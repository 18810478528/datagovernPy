import re
import pandas
import math
import itertools

import pandas as pd

from cube.cube_tools.docx_pretreatment.constant import BaseConstant
from cube.cube_tools.seg_mark.seg_mark import SegMark
from cube.utils.base_func import g_words_dict_obj
from cube.utils.base_func1 import TypeJudgment


class FormExtractionFunc(object):
    """表格加工处理基础函数
    """
    def __init__(self):
        self.paragraph_seg_mark = SegMark()
        # redis_obj = self.paragraph_seg_mark.words_dict_obj
        self.unit_words = g_words_dict_obj.get_hash('words_dict', 'unit_words')

    @staticmethod
    def row_col_merge(row_col, *args):
        """
        获得每个元素的索引   [{'地理位置': ['地理位置', '地理位置', '地理位置']] ==>[{'地理位置': [0, 1, 2]}]
        :param row_col:行或列
        :return:索引列表
        """
        index_list = []
        res = itertools.groupby(row_col)
        for k, v in res:
            v = list(v)
            if type(k) == str:
                index_list.append((k, v))
        count = 0
        # 通过count计数给列表中的元素赋值索引
        new_index_list = []
        for cell_val, val_list in index_list:
            # 如果是横向的数字或空，看上一行来判断他的列索引
            if args and args[0] and (cell_val.replace('.', '').isdigit() or cell_val == ''):
                up_pre_cell = []
                # 查上一行的单元格
                for pre_cell in args[0]:
                    if pre_cell[1][0] == count:
                        up_pre_cell = pre_cell[1]
                # 如果超过上一行单元格个数，分隔单元格
                new_val_list = []
                for val_index in range(len(val_list)):
                    if val_index < len(up_pre_cell)-1:
                        new_val_list.append(count)
                        count += 1
                    else:
                        new_val_list.append(count)
                        count += 1
                        new_index_list.append((cell_val, new_val_list))
                        new_val_list = []
                        for pre_cell in args[0]:
                            if pre_cell[1][0] == count:
                                up_pre_cell = pre_cell
                        continue
                    if val_index == len(val_list)-1:
                        new_index_list.append((cell_val, new_val_list))

            else:
                for val_index in range(len(val_list)):
                    val_list[val_index] = count
                    count += 1
                new_index_list.append((cell_val, val_list))
        return new_index_list

    def table_merge_cell(self, table_list):
        """通过输出的内容用pandas工具变成矩阵的形式，再用itertools按行、列输入可以把他们连续相同
           的元素放进一个列表，再进行[x方向下标列表]、[y方向下标列表]处理。
        获得表中每中每个内容中的[x方向下标列表]、[y方向下标列表]
        :param table_list:表格数据
        :return:每个元素  为['内容',[x方向下标列表],[y方向下标列表]]
        """
        pd1, all1, pre_x_index = pd.DataFrame(table_list), [], None
        # 读取每行每列  i ==> x方向    j ==> y方向
        for i in range(pd1.shape[0]):
            hang_list = []
            x_direction = pd1.iloc[i]  # x方向所有内容
            x_index = self.row_col_merge(x_direction, pre_x_index)
            pre_x_index = x_index
            for j in range(pd1.shape[1]):
                y_direction = pd1[j]  # y方向所有内容
                content = pd1.iloc[i, j]  # 一个内容
                if content is None:
                    continue
                # 解决 油气显示统计\n米/层 的问题
                last_row_word = content.split('\n')[-1]
                if self.unit_words.get(last_row_word, None):
                    content = content.replace(last_row_word, '，'+last_row_word)
                # 替换空格和空行
                content = re.sub('[\\u3000\n]', '', content)
                content = content.replace(' ', '')
                # 分别获取 [x方向下标列表]、[y方向下标列表]
                y_index = self.row_col_merge(y_direction)
                # 合并为一个列表  hang_list = 内容、[x方向下标列表]、[y方向下标列表]==>['内容',[x方向下标列表],[y方向下标列表]],
                # 并把y方向内容放进一个列表中，进行去重，再把hang_list放进all1列表中代表所有表。
                index_all = []
                for key_x, value_x in x_index:
                    if j in value_x:
                        index_all.append(content)
                        index_all.append(value_x)
                        for key_y, value_y in y_index:
                            if i in value_y:
                                index_all.append(value_y)
                if index_all in hang_list:
                    pass
                else:
                    hang_list.append(index_all)
            all1.append(hang_list)
        # 针对钻井井史中套管记录 外径(mm)：273.10螺纹：短圆 的情况, 表格读取本身有错误
        if len(all1) > 2 and len(all1[0]) == 2 and all1[0][-1][0] == all1[1][0][0]:
            all1[0].pop()
            if len(all1[1]) > 1 and len(all1[2]) > 1 and all1[1][-1][0] == all1[2][0][0]:
                all1[1].pop()
        return all1

    @staticmethod
    def table_horizontal_split(merge_list):
        """横向拆分表格，统一单元格格式
           [内容，是否是表头，x方向，y方向，x方向表头，y方向表头，合并表头，计量单位]
        """
        table_output_list, table_output, pre_row = [], [], None
        for row in merge_list:
            have_he_ji, have_chinese = 0, 0
            new_row = [[r[0], 1, r[1], r[2], '', '', '', ''] for r in row]
            if not new_row:
                continue
            # 记录是否有合计单元格，记录汉字单元格
            row_len = len(row)-1
            for cell_index, table_cell in enumerate(row):
                if table_cell[0] == '合计' and cell_index < row_len:
                    have_he_ji = 1
                elif TypeJudgment.is_chinese(table_cell[0]):
                    have_chinese += 1
            # 拆分单元格的情况
            now_len, pre_len = len(row), len(pre_row) if pre_row else 0
            # # 如果一行有合计，而且其他单元格没有汉字
            if have_he_ji and have_chinese < 3:
                table_output.append(new_row)
                table_output_list.append(table_output)
                table_output = []
                continue
            # 如果该行单元格个数小于等于上一行个数/2,或者个数为1，或者该行是2个上一行是4个，并且该行所有单元格y方向开始索引都一样
            elif pre_row and (now_len == 1 or now_len < (pre_len-1)/2 or (now_len == 2 and pre_len == 4)):
                # 有的是因为空单元格导致的这种情况，把这种情况去掉
                all_start_y = set([i[2][0] for i in row])
                if len(all_start_y) == 1 and row[0][0] != '钻井液类型':
                    if table_output:
                        table_output_list.append(table_output)
                    table_output = [new_row]
                else:
                    table_output.append(new_row)
            # 如果该行单元格个数是两个，上衣和
            else:
                table_output.append(new_row)
            pre_row = row
        if table_output:
            table_output_list.append(table_output)
        return table_output_list

    @staticmethod
    def table_vertical_split(table_output):
        """纵向拆分表格
        """
        table_output_list = []
        first_row_satisfies, second_row_satisfies, first_row, x_max1 = 0, 0, None, None
        # =========================
        # 大庆油田测试临时加的
        if len(table_output) > 1 and len(table_output[0]) > 1 and table_output[0][-1][0] == '地质分层':
            if len(table_output[1]) > 1 and table_output[1][-1][0] in ['厚度', '底深']:
                x_max1 = table_output[0][-1][2][0]-1
                first_row_satisfies, second_row_satisfies = 1, 1
                # 目的层之前为pd 这里为pp
                for row in table_output:
                    is_break = 0
                    for table_cell in row:
                        if table_cell[0] == '目的层':
                            table_cell[1] = 0
                            is_break = 1
                            break
                    if is_break:
                        break
        # =========================
        else:
            # 第一行有两个单元格, 且并且该行所有单元格y方向结束索引都一样
            if len(table_output) > 1 and len(table_output[0]) == 2:
                first_row = table_output[0]
                all_start_y = set([i[3][-1] for i in first_row])
                if len(all_start_y) == 1:
                    first_row_satisfies = 1
            # 如果第一行满足,第二行有单元格和第一行第一个单元格对齐，且第二行单元格数超过4
            if first_row_satisfies:
                x_max1, second_row = first_row[0][2][-1], table_output[1]
                row1, row2 = [cell for cell in second_row if cell[2][-1] <= x_max1], [cell for cell in second_row if x_max1 < cell[2][0]]
                if any([cell[2][-1] == x_max1 for cell in second_row]) and len(row1) > 2 and len(row2) > 2:
                    second_row_satisfies = 1
        # 如果第一行满足
        if first_row_satisfies and second_row_satisfies:
            table_output1, table_output2 = [], []
            # 循环切分每行,以第一行第一个单元格的最大x为分割条件
            for row in table_output:
                row1, row2 = [cell for cell in row if cell[2][-1] <= x_max1], [cell for cell in row if x_max1 < cell[2][0]]
                if row1:
                    table_output1.append(row1)
                if row2:
                    table_output2.append(row2)
            table_output_list.append(table_output1)
            table_output_list.append(table_output2)
        return table_output_list

    def tow_cols_table(self, table_output_new):
        """
        :param table_output_new: 两列的 表进行处理
        :return:
        """
        # 如果第一行第二个是 数据,第一列是表头
        try:
            if table_output_new[0][1][1] == 1:
                for row in table_output_new:
                    # 提高表头精度
                    try:
                        row[0][1], pre_cell = 0, None
                        for table_cell in row:
                            if table_cell[1] == 1:
                                table_cell[4], table_cell[7] = pre_cell[0], pre_cell[7]
                            self.cell_output_format(table_cell)
                            pre_cell = table_cell
                    except IndexError:
                        pass
            # 否则第一行是表头
            else:
                table_output_new[0][0][1], table_output_new[0][0][2], pre_row = 0, 0, None
                for row in table_output_new:
                    for table_cell in row:
                        if table_cell[1] == 1:
                            for pre_row_cell in pre_row:
                                if pre_row_cell[1] == 0 and pre_row_cell[2] == table_cell[2]:
                                    table_cell[5], table_cell[7] = pre_row_cell[0], pre_row_cell[7]
                                elif pre_row_cell[1] == 1 and pre_row_cell[2] == table_cell[2]:
                                    table_cell[5], table_cell[7] = pre_row_cell[5], pre_row_cell[7]
                        self.cell_output_format(table_cell)
                    pre_row = row
        except IndexError:
            pass
        return table_output_new

    def one_row_table(self, table_output):
        """
        :param table_output: 只有一行的表
        :return:
        """
        for row in table_output:
            pre_cell = None
            for table_cell in row:
                if pre_cell and table_cell[1] == 1:
                    if pre_cell[1] == 0 and table_cell[3] == pre_cell[3]:
                        table_cell[4] = pre_cell[0]
                    if pre_cell[1] == 1 and table_cell[3] == pre_cell[3] and pre_cell[4]:
                        table_cell[4] = pre_cell[4]
                self.cell_output_format(table_cell)
                pre_cell = table_cell
        return table_output

    @staticmethod
    def table_cell_pp_not_pp(table_content):
        """单元格内容是pp但不能作为表头
        """
        for word in BaseConstant.pp_not_pp_list:
            if word in table_content:
                return False
        return True

    def two_dimension_true(self, table_output, row_num):
        """判断是不是二维表
           计算右下角表头个数，如果pp个数大于1，或者整行没有pd，则不是二维表
        """
        pp_num = 0
        half_row_num = 4 if row_num > 7 else math.ceil(row_num / 2)
        for row in table_output[half_row_num:]:
            # 整行是合计的情况
            if len(row) == 1 and row[0][0] == '合计':
                continue
            # 一个表头一个数据一个表头一个数据，则不是二维表
            if len(row) > 3:
                if row[0][1] == 0 and row[1][1] == 1 and row[2][1] == 0:
                    return False
            # 如果pp个数大于1，或者整行没有pd
            have_pd = 0
            for table_cell in row[math.ceil(len(row) / 2):]:
                if table_cell[1] == 0 and self.table_cell_pp_not_pp(table_cell[0]):
                    pp_num += 1
                else:
                    have_pd += 1
                if pp_num > 1:
                    return False
            if have_pd == 0:
                return False
        return True

    @staticmethod
    def cell_output_format(table_cell):
        """单元格按格式输出
        :param table_cell:
        :return:
        """
        # 哪个方向的表头长度长取哪个
        if table_cell[1] == 0:
            if (table_cell[4] == '') and (table_cell[5] == ''):
                table_cell[6] = table_cell[0]
            elif len(table_cell[4]) > len(table_cell[5]):
                table_cell[6] = table_cell[4] + table_cell[0]
            else:
                table_cell[6] = table_cell[5] + table_cell[0]
        else:
            cell_unit = "--，"+"/=，" if table_cell[0] == '' else "--，"+table_cell[0]+table_cell[7]+"/=，"
            if table_cell[4] == '' and table_cell[5] == '':
                table_cell[6] = table_cell[0]
            elif len(table_cell[4]) >= len(table_cell[5]):
                table_cell[6] = table_cell[4] + cell_unit
            else:
                table_cell[6] = table_cell[5] + cell_unit

    def x_header(self, table_cell, pre_cell):
        """
        x方向表头
        :param table_cell: 单元格
        :param pre_cell:  同一行前一个单元格
        :return:
        """
        if pre_cell and table_cell[1] == 0:
            # 当前表头的前一个是表头且Y方向索引列表包含当前的Y方向索引列表
            if (set(table_cell[3]) < set(pre_cell[3])) and pre_cell[1] == 0 and len(pre_cell[3]) > 2:
                table_cell[4] = pre_cell[6]
            # 单元格是单位
            elif table_cell[0] == '：':
                table_cell[4] = pre_cell[6]
            # 当前表头的前一个的Y方向索引列表相等
            elif (set(table_cell[3]) == set(pre_cell[3])) and (pre_cell[1] == 0):
                table_cell[4] = pre_cell[4]
        elif pre_cell:
            # x方向表头
            table_cell[4] = pre_cell[6] if pre_cell[1] == 0 else pre_cell[4]
            table_cell[7] = pre_cell[7]
        # 合并表头
        self.cell_output_format(table_cell)

    def y_header(self, table_cell, next_cell, pre_row):
        """
        y方向表头
        :param table_cell: 单元格
        :param next_cell: 下一个单元格
        :param pre_row:  前一行
        :return:
        """
        if pre_row and table_cell[1] == 0:
            for pre_cell in pre_row:
                # y方向包含 且是表头, 下一个单元格也被包含
                if (set(table_cell[2]) < set(pre_cell[2])) and (pre_cell[1] == 0) and max(table_cell[2]) < max(pre_cell[2]):
                    if set(next_cell[2]) < set(pre_cell[2]):
                        table_cell[5] = pre_cell[6]
                        break
                # y方向包含 且是表头，而且是最后一个单元格或下一个不是pd
                elif (set(table_cell[2]) < set(pre_cell[2])) and (pre_cell[1] == 0):
                    table_cell[5] = pre_cell[6]
                    break
                # # 单元格是单位
                elif (table_cell[2] == pre_cell[2]) and (pre_cell[1] == 0) and (table_cell[0] == '：'):
                    table_cell[5] = pre_cell[6]
                # y方向索引相等 且内容相等
                # elif (table_cell[2] == pre_cell[2]) and (table_cell[0] == pre_cell[0]):
                elif (table_cell[2] == pre_cell[2]) and (pre_cell[1] == 0) and (table_cell[0] != pre_cell[5]):
                    table_cell[5] = pre_cell[5]
                    break
        elif pre_row:
            for pre_cell in pre_row:
                if (set(table_cell[2]) <= set(pre_cell[2])) or (not pre_cell[0] and set(pre_cell[2]) <= set(table_cell[2])):
                    table_cell[5] = pre_cell[6] if pre_cell[1] == 0 else pre_cell[5]
                    if not table_cell[7]:
                        table_cell[7] = pre_cell[7]
                    break
        # 合并表头
        self.cell_output_format(table_cell)

    @staticmethod
    def output_result(table_output, *args):
        """
        输出最后结果
        :param table_output:
        :param args:
        :return:
        """
        data, data_all, key_data = [], [], []
        if args:
            # 如果是纵向二维表
            table_output_new = []
            for col in range(args[0]+2):
                new_row = []
                for row in table_output:
                    for table_cell in row:
                        if col in table_cell[2]:
                            new_row.append(table_cell)
                table_output_new.append(new_row)
            table_output = table_output_new
        for row in table_output:
            row_data = []
            for table_cell in row:
                table_cell_pp, table_cell_content = table_cell[1], table_cell[6]
                if table_cell_pp == 0 and table_cell_content not in key_data:
                    key_data.append(table_cell_content)
                if table_cell_pp == 1:
                    if table_cell_content in row_data:
                        pass
                    elif '--，' in table_cell_content:
                        row_data.append(table_cell_content)
                    else:
                        data.append(table_cell_content)
            row_data_str = ''.join(row_data)
            if row_data_str in data_all:
                pass
            else:
                data_all.append(row_data_str)
        # data_str = ' '.join(set(data))
        # data_all.append(data_str)
        have_pd_str = '\n'.join(data_all)
        only_head_str = '，'.join(key_data)
        return have_pd_str, only_head_str

    @staticmethod
    def two_dimension_is_portrait(table_output):
        """判断二维表格式
        """
        row_count, row_head_count, col_count, col_head_count = 0, 0, 0, 0
        # 计算前两行表头个数
        for row in table_output[:2]:
            row_count += len(row)
            row_head_count += len([i for n, i in enumerate(row) if (i[1] == 0 and n > 1)])
        # 计算前两列表头个数
        col_head_list = []
        for row_index, row in enumerate(table_output):
            if row_index < 3:
                continue
            for index, table_cell in enumerate(row):
                col_count += 1
                if table_cell[1] == 0:
                    col_head_count += 1
                    if table_cell[0] not in ['合计', '备注']:
                        col_head_list.append(table_cell[0])
                if index == 1:
                    break
        # 如果前两列表头数>1,并且列表头占比>行表头占比，为纵向表
        if len(set(col_head_list)) > 1 and (col_head_count/col_count) > (row_head_count/row_count):
            return 1
        # 如果不是纵向表，且第一列的全是表头，则为三维表
        first_col_head = [1 for row in table_output if row[0][1] == 0]
        if len(first_col_head) == len(table_output):
            return 3
        return 0

    @staticmethod
    def count_cols_number(table_output):
        """
        :param table_output: 用于给table_output[i][j][0]==''的去掉table_output[i][j]
        :return: size 列数，table_output_new,去掉空格的 便于 两列的表格数据内容获取表头方便
        """
        # 去掉空的元素
        table_output_new = []
        for i in table_output:
            table_output_new.append([j for j in i if j[0] != ''])
        # 行列数
        table_shape = pandas.DataFrame(table_output_new).shape
        row_num, cols_num = table_shape[0], table_shape[1]
        return row_num, cols_num, table_output_new

    @staticmethod
    def extract_table_heading(table_output):
        """提取表格标题
        """
        first_row_values, first_col_values = [], []
        for table_cell in table_output[0]:
            first_row_values.append(table_cell[0])
        if len(set(first_row_values)) == 1:
            return first_row_values[0]
        for row in table_output:
            first_col_values.append(row[0][0])
        if len(set(first_col_values)) == 1:
            return first_col_values[0]
        return ''

    @staticmethod
    def get_table_raw_data(table_block, table_title):
        old_table = []
        # 按行读取表格
        # # 如果有特殊情况，按特殊情况处理
        if table_title in BaseConstant.special_table_record.keys():
            for row in table_block.rows[:]:
                row_content = []
                for cell in row.cells[:]:
                    cell_text = cell.text
                    for special_word in BaseConstant.special_table_record[table_title]:
                        if cell_text.endswith(special_word):
                            cell_text = ''
                            break
                    row_content.append(cell_text)
                old_table.append(row_content)
        else:
            for row in table_block.rows[:]:
                try:
                    row_content = [cell.text for cell in row.cells[:]]
                except:
                    continue
                old_table.append(row_content)
        return old_table
