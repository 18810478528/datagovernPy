import itertools
import re
import pandas
import math

from cube.cube_tools.docx_pretreatment.func import data_handle
from cube.cube_tools.seg_mark.seg_mark import SegMark
from cube.database.redis.base_func import RedisBaseOP


class FormExtraction(object):
    def __init__(self):
        redis_obj = RedisBaseOP()
        # 标记函数
        self.paragraph_seg_mark = SegMark()
        # 计量单位
        self.unit_words = redis_obj.get_hash('words_dict', 'unit_words')

    def lianxu(self,HangOrLie):
         """
         获得每个元素的索引   [{'地理位置': ['地理位置', '地理位置', '地理位置']] ==>[{'地理位置': [0, 1, 2]}]
         :param HangOrLie:行或列
         :return:索引列表
         """
         index_list = []
         for k, v in itertools.groupby(HangOrLie):
             content = {}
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

    def merge(self,table):
         """
              获得表中每中每个内容中的[x方向下标列表]、[y方向下标列表]
              :param table_list:表格数据
              :return:每个元素  为['内容',[x方向下标列表],[y方向下标列表]]
         """
         # 用panads工具变成矩阵的形式
         pd1 = pandas.DataFrame(table)

         all1 = []
         # 读取每行每列  i ==> x方向    j ==> y方向
         for i in range(pd1.shape[0]):
             hang_list = []
             for j in range(pd1.shape[1]):
                 # x方向所有内容
                 x_direction = pd1.iloc[i]
                 # y方向所有内容
                 y_direction = pd1[j]
                 # 一个内容
                 content = pd1.iloc[i, j]
                 # 分别获取 [x方向下标列表]、[y方向下标列表]
                 x_index = self.lianxu(x_direction)
                 y_index = self.lianxu(y_direction)

                 # 合并为一个列表  hang_list = 内容、[x方向下标列表]、[y方向下标列表]==>['内容',[x方向下标列表],[y方向下标列表]],并把y方向内容放进一个列表中，进行去重，再把hang_list放进all1列表中代表所有表。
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
                 hang_list.append(index_all)
             # 行中相同的去重
             new_list = []
             for i in hang_list:
                 if i not in new_list:
                     new_list.append(i)
             all1.append(new_list)

         # 去掉内容中\u3000\n
         for i in range(len(all1)):
             for j in range(len(all1[i])):
                 all1[i][j][0] = re.sub('[\\u3000\n]', '', all1[i][j][0])

         return all1

    def measuring_unit(self,table_output):
        if ('(' in table_output[0]) or ('（' in table_output[0]):
            findall = re.findall(r'[(（](.*?)[）)]', table_output[0])[-1]
            # findall = ''.join(findall)
            zhmodel = re.compile(u'[\u4e00-\u9fa5]')
            match = zhmodel.search(findall)
            p = re.compile(r'[(（](.*?)[）)]', re.S)
            table_output[0] = re.sub(p, '', table_output[0])

            if '/' in findall:
                table_output[7] = findall
                table_output[1] = 0
            elif not match:
                table_output[7] = findall
                table_output[1] = 0
                # print(table_output)
            else:
                for key in self.unit_words.keys():
                    if findall == key:
                        table_output[7] = findall
        elif (',' in table_output[0]):
            sp = table_output[0].split(',')[-1]
            for key in self.unit_words.keys():
                if sp == key:
                    table_output[7] = sp
                    table_output[1] = 0
                    del_=','+sp
                    table_output[0] =table_output[0].replace(del_,"")

        elif ('，' in table_output[0]):
            sp = table_output[0].split('，')[-1]
            for key in self.unit_words.keys():
                if sp == key:
                    table_output[7] = sp
                    table_output[1] = 0
                    del_ = '，' + sp
                    table_output[0] = table_output[0].replace(del_, "")




    def data_processing(self,item):
        old_table = []
        data = []
        data_all = []
        key_data = []
        data_all_str = ''
        # 按行读取表格
        for i, row in enumerate(item.get('table').rows[:]):  # 读每行
            row_content = []
            try:
                for cell in row.cells[:]:  # 读一行中的所有单元格
                    c = cell.text
                    row_content.append(c)
                # print(row_content)  # 以列表形式导出每一行数据
            except:
                continue
            old_table.append(row_content)
            # print(old_table)
        # 把整体的表格进行合并
        merge_list = self.merge(old_table)
        merge_list_new = []
        # 去掉空的元素
        for i in merge_list:
            merge_list_hang = []
            for j in i:
                if j[0]!='':
                    merge_list_hang.append(j)
            merge_list_new.append(merge_list_hang)
        # merge_list = merge_list_new
        # 列
        size_1 = pandas.DataFrame(merge_list_new).shape[1]
        for i in merge_list:
            print(i)
        print("------------------")
        # print(size_)
        table_output = []
        if size_1 == 2:
            for i in merge_list_new:
                table_hang = []
                tou_data = self.paragraph_seg_mark.paragraph_seg_mark(merge_list[0][1][0])
                if 'pp' not in tou_data:
                    try:
                        if len(i) != 0:
                            # print(i[0][0])
                            # print(i[1][0])
                            for j in range(len(i)):
                                tableInfos = []
                                if j == 0 :
                                    # print(i[j][0])
                                    tableInfos.append(i[j][0])
                                    tableInfos.append(0)
                                    tableInfos.append(i[j][1])
                                    tableInfos.append(i[j][2])
                                    for k in range(4):
                                        tableInfos.append('')
                                elif len(i[j][0].replace(" ", ""))!=0:
                                    # print(i[j][0])
                                    tableInfos.append(i[j][0])
                                    tableInfos.append(1)
                                    tableInfos.append(i[j][1])
                                    tableInfos.append(i[j][2])
                                    for k in range(4):
                                        tableInfos.append('')
                                table_hang.append(tableInfos)
                                table_hang = list(filter(None, table_hang))
                    except IndexError:
                        pass
                table_output.append(table_hang)
                table_output = list(filter(None, table_output))


            for i in range(len(table_output)):
                row_data = []
                for j in range(len(table_output[i])):
                    if table_output[i][j][1]==0:
                        # 计量单位
                        self.measuring_unit(table_output[i][j])
                        key_data.append(table_output[i][j][0])
                    if table_output[i][j][1] == 1:
                        if table_output[i][j-1][1] == 0:
                            #x表头
                            table_output[i][j][5] =table_output[i][j-1][0]
                            table_output[i][j][7] = table_output[i][j - 1][7]
                        if table_output[i][j][5] != '':
                            table_output[i][j][6] = table_output[i][j][5] + "--，" + table_output[i][j][0] + table_output[i][j][7] + "/=，"
                            row_data.append(table_output[i][j][6])
                row_data_str = ''.join(row_data)
                data_all.append(row_data_str)
            # data_str = ''.join(set(data))
            # data_all.append(data_str)
            data_all_str = '\n'.join(data_all)
            key_data = '，'.join(set(key_data))








        else:
            table_output = data_handle(merge_list)
            # if tow:
            #     pass
            # else:
            # 行
            size2_1 = pandas.DataFrame(table_output).shape[0]
            # 列
            size2_2 = pandas.DataFrame(table_output).shape[1]
            print(size2_1,size2_2)
            count_all = 0
            count_1=0
            for i in range(len(table_output)):
                for j in range(len(table_output[i])):
                    tou_data = self.paragraph_seg_mark.paragraph_seg_mark(table_output[i][j][0])
                    # print(tou_data)
                    tou_data_sp = tou_data.split('||')
                    tou_data_sp = [i for i in tou_data_sp if i != ""]
                    # print(tou_data_sp)
                    # for pd in tou_data_sp:
                    pattern3 = re.compile(r'^[0-9]+[、. ].*')
                    zhmodel = re.compile(u'[\u4e00-\u9fa5]')
                    if pattern3.match(table_output[i][j][0]) and zhmodel.search(table_output[i][j][0]):
                        table_output[i][j][1] = 0
                        table_output[i][j][0] = table_output[i][j][0].replace(" ", "")
                    elif (len(tou_data_sp) <= 6) and ('pp' in tou_data):
                        table_output[i][j][1] = 0
                        table_output[i][j][0] = table_output[i][j][0].replace(" ", "")
                        pd = tou_data_sp[-1]
                        # print("tou_data_sp[-1]:",pd)
                        pd_data = pd.split('./')[0]
                        # print("pd_data:",pd_data)
                        for key in self.unit_words.keys():
                            if pd_data == key:
                                table_output[i][j][7] = pd_data
                                table_output[i][j][0] = table_output[i][j][0].replace(pd_data, "")
                    self.measuring_unit(table_output[i][j])


            for i in range(math.ceil(size2_1/2),size2_1):
                for j in range(math.ceil(len(table_output[i])/2),len(table_output[i])):
                    count_all =count_all+1
                    if table_output[i][j][1] == 1:
                        count_1+=1

            # if count_all !=0 and count_1 !=0:
                # print(count_all, "------", count_1,"-----",count_1/count_all)

            if count_all != 0 or count_1 != 0:
                if count_1/count_all > 0.9:
                    for i in range(math.ceil(size2_1 / 2), size2_1):
                        for j in range(math.ceil(len(table_output[i]) / 2), len(table_output[i])):
                            table_output[i][j][1]=1
                            # print(table_output[i][j])
                    count_0_hang = 0
                    count_hang =0
                    for i in table_output[0]:
                        count_hang += 1
                        if i[1] == 0:
                            count_0_hang += 1

                    count_lie = 0
                    count_0_lie = 0
                    for i in table_output:
                        count_lie += count_lie
                        if i[0][1] == 0:
                            count_0_lie +=1

                    lie_score = 0
                    if count_0_lie != 0 and count_lie != 0:
                        lie_score = count_0_lie / count_lie
                    hang_score = 0
                    if count_0_hang != 0 and count_hang != 0:
                        hang_score = count_0_hang / count_hang

                    if lie_score >=0.5:# 前面
                        for i in range(len(table_output)):
                            if table_output[i][0][0] != '':
                                table_output[i][0][1] = 0
                                table_output[i][0][0] = table_output[i][0][0].replace(" ","")

                        if len(table_output[0][0][2]) >1:
                            for i in range(len(table_output)):
                                for j in range(len(table_output[i])):
                                    if (len(table_output[i][j][2]) < len(table_output[0][0][2])) and (set(table_output[i][j][2]) <set(table_output[0][0][2])) and table_output[i][j][0]!='':
                                        table_output[i][j][1] = 0
                                        table_output[i][j][0] = table_output[i][0][0].replace(" ", "")
                        for i in range(len(table_output)):
                            row_data = []
                            for j in range(len(table_output[i])):
                                if table_output[i][j][1] == 0:
                                    try:
                                        if j - 1 != -1:
                                            # 当前表头的前一个是表头且Y方向索引列表包含当前的Y方向索引列表
                                            if (set(table_output[i][j][3]) < set(table_output[i][j - 1][3])) and (
                                                    table_output[i][j - 1][1] == 0):
                                                table_output[i][j][5] = table_output[i][j - 1][6]
                                            # 当前表头的前一个的Y方向索引列表相等当前的Y方向索引列表 且 内容相同
                                            elif (table_output[i][j][3] == table_output[i][j - 1][3]) and (
                                                    table_output[i][j][0] == table_output[i][j - 1][0]):
                                                table_output[i][j][5] = table_output[i][j - 1][5]
                                        # 合并表头
                                        # y表头、x表头都为空
                                        if (table_output[i][j][4] == '') and (table_output[i][j][5] == ''):
                                            table_output[i][j][6] = table_output[i][j][0]
                                        # Y表头为空、x表头不为空
                                        elif (table_output[i][j][4] == '') and (table_output[i][j][5] != ''):
                                            table_output[i][j][6] = table_output[i][j][5] + table_output[i][j][0]
                                        # Y表头不为空、x表头空
                                        elif (table_output[i][j][4] != '') and (table_output[i][j][5] == ''):
                                            table_output[i][j][6] = table_output[i][j][4] + table_output[i][j][0]
                                        # y表头、x表头都不为空
                                        elif (table_output[i][j][4] != '') and (table_output[i][j][5] != ''):
                                            for l in range(j + 1, len(table_output[i])):
                                                if table_output[i][l][1] == 1:
                                                    table_output[i][j][6] = table_output[i][j][5] + table_output[i][j][0]
                                                    break
                                                else:
                                                    table_output[i][j][6] = table_output[i][j][4] + table_output[i][j][0]
                                        print(table_output[i][j])


                                    except IndexError:
                                        pass
                                    key_data.append(table_output[i][j][0])
                                else:
                                    try:
                                        # x方向表头
                                        if j - 1 != -1:
                                            if (set(table_output[i][j][3]) <= set(table_output[i][j - 1][3])) and (
                                                    table_output[i][j - 1][1] == 0):
                                                table_output[i][j][5] = table_output[i][j - 1][6]
                                                if table_output[i][j - 1][7] != '':
                                                    table_output[i][j][7] = table_output[i][j - 1][7]
                                            elif (set(table_output[i][j][3]) <= set(table_output[i][j - 1][3])) and (
                                                    table_output[i][j - 1][1] == 1):
                                                table_output[i][j][5] = table_output[i][j - 1][5]


                                        # 合并表头
                                        if (table_output[i][j][4] == '') and (table_output[i][j][5] == ''):
                                            table_output[i][j][6] = table_output[i][j][0] + "，"
                                            data.append(table_output[i][j][6])
                                        elif (table_output[i][j][4] == '') and (table_output[i][j][5] != ''):
                                            table_output[i][j][6] = table_output[i][j][5] + "--，" + table_output[i][j][
                                                0] + \
                                                                    table_output[i][j][7] + "/=，"
                                            row_data.append(table_output[i][j][6])
                                        elif (table_output[i][j][4] != '') and (table_output[i][j][5] == ''):
                                            table_output[i][j][6] = table_output[i][j][4] + "--，" + table_output[i][j][
                                                0] + \
                                                                    table_output[i][j][7] + "/=，"
                                            row_data.append(table_output[i][j][6])
                                        elif (table_output[i][j][4] != '') and (table_output[i][j][5] != ''):
                                            if len(table_output[i][j][4]) > len(table_output[i][j][5]):
                                                table_output[i][j][6] = table_output[i][j][4] + "--，" + \
                                                                        table_output[i][j][0] + \
                                                                        table_output[i][j][7] + "/=，"
                                                row_data.append(table_output[i][j][6])
                                            else:
                                                table_output[i][j][6] = table_output[i][j][5] + "--，" + \
                                                                        table_output[i][j][0] + \
                                                                        table_output[i][j][7] + "/=，"
                                                row_data.append(table_output[i][j][6])
                                    except IndexError:
                                        pass
                            row_data_str = ''.join(row_data)
                            data_all.append(row_data_str)
                        data_str = ''.join(set(data))
                        data_all.append(data_str)
                        data_all_str = '\n'.join(data_all)
                        key_data = '，'.join(set(key_data))



                    elif hang_score >=0.5:# 上面
                        for j in range(len(table_output[0])):
                            zhmodel = re.compile(u'[\u4e00-\u9fa5]')

                            if not zhmodel.search(table_output[0][j][0]):
                                table_output[0][j][1]=1
                            else:
                                table_output[0][j][1] = 0
                                table_output[0][j][0] = table_output[0][j][0].replace(" ", "")
                        for i in range(len(table_output[0][0][3])):
                            for j in range(len(table_output[i])):
                                if table_output[i][j][1]==1:
                                    table_output[i][j][1] = 0
                                    table_output[i][j][0] = table_output[i][j][0].replace(" ", "")

                        for i in range(len(table_output)):
                            row_data = []
                            for j in range(len(table_output[i])):
                                if table_output[i][j][1] == 0:
                                    try:
                                        # y方向表头
                                        if i - 1 != -1:
                                            for k in table_output[i - 1]:
                                                # 包含 且是表头
                                                if (set(table_output[i][j][2]) < set(k[2])) and (k[1] == 0):
                                                    table_output[i][j][4] = k[6]
                                                # x方向索引相等 且内容相等
                                                elif (table_output[i][j][2] == k[2]) and (table_output[i][j][0] == k[0]):
                                                    table_output[i][j][4] = k[4]

                                        # 合并表头
                                        # y表头、x表头都为空
                                        if (table_output[i][j][4] == '') and (table_output[i][j][5] == ''):
                                            table_output[i][j][6] = table_output[i][j][0]
                                        # Y表头为空、x表头不为空
                                        elif (table_output[i][j][4] == '') and (table_output[i][j][5] != ''):
                                            table_output[i][j][6] = table_output[i][j][5] + table_output[i][j][0]
                                        # Y表头不为空、x表头空
                                        elif (table_output[i][j][4] != '') and (table_output[i][j][5] == ''):
                                            table_output[i][j][6] = table_output[i][j][4] + table_output[i][j][0]
                                        # y表头、x表头都不为空
                                        elif (table_output[i][j][4] != '') and (table_output[i][j][5] != ''):
                                            for l in range(j + 1, len(table_output[i])):
                                                if table_output[i][l][1] == 1:
                                                    table_output[i][j][6] = table_output[i][j][5] + table_output[i][j][0]
                                                    break
                                                else:
                                                    table_output[i][j][6] = table_output[i][j][4] + table_output[i][j][0]
                                        # print(table_output[i][j])
                                    except IndexError:
                                        pass
                                    key_data.append(table_output[i][j][0])
                                else:
                                    try:
                                        # y方向表头
                                        if i - 1 != -1:
                                            small_d=[]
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

                                        # 合并表头
                                        if (table_output[i][j][4] == '') and (table_output[i][j][5] == ''):
                                            table_output[i][j][6] = table_output[i][j][0] + "，"
                                            data.append(table_output[i][j][6])
                                        elif (table_output[i][j][4] == '') and (table_output[i][j][5] != ''):
                                            table_output[i][j][6] = table_output[i][j][5] + "--，" + table_output[i][j][
                                                0] + \
                                                                    table_output[i][j][7] + "/=，"
                                            row_data.append(table_output[i][j][6])
                                        elif (table_output[i][j][4] != '') and (table_output[i][j][5] == ''):
                                            table_output[i][j][6] = table_output[i][j][4] + "--，" + table_output[i][j][
                                                0] + \
                                                                    table_output[i][j][7] + "/=，"
                                            row_data.append(table_output[i][j][6])
                                        elif (table_output[i][j][4] != '') and (table_output[i][j][5] != ''):
                                            if len(table_output[i][j][4]) > len(table_output[i][j][5]):
                                                table_output[i][j][6] = table_output[i][j][4] + "--，" + \
                                                                        table_output[i][j][0] + \
                                                                        table_output[i][j][7] + "/=，"
                                                row_data.append(table_output[i][j][6])
                                            else:
                                                table_output[i][j][6] = table_output[i][j][5] + "--，" + \
                                                                        table_output[i][j][0] + \
                                                                        table_output[i][j][7] + "/=，"
                                                row_data.append(table_output[i][j][6])
                                    except IndexError:
                                        pass
                            row_data_str = ''.join(row_data)
                            data_all.append(row_data_str)
                        data_str = ''.join(set(data))
                        data_all.append(data_str)
                        data_all_str = '\n'.join(data_all)
                        key_data = '，'.join(set(key_data))
                else:
                    # data = []
                    # data_all = []
                    # key_data = []
                    for i in range(len(table_output)):
                        row_data = []
                        for j in range(len(table_output[i])):
                            # print(table_output[i][j][0])
                            if table_output[i][j][1] == 0:
                                # print(table_output[i][j][0])
                                # 判断计量单位
                                tou_data = self.paragraph_seg_mark.paragraph_seg_mark(
                                    table_output[i][j][0].replace(" ", ""))
                                # print(tou_data)
                                tou_data_sp = tou_data.split('||')
                                tou_data_sp = [i for i in tou_data_sp if i != ""]
                                # print(tou_data_sp)
                                for pd in tou_data_sp:
                                    if 'pd' in pd:
                                        pd_data = pd.split('./')[0]
                                        pd_data = re.sub('[(（)）]', '', pd_data)
                                        for key in self.unit_words.keys():
                                            if pd_data == key:
                                                table_output[i][j][7] = key
                                                table_output[i][j][0] = re.sub('[，,]', '', table_output[i][j][0])
                                                # table_output[i][j][0] = table_output[i][j][0].replace(table_output[i][j][7], '')
                                if table_output[i][j][7] in table_output[i][j][0]:
                                    table_output[i][j][0] = table_output[i][j][0].replace(table_output[i][j][7], '')
                                    table_output[i][j][0] = re.sub('[(（)）]', '', table_output[i][j][0])

                                try:
                                    # y方向表头
                                    if i - 1 != -1:
                                        a = table_output[i - 1]
                                        # print(a)
                                        for k in table_output[i - 1]:
                                            # 包含 且是表头
                                            if (set(table_output[i][j][2]) < set(k[2])) and (k[1] == 0):
                                                table_output[i][j][4] = k[6]
                                            # x方向索引相等 且内容相等
                                            elif (table_output[i][j][2] == k[2]) and (table_output[i][j][0] == k[0]):
                                                table_output[i][j][4] = k[4]
                                    # x方向表头
                                    # print(table_output[i][j][0])
                                    if j - 1 != -1:
                                        # 当前表头的前一个是表头且Y方向索引列表包含当前的Y方向索引列表
                                        if (set(table_output[i][j][3]) < set(table_output[i][j - 1][3])) and (
                                                table_output[i][j - 1][1] == 0):
                                            table_output[i][j][5] = table_output[i][j - 1][6]
                                        # 当前表头的前一个的Y方向索引列表相等当前的Y方向索引列表 且 内容相同
                                        elif (table_output[i][j][3] == table_output[i][j - 1][3]) and (
                                                table_output[i][j][0] == table_output[i][j - 1][0]):
                                            table_output[i][j][5] = table_output[i][j - 1][5]
                                    # 合并表头
                                    # y表头、x表头都为空
                                    if (table_output[i][j][4] == '') and (table_output[i][j][5] == ''):
                                        table_output[i][j][6] = table_output[i][j][0]
                                    # Y表头为空、x表头不为空
                                    elif (table_output[i][j][4] == '') and (table_output[i][j][5] != ''):
                                        table_output[i][j][6] = table_output[i][j][5] + table_output[i][j][0]
                                    # Y表头不为空、x表头空
                                    elif (table_output[i][j][4] != '') and (table_output[i][j][5] == ''):
                                        table_output[i][j][6] = table_output[i][j][4] + table_output[i][j][0]
                                    # y表头、x表头都不为空
                                    elif (table_output[i][j][4] != '') and (table_output[i][j][5] != ''):
                                        for l in range(j + 1, len(table_output[i])):
                                            if table_output[i][l][1] == 1:
                                                table_output[i][j][6] = table_output[i][j][5] + table_output[i][j][0]
                                                break
                                            else:
                                                table_output[i][j][6] = table_output[i][j][4] + table_output[i][j][0]
                                    # print(table_output[i][j])


                                except IndexError:
                                    pass
                                key_data.append(table_output[i][j][0])
                            # 为数据  寻找y、x方向的表头
                            else:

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

                                    # x方向表头
                                    if j - 1 != -1:
                                        if (set(table_output[i][j][3]) <= set(table_output[i][j - 1][3])) and (
                                                table_output[i][j - 1][1] == 0):
                                            table_output[i][j][5] = table_output[i][j - 1][6]
                                            if table_output[i][j - 1][7] != '':
                                                table_output[i][j][7] = table_output[i][j - 1][7]
                                        elif (set(table_output[i][j][3]) <= set(table_output[i][j - 1][3])) and (
                                                table_output[i][j - 1][1] == 1):
                                            table_output[i][j][5] = table_output[i][j - 1][5]

                                    # 合并表头
                                    if (table_output[i][j][4] == '') and (table_output[i][j][5] == ''):
                                        table_output[i][j][6] = table_output[i][j][0] + "，"
                                        data.append(table_output[i][j][6])
                                    elif (table_output[i][j][4] == '') and (table_output[i][j][5] != ''):
                                        table_output[i][j][6] = table_output[i][j][5] + "--，" + table_output[i][j][0] + \
                                                                table_output[i][j][7] + "/=，"
                                        row_data.append(table_output[i][j][6])
                                    elif (table_output[i][j][4] != '') and (table_output[i][j][5] == ''):
                                        table_output[i][j][6] = table_output[i][j][4] + "--，" + table_output[i][j][0] + \
                                                                table_output[i][j][7] + "/=，"
                                        row_data.append(table_output[i][j][6])
                                    elif (table_output[i][j][4] != '') and (table_output[i][j][5] != ''):
                                        if len(table_output[i][j][4]) > len(table_output[i][j][5]):
                                            table_output[i][j][6] = table_output[i][j][4] + "--，" + table_output[i][j][
                                                0] + \
                                                                    table_output[i][j][7] + "/=，"
                                            row_data.append(table_output[i][j][6])
                                        else:
                                            table_output[i][j][6] = table_output[i][j][5] + "--，" + table_output[i][j][
                                                0] + \
                                                                    table_output[i][j][7] + "/=，"
                                            row_data.append(table_output[i][j][6])



                                except IndexError:
                                    pass
                            # if table_output[i][j][1] ==1:
                            #     print(table_output[i][j][6])
                        row_data_str = ''.join(row_data)
                        data_all.append(row_data_str)

                    data_str = ''.join(set(data))
                    data_all.append(data_str)
                    data_all_str = '\n'.join(data_all)
                    key_data ='，'.join(set(key_data))

        return [data_all_str, key_data]