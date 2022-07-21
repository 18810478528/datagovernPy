#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import re

from docx import Document

from config import MongoDBConfig
from cube.cube_tools.semantic_recognition.func import IdentifyBase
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
        important_words, combine_words = self.get_document_important_words(document, 1)
        relate_obj = SemanticWebRelated(self.semantic)
        word_score_dict = relate_obj.major_dict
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
                    if heading_ontology and sentence and table_end:
                        ontology_res, s_words = [(heading_ontology, 20)], {i: 1 for i in normal_words[:5]}
                    else:
                        # 语义网识别相关点
                        original_words = {'heading': heading_words, 'normal': normal_words}
                        if table_mark == 1 or len(normal_words) < 3:
                            continue
                        real_words, center_words = relate_obj.semantic_web_related(original_words, important_words, combine_words, table_end)
                        # 如果识别成功，去找本体
                        if real_words and center_words:
                            # heading_words = [i for i in heading_words if (word_score_dict.get(i) and word_score_dict.get(i) > 0)]
                            heading_words = [i for i in heading_words if i in [k[0] for k in real_words]]
                            normal_words_len = len(normal_words)
                            ontology_res, s_words = ontology_obj.find_ontology(normal_words_len, real_words, center_words, heading_words, table_end)
                    if ontology_res:
                        # 保存到mongo
                        data_modify = dict()
                        data_modify['name'] = ontology_res[0][0]
                        data_modify['head'] = heading_dict.copy()
                        if table_mark == 1 and '$$$$./pd.||' not in normal_list:
                            normal_list.append('$$$$./pd.||')
                        normal_val = '-&-'.join(normal_list)
                        data_modify["normal"] = re.sub(r'--.*?\./pd', '--./pp.||', normal_val)
                        data_modify['s_words'] = [i for i in s_words.keys()]
                        identify_res.append(data_modify)
                        has_ontology = 1
                        # 清空正文
                        normal_words, normal_list = [], []
                if table_end:
                    table_end = 0
                # 没有找到本体的的情况
                if (text.startswith('$$$$') and has_ontology == 0) or \
                        (normal_list and has_ontology == 0 and
                         (table_mark == 0 and (len(normal_words) > 8 and len(text) > 140))):
                    # 清空正文
                    normal_words, normal_list = [], []
                # 表格结束
                if text.startswith('$$$$'):
                    normal_words, normal_list = [], []
        # 保存到mongo
        mongo_obj = MongoDBOP(MongoDBConfig.db_files)
        if identify_res:
            mongo_obj.insert_json_list(file_id+'_para', identify_res)
        else:
            mongo_obj.insert_json_list(file_id + '_para', [{}])


if __name__ == '__main__':
    recognition_obj = IdentifyParaData('COZJ_SGN_11_6_H', 'COZJ_11_6_H')
    recognition_obj.docx_handle(r'C:\Users\huzhe\Desktop\abc.docx', 'abcd')
