import re
import itertools

import pandas as pd


class FormExtractionBase(object):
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
        # 用pandas工具变成矩阵的形式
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
    def data_handle(merge_list):
        table_output = []
        for i in range(len(merge_list)):
            table_hang = []
            for j in range(len(merge_list[i])):
                try:
                    table_info = list()
                    table_info.append(merge_list[i][j][0])
                    table_info.append(1)
                    table_info.append(merge_list[i][j][1])
                    table_info.append(merge_list[i][j][2])
                    for k in range(4):
                        table_info.append('')
                    table_hang.append(table_info)
                except IndexError:
                    pass
            table_output.append(table_hang)
        return table_output

