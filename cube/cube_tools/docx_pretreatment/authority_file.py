#!usr/bin/env python
# -*- coding:utf-8 -*-
"""
@author: msj
@email: mashaojun777@163.com
@site: https://github.com/
@software: PyCharm & Python 3.7
@file: read_word_table.py
@time: 2022/03/11 10：54
UPDATE: HuZhe: 2022/05/12
"""
import os
import re

from docx.oxml.table import CT_Tbl
from docx.oxml.text.paragraph import CT_P
from docx.shared import RGBColor
from docx.table import Table
from config import BasePathConfig, FastDfsConfig
from cube.database.fast_dfs.dfs_base_func import FastDfsBase
from docx.text.paragraph import Paragraph
from cube.cube_tools.docx_pretreatment.form_extraction import FormExtraction
from cube.cube_tools.docx_pretreatment.title_extraction_process import TitleExtraction
from cube.utils.base_func import get_short_uuid
from cube.utils.base_func1 import TypeJudgment


class Pretreatment(object):
    """
    预处理主函数
    :return:知识点文件，数据文件
    """
    def __init__(self, file_name):
        self.file = file_name

    @staticmethod
    def iter_block_items(parent):
        """
        区别表格
        :return:docx文件文本对象
        """
        parent_elm = parent.element.body
        for child in parent_elm.iterchildren():
            if isinstance(child, CT_P):
                yield Paragraph(child, parent)
            elif isinstance(child, CT_Tbl):
                yield Table(child, parent)

    @staticmethod
    def table_block_handle(table_str_list, output_file):
        for table_str in table_str_list:
            if not table_str:
                continue
            if '&&' in table_str:
                table_heading = table_str.replace('&&', '')
                if TypeJudgment.is_all_chinese(table_heading):
                    output_file.add_heading(table_heading, 7)
                continue
            output_file.add_paragraph('$$$')
            for min_have_pd_str in table_str.split('\n'):
                output_file.add_paragraph(min_have_pd_str)
            output_file.add_paragraph('$$$$')

    @staticmethod
    def extract_computing(res_file):
        """提取文章标题
            return：dict
        """
        res_dict, res_list, head_num, pre_text = dict(), [], 0, ''
        for paragraph in res_file.paragraphs:
            style_name, text = paragraph.style.name, paragraph.text.strip()
            text = text.replace('.', '_')
            if not text:
                continue
            if 'Heading' in style_name:
                level = style_name.split(' ')[-1]
                position = '##%d' % head_num
                if text == pre_text:
                    pass
                else:
                    res_list.append({text: level, 'f': position})
                run = paragraph.add_run(position)
                run.font.color.rgb = RGBColor(255, 255, 255)
                head_num += 1
            pre_text = text
        res_dict['loc'] = res_list
        return res_dict, res_file

    def main_function(self):
        """
        主函数
        :return:
        """
        store_path = BasePathConfig.upload_path
        # 标题加工处理
        title_obj = TitleExtraction(self.file)
        title_obj.extract_process()
        new_input_file = title_obj.doc_obj
        # 读取文档所有part
        article_list = []
        for block in self.iter_block_items(new_input_file):
            if block.style is None:
                continue
            # 正文处理 标题处理  Table Normal
            if 'Table' not in block.style.name:
                if block.text == '':
                    continue
                article_list.append((block.style.name, block.text))
            # 表格处理
            else:
                article_list.append(('Table', block))
        computing, raw_file = self.extract_computing(new_input_file)
        # 输出知识点文档、数据文档
        from docx import Document
        output_file_data = Document()       # 输出数据对象，包含所有内容
        output_file_knowledge = Document()  # 输出知识点对象，表格只包含表头
        extraction_obj = FormExtraction()
        level, now_head = None, ''
        for style_name, context in article_list:
            if style_name == 'Table':
                have_pd_list, only_head_list = extraction_obj.convert_table_to_text(context, now_head)
                self.table_block_handle(have_pd_list, output_file_data)
                self.table_block_handle(only_head_list, output_file_knowledge)
            elif style_name:
                if style_name == 'Title':
                    level = 0
                elif 'Heading' in style_name:
                    level = int(style_name.split(' ')[1])
                else:
                    level = None
                if level or level == 0:
                    output_file_data.add_heading(context, level=level)
                    output_file_knowledge.add_heading(context, level=level)
                    now_head = context
                else:
                    context = re.sub(r'\s{5,}', '，', context)
                    for min_context in context.split('\n'):
                        output_file_data.add_paragraph(min_context)
                    output_file_knowledge.add_paragraph(context)
            else:
                continue
        # # 保存.docx文档
        # uuid = get_short_uuid()
        # uuid_data = store_path + uuid + 'result_data.docx'
        # uuid_knowledge = store_path + uuid + 'result_knowledge.docx'
        # uuid_raw = store_path + uuid + 'result_raw.docx'
        # output_file_data.save(uuid_data)
        # output_file_knowledge.save(uuid_knowledge)
        # raw_file.save(uuid_raw)

        # raw_file.save(self.file.replace('.docx', '_123.docx'))
        output_file_data.save(self.file.replace('.docx', '_data.docx'))
        # output_file_knowledge.save('result_knowledge.docx')
        # 文档上传到 fast_dfs   返回上传的地址

        # res_list = []
        # fast_obj = FastDfsBase(FastDfsConfig.host, FastDfsConfig.port)
        # res_data = fast_obj.upload_filename(uuid_data)
        # res_knowledge = fast_obj.upload_filename(uuid_knowledge)
        # res_raw = fast_obj.upload_filename(uuid_raw)
        # # 上传完成后删除本地文件
        # if os.path.exists(uuid_data):
        #     os.remove(uuid_data)
        # if os.path.exists(uuid_knowledge):
        #     os.remove(uuid_knowledge)
        # if os.path.exists(uuid_raw):
        #     os.remove(uuid_raw)
        # res_list.append(res_data)
        # res_list.append(res_knowledge)
        # res_list.append(res_raw)
        # res_list.append(computing)
        # return res_list


if __name__ == '__main__':
    # handler = Pretreatment(r'C:\Users\huzhe\Desktop\表格测试三篇\表格测试_hu\垦92-斜36井完井地质总结报告.docx')
    handler = Pretreatment(r'7.2.1.2-T-开题设计报告及知识产权报告--整理后.docx')
    handler.main_function()
