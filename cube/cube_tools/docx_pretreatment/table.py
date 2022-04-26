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
import os
import docx
from docx.document import Document
from docx.oxml.table import CT_Tbl
from docx.oxml.text.paragraph import CT_P
from docx.table import Table, _Cell
from config import BasePathConfig, FastDfsConfig
from cube.database.fast_dfs.dfs_base_func import FastDfsBase
from cube.database.redis.base_func import RedisBaseOP
from cube.cube_tools.seg_mark.seg_mark import SegMark
from docx.text.paragraph import Paragraph
from cube.cube_tools.docx_pretreatment.form_extraction import FormExtraction
import pandas as pd
class Pretreatment(object):
    def __init__(self, file_name):
        self.fast_obj = FastDfsBase(FastDfsConfig.host, FastDfsConfig.port)
        self.file = file_name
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
        # print("===========计量单位==========\n", self.unit_words)
        # 标记函数
        self.paragraph_seg_mark = SegMark()
        # 独立pp
        self.pp = []
        # 标题等级依据
        self.level_1 = ['一、', '二、', '三、', '四、', '五、', '六、', '七、', '八、', '九、', '十、', '十一、']
        self.level_2 = ['（一）', '（二）', '（三）', '（四）', '（五）', '（六）', '（七）', '（八）', '（九）', '（十）']
        self.level_3 = ['1.', '2.', '3.', '4.', '5.', '6.', '7.', '8.', '9.', '10.',
                        '1、', '2、', '3、', '4、', '5、', '6、', '7、', '8、', '9、', '10、']
        self.level_4 = ['（1）', '（2）', '（3）', '（4）', '（5）', '（6）', '（7）', '（8）', '（9）', '（10）']
        self.unit = ['。']

    def main_function(self):
        store_path = BasePathConfig.upload_path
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
        # print(article_list)
        for item in article_list:
            # 如果没有标题等级全部是正文
            if 'Heading 1' and 'Heading 2' and 'Heading 3' and 'Title' not in self.get_type_list():
                # 获取value   进行标题等级判断
                part = str(item.get('Normal'))
                pattern = re.compile(u'[^\u4e00-\u9fa5]')
                title = re.sub(pattern, '', part)
                # print(part)
                if title == part and item == article_list[0]:
                    output_file_data.add_heading(part, level=0)
                    output_file_knowledge.add_heading(part, level=0)
                elif any(list_element in part for list_element in self.level_1) and len(part) < 38:
                    output_file_data.add_heading(part, level=1)
                    output_file_knowledge.add_heading(part, level=1)
                elif any(list_element in part for list_element in self.level_2) and len(part) < 38:
                    output_file_data.add_heading(part, level=2)
                    output_file_knowledge.add_heading(part, level=2)
                elif any(list_element in part for list_element in self.level_3) and len(part) < 38:
                    output_file_data.add_heading(part, level=3)
                    output_file_knowledge.add_heading(part, level=3)
                elif any(list_element in part for list_element in self.level_4) and len(part) < 38:
                    output_file_data.add_heading(part, level=4)
                    output_file_knowledge.add_heading(part, level=4)
                elif 'table' in item.keys():
                    extraction_obj = FormExtraction()
                    table_list = extraction_obj.data_processing(item)
                    # print(table_obj)
                    output_file_data.add_paragraph('$$$')
                    output_file_data.add_paragraph(table_list[0])
                    output_file_data.add_paragraph('$$$$')
                    output_file_knowledge.add_paragraph('$$$')
                    output_file_knowledge.add_paragraph(table_list[1])
                    output_file_knowledge.add_paragraph('$$$$')
                elif 'Normal' in item.keys():
                    output_file_data.add_paragraph(item.get('Normal'))
                    output_file_knowledge.add_paragraph(item.get('Normal'))
                elif 'Body Text' in item.keys():
                    output_file_data.add_paragraph(item.get('Body Text'))
                    output_file_knowledge.add_paragraph(item.get('Body Text'))
                elif 'List Paragraph' in item.keys():
                    output_file_data.add_paragraph(item.get('List Paragraph'))
                    output_file_knowledge.add_paragraph(item.get('List Paragraph'))
                elif 'toc' in item.keys():
                    continue
                else:
                    continue

            # 有标题等级按照标题等级写入文件
            elif 'Title' in item.keys():
                output_file_data.add_heading(item.get('Title'), level=0)
                output_file_knowledge.add_heading(item.get('Title'), level=0)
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
                extraction_obj = FormExtraction()
                table_list = extraction_obj.data_processing(item)
                # print(a)
                output_file_data.add_paragraph('$$$')
                output_file_data.add_paragraph(table_list[0])
                output_file_data.add_paragraph('$$$$')
                output_file_knowledge.add_paragraph('$$$')
                output_file_knowledge.add_paragraph(table_list[1])
                output_file_knowledge.add_paragraph('$$$$')
                # print("--------表---------")
            elif 'toc' in item.keys():
                continue
            # 其他 类型  直接跳过
            else:
                continue
            # 保存.docx文档

            output_file_data.save(store_path + './result_data.docx')
            output_file_knowledge.save(store_path + './result_knowledge.docx')
            # output_file_data.save('./result_data555.docx')
            # output_file_knowledge.save('./result_knowledge555.docx')
        # 文档上传到 fast_dfs   返回上传的地址
        res_list = []
        res_data = self.fast_obj.upload_filename(store_path + './result_data.docx')
        res_knowledge = self.fast_obj.upload_filename(store_path + './result_knowledge.docx')
        # 上传完成后删除本地文件
        os.remove(store_path + './result_data.docx')
        os.remove(store_path + './result_knowledge.docx')
        res_list.append(res_data)
        res_list.append(res_knowledge)
        return res_list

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
    handler = Pretreatment('3-8-斜更164_3.docx')
    handler.main_function()
