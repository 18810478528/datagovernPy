import re
import pandas
import math
import itertools

import pandas as pd


class FormExtractionFunc(object):
    """表格加工处理基础函数
    """
    @staticmethod
    def row_col_merge(row_col):
        """
        获得每个元素的索引   [{'地理位置': ['地理位置', '地理位置', '地理位置']] ==>[{'地理位置': [0, 1, 2]}]
        :param row_col:行或列
        :return:索引列表
        """
        index_list = []
        res = itertools.groupby(row_col)
        for k, v in res:
            if type(k) == str:
                if k.replace('.', '').isdigit() or k == '':
                    for min_k in v:
                        content = dict()
                        content[min_k] = [min_k]
                        index_list.append(content)
                else:
                    content = dict()
                    content[k] = list(v)
                    index_list.append(content)
        count = 0
        # 通过count计数给列表中的元素赋值索引
        for i in index_list:
            for k, v in i.items():
                for j in range(len(v)):
                    v[j] = count
                    count += 1
        return index_list

    def table_merge_cell(self, table_list):
        """通过输出的内容用pandas工具变成矩阵的形式，再用itertools按行、列输入可以把他们连续相同
           的元素放进一个列表，再进行[x方向下标列表]、[y方向下标列表]处理。
        获得表中每中每个内容中的[x方向下标列表]、[y方向下标列表]
        :param table_list:表格数据
        :return:每个元素  为['内容',[x方向下标列表],[y方向下标列表]]
        """
        pd1 = pd.DataFrame(table_list)
        all1 = []
        # 读取每行每列  i ==> x方向    j ==> y方向
        for i in range(pd1.shape[0]):
            hang_list = []
            for j in range(pd1.shape[1]):
                x_direction = pd1.iloc[i]  # x方向所有内容
                y_direction = pd1[j]       # y方向所有内容
                content = pd1.iloc[i, j]    # 一个内容
                content = re.sub('[\\u3000\n]', '', content)
                # 分别获取 [x方向下标列表]、[y方向下标列表]
                x_index = self.row_col_merge(x_direction)
                y_index = self.row_col_merge(y_direction)
                # 合并为一个列表  hang_list = 内容、[x方向下标列表]、[y方向下标列表]==>['内容',[x方向下标列表],[y方向下标列表]],
                # 并把y方向内容放进一个列表中，进行去重，再把hang_list放进all1列表中代表所有表。
                index_all = []
                for x in x_index:
                    for key_x, value_x in x.items():
                        if j in value_x:
                            index_all.append(content)
                            index_all.append(value_x)
                            for y in y_index:
                                for key_y, value_y in y.items():
                                    if i in value_y:
                                        index_all.append(value_y)
                if index_all in hang_list:
                    pass
                else:
                    hang_list.append(index_all)
            all1.append(hang_list)
        return all1

    @staticmethod
    def uniform_cell_format(merge_list):
        """统一单元格格式
           [内容，是否是表头，x方向，y方向，x方向表头，y方向表头，合并表头，计量单位]
        """
        table_output = []
        for row in merge_list:
            table_row = []
            for table_cell in row:
                try:
                    table_row.append([table_cell[0], 1, table_cell[1], table_cell[2], '', '', '', ''])
                except IndexError:
                    pass
            table_output.append(table_row)
        return table_output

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
                            self.output_format(table_cell)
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
                        self.output_format(table_cell)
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

                if table_cell[1] == 1:
                    if pre_cell[1] == 0 and table_cell[3] == pre_cell[3]:
                        table_cell[4] = pre_cell[0]
                    if pre_cell[1] == 1 and table_cell[3] == pre_cell[3] and pre_cell[4]:
                        table_cell[4] = pre_cell[4]
                self.output_format(table_cell)
                pre_cell = table_cell
        return table_output

    @staticmethod
    def two_dimension_true(table_output, row_num):
        """计算右下角pd个数
        """
        count_all, count_pd = 0, 0
        for i in range(math.ceil(row_num / 2), row_num):
            for j in range(math.ceil(len(table_output[i]) / 2), len(table_output[i])):
                count_all = count_all + 1
                if table_output[i][j][1] == 1:
                    count_pd += 1
        return count_all, count_pd

    @staticmethod
    def output_format(table_cell):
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
            cell_unit = "--，"+"/=，" if table_cell[0].replace(" ", "") == '' else "--，"+table_cell[0]+table_cell[7]+"/=，"
            if table_cell[4] == '' and table_cell[5] == '':
                table_cell[6] = table_cell[0]
            elif len(table_cell[4]) > len(table_cell[5]):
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
            if (set(table_cell[3]) < set(pre_cell[3])) and (pre_cell[1] == 0):
                table_cell[4] = pre_cell[6]
            # 当前表头的前一个的Y方向索引列表相等当前的Y方向索引列表 且 内容相同
        elif pre_cell:
            # x方向表头
            if pre_cell[1] == 0:
                table_cell[4], table_cell[7] = pre_cell[6], pre_cell[7]
            elif table_cell[1] == 1:
                table_cell[4], table_cell[7] = pre_cell[4], pre_cell[7]
        # 合并表头
        self.output_format(table_cell)

    def y_header(self, table_cell, pre_row):
        """
        y方向表头
        :param table_cell: 单元格
        :param pre_row:  前一行
        :return:
        """
        if pre_row and table_cell[1] == 0:
            for pre_cell in pre_row:
                # 包含 且是表头
                if (set(table_cell[2]) < set(pre_cell[2])) and (pre_cell[1] == 0):
                    table_cell[5] = pre_cell[6]
                # x方向索引相等 且内容相等
                elif (table_cell[2] == pre_cell[2]) and (table_cell[0] == pre_cell[0]):
                    table_cell[5] = pre_cell[5]
        elif pre_row:
            for pre_cell in pre_row:
                if (set(table_cell[2]) <= set(pre_cell[2])) and (pre_cell[1] == 0):
                    table_cell[5], table_cell[7] = pre_cell[6], pre_cell[7]
                # x方向索引相等 且内容相等
                elif (set(table_cell[2]) <= set(pre_cell[2])) and (pre_cell[1] == 1):
                    table_cell[5], pre_cell[7] = pre_cell[5], pre_cell[7]
        # 合并表头
        self.output_format(table_cell)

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
            for col in range(len(table_output[0])):
                row = [r[col] for r in table_output]
                table_output_new.append(row)
            table_output = table_output_new
        for row in table_output:
            row_data = []
            for table_cell in row:
                if table_cell[1] == 0:
                    key_data.append(table_cell[0])
                if table_cell[1] == 1:
                    if '--，' in table_cell[6] and table_cell[6] not in row_data:
                        row_data.append(table_cell[6])
                    else:
                        data.append(table_cell[6])
            row_data_str = ''.join(row_data)
            if row_data_str in data_all:
                pass
            else:
                data_all.append(row_data_str)
        data_str = ' '.join(set(data))
        data_all.append(data_str)
        data_all_str = '\n\n'.join(data_all)
        key_data = '，'.join(set(key_data))
        return [data_all_str, key_data]

    @staticmethod
    def count_header_number(table_output):
        """计算行列表头个数
        """
        row_count, row_head_count, col_count, col_head_count = 0, 0, 0, 0
        # 计算前两行表头个数
        for row in table_output[:2]:
            row_count += len(row)
            row_head_count += len([i for i in row if i[1] == 0])
        # 计算前两列表头个数
        for row in table_output:
            for index, i in enumerate(row):
                col_count += 1
                if i[1] == 0:
                    col_head_count += 1
                if index == 1:
                    break
        return row_count, row_head_count, col_count, col_head_count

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
        table_shape = pandas.DataFrame(table_output).shape
        row_num, cols_num = table_shape[0], table_shape[1]
        return row_num, cols_num, table_output_new
