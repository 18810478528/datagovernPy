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


class Pretreatment(object):
    def __init__(self):
        # self.fast_obj = FastDfsBase(FastDfsConfig.host, FastDfsConfig.port)

        self.file = '坨斜XX井完井地质总结报告.docx'
        # redis
        redis_obj = RedisBaseOP()
        # 基础词
        self.base_obj = redis_obj.get_hash('words_dict', 'base_words')
        # 组合词
        self.combine_obj = redis_obj.get_hash('words_dict', 'combine_words')
        # 计量单位
        self.unit_words = redis_obj.get_hash('words_dict', 'unit_words')
        # 标记函数
        self.paragraph_seg_mark = SegMark()
        # 缺失的单位
        self.missing_unit = ['m/台月', '台月', '只', '元/只', '元', 'm/筒']
        # 标题等级依据
<<<<<<< HEAD
        self.secondary_title_feature = ['一、', '二、', '三、', '四、', '五、', '六、', '七、', '八、', '九、', '十、', '十一、']
        self.level_3_title_feature = ['（一）', '（二）', '（三）', '（四）', '（五）', '（六）', '（七）', '（八）', '（九）', '（十）']
        self.level_4_titles_feature = ['1.', '2.', '3.', '4.', '5.', '6.', '7.', '8.', '9.', '10.']
=======
        self.level_1 = ['一、', '二、', '三、', '四、', '五、', '六、', '七、', '八、', '九、', '十、', '十一、']
        self.level_2 = ['（一）', '（二）', '（三）', '（四）', '（五）', '（六）', '（七）', '（八）', '（九）', '（十）']
        self.level_3 = ['1.', '2.', '3.', '4.', '5.', '6.', '7.', '8.', '9.', '10.',
                        '1、', '2、', '3、', '4、', '5、', '6、', '7、', '8、', '9、', '10、']
        self.level_4 = ['（1）', '（2）', '（3）', '（4）', '（5）', '（6）', '（7）', '（8）', '（9）', '（10）']
>>>>>>> dev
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
<<<<<<< HEAD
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

        for item in article_list:
            print(item)
            # 如果没有标题等级全部是正文
            if 'Heading 1' and 'Heading 2' and 'Heading 3' not in self.get_type_list():
                # 获取value   进行标题等级判断
                part = item.get('Normal')
                pattern = re.compile(u'[^\u4e00-\u9fa5]')
                title = re.sub(pattern, '', part)
                print(part)
                if title == part and item == article_list[0]:
                    output_file_data.add_heading(part, level=0)
                elif any(list_element in part for list_element in self.secondary_title_feature) and len(part) < 38:
                    output_file_data.add_heading(part, level=1)
                elif any(list_element in part for list_element in self.level_3_title_feature) and len(part) < 38:
                    output_file_data.add_heading(part, level=2)
                elif any(list_element in part for list_element in self.level_4_titles_feature) and len(part) < 38:
                    output_file_data.add_heading(part, level=3)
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
                # 获取一个表格的所有单元格
                # cells = item.get('table')._cells
                # # 获取单元格内所有文字信息
                # cells_string = [cell.text for cell in cells]
                # print(cells_string)

                for i, row in enumerate(item.get('table').rows[:]):  # 读每行
                    row_content = []
                    try:
                        for cell in row.cells[:]:  # 读一行中的所有单元格
                            c = cell.text
                            row_content.append(c)
                        print(row_content)  # 以列表形式导出每一行数据
                    except:
                        continue
            elif 'toc' in item.keys():
                # output_file_data.add_paragraph(item.get('toc 1'))
                # output_file_knowledge.add_paragraph(item.get('toc 1'))
                continue
            # 其他 类型  直接跳过
            else:
                continue
=======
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
>>>>>>> dev
        output_file_data.save('./data.docx')
        output_file_knowledge.save('./knowledge.docx')
        print(article_list)

    def get_type_list(self):
        type_list = []
        input_file = docx.Document(self.file)
        for block in self.iter_block_items(input_file):
            type_list.append(block.style.name)
        return type_list

    def write_heading(self):
        pass

    def write_normal(self):
        pass

    def write_table(self):
        pass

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
