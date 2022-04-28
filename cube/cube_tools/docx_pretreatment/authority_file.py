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
from docx.text.paragraph import Paragraph
from cube.cube_tools.docx_pretreatment.form_extraction import FormExtraction
from cube.cube_tools.docx_pretreatment.title_extraction_process import TitleExtraction


class Pretreatment(object):
    """
    预处理主函数
    :return:知识点文件，数据文件
    """

    def __init__(self, file_name):
        self.fast_obj = FastDfsBase(FastDfsConfig.host, FastDfsConfig.port)
        self.file = file_name

    def main_function(self):
        """
        主函数
        :return:
        """
        store_path = BasePathConfig.upload_path
        # 读文件，生成新文件
        # input_file = docx.Document(self.file)
        # 标题类实例化
        title_obj = TitleExtraction(self.file)
        new_input_file = title_obj.extract_process()
        print(new_input_file)
        # i_file = docx.Document(new_input_file)
        from docx import Document
        #in_file = docx.Document(new_input_file)
        # 输出数据对象，包含所有内容
        output_file_data = Document()
        # 输出知识点对象，表格只包含表头
        output_file_knowledge = Document()
        # 所有part得类型和数据   {类型：文本内容/文本对象}
        article_list = []
        # document = Document(in_file)
        for block in self.iter_block_items(new_input_file):
            # 正文处理 标题处理  Table Normal
            if 'Table' in block.style.name:
                continue
            print(block.style.name, block.text)

        for item in article_list:
            if 'table' in item.keys():
                extraction_obj = FormExtraction()
                table_list = extraction_obj.data_processing(item)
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
            # 保存.docx文档
        #     output_file_data.save(store_path + './result_data.docx')
        #     output_file_knowledge.save(store_path + './result_knowledge.docx')
        output_file_data.save('./result_data.docx')
        output_file_knowledge.save('./result_knowledge.docx')
        # # 文档上传到 fast_dfs   返回上传的地址
        # res_list = []
        # res_data = self.fast_obj.upload_filename(store_path + './result_data.docx')
        # res_knowledge = self.fast_obj.upload_filename(store_path + './result_knowledge.docx')
        # # 上传完成后删除本地文件
        # if os.path.exists(store_path + './result_data.docx'):
        #     os.remove(store_path + './result_data.docx')
        # if os.path.exists(store_path + './result_knowledge.docx'):
        #     os.remove(store_path + './result_knowledge.docx')
        # res_list.append(res_data)
        # res_list.append(res_knowledge)
        # return res_list

    @staticmethod
    def iter_block_items(parent):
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


if __name__ == '__main__':
    handler = Pretreatment('滨404-斜1【表格转换】.docx')
    handler.main_function()
