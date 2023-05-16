#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@author: LiXing
update: HuZhe: 2022/05/12
"""
import re

from cube.cube_tools.docx_pretreatment.constant import BaseConstant
from cube.cube_tools.docx_pretreatment.func import FormExtractionFunc
from cube.utils.base_func1 import TypeJudgment
from cube.utils.para import word_split, special_split

serial_start = re.compile(r'^[0-9a-z]+[、. ．]')
match_start_num = re.compile(r'^\d*[.]\d*')
match_fh = re.compile(r"[。！!?？]")
match_num = re.compile(u"[0-9]")
match_brackets = re.compile(r'[(（](.*?)[）)]', re.S)


class FormExtraction(FormExtractionFunc):
    """表格加工抽取
    """
    def __init__(self):
        super().__init__()

    def measuring_unit(self, table_cell):
        """
        判断表头，给内容去掉空格和计量单位，取出计量单位
        :param table_cell: 单元格内容 table_cell[i][j] [0]=内容 [1]=表头赋值（0/1） [7]=计量单位
        """
        table_content, table_head, table_unit = table_cell[0], table_cell[1], table_cell[7]
        have_fh = match_fh.findall(table_content)
        have_chinese = TypeJudgment.is_chinese(table_content)
        if not table_content or have_fh or len(table_content) >= 19 or len(table_content) == 1:
            return
        # 1.在默认列表中 。2. 序号开头且有汉字的为表头
        if (table_content in BaseConstant.default_table_head) or 'θ' in table_content:
            table_head = 0
        # elif serial_start.match(table_content) and have_chinese:
        #     if match_start_num.match(table_content):
        #         if float(match_start_num.match(table_content).group()) < 30:
        #             table_content, table_head = re.sub(serial_start, '', table_content), 0
        #     else:
        #         table_content, table_head = re.sub(serial_start, '', table_content), 0
        # 分号结尾
        elif table_content.endswith(':') or table_content.endswith('：'):
            table_content, table_head = re.sub(r'[:：]', '', table_content), 0
        # 如果有括号，并且括号中的内容是计量单位（1.有/;2.没有英文;3.可以匹配到计量单位字典）
        if table_content.endswith(')') or table_content.endswith('）'):
            table_content1 = match_brackets.findall(table_content)
            if not table_content1 or TypeJudgment.fun_isdigit(table_content):
                pass
            else:
                brackets_val = table_content1[-1]
                brackets_have_chinese = TypeJudgment.is_chinese(brackets_val)
                table_content = re.sub(match_brackets, '', table_content)
                if brackets_val and (brackets_val not in BaseConstant.brackets_val_not_unit) and \
                        (('/' in brackets_val) or (not brackets_have_chinese) or (self.unit_words.get(brackets_val, None))):
                    table_unit, table_head = brackets_val, 0
                    # 如果该单元格只有单位
                    if table_content == '':
                        table_content = '：'
        # 如果有逗号，并且逗号后面的内容是计量单位（1.没有英文;2.可以匹配到计量单位字典）
        elif have_chinese and ('，' in table_content or ',' in table_content):
            table_content = table_content.replace(',', '，')
            sp = table_content.split('，')[-1]
            sp_have_chinese = TypeJudgment.is_chinese(sp)
            if sp and (not sp_have_chinese or self.unit_words.get(sp, None)):
                table_unit, table_head = sp, 0
                table_content = table_content.replace('，' + sp, "")
        # 分词后判断
        if have_chinese and table_head == 1:
            table_content1 = re.sub(match_brackets, '', table_content)
            content_seg_mark = self.paragraph_seg_mark.paragraph_seg_mark(table_content1)
            if not content_seg_mark:
                return
            seg_mark_sp = [i for i in content_seg_mark.split(word_split) if i != ""]
            last_word, last_type_code = seg_mark_sp[-1].split('./')[0], seg_mark_sp[-1].split('./')[-1]
            # 包含t_且没有数字的为表头
            if (last_type_code == 't_') and (not match_num.search(table_content)):
                table_head = 0
            # 包含pp ||分隔之后长度<5 且最后一个pd为计量单位的为表头
            elif('pp' in content_seg_mark) and (not have_fh) and (len(table_content) <= 20):
                if last_type_code.replace(special_split, '') == 'pp':
                    table_head = 0
                if len(seg_mark_sp) < 5 and self.unit_words.get(last_word):
                    table_head, table_unit, table_content = 0, last_word, table_content.rstrip(last_word)
            # 活动定为表头
            if table_head == 1 and table_cell[2] == [0] and (not have_fh) and (len(table_content) <= 15) \
                and special_split in content_seg_mark \
                    and (('pm' in content_seg_mark) or ('v_' in content_seg_mark) or ('b_' in content_seg_mark)):
                if last_type_code.replace(special_split, '') in ['pm', 'v_', 'b_'] and len(table_cell[3]) > 2:
                    table_head = 0
        if table_head == 0:
            table_content = re.sub(r'[:：]', '', table_content)
        table_cell[0], table_cell[1], table_cell[7] = table_content, table_head, table_unit
        # 钻井液体系特殊情况
        if '钻井液体系' in table_content and len(table_content) > 6:
            table_cell[1] = 1

    def measuring_unit_small(self, table_cell):
        """最后一个pd是计量单位的情况
        """
        table_content, table_unit = table_cell[0], table_cell[7]
        pp_other = self.paragraph_seg_mark.paragraph_seg_mark(table_content)
        pp_other_sp = pp_other.split('||')
        if len(pp_other_sp) <= 5:
            try:
                pd = pp_other_sp[-1].split('./')[0]
                if self.unit_words.get(pd, None):
                    table_unit, table_content = pd, table_content.rstrip(pd)
            except IndexError:
                pass
        table_cell[0], table_cell[7] = table_content, table_unit

    def two_dimensional_horizontal(self, table_output):
        """二维表 横向
        """
        pre_row = None
        for index, row in enumerate(table_output):
            row_head_len = len([i for i in row if i[1] == 0])
            for cell_index, table_cell in enumerate(row):
                cell_content, cell_head, cell_unit = table_cell[0], table_cell[1], table_cell[7]
                # 该行表头数超过2，则该行所有单元格都赋值为表头
                if not cell_content or TypeJudgment.is_chinese(cell_content) == 0:
                    pass
                elif not pre_row or (row_head_len >= 2 and index <= 2):
                    cell_head = 0
                    self.measuring_unit_small(table_cell)
                # x方向索引<上一行为表头的单元格，该单元格赋值为表头
                elif pre_row and index <= 2:
                    # 循环上一行单元格
                    for pre_row_cell in pre_row:
                        # 遇到x方向索引相等的表头，x方向表头赋值为该单元格合并表头
                        if (set(table_cell[2]) < set(pre_row_cell[2]) or cell_content == pre_row_cell[0]) and (pre_row_cell[1] == 0):
                            cell_head, table_cell[4] = 0, pre_row_cell[6]
                            cell_unit = pre_row_cell[7] if pre_row_cell[7] else cell_unit
                            break
                table_cell[0], table_cell[1], table_cell[7] = cell_content, cell_head, cell_unit
                try:
                    next_cell = row[cell_index+1]
                except:
                    next_cell = None
                self.y_header(table_cell, next_cell, pre_row)
            pre_row = row
        # # 输出
        have_pd_str, only_head_str = self.output_result(table_output)
        return have_pd_str, only_head_str

    def two_dimensional_portrait(self, table_output, cols_num):
        """二维表 纵向
        """
        # 合并表头处理
        for row in table_output:
            pre_cell = None
            for index, table_cell in enumerate(row):
                cell_content, cell_head, cell_unit = table_cell[0], table_cell[1], table_cell[7]
                if not cell_content or index > 2:
                    pass
                # 第一列为表头
                elif not pre_cell:
                    cell_head = 0
                    self.measuring_unit_small(table_cell)
                elif (set(table_cell[3]) < set(pre_cell[3])) and (pre_cell[1] == 0):
                    cell_head = 0
                    self.measuring_unit_small(table_cell)
                table_cell[0], table_cell[1], table_cell[7] = cell_content, cell_head, cell_unit
                self.x_header(table_cell, pre_cell)
                pre_cell = table_cell
        have_pd_str, only_head_str = self.output_result(table_output, cols_num)
        return have_pd_str, only_head_str

    def no_dimensional_table(self, table_output):
        """复杂表处理
        """
        # 每行是表头的个数大于一半，且行数<2，这一行则全是表头
        row_index = 0
        for row in table_output:
            row_head_len = len([i for i in row if i[1] == 0])
            head_rate = row_head_len/len(row)
            if head_rate > 0.5 and row_index < 2:
                for table_cell in row:
                    cell_content = table_cell[0]
                    if cell_content and TypeJudgment.is_chinese(cell_content):
                        table_cell[1] = 0
                        self.measuring_unit_small(table_cell)
            row_index += 1
        # 复杂表输出
        pre_row = None
        for row in table_output:
            pre_cell = None
            for cell_index, table_cell in enumerate(row):
                if table_cell[0] == "0.3":
                    a = 1
                self.x_header(table_cell, pre_cell)
                try:
                    next_cell = row[cell_index+1]
                except:
                    next_cell = None
                self.y_header(table_cell, next_cell, pre_row)
                pre_cell = table_cell
            pre_row = row
        have_pd_str, only_head_str = self.output_result(table_output)
        return have_pd_str, only_head_str

    def convert_table_to_text(self, table_block, table_title):
        """表格处理main函数
        :param table_block:
        :param table_title: 当前标题
        :return:
        """
        # 读取表格内容
        old_table = self.get_table_raw_data(table_block, table_title)
        # 把整体的表格进行合并
        merge_list = self.table_merge_cell(old_table)
        # 横向拆分表格
        table_output_list = self.table_horizontal_split(merge_list)
        have_pd_list, only_head_list = [], []
        # 判断表头， 纵向拆分表格
        table_output_list1 = []
        for table_output in table_output_list:
            # 判断表头
            for row in table_output:
                for table_cell in row:
                    self.measuring_unit(table_cell)
            # 纵向拆分表格
            min_table_output_list = self.table_vertical_split(table_output)
            if min_table_output_list:
                table_output_list1.extend(min_table_output_list)
            else:
                table_output_list1.append(table_output)
        # 循环处理
        for table_output in table_output_list1:
            # 行列数
            row_num, cols_num, table_output_new = self.count_cols_number(table_output)
            # 提取表格中的标题
            table_heading = ''
            if cols_num > 2 and row_num > 1:
                table_heading = self.extract_table_heading(table_output)
            # 如果表格只有两列
            if cols_num == 2:
                table_output_new = self.tow_cols_table(table_output_new)
                have_pd_str, only_head_str = self.output_result(table_output_new)
            else:
                # 右下角单元格总数、数据数
                is_two_dimension = self.two_dimension_true(table_output, row_num)
                # 表格只有一行的情况处理
                if row_num == 1:
                    table_output = self.one_row_table(table_output)
                    have_pd_str, only_head_str = self.output_result(table_output)
                # 二维表
                elif is_two_dimension:
                    # # 第一、二行为表头的个数, 第一、二列为表头的个数
                    # is_portrait = self.two_dimension_is_portrait(table_output)
                    # # 列为表头
                    # if is_portrait == 1:
                    #     have_pd_str, only_head_str = self.two_dimensional_portrait(table_output, cols_num)
                    # # 行为表头
                    # elif is_portrait == 0:
                    #     have_pd_str, only_head_str = self.two_dimensional_horizontal(table_output)
                    # # 三维表
                    # else:
                    have_pd_str, only_head_str = self.no_dimensional_table(table_output)
                else:
                    # 复杂表
                    have_pd_str, only_head_str = self.no_dimensional_table(table_output)
            if table_heading:
                have_pd_str = have_pd_str.replace(table_heading, '')
                have_pd_list.append('&&'+table_heading)
                only_head_str = only_head_str.replace(table_heading, '')
                only_head_list.append('&&'+table_heading)
            have_pd_list.append(have_pd_str)
            only_head_list.append(only_head_str)
        return have_pd_list, only_head_list
