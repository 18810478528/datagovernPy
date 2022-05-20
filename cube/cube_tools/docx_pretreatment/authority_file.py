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
from docx.text.paragraph import Paragraph
from cube.cube_tools.docx_pretreatment.form_extraction import FormExtraction
from cube.cube_tools.docx_pretreatment.title_extraction_process import TitleExtraction
from cube.utils.base_func import get_short_uuid


class Pretreatment(object):
    """
    预处理主函数
    :return:知识点文件，数据文件
    """

    def __init__(self, file_name):
        self.fast_obj = FastDfsBase(FastDfsConfig.host, FastDfsConfig.port)
        self.file = file_name
        self.uuid = get_short_uuid()


    def main_function(self):
        """
        主函数
        :return:
        """
        store_path = BasePathConfig.upload_path
        # 标题类实例化
        title_obj = TitleExtraction(self.file)
        title_obj.extract_process()
        new_input_file = title_obj.doc_obj
        from docx import Document
        # 输出数据对象，包含所有内容
        output_file_data = Document()
        # 输出知识点对象，表格只包含表头
        output_file_knowledge = Document()
        # 所有part得类型和数据   {类型：文本内容/文本对象}
        article_list = []
        for block in self.iter_block_items(new_input_file):
            # 正文处理 标题处理  Table Normal
            if 'Table' not in block.style.name:
                block_type_name = {block.style.name: block.text}
                # if 'Title' or 'Heading' in block.style.name:
                #     self.article_list.append({block.style.name: block.text})
                # 去掉value为空得
                if block.text == '':
                    continue
                else:
                    article_list.append(block_type_name)

            # 表格处理
            else:
                block_type_name = {'table': block}
                article_list.append(block_type_name)
        # print(article_list)
        for item in article_list:
            if 'table' in item.keys():
                extraction_obj = FormExtraction()
                table_list = extraction_obj.data_processing(item)
                output_file_data.add_paragraph('$$$')
                res = table_list[0].split('\n')
                for i in res:
                    output_file_data.add_paragraph(i)
                output_file_data.add_paragraph('$$$$')
                output_file_knowledge.add_paragraph('$$$')
                output_file_knowledge.add_paragraph(table_list[1])
                output_file_knowledge.add_paragraph('$$$$')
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
            elif 'toc' in item.keys():
                continue
            else:
                continue
            # 保存.docx文档
        uuid_data = store_path + self.uuid + 'result_data.docx'
        uuid_knowledge = store_path + self.uuid + 'result_knowledge.docx'
        # uuid_data = 'result_data.docx'
        # uuid_knowledge = 'result_knowledge.docx'
        output_file_data.save(uuid_data)
        output_file_knowledge.save(uuid_knowledge)
        computing = self.extract_computing(new_input_file)
        # print(computing)
        # 文档上传到 fast_dfs   返回上传的地址
        res_list = []
        res_data = self.fast_obj.upload_filename(uuid_data)
        res_knowledge = self.fast_obj.upload_filename(uuid_knowledge)
        # 上传完成后删除本地文件
        if os.path.exists(uuid_data):
            os.remove(uuid_data)
        if os.path.exists(uuid_knowledge):
            os.remove(uuid_knowledge)
        res_list.append(res_data)
        res_list.append(res_knowledge)
        res_list.append(computing)
        # print(res_list)
        return res_list

    def iter_block_items(self, parent):
        """
        区别表格
        :return:docx文件文本对象
        """
        if isinstance(parent, Document):
            parent_elm = parent.element.body
        elif isinstance(parent, _Cell):
            parent_elm = parent.tc
        else:
            raise ValueError("something's not right")
        for child in parent_elm.iterchildren():
            if isinstance(child, CT_P):
                yield Paragraph(child, parent)
            elif isinstance(child, CT_Tbl):
                yield Table(child, parent)

    @staticmethod
    def extract_computing(res_file):
        """提取文章标题
            return：dict
        """
        # from docx import Document
        # document_ = Document(res_file)
        res_dict = {}
        res_list = []
        for paragraph in res_file.paragraphs:
            # mid_dict = {}
            # print(paragraph.style.name)
            if 'Title' in paragraph.style.name:
                res_list.append({paragraph.style.name: paragraph.text})
            if 'Heading' in paragraph.style.name:
                res_list.append({paragraph.style.name: paragraph.text})
            else:
                continue
        res_dict['loc'] = res_list
        # print(res_dict)
        return res_dict


if __name__ == '__main__':
    handler = Pretreatment('钻井井史样例井1井5.20.docx')
    handler.main_function()
    # handler.extract_computing()
