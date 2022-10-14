#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import re

from docx import Document

from config import MongoDBConfig
from cube.cube_tools.semantic_recognition.func import IdentifyBase, SemanticPara
from cube.cube_tools.semantic_recognition.ontology_recognition import FindOntology
from cube.cube_tools.semantic_recognition.semantic_recognition import SemanticWebRelated
from cube.database.mongo.base_func import MongoDBOP


class IdentifyParaData(IdentifyBase):
    """语义识别
    """
    def __init__(self, semantic, co_label_name):
        self.semantic = semantic
        self.co_label_name = co_label_name

    def docx_handle(self, docx_path, file_id):
        """识别word文档
        """
        # 准备工作
        document = Document(docx_path)
        document_all_words = self.get_document_important_words(document, 1)
        relate_obj = SemanticWebRelated(self.semantic)
        ontology_obj = FindOntology(self.co_label_name, None)
        # 识别
        normal_words, normal_list, pre_paragraph, heading_dict, pre_heading_dict = [], [], '', {}, {}     # 原文档基础词， 前一段内容
        # 每段
        identify_res = []
        table_mark, table_end, heading_ontology, heading_words = 0, 0, '', []
        have_catalogue, have_heading = 0, 0
        for paragraph in document.paragraphs:
            paragraph_style = paragraph.style.name
            text = paragraph.text.replace(" ", "").replace("\n", "")
            if re.search(r'\t\d', text):
                continue
            # 遇到标题重新积累original_words
            if 'Heading' in paragraph_style:
                normal_words, normal_list, heading_words, heading_ontology, have_heading = [], [], [], '', 1
                heading_dict, heading_words, heading_ontology = self.heading_handle(paragraph_style, heading_dict, text)
            # 有目录的文章，直到遇到标题再识别
            if text in ['目录./po.||', '目次./po.||']:
                have_catalogue, identify_res = 1, []
            if have_catalogue == 1 and have_heading == 0:
                continue
            # 表格标记
            if text.startswith('$$$$'):
                table_mark, table_end = 0, 1
            elif text.startswith('$$$'):
                table_mark, normal_words, normal_list = 1, [], []
                continue
            # 遇到正文
            if paragraph_style == 'Normal':
                # 两段相同
                if '--' in text:
                    table_text = re.sub(r'--.*?\./pd', '--./pp.||', text)
                    if table_text == pre_paragraph:
                        continue
                    pre_paragraph = table_text
                else:
                    if text == pre_paragraph and pre_heading_dict == heading_dict:
                        continue
                    pre_paragraph, pre_heading_dict = text, heading_dict.copy()
                # 每句
                has_ontology = 0  # 有无识别到本体
                for sentence in text.split('。'):
                    if not sentence:
                        continue
                    ontology_res, s_words = [], {}
                    normal_words, normal_list = self.get_original_words(sentence, normal_words, normal_list, 1)
                    # 如果是表格且标题作为识别结果
                    if heading_ontology and table_end:
                        ontology_res, s_words = [(heading_ontology, 20)], {i: 1 for i in normal_words[:5]}
                    else:
                        # 语义网识别相关点
                        original_words = {'heading': heading_words, 'normal': normal_words}
                        if table_mark == 1 or len(normal_words) < 3:
                            continue
                        # 识别最相关词
                        real_words, center_words = relate_obj.semantic_web_related(original_words, document_all_words, table_end)
                        # 如果识别成功，去找本体
                        if real_words and center_words:
                            ontology_res, s_words = ontology_obj.find_ontology(original_words, real_words, center_words, table_end)
                    if ontology_res:
                        data_modify = self.identify_res_row(ontology_res, heading_dict, normal_list, table_mark, s_words)
                        identify_res.append(data_modify)
                        # 清空正文
                        normal_words, normal_list, has_ontology = [], [], 1
                # 表格结束
                if table_end:
                    table_end = 0
                # 如果是文本并且有部分句子有识别结果
                if table_end == 0 and table_mark == 0 and normal_list and has_ontology:
                    ontology_res, s_words = [], {}
                    normal_words, normal_list = self.get_original_words(text, [], [], 1)
                    original_words = {'heading': heading_words, 'normal': normal_words}
                    real_words, center_words = relate_obj.semantic_web_related(original_words, document_all_words, table_end)
                    if real_words and center_words:
                        ontology_res, s_words = ontology_obj.find_ontology(original_words, real_words, center_words, table_end)
                    if ontology_res:
                        data_modify = self.identify_res_row(ontology_res, heading_dict, normal_list, table_mark, s_words)
                        identify_res.append(data_modify)
                    # 清空正文
                    normal_words, normal_list, has_ontology = [], [], 1
                # 没有找到本体的的情况: 表格结束；没有找到本体的正文，且正文词数大于8，正文字数大于140
                if text.startswith('$$$$') or \
                        (normal_list and has_ontology == 0 and
                         (table_mark == 0 and (len(normal_words) > 8 and len(text) > 140))):
                    # 清空正文
                    normal_words, normal_list = [], []
        # 保存到mongo
        mongo_obj = MongoDBOP(MongoDBConfig.db_files)
        if identify_res:
            mongo_obj.insert_json_list(file_id+'_para', identify_res)
        else:
            mongo_obj.insert_json_list(file_id + '_para', [{}])


if __name__ == '__main__':
    recognition_obj = IdentifyParaData('COZJ_SGN_11_7', 'COZJ_11_7')
    recognition_obj.docx_handle(r'C:\Users\huzhe\Desktop\坨斜XX井完井地质总结报告_test101_数据标注.docx', 'abcd')
