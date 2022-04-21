#!usr/bin/env python
# -*- coding:utf-8 -*-
"""
@author: msj
@email: mashaojun777@163.com
@site: https://github.com/
@software: PyCharm & Python 3.7
@file: read_word_table.py
@time: 2022/03/11 10：54
"""
import re
import docx
from docx.document import Document
from docx.oxml.table import CT_Tbl
from docx.oxml.text.paragraph import CT_P
from docx.table import Table, _Cell
from cube.database.fast_dfs.dfs_base_func import FastDfsBase
from cube.database.redis.base_func import RedisBaseOP
from cube.cube_tools.seg_mark.seg_mark import SegMark
from docx.text.paragraph import Paragraph
from cube.cube_tools.docx_pretreatment.Merge import merge
import pandas as pd
class Pretreatment(object):
    def __init__(self):
        # self.fast_obj = FastDfsBase(FastDfsConfig.host, FastDfsConfig.port)

<<<<<<< HEAD
        self.file = '样例井1钻井井史.docx'
=======
        self.file = 'C:/Users/l/Desktop/文档处理/输入2022.4.7/完井地质总结报告--docx/完井地质总结报告--docx/垦92-斜36井完井地质总结报告.docx'#滨404-斜1.docx 样例井1钻井井史.docx
>>>>>>> origin/dev_lx
        # redis
        redis_obj = RedisBaseOP()
        # 基础词
        self.base_obj = redis_obj.get_hash('words_dict', 'base_words')
        # print("==========基础词===========\n",)
        # print(self.base_obj)
        # 组合词
        self.combine_obj = redis_obj.get_hash('words_dict', 'combine_words')
        # print("==========组合词===========\n",)
        # print(self.combine_obj)
        # 计量单位
        self.unit_words = redis_obj.get_hash('words_dict', 'unit_words')
        print("===========计量单位==========\n", self.unit_words)
        # 标记函数
        self.paragraph_seg_mark = SegMark()
        # 独立pp
        self.pp = ['设计','实际']
        # 标题等级依据
        self.level_1 = ['一、', '二、', '三、', '四、', '五、', '六、', '七、', '八、', '九、', '十、', '十一、']
        self.level_2 = ['（一）', '（二）', '（三）', '（四）', '（五）', '（六）', '（七）', '（八）', '（九）', '（十）']
        self.level_3 = ['1.', '2.', '3.', '4.', '5.', '6.', '7.', '8.', '9.', '10.',
                        '1、', '2、', '3、', '4、', '5、', '6、', '7、', '8、', '9、', '10、']
        self.level_4 = ['（1）', '（2）', '（3）', '（4）', '（5）', '（6）', '（7）', '（8）', '（9）', '（10）']
        self.unit = ['。']

    def main_function(self):
        # 读文件，生成新文件
        input_file = docx.Document(self.file)
        from docx import Document
        # 输出数据对象，包含所有内容
        output_file_data = Document()
        # 输出知识点对象，表格只包含表头
        output_file_knowledge = Document()
        # 所有part得类型和数据   {类型：文本内容/文本对象}
        article_list = []
        type_list = []
        for block in self.iter_block_items(input_file):
            type_list.append(block.style.name)
            # 正文处理 标题处理  Table Normal
            if 'Table' not in block.style.name:
                block_type_name = {block.style.name: block.text}
                # 去掉value为空得
                if block.text == '':
                    continue
                else:
                    article_list.append(block_type_name)
            # 表格处理
            else:
                block_type_name = {'table': block}
                article_list.append(block_type_name)
        count = 0
        for item in article_list:
            # 如果没有标题等级全部是正文
            if 'Heading 1' and 'Heading 2' and 'Heading 3' not in self.get_type_list():
                # 获取value   进行标题等级判断
                part = str(item.get('Normal'))
                pattern = re.compile(u'[^\u4e00-\u9fa5]')
                title = re.sub(pattern, '', part)
                # print(part)
                if title == part and item == article_list[0]:
                    output_file_data.add_heading(part, level=0)
                elif any(list_element in part for list_element in self.level_1) and len(part) < 38:
                    output_file_data.add_heading(part, level=1)
                elif any(list_element in part for list_element in self.level_2) and len(part) < 38:
                    output_file_data.add_heading(part, level=2)
                elif any(list_element in part for list_element in self.level_3) and len(part) < 38:
                    output_file_data.add_heading(part, level=3)

                elif 'table' in item.keys():
                    # print(1)
                    # print(item.get('table'))
                    old_table = []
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
                        print(old_table)
                    # 处理好的table列表 [[['内容',[1],0,'']]]




                else:
                    output_file_data.add_paragraph(part)
            # 有标题等级按照标题等级写入文件
            elif 'Heading 1' in item.keys():
                output_file_data.add_heading(item.get('Heading 1'), level=1)
                output_file_knowledge.add_heading(item.get('Heading 1'), level=1)
            elif 'Heading 2' in item.keys():
                output_file_data.add_heading(item.get('Heading 2'), level=2)
                output_file_knowledge.add_heading(item.get('Heading 2'), level=2)
            elif 'Heading 3' in item.keys():
                output_file_data.add_heading(item.get('Heading 3'), level=3)
                output_file_knowledge.add_heading(item.get('Heading 3'), level=3)
            elif 'Heading 4' in item.keys():
                output_file_data.add_heading(item.get('Heading 4'), level=4)
                output_file_knowledge.add_heading(item.get('Heading 4'), level=4)
            elif 'Heading 5' in item.keys():
                output_file_data.add_heading(item.get('Heading 5'), level=5)
                output_file_knowledge.add_heading(item.get('Heading 5'), level=5)
            elif 'Normal' in item.keys():
                output_file_data.add_paragraph(item.get('Normal'))
                output_file_knowledge.add_paragraph(item.get('Normal'))
            elif 'Body Text' in item.keys():
                output_file_data.add_paragraph(item.get('Body Text'))
                output_file_knowledge.add_paragraph(item.get('Body Text'))
            elif 'List Paragraph' in item.keys():
                output_file_data.add_paragraph(item.get('List Paragraph'))
                output_file_knowledge.add_paragraph(item.get('List Paragraph'))
            # 表格对象处理

            elif 'table' in item.keys():
                # print(1)
                # print(item.get('table'))
                old_table = []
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

                merge_list = merge(old_table)
                # print(merge_list)
                table_output=[]
                for i in merge_list:
                    table_hang=[]
                    for j in i:
                        tableInfos = []
                        # print(j[0])
                        # print(j[1])
                        # print(j[2])
                        tou_data = self.paragraph_seg_mark.paragraph_seg_mark(j[0].replace(" ", ""))

                        # print(tou_data)
                        tou_data_sp = tou_data.split('||')
                        tou_data_sp = [i for i in tou_data_sp if i != ""]
                        # print(tou_data_sp)
                        # print('-长度',len(tou_data_sp))
                        v = re.compile(r"[。:：！!?？]")
                        number = re.compile(r"[0-9]")

                        res = v.findall(j[0])
                        res2 = number.findall(j[0])
                        if ('pp' in tou_data) and (len(tou_data_sp)>=10):
                            tableInfos.append(j[0])
                            tableInfos.append(1)
                            tableInfos.append(j[1])
                            tableInfos.append(j[2])
                            for i in range(4):
                                tableInfos.append('')
                        elif('pp' in tou_data) and (res or res2):
                            tableInfos.append(j[0])
                            tableInfos.append(1)
                            tableInfos.append(j[1])
                            tableInfos.append(j[2])
                            for i in range(4):
                                tableInfos.append('')
                        elif('pp' in tou_data) and (len(tou_data_sp) < 10):
                            clear = re.sub('[ ]', '', j[0])
                            tableInfos.append(clear)
                            tableInfos.append(0)
                            tableInfos.append(j[1])
                            tableInfos.append(j[2])
                            for i in range(4):
                                tableInfos.append('')
                        elif (j[0].replace(" ", "") in self.pp):

                            clear = re.sub('[ ]', '', j[0])
                            tableInfos.append(clear)
                            tableInfos.append(0)
                            tableInfos.append(j[1])
                            tableInfos.append(j[2])
                            for i in range(4):
                                tableInfos.append('')

                        elif("pp" not in tou_data and j[0]!=''):
                            tableInfos.append(j[0])
                            tableInfos.append(1)
                            tableInfos.append(j[1])
                            tableInfos.append(j[2])
                            for i in range(4):
                                tableInfos.append('')
                        table_hang.append(tableInfos)
                        table_hang = list(filter(None, table_hang))
                    table_output.append(table_hang)
                    table_output = list(filter(None, table_output))
                # print(table_output)
                for i in range(len(table_output)):
                    for j in range(len(table_output[i])):
                        # print(table_output[i][j][0])

                        if table_output[i][j][1] == 0:
                            print(table_output[i][j][0])
                            # 判断计量单位
                            tou_data = self.paragraph_seg_mark.paragraph_seg_mark(table_output[i][j][0].replace(" ", ""))
                            print(tou_data)
                            tou_data_sp = tou_data.split('||')
                            tou_data_sp = [i for i in tou_data_sp if i != ""]
                            # print(tou_data_sp)
                            for pd in tou_data_sp:
                                if 'pd' in pd:
                                    pd_data = pd.split('./')[0]
                                    pd_data = re.sub('[(（)）]', '', pd_data)
                                    for key in self.unit_words.keys():
                                        if pd_data == key:
                                            table_output[i][j][7]=key
                                            table_output[i][j][0] = re.sub('[，,]', '', table_output[i][j][0])
                                            # table_output[i][j][0] = table_output[i][j][0].replace(table_output[i][j][7], '')
                            if table_output[i][j][7] in table_output[i][j][0]:
                                table_output[i][j][0] = table_output[i][j][0].replace(table_output[i][j][7], '')
                                table_output[i][j][0] = re.sub('[(（)）]', '', table_output[i][j][0])

                            try:
                                # x方向表头
                                if i-1 != -1:
                                    a=table_output[i-1]
                                    # print(a)
                                    for k in table_output[i-1]:
                                        #包含 且是表头
                                        if (set(table_output[i][j][2])<set(k[2])) and (k[1]==0):
                                            table_output[i][j][4] = k[6]
                                        # x方向索引相等 且内容相等
                                        elif(table_output[i][j][2] ==k[2]) and (table_output[i][j][0] ==k[0]):
                                            table_output[i][j][4] = k[6]


                                # y方向表头
                                # print(table_output[i][j][0])
                                if j-1 != -1:
                                    if(set(table_output[i][j][3])<set(table_output[i][j-1][3])) and (table_output[i][j-1][1]==0):
                                         if table_output[i][j][6] == '':
                                             table_output[i][j][5]=table_output[i][j-1][0]
                                         else:
                                             table_output[i][j][5]=table_output[i][j-1][6]
                                    elif(table_output[i][j][3] ==table_output[i][j-1][3]) and (table_output[i][j][0] ==table_output[i][j-1][0]):
                                         table_output[i][j][5] = table_output[i][j-1][5]

                                #     print(b)
                                # print("-----")
                                print(table_output[i][j])
                                #合并表头
                            except IndexError:
                                pass
                #     print("-------行-------")
                # for i in table_output:
                #     print(i)
                # print(table_output)
                print("--------表---------")
            elif 'toc' in item.keys():
                continue
            # 其他 类型  直接跳过
            else:
                continue
