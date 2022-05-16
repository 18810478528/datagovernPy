#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@author: LiXing
update: HuZhe: 2022/05/12
"""
import re
import pandas
import math

from cube.cube_tools.docx_pretreatment.func import FormExtractionBase
from cube.cube_tools.seg_mark.seg_mark import SegMark
from cube.database.redis.base_func import RedisBaseOP
from cube.utils.base_func1 import TypeJudgment


serial_start = re.compile(r'^[0-9a-z]+[、. ．].*')
match_fh = re.compile(r"[。！!?？]")
match_num = re.compile(u"[0-9]")
match_brackets = re.compile(r'[(（](.*?)[）)]', re.S)


class FormExtraction(object):
    def __init__(self):
        redis_obj = RedisBaseOP()
        self.paragraph_seg_mark = SegMark()
        self.unit_words = redis_obj.get_hash('words_dict', 'unit_words')

    def measuring_unit(self, table_output):
        """
        判断表头，给内容去掉空格和计量单位，取出计量单位
        :param table_output: 单元格内容 table_output[i][j] [0]=内容 [1]=表头赋值（0/1） [7]=计量单位
        """
        table_content, table_val, table_unit = table_output[0].replace(" ", ""), table_output[1], table_output[7]
        pp_other = self.paragraph_seg_mark.paragraph_seg_mark(table_content)
        have_fh = match_fh.findall(table_content)
        have_chinese = TypeJudgment.is_chinese(table_content)
        # 1. 包含t_且没有数字的为表头。2. 序号开头且有汉字的为表头
        if (('t_' in pp_other) and (table_val == 1) and (not match_num.search(table_content))) \
                or (serial_start.match(table_content) and TypeJudgment.is_chinese(table_content)):
            table_content, table_val = re.sub(r'^[0-9a-z]+[、. ．]', '', table_content), 0
        # 如果有括号，并且括号中的内容是计量单位（1.有/;2.没有英文;3.可以匹配到计量单位字典）
        elif (('(' in table_content) or ('（' in table_content)) and have_chinese:
            findall = re.findall(r'[(（](.*?)[）)]', table_content)[-1]
            have_chinese = TypeJudgment.is_chinese(findall)
            table_content = re.sub(match_brackets, '', table_content)
            if findall and (('/' in findall) or (not have_chinese) or (self.unit_words.get(findall, None))):
                table_unit, table_val = findall, 0
        # 如果有逗号，并且逗号后面的内容是计量单位（1.没有英文;2.可以匹配到计量单位字典）
        elif '，' in table_content or ',' in table_content:
            table_content = table_content.replace(',', '，')
            sp = table_content.split('，')[-1]
            have_chinese = TypeJudgment.is_chinese(sp)
            if sp and (not have_chinese or self.unit_words.get(sp, None)):
                table_unit, table_val = sp, 0
                table_content = table_content.replace('，' + sp, "")
        # 包含pp ||分隔之后长度<5 且最后一个pd为计量单位的为表头
        elif('pp' in pp_other) and (table_val == 1) and (not have_fh) and (len(table_content) <= 20):
            pp_other_sp = [i for i in pp_other.split('||') if i != ""]
            if len(pp_other_sp) < 5:
                table_val = 0
                pd = pp_other_sp[-1].split('./')[0]
                if self.unit_words.get(pd):
                    table_unit, table_content = pd, table_content.rstrip(pd)
        table_output[0], table_output[1], table_output[7] = table_content, table_val, table_unit

    def measuring_unit_small(self, table_output, i, j):
        """最后一个pd是计量单位的情况
        """
        pp_other = self.paragraph_seg_mark.paragraph_seg_mark(table_output[i][j][0])
        pp_other_sp = pp_other.split('||')
        pp_other_sp = [i for i in pp_other_sp if i != ""]
        if len(pp_other_sp) <= 5:
            table_output[i][j][0] = table_output[i][j][0].replace(" ", "")
            try:
                pd = pp_other_sp[-1].split('./')[0]
                if self.unit_words.get(pd, None):
                    table_output[i][j][7] = pd
                    table_output[i][j][0] = table_output[i][j][0].rstrip(pd)
            except IndexError:
                pass

    @staticmethod
    def two_true(table_output):
        """
        :param table_output: 用于给table_output[i][j][0]==''的去掉table_output[i][j]
        :return: size 大小，table_output_new,去掉空格的 便于 两列的表格数据内容获取表头方便
        """
        table_output_new = []
        # 去掉空的元素
        for i in table_output:
            table_output_hang = []
            for j in i:
                if j[0] != '':
                    table_output_hang.append(j)
            table_output_new.append(table_output_hang)
        # 列
        size_1 = pandas.DataFrame(table_output_new).shape[1]
        return size_1, table_output_new

    def tow_table(self, table_output_new):
        """
        :param table_output_new: 两列的 表进行处理
        :return:
        """
        # 判断第一行第二个是 数据,第一列是表头
        try:
            if table_output_new[0][1][1] == 1:
                for i in range(len(table_output_new)):
                    # 提高表头精度
                    try:
                        table_output_new[i][0][1] = 0
                        for j in range(len(table_output_new[i])):
                            # x表头
                            if table_output_new[i][j][1] == 1:
                                table_output_new[i][j][4] = table_output_new[i][j - 1][0]
                                table_output_new[i][j][7] = table_output_new[i][j - 1][7]
                            self.output_format(table_output_new, i, j)
                    except IndexError:
                        pass
            # 否则第一行是表头
            else:
                for i in range(len(table_output_new)):
                    for j in range(len(table_output_new[i])):
                        table_output_new[0][j][1] = 0
                        # y表头
                        if table_output_new[i][j][1] == 1:
                            for k in table_output_new[i - 1]:
                                if k[1] == 0 and k[2] == table_output_new[i][j][2]:
                                    table_output_new[i][j][5] = k[0]
                                    table_output_new[i][j][7] = k[7]
                                elif k[1] == 1 and k[2] == table_output_new[i][j][2]:
                                    table_output_new[i][j][5] = k[5]
                                    table_output_new[i][j][7] = k[7]
                        self.output_format(table_output_new, i, j)
        except IndexError:
            pass
        return table_output_new

    def one_table(self, table_output):
        """
        :param table_output: 只有一行的表
        :return:
        """
        for i in range(len(table_output)):
            for j in range(len(table_output[i])):
                if table_output[i][j][1] == 1:
                    if table_output[i][j - 1][1] == 0 and table_output[i][j][3] == table_output[i][j - 1][3]:
                        # x表头
                        table_output[i][j][4] = table_output[i][j - 1][0]

                    if table_output[i][j - 1][1] == 1 and table_output[i][j][3] == table_output[i][j - 1][3] and \
                            table_output[i][j - 1][4] != '':
                        table_output[i][j][4] = table_output[i][j - 1][4]
                self.output_format(table_output, i, j)
        return table_output

    @staticmethod
    def two_dimension_true(table_output):
        size2_1 = pandas.DataFrame(table_output).shape[0]
        count_all = 0
        count_1 = 0
        for i in range(math.ceil(size2_1 / 2), size2_1):
            for j in range(math.ceil(len(table_output[i]) / 2), len(table_output[i])):
                count_all = count_all + 1
                a = table_output[i][j][0]
                if a == '距井口':
                    b = 1
                if table_output[i][j][1] == 1:
                    count_1 += 1
        return count_all, count_1

    @staticmethod
    def output_format(table_output, i, j):
        """
        表头/数据分别输出的格式设置
        :param table_output:
        :param i:
        :param j:
        :return:
        """
        if table_output[i][j][1] == 0:
            if (table_output[i][j][4] == '') and (table_output[i][j][5] == ''):
                table_output[i][j][6] = table_output[i][j][0]
            # Y表头为空、x表头不为空
            elif (table_output[i][j][4] == '') and (table_output[i][j][5] != ''):
                table_output[i][j][6] = table_output[i][j][5] + table_output[i][j][0]
            # Y表头不为空、x表头空
            elif (table_output[i][j][4] != '') and (table_output[i][j][5] == ''):
                table_output[i][j][6] = table_output[i][j][4] + table_output[i][j][0]
            elif (table_output[i][j][4] != '') and (table_output[i][j][5] != ''):
                if len(table_output[i][j][4]) > len(table_output[i][j][5]):
                    table_output[i][j][6] = table_output[i][j][4] + table_output[i][j][0]
                else:
                    table_output[i][j][6] = table_output[i][j][5] + table_output[i][j][0]
        else:
            if table_output[i][j][4] != '' and table_output[i][j][5] == '':
                if table_output[i][j][0].replace(" ","") == '':
                    table_output[i][j][6] = table_output[i][j][4] + "--，" + table_output[i][j][0]+ "/=，"
                else:
                    table_output[i][j][6] = table_output[i][j][4] + "--，" + table_output[i][j][0] + \
                                                    table_output[i][j][7] + "/=，"

            elif table_output[i][j][4] == '' and table_output[i][j][5] != '':
                if table_output[i][j][0].replace(" ", "") == '':
                    table_output[i][j][6] = table_output[i][j][5] + "--，" + table_output[i][j][0] + "/=，"
                else:
                    table_output[i][j][6] = table_output[i][j][5] + "--，" + table_output[i][j][0] + \
                                            table_output[i][j][7] + "/=，"

            elif table_output[i][j][4] == '' and table_output[i][j][5] == '':
                table_output[i][j][6] = table_output[i][j][0]
            elif (table_output[i][j][4] != '') and (table_output[i][j][5] != ''):

                if len(table_output[i][j][4]) > len(table_output[i][j][5]):
                    if table_output[i][j][0].replace(" ", "") == '':
                        table_output[i][j][6] = table_output[i][j][4] + "--，" + table_output[i][j][0] + "/=，"
                    else:
                        table_output[i][j][6] = table_output[i][j][4] + "--，" + table_output[i][j][0] + \
                                                table_output[i][j][7] + "/=，"
                else:
                    if table_output[i][j][0].replace(" ", "") == '':
                        table_output[i][j][6] = table_output[i][j][5] + "--，" + table_output[i][j][0] + "/=，"
                    else:
                        table_output[i][j][6] = table_output[i][j][5] + "--，" + table_output[i][j][0] + \
                                                table_output[i][j][7] + "/=，"
            # elif table_output[i][j][0] == '':
            #     table_output[i][j][6] = table_output[i][j][5] + "--，" + \
            #                             table_output[i][j][0] + "/=，"

    def x_header(self, table_output, i, j):
        """
        x方向表头
        :param table_output:
        :param i:
        :param j:
        :return:
        """
        a = table_output[i][j]
        if table_output[i][j][1] == 0:
            if j - 1 != -1:
                # 当前表头的前一个是表头且Y方向索引列表包含当前的Y方向索引列表
                if (set(table_output[i][j][3]) < set(table_output[i][j - 1][3])) and (
                        table_output[i][j - 1][1] == 0):
                    table_output[i][j][4] = table_output[i][j - 1][6]
                # 当前表头的前一个的Y方向索引列表相等当前的Y方向索引列表 且 内容相同
            # 合并表头
            self.output_format(table_output, i, j)
        else:
            # x方向表头
            if j - 1 != -1:
                if table_output[i][j - 1][1] == 0:
                    table_output[i][j][4] = table_output[i][j - 1][6]
                    if table_output[i][j - 1][7] != '':
                        table_output[i][j][7] = table_output[i][j - 1][7]
                elif table_output[i][j - 1][1] == 1:
                    table_output[i][j][4] = table_output[i][j - 1][4]
                    if table_output[i][j - 1][7] != '':
                        table_output[i][j][7] = table_output[i][j - 1][7]
            # 合并表头
            self.output_format(table_output, i, j)

    def y_header(self, table_output, i, j):
        """
        y方向表头
        :param table_output:
        :param i:
        :param j:
        :return:
        """
        b = table_output[i][j]
        if table_output[i][j][1] == 0:
            # y方向表头
            if i - 1 != -1:
                for k in table_output[i - 1]:
                    # 包含 且是表头
                    if (set(table_output[i][j][2]) < set(k[2])) and (k[1] == 0):
                        table_output[i][j][5] = k[6]
                    # x方向索引相等 且内容相等
                    elif (table_output[i][j][2] == k[2]) and (
                            table_output[i][j][0] == k[0]):
                        table_output[i][j][5] = k[5]

            # 合并表头
            self.output_format(table_output, i, j)
        else:
            # y方向表头
            if i - 1 != -1:
                for k in table_output[i - 1]:
                    if (set(table_output[i][j][2]) <= set(k[2])) and (k[1] == 0):
                        table_output[i][j][5] = k[6]
                        if k[7] != '':
                            table_output[i][j][7] = k[7]
                    # x方向索引相等 且内容相等
                    elif (set(table_output[i][j][2]) <= set(k[2])) and (k[1] == 1):
                        table_output[i][j][5] = k[5]
                        if k[7] != '':
                            table_output[i][j][7] = k[7]
            # 合并表头
            self.output_format(table_output, i, j)

    @staticmethod
    def output_result(table_output):
        """
        输出最后结果
        :param table_output:
        :return:
        """
        data = []
        data_all = []
        key_data = []
        for i in range(len(table_output)):
            row_data = []
            for j in range(len(table_output[i])):
                if table_output[i][j][1] == 0:
                    key_data.append(table_output[i][j][0])
                if table_output[i][j][1] == 1:
                    if '--，' in table_output[i][j][6]:
                        row_data.append(table_output[i][j][6])
                    else:
                        data.append(table_output[i][j][6])
            row_data_str = ''.join(row_data)
            if row_data_str in data_all:
                pass
            else:
                data_all.append(row_data_str)
        data_str = ' '.join(set(data))
        data_all.append(data_str)
        data_all_str = '\n'.join(data_all)
        key_data = '，'.join(set(key_data))
        # print(data_all_str)
        # print("====")
        # print(key_data)
        return [data_all_str, key_data]

    def data_processing(self, table_block):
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
        base_obj = FormExtractionBase()
        merge_list = base_obj.table_merge_cell(old_table)
        # 统一每个内容的格式
        table_output = base_obj.data_handle(merge_list)
        # 大概判断是表头，其中有小部分可能没判断出来
        for i in range(len(table_output)):
            for j in range(len(table_output[i])):
                self.measuring_unit(table_output[i][j])

        # 判断表格两列
        size_all, table_output_new = self.two_true(table_output)
        if size_all == 2:
            table_output_new = self.tow_table(table_output_new)
            result = self.output_result(table_output_new)
            return result
        else:
            size2_1 = pandas.DataFrame(table_output).shape[0]
            # size2_2 = pandas.DataFrame(table_output).shape[1]
            # 列
            # print(size2_1, size2_2)
            count_all, count_1 = self.two_dimension_true(table_output)

            if size2_1 == 1:
                table_output = self.one_table(table_output)
                result = self.output_result(table_output)
                return result

            elif count_all != 0 or count_1 != 0:
                if count_1/count_all > 0.95:
                    for i in range(math.ceil(size2_1 / 2), size2_1):
                        for j in range(math.ceil(len(table_output[i]) / 2), len(table_output[i])):
                            table_output[i][j][1] = 1
                    # 第一、二行为表头的个数
                    count_0_hang = 0
                    count_hang = 0
                    for i in table_output[0]:
                        count_hang += 1
                        try:
                            if i[1] == 0:
                                count_0_hang += 1
                        except IndexError:
                            pass
                    for i in table_output[1]:
                        count_hang += 1
                        try:
                            if i[1] == 0:
                                count_0_hang += 1
                        except IndexError:
                            pass
                    # 第一、二列为表头的个数
                    count_0_lie = 0
                    count_lie = 0
                    for i in table_output:

                        try:
                            if i[0][1] == 0:
                                count_lie += 1
                                count_0_lie += 1
                            elif i[0][1] == 1:
                                count_lie += 1
                        except IndexError:
                            pass
                        try:
                            if i[1][1] == 0:
                                count_lie += 1
                                count_0_lie += 1
                            elif i[0][1] == 1:
                                count_lie += 1
                        except IndexError:
                            pass
                    # print(count_0_lie/count_lie, "  行：", count_0_hang/count_hang)

                    # 第一列为表头
                    if (count_0_lie/count_lie) >( count_0_hang/count_hang):
                        # 列都为表头  为空 没有汉字的除外
                        # print("列为表头")
                        zhmodel = re.compile(u'[\u4e00-\u9fa5]')
                        for i in range(len(table_output)):
                            for j in range(len(table_output[i])):
                                match = zhmodel.search(table_output[i][j][0])
                                if (set(table_output[0][0][2]) >= set(table_output[i][j][2])) and (table_output[i][j][0] != ""):
                                    table_output[i][j][1] = 0
                                    table_output[i][j][0] = table_output[i][j][0].replace(" ", "")
                                    self.measuring_unit_small(table_output, i, j)
                                # else:
                                #     table_output[i][j][1] = 1

                                try:
                                    # y方向表头
                                    if i - 1 != -1:
                                        for k in table_output[i - 1]:
                                            if (table_output[i][j][2] == k[2]) and (k[1] == 0):
                                                table_output[i][j][4] = k[6]
                                                if k[7] != '':
                                                    table_output[i][j][7] = k[7]
                                            # x方向索引相等 且内容相等
                                            elif (set(table_output[i][j][2]) <= set(k[2])) and (k[1] == 1):
                                                table_output[i][j][4] = k[4]
                                                if k[7] != '':
                                                    table_output[i][j][7] = k[7]
                                except:
                                    pass

                        # 找x表头
                        for i in range(len(table_output)):
                            for j in range(len(table_output[i])):
                                self.x_header(table_output, i, j)
                        result = self.output_result(table_output)
                        return result

                    elif (count_0_lie/count_lie) <= (count_0_hang/count_hang):
                        # print("行为表头")
                        zhmodel = re.compile(u'[\u4e00-\u9fa5]')
                        for i in range(len(table_output)):
                            count = 0
                            for j in range(len(table_output[i])):
                                if table_output[i][j][1] == 0:
                                    count += 1
                            # 每行是表头的个数大于等于2个，这一行则全是表头
                            if count >=2:
                                for j in range(len(table_output[i])):
                                    match = zhmodel.search(table_output[i][j][0])
                                    if table_output[i][j][0] != "":
                                        table_output[i][j][1] = 0
                                        table_output[i][j][0] = table_output[i][j][0].replace(" ", "")
                                        self.measuring_unit_small(table_output, i, j)
                            # else:
                            #     for j in range(len(table_output[i])):
                            #         table_output[i][j][1] = 1
                        for i in range(len(table_output)):
                            for j in range(len(table_output[i])):
                                # y方向表头
                                self.y_header(table_output, i, j)
                        result = self.output_result(table_output)
                        return result
                    # else:
                    #     print("其他1")
                    #
                    #     for i in range(len(table_output)):
                    #         for j in range(len(table_output[i])):
                    #             self.x_header(table_output, i, j)
                    #             self.y_header(table_output, i, j)
                    #     for i in table_output:
                    #         print(i)
                    #     # print("------------------")
                    #     result = self.output_result(table_output)
                    #     return result
                else:
                    # print("复杂")
                    hang_true = False
                    zhmodel = re.compile(u'[\u4e00-\u9fa5]')
                    for i in range(len(table_output)):
                        count = 0
                        for j in range(len(table_output[i])):
                            if table_output[i][j][1] == 0:
                                count += 1
                        # 每行是表头的个数大于等于4个，这一行则全是表头
                        if count >= 4:
                            for j in range(len(table_output[i])):
                                match = zhmodel.search(table_output[i][j][0])
                                if table_output[i][j][0] != "" and match:
                                    table_output[i][j][1] = 0
                                    table_output[i][j][0] = table_output[i][j][0].replace(" ", "")
                                    self.measuring_unit_small(table_output, i, j)
                    count = 0
                    for i in table_output[0]:
                        if i[1] == 0:
                            count += 1
                    for i in table_output[1]:
                        if i[1] == 0:
                            count += 1
                    if count >= 6:
                        hang_true = True

                    if hang_true:
                        for i in range(len(table_output)):
                            for j in range(len(table_output[i])):
                                self.y_header(table_output, i, j)
                    else:
                        for i in range(len(table_output)):
                            for j in range(len(table_output[i])):
                                self.x_header(table_output, i, j)
                                self.y_header(table_output, i, j)

                    result = self.output_result(table_output)
                    return result
            else:
                # print("其他")
                zhmodel = re.compile(u'[\u4e00-\u9fa5]')
                for i in range(len(table_output)):
                    count = 0
                    for j in range(len(table_output[i])):
                        if table_output[i][j][1] == 0:
                            count += 1
                    # 每行是表头的个数大于等于2个，这一行则全是表头
                    if count >= 2:
                        for j in range(len(table_output[i])):
                            match = zhmodel.search(table_output[i][j][0])
                            if table_output[i][j][0] != "" and match:
                                table_output[i][j][1] = 0
                                table_output[i][j][0] = table_output[i][j][0].replace(" ", "")
                                self.measuring_unit_small(table_output, i, j)
                    else:
                        for j in range(len(table_output[i])):
                            table_output[i][j][1] = 1
                for i in range(len(table_output)):
                    for j in range(len(table_output[i])):
                        self.y_header(table_output, i, j)
                result = self.output_result(table_output)
                return result
