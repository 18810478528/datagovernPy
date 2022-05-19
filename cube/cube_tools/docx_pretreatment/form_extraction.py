#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@author: LiXing
update: HuZhe: 2022/05/12
"""
import re
import math

from cube.cube_tools.docx_pretreatment.func import FormExtractionFunc
from cube.cube_tools.seg_mark.seg_mark import SegMark
from cube.database.redis.base_func import RedisBaseOP
from cube.utils.base_func1 import TypeJudgment


serial_start = re.compile(r'^[0-9a-z]+[、. ．].*')
match_fh = re.compile(r"[。！!?？]")
match_num = re.compile(u"[0-9]")
match_brackets = re.compile(r'[(（](.*?)[）)]', re.S)


class FormExtraction(FormExtractionFunc):
    def __init__(self):
        redis_obj = RedisBaseOP()
        self.paragraph_seg_mark = SegMark()
        self.unit_words = redis_obj.get_hash('words_dict', 'unit_words')

    def measuring_unit(self, table_cell):
        """
        判断表头，给内容去掉空格和计量单位，取出计量单位
        :param table_cell: 单元格内容 table_cell[i][j] [0]=内容 [1]=表头赋值（0/1） [7]=计量单位
        """
        table_content, table_head, table_unit = table_cell[0].replace(" ", ""), table_cell[1], table_cell[7]
        pp_other = self.paragraph_seg_mark.paragraph_seg_mark(table_content)
        have_fh = match_fh.findall(table_content)
        have_chinese = TypeJudgment.is_chinese(table_content)
        # 1. 包含t_且没有数字的为表头。2. 序号开头且有汉字的为表头
        if (('t_' in pp_other) and (table_head == 1) and (not match_num.search(table_content))) \
                or (serial_start.match(table_content) and TypeJudgment.is_chinese(table_content)):
            table_content, table_head = re.sub(r'^[0-9a-z]+[、. ．]', '', table_content), 0
        # 如果有括号，并且括号中的内容是计量单位（1.有/;2.没有英文;3.可以匹配到计量单位字典）
        elif (('(' in table_content) or ('（' in table_content)) and have_chinese:
            findall = re.findall(r'[(（](.*?)[）)]', table_content)[-1]
            have_chinese = TypeJudgment.is_chinese(findall)
            table_content = re.sub(match_brackets, '', table_content)
            if findall and (('/' in findall) or (not have_chinese) or (self.unit_words.get(findall, None))):
                table_unit, table_head = findall, 0
        # 如果有逗号，并且逗号后面的内容是计量单位（1.没有英文;2.可以匹配到计量单位字典）
        elif '，' in table_content or ',' in table_content:
            table_content = table_content.replace(',', '，')
            sp = table_content.split('，')[-1]
            have_chinese = TypeJudgment.is_chinese(sp)
            if sp and (not have_chinese or self.unit_words.get(sp, None)):
                table_unit, table_head = sp, 0
                table_content = table_content.replace('，' + sp, "")
        # 包含pp ||分隔之后长度<5 且最后一个pd为计量单位的为表头
        elif('pp' in pp_other) and (table_head == 1) and (not have_fh) and (len(table_content) <= 20):
            pp_other_sp = [i for i in pp_other.split('||') if i != ""]
            if len(pp_other_sp) < 5:
                table_head = 0
                pd = pp_other_sp[-1].split('./')[0]
                if self.unit_words.get(pd):
                    table_unit, table_content = pd, table_content.rstrip(pd)
        table_cell[0], table_cell[1], table_cell[7] = table_content, table_head, table_unit

    def measuring_unit_small(self, table_cell):
        """最后一个pd是计量单位的情况
        """
        table_content, table_unit = table_cell[0].replace(" ", ""), table_cell[7]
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
        for row in table_output:
            row_head_len = len([i for i in row if i[1] == 0])
            for table_cell in row:
                if row_head_len >= 2:
                    if table_cell[0]:
                        table_cell[1] = 0
                        self.measuring_unit_small(table_cell)
                self.y_header(table_cell, pre_row)
            pre_row = row
        # # 输出
        result = self.output_result(table_output)
        return result

    def two_dimensional_portrait(self, table_output):
        """二维表 纵向
        """
        # 合并表头处理
        first_cell, pre_row = table_output[0][0], None
        for row in table_output:
            pre_cell = None
            for table_cell in row:
                cell_content, cell_head, cell_unit = table_cell[0], table_cell[1], table_cell[7]
                # 利用合并单元格确定表头
                if (set(first_cell[2]) >= set(table_cell[2])) and (cell_content != ""):
                    cell_head = 0
                    self.measuring_unit_small(table_cell)
                try:
                    if pre_row:
                        # 循环上一行单元格
                        for pre_row_cell in pre_row:
                            # 遇到x方向索引相等的表头，x方向表头赋值为该单元格合并表头
                            if (table_cell[2] == pre_row_cell[2]) and (pre_row_cell[1] == 0):
                                table_cell[4] = pre_row_cell[6]
                                if pre_row_cell[7]:
                                    cell_unit = pre_row_cell[7]
                            # 遇到x方向索引相等的数据，x方向表头赋值为该单元格x方向表头
                            elif (set(table_cell[2]) <= set(pre_row_cell[2])) and (pre_row_cell[1] == 1):
                                table_cell[4] = pre_row_cell[4]
                                if pre_row_cell[7]:
                                    cell_unit = pre_row_cell[7]
                        table_cell[0], table_cell[1], table_cell[7] = cell_content, cell_head, cell_unit
                except:
                    pass
                self.x_header(table_cell, pre_cell)
                pre_cell = table_cell
            pre_row = row
        result = self.output_result(table_output, 1)
        return result

    def no_dimensional_table(self, table_output):
        """复杂表处理
        """
        # 每行是表头的个数大于等于4个，这一行则全是表头
        for row in table_output:
            row_head_len = len([i for i in row if i[1] == 0])
            if row_head_len >= 4:
                for table_cell in row:
                    cell_content = table_cell[0]
                    if cell_content and TypeJudgment.is_chinese(cell_content):
                        table_cell[1] = 0
                        self.measuring_unit_small(table_cell)
        # 如果前两行表头个数大于6，则按二维表处理
        pre_two_head_len = 0
        for row in table_output[:2]:
            row_head_len = len([i for i in row if i[1] == 0])
            pre_two_head_len += row_head_len
        if pre_two_head_len >= 6:
            pre_row = None
            for row in table_output:
                for table_cell in row:
                    self.y_header(table_cell, pre_row)
                pre_row = row
        # 复杂表输出
        else:
            pre_row = None
            for row in table_output:
                pre_cell = None
                for table_cell in row:
                    self.x_header(table_cell, pre_cell)
                    self.y_header(table_cell, pre_row)
                    pre_cell = table_cell
                pre_row = row
        result = self.output_result(table_output)
        return result

    def special_table_handle(self, table_output):
        """特殊表处理
        """
        pre_row = None
        for row in table_output:
            row_head_len = len([i for i in row if i[1] == 0])
            # 每行是表头的个数大于等于2个，这一行则全是表头
            if row_head_len >= 2:
                for table_cell in row:
                    cell_content = table_cell[0]
                    if cell_content and TypeJudgment.is_chinese(cell_content):
                        table_cell[1] = 0
                        self.measuring_unit_small(table_cell)
            else:
                for table_cell in row:
                    table_cell[1] = 1
            for table_cell in row:
                self.y_header(table_cell, pre_row)
            pre_row = row
        result = self.output_result(table_output)
        return result

    def convert_table_to_text(self, table_block):
        """表格处理main函数
        :param table_block:
        :return:
        """
        old_table = []
        # 按行读取表格
        for row in table_block.rows[:]:
            row_content = []
            try:
                for cell in row.cells[:]:  # 读一行中的所有单元格
                    row_content.append(cell.text)
            except:
                continue
            old_table.append(row_content)
        # 把整体的表格进行合并
        merge_list = self.table_merge_cell(old_table)
        # 统一每个内容的格式
        table_output = self.uniform_cell_format(merge_list)
        # 判断表头
        for i in range(len(table_output)):
            for j in range(len(table_output[i])):
                self.measuring_unit(table_output[i][j])
        # 行列数
        row_num, cols_num, table_output_new = self.count_cols_number(table_output)
        # 如果表格只有两列
        if cols_num == 2:
            table_output_new = self.tow_cols_table(table_output_new)
            result = self.output_result(table_output_new)
        else:
            # 右下角单元格总数、数据数
            count_all, count_pd = self.two_dimension_true(table_output, row_num)
            # 表格只有一行的情况处理
            if row_num == 1:
                table_output = self.one_row_table(table_output)
                result = self.output_result(table_output)
            # 如果右下角单元格数不为0
            elif count_all or count_pd:
                # 二维表
                if count_pd/count_all > 0.95:
                    # 右下角全部赋为数据
                    for i in range(math.ceil(row_num / 2), row_num):
                        for j in range(math.ceil(len(table_output[i]) / 2), len(table_output[i])):
                            table_output[i][j][1] = 1
                    # 第一、二行为表头的个数, 第一、二列为表头的个数
                    row_count, row_head_count, col_count, col_head_count = self.count_header_number(table_output)
                    # 列为表头
                    if (col_head_count/col_count) > (row_head_count/row_count):
                        result = self.two_dimensional_portrait(table_output)
                    # 行为表头
                    else:
                        result = self.two_dimensional_horizontal(table_output)
                else:
                    # 复杂表
                    result = self.no_dimensional_table(table_output)
            else:
                # 其他
                result = self.special_table_handle(table_output)
        return result