<<<<<<< HEAD
        for paragraph in input_file.paragraphs:
            print(paragraph.style.name)
        # for block in self.iter_block_items(input_file):
        #     type_list.append(block.style.name)
        #     # 正文处理 标题处理  Table Normal
        #     if 'Table' not in block.style.name:
        #         block_type_name = {block.style.name: block.text}
        #         # 去掉value为空得
        #         if block.text == '':
        #             continue
        #         else:
        #             article_list.append(block_type_name)
        #     # 表格处理
        #     else:
        #         block_type_name = {'table': block}
        #         article_list.append(block_type_name)

        # for item in article_list:
        #     print(item)
        #     # 如果没有标题等级全部是正文
        #     if 'Heading 1' and 'Heading 2' and 'Heading 3' not in self.get_type_list():
        #         # 获取value   进行标题等级判断
        #         part = item.get('Normal')
        #         pattern = re.compile(u'[^\u4e00-\u9fa5]')
        #         title = re.sub(pattern, '', part)
        #         print(part)
        #         if title == part and item == article_list[0]:
        #             output_file_data.add_heading(part, level=0)
        #         elif any(list_element in part for list_element in self.secondary_title_feature) and len(part) < 38:
        #             output_file_data.add_heading(part, level=1)
        #         elif any(list_element in part for list_element in self.level_3_title_feature) and len(part) < 38:
        #             output_file_data.add_heading(part, level=2)
        #         elif any(list_element in part for list_element in self.level_4_titles_feature) and len(part) < 38:
        #             output_file_data.add_heading(part, level=3)
        #         else:
        #             output_file_data.add_paragraph(part)
        #
        #     # 有标题等级按照标题等级写入文件
        #     elif 'Heading 1' in item.keys():
        #         output_file_data.add_heading(item.get('Heading 1'), level=1)
        #         output_file_knowledge.add_heading(item.get('Heading 1'), level=1)
        #     elif 'Heading 2' in item.keys():
        #         output_file_data.add_heading(item.get('Heading 2'), level=2)
        #         output_file_knowledge.add_heading(item.get('Heading 2'), level=2)
        #     elif 'Heading 3' in item.keys():
        #         output_file_data.add_heading(item.get('Heading 3'), level=3)
        #         output_file_knowledge.add_heading(item.get('Heading 3'), level=3)
        #     elif 'Heading 4' in item.keys():
        #         output_file_data.add_heading(item.get('Heading 4'), level=4)
        #         output_file_knowledge.add_heading(item.get('Heading 4'), level=4)
        #     elif 'Heading 5' in item.keys():
        #         output_file_data.add_heading(item.get('Heading 5'), level=5)
        #         output_file_knowledge.add_heading(item.get('Heading 5'), level=5)
        #     elif 'Normal' in item.keys():
        #         output_file_data.add_paragraph(item.get('Normal'))
        #         output_file_knowledge.add_paragraph(item.get('Normal'))
        #     elif 'Body Text' in item.keys():
        #         output_file_data.add_paragraph(item.get('Body Text'))
        #         output_file_knowledge.add_paragraph(item.get('Body Text'))
        #     elif 'List Paragraph' in item.keys():
        #         output_file_data.add_paragraph(item.get('List Paragraph'))
        #         output_file_knowledge.add_paragraph(item.get('List Paragraph'))
        #     # 表格对象处理
        #     elif 'table' in item.keys():
        #         # 获取一个表格的所有单元格
        #         # cells = item.get('table')._cells
        #         # # 获取单元格内所有文字信息
        #         # cells_string = [cell.text for cell in cells]
        #         # print(cells_string)
        #
        #         for i, row in enumerate(item.get('table').rows[:]):  # 读每行
        #             row_content = []
        #             try:
        #                 for cell in row.cells[:]:  # 读一行中的所有单元格
        #                     c = cell.text
        #                     row_content.append(c)
        #                 print(row_content)  # 以列表形式导出每一行数据
        #             except:
        #                 continue
        #     elif 'toc' in item.keys():
        #         # output_file_data.add_paragraph(item.get('toc 1'))
        #         # output_file_knowledge.add_paragraph(item.get('toc 1'))
        #         continue
        #     # 其他 类型  直接跳过
        #     else:
        #         continue
        output_file_data.save('./data.docx')
        output_file_knowledge.save('./knowledge.docx')
        print(article_list)
=======
        # for paragraph in input_file.paragraphs:
        #     print(paragraph.style.name)
        #
        # print(article_list)
>>>>>>> origin/dev_lx

    def get_type_list(self):
        type_list = []
        input_file = docx.Document(self.file)
        for block in self.iter_block_items(input_file):
            type_list.append(block.style.name)
        return type_list


    def iter_block_items(self, parent):
        if isinstance(parent, Document):
            parent_elm = parent.element.body
        elif isinstance(parent, _Cell):
            parent_elm = parent._tc
        else:
            raise ValueError("something's not right")
        for child in parent_elm.iterchildren():
            if isinstance(child, CT_P):
                yield Paragraph(child, parent)
            elif isinstance(child, CT_Tbl):
                yield Table(child, parent)


if __name__ == '__main__':
    handler = Pretreatment()
    handler.main_function()
