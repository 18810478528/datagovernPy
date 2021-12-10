import pandas as pd
import os
from treelib import Tree
# 把一个 路径集合 变成一个 树状字典
# list 转 dict
#coding=utf-8

import uuid

# name = 'test_name'
# # namespace = 'test_namespace'
# namespace = uuid.NAMESPACE_URL
#
# print uuid.uuid1()
# print uuid.uuid3(namespace,name)
# print uuid.uuid4()
# print uuid.uuid5(namespace,name)


class DataElementTools(object):
    """临时工具
    """
    def __init__(self, download_file_path, upload_file_path):
        self.data_path = download_file_path
        self.data_to_path = upload_file_path

        self.tree1 = Tree()

    def deal_excel(self):
        data = pd.read_excel(self.data_path, sheet_name='元数据模型',usecols=['业务标识','要素关系','要素名称','重度'], engine='openpyxl')
        # data.loc[index, 'NEW重度'] = row['后字重度']
        onepoint=[]
        pointlist=[]
        for index, row in data.iterrows():
            self.tree1.show()
            print(row['要素名称'])
            print(row['重度'])
            onepoint=row['要素关系'].split('==')
            print(onepoint)
            if index==0:
                print('根节点')
                tag = onepoint[index] + '==' + str(row['重度'])
                self.tree1.create_node(tag, onepoint[0], data = onepoint[0]);
            else:
                l=len(onepoint)
                for i in range(l):
                    print('index:')
                    print(i)
                    tag = onepoint[i] + '==' + str(row['重度'])
                    # tag = onepoint[i] + '_' + str(uuid.uuid1()) + '_' + str(row['重度'])
                    print(tag)
                    if l-i-1==0:
                        if self.tree1.contains(onepoint[i]) == True:  # true  falsh
                            print('节点已存在')
                            print(onepoint[i])
                        elif self.tree1.contains(onepoint[i]) == False:
                            # identifier=onepoint[i]+'_'+str(uuid.uuid1())+'_'+str(row['重度'])
                            self.tree1.create_node(tag=tag, identifier=onepoint[i],
                                                   parent=onepoint[i - 1], data=onepoint[i])
                        continue
                    # tree1.create_node('Child1', 'child1', parent='root', data=Nodex('4'))
                    elif i+1<l:
                        # self.tree1.show()
                        if i==0:
                            if self.tree1.children(onepoint[i]):
                                print('节点已存在')
                                print(onepoint[i])
                            else:
                                tag = onepoint[i+1] + '==' + str(row['重度'])
                                self.tree1.create_node(tag=tag,identifier=onepoint[i + 1], parent=onepoint[i], data=onepoint[i + 1])
                        elif i==1:
                            if self.tree1.contains(onepoint[i]) == True:  # true  falsh
                                print('节点已存在')
                                print(onepoint[i])
                            elif self.tree1.contains(onepoint[i]) == False:
                                self.tree1.create_node(tag=onepoint[i], identifier=onepoint[i],
                                                       parent=onepoint[i - 1], data=onepoint[i])
                        elif i == 2:
                            if self.tree1.contains(onepoint[i]) == True:  # true  falsh
                                print('节点已存在')
                                print(onepoint[i])
                            elif self.tree1.contains(onepoint[i]) == False:
                                self.tree1.create_node(tag=onepoint[i], identifier=onepoint[i],
                                                       parent=onepoint[i - 1], data=onepoint[i])
                        elif i == 3:
                            if self.tree1.contains(onepoint[i]) == True:  # true  falsh
                                print('节点已存在')
                                print(onepoint[i])
                            elif self.tree1.contains(onepoint[i]) == False:
                                self.tree1.create_node(tag=onepoint[i], identifier=onepoint[i],
                                                       parent=onepoint[i - 1], data=onepoint[i])
                        elif i == 4:
                            if self.tree1.contains(onepoint[i]) == True:  # true  falsh
                                print('节点已存在')
                                print(onepoint[i])
                            elif self.tree1.contains(onepoint[i]) == False:
                                self.tree1.create_node(tag=onepoint[i], identifier=onepoint[i],
                                                       parent=onepoint[i - 1], data=onepoint[i])
                        elif i == 5:

                            if  self.tree1.contains(onepoint[i])==True :#true  falsh
                                print('节点已存在')
                                print(onepoint[i])
                            elif self.tree1.contains(onepoint[i])==False:
                                self.tree1.create_node(tag=onepoint[i], identifier=onepoint[i],
                                                       parent=onepoint[i-1], data=onepoint[i])
                        elif i == 6:
                            if self.tree1.contains(onepoint[i]) == True:  # true  falsh
                                print('节点已存在')
                                print(onepoint[i])
                            elif self.tree1.contains(onepoint[i]) == False:
                                self.tree1.create_node(tag=onepoint[i], identifier=onepoint[i],
                                                       parent=onepoint[i - 1], data=onepoint[i])
                        elif i == 7:
                            if self.tree1.contains(onepoint[i]) == True:  # true  falsh
                                print('节点已存在')
                                print(onepoint[i])
                            elif self.tree1.contains(onepoint[i]) == False:
                                self.tree1.create_node(tag=onepoint[i], identifier=onepoint[i],
                                                       parent=onepoint[i - 1], data=onepoint[i])
                        elif i == 8:
                            if self.tree1.contains(onepoint[i]) == True:  # true  falsh
                                print('节点已存在')
                                print(onepoint[i])
                            elif self.tree1.contains(onepoint[i]) == False:
                                self.tree1.create_node(tag=onepoint[i], identifier=onepoint[i],
                                                       parent=onepoint[i - 1], data=onepoint[i])
                        elif i == 9:
                            if self.tree1.contains(onepoint[i]) == True:  # true  falsh
                                print('节点已存在')
                                print(onepoint[i])
                            elif self.tree1.contains(onepoint[i]) == False:
                                self.tree1.create_node(tag=onepoint[i], identifier=onepoint[i],
                                                       parent=onepoint[i - 1], data=onepoint[i])
                        elif i == 10:
                            if self.tree1.contains(onepoint[i]) == True:  # true  falsh
                                print('节点已存在')
                                print(onepoint[i])
                            elif self.tree1.contains(onepoint[i]) == False:
                                self.tree1.create_node(tag=onepoint[i], identifier=onepoint[i],
                                                       parent=onepoint[i - 1], data=onepoint[i])
                        elif i == 11:
                            if self.tree1.contains(onepoint[i]) == True:  # true  falsh
                                print('节点已存在')
                                print(onepoint[i])
                            elif self.tree1.contains(onepoint[i]) == False:
                                self.tree1.create_node(tag=onepoint[i], identifier=onepoint[i],
                                                       parent=onepoint[i - 1], data=onepoint[i])
                        elif i == 12:
                            if self.tree1.contains(onepoint[i]) == True:  # true  falsh
                                print('节点已存在')
                                print(onepoint[i])
                            elif self.tree1.contains(onepoint[i]) == False:
                                self.tree1.create_node(tag=onepoint[i], identifier=onepoint[i],
                                                       parent=onepoint[i - 1], data=onepoint[i])

                        elif i == 13:
                            if self.tree1.contains(onepoint[i]) == True:  # true  falsh
                                print('节点已存在')
                                print(onepoint[i])
                            elif self.tree1.contains(onepoint[i]) == False:
                                self.tree1.create_node(tag=onepoint[i], identifier=onepoint[i],
                                                       parent=onepoint[i - 1], data=onepoint[i])

                        elif i == 14:
                            if self.tree1.contains(onepoint[i]) == True:  # true  falsh
                                print('节点已存在')
                                print(onepoint[i])
                            elif self.tree1.contains(onepoint[i]) == False:
                                self.tree1.create_node(tag=onepoint[i], identifier=onepoint[i],
                                                       parent=onepoint[i - 1], data=onepoint[i])


                        elif i == 15:
                            if self.tree1.contains(onepoint[i]) == True:  # true  falsh
                                print('节点已存在')
                                print(onepoint[i])
                            elif self.tree1.contains(onepoint[i]) == False:
                                self.tree1.create_node(tag=onepoint[i], identifier=onepoint[i],
                                                       parent=onepoint[i - 1], data=onepoint[i])


                        elif i == 16:
                            if self.tree1.contains(onepoint[i]) == True:  # true  falsh
                                print('节点已存在')
                                print(onepoint[i])
                            elif self.tree1.contains(onepoint[i]) == False:
                                self.tree1.create_node(tag=onepoint[i], identifier=onepoint[i],
                                                       parent=onepoint[i - 1], data=onepoint[i])


                        elif i == 17:
                            if self.tree1.contains(onepoint[i]) == True:  # true  falsh
                                print('节点已存在')
                                print(onepoint[i])
                            elif self.tree1.contains(onepoint[i]) == False:
                                self.tree1.create_node(tag=onepoint[i], identifier=onepoint[i],
                                                       parent=onepoint[i - 1], data=onepoint[i])

                        elif i == 18:
                            if self.tree1.contains(onepoint[i]) == True:  # true  falsh
                                print('节点已存在')
                                print(onepoint[i])
                            elif self.tree1.contains(onepoint[i]) == False:
                                self.tree1.create_node(tag=onepoint[i], identifier=onepoint[i],
                                                       parent=onepoint[i - 1], data=onepoint[i])


                        elif i == 19:
                            if self.tree1.contains(onepoint[i]) == True:  # true  falsh
                                print('节点已存在')
                                print(onepoint[i])
                            elif self.tree1.contains(onepoint[i]) == False:
                                self.tree1.create_node(tag=onepoint[i], identifier=onepoint[i],
                                                       parent=onepoint[i - 1], data=onepoint[i])


                        elif i == 20:
                            if self.tree1.contains(onepoint[i]) == True:  # true  falsh
                                print('节点已存在')
                                print(onepoint[i])
                            elif self.tree1.contains(onepoint[i]) == False:
                                self.tree1.create_node(tag=onepoint[i], identifier=onepoint[i],
                                                       parent=onepoint[i - 1], data=onepoint[i])


                        else:
                            # self.tree1.create_node(parent=onepoint[i], data=onepoint[i])
                            if self.tree1.children(onepoint[i]):
                                print('节点已存在')
                                print(onepoint[i])
                            else:
                                if self.tree1.children(onepoint[i]):
                                    print('父节点存在')
                                    self.tree1.create_node(tag=onepoint[i + 1], identifier=onepoint[i + 1],parent=onepoint[i], data=onepoint[i + 1])
                                else:
                                    self.tree1.create_node(tag=onepoint[i],identifier=onepoint[i],parent=onepoint[i-1],data=onepoint[i])
                                    self.tree1.create_node(tag=onepoint[i+1],identifier=onepoint[i + 1],parent=onepoint[i],data=onepoint[i+1] )

        print('tree leaves:', self.tree1.leaves())
        Data_element=[]
        Data_element=self.tree1.paths_to_leaves()
        print(self.tree1.paths_to_leaves())
        # res = open('Data_element.xls', 'w', encoding='utf-8')
        res = open(self.data_to_path, 'w', encoding='utf-8')
        # for item in Data_element:
        #     item.reverse()
        #     lead_node =[]
        #     for index in range(len(item)):
        #         if index==0:
        #             lead_node = item[index].split('_')
        #             for item2 in lead_node:
        #                 res.write(item2)
        #                 res.write('\t')
        #         else:
        #             res.write(item[index])
        #             res.write('\t')
        #     # items=''
        #     # items=','.join(item)
        #     # res.write(items)
        #     res.write('\n')
        major_list=[]
        # for item in Data_element:
        #     # item.reverse()#正向--逆向
        #     newstr=''
        #     for item1 in item:
        #         # res.write(item1)
        #         # res.write('\t')
        #         newstr=newstr+item1+'.'
        #         # major_list=(self.tree1.nodes[item1].tag).split('==')
        #         # print(major_list)
        #         # res.write(major_list[1])
        #         # res.write('\t')
        #     res.write(newstr)
        #     # items=''
        #     # items=','.join(item)
        #     # res.write(items)
        #     res.write('\n')


        for item in Data_element:
            # item.reverse()#正向--逆向
            short_words=[]
            for key in item:
                if short_words.__contains__(key):
                    continue
                else:
                    short_words.append(key)

            newstr=''
            for item1 in short_words:
                # res.write(item1)
                # res.write('\t')
                newstr=newstr+item1+'.'
                major_list=newstr.split('.')
                for key in major_list:
                    if short_words.__contains__(key) or key=='':
                        continue
                    else:
                        short_words.append(key)
                # print(major_list)
                # res.write(major_list[1])
                # res.write('\t')
            new_str=''
            for item1 in short_words:
                # res.write(item1)
                # res.write('\t')
                new_str=new_str+item1+'.'
            major_new_list = newstr.split('.')
            short_new_words=[]
            for key in major_new_list:
                if short_new_words.__contains__(key) or key == '':
                    continue
                else:
                    short_new_words.append(key)
            new_str_new=''
            for item1 in short_new_words:
                # res.write(item1)
                # res.write('\t')
                new_str_new=new_str_new+item1+'.'
            res.write(new_str_new)
            # items=''
            # items=','.join(item)
            # res.write(items)
            res.write('\n')


if __name__ == '__main__':
    handler = DataElementTools()
    handler.deal_excel()