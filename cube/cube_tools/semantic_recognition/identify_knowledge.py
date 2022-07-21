#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import re

from docx import Document

from config import MongoDBConfig
from cube.cube_tools.semantic_recognition.func import IdentifyBase
from cube.cube_tools.semantic_recognition.ontology_recognition import FindOntology
from cube.cube_tools.semantic_recognition.semantic_recognition import SemanticWebRelated
from cube.database.mongo.base_func import MongoDBOP


class IdentifyKnowledge(IdentifyBase):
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
        important_words, combine_words = self.get_document_important_words(document)
        relate_obj = SemanticWebRelated(self.semantic)
        word_score_dict = relate_obj.major_dict
        ontology_obj = FindOntology(self.co_label_name, None)
        # 识别
        normal_words, normal_list, pre_paragraph, heading_dict, pre_heading_dict = [], [], '', {}, {}     # 原文档基础词， 前一段内容
        # 每段
        identify_res = []
        table_mark, table_end, heading_ontology, heading_words = 0, 0, '', []
        title_modify = {'name': 'title'}  # 标题
        have_heading, have_catalogue, have_wj = 0, 0, 0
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
                if text == pre_paragraph and pre_heading_dict == heading_dict:
                    continue
                if '$$$' in text:
                    pass
                else:
                    pre_paragraph, pre_heading_dict = text, heading_dict.copy()
                # 每句
                has_ontology = 0   # 有无识别到本体
                for sentence in text.split('。'):
                    ontology_res, s_words = [], {}
                    normal_words, normal_list = self.get_original_words(sentence, normal_words, normal_list)
                    if heading_ontology and sentence and table_end:
                        ontology_res, s_words = [(heading_ontology, 20)], {heading_ontology: 1}
                    else:
                        # 语义网识别相关点
                        original_words = {'heading': heading_words, 'normal': normal_words}
                        if table_mark == 1:
                            continue
                        real_words, center_words = relate_obj.semantic_web_related(original_words, important_words, combine_words, table_end)
                        # 如果识别成功，去找本体
                        if real_words and center_words:
                            # heading_words = [i for i in heading_words if (word_score_dict.get(i) and word_score_dict.get(i) > 0)]
                            heading_words = [i for i in heading_words if i in [k[0] for k in real_words]]
                            normal_words_len = len(normal_words)
                            ontology_res, s_words = ontology_obj.find_ontology(normal_words_len, real_words, center_words, heading_words, table_end, 1)
                    if ontology_res:
                        # 保存到mongo
                        data_modify = dict()
                        data_modify['name'] = ontology_res[0][0]
                        s_context_dict = heading_dict.copy()
                        if table_mark == 1 and '$$$$./pd.||' not in normal_list:
                            normal_list.append('$$$$./pd.||')
                        s_context_dict["Normal"] = '-&-'.join(normal_list)
                        data_modify['s_context'] = s_context_dict
                        data_modify['s_words'] = [i for i in s_words.keys()]
                        data_modify['insert_context'] = []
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
                    if normal_list == ['$$$$./pd.||'] or len(normal_words) < 3:
                        pass
                    else:
                        # 保存到mongo
                        data_modify = dict()
                        data_modify['name'] = '无'
                        s_context_dict = heading_dict.copy()
                        if table_mark == 1 and '$$$$./pd.||' not in normal_list:
                            normal_list.append('$$$$./pd.||')
                        s_context_dict["Normal"] = '-&-'.join(normal_list)
                        data_modify['s_context'] = s_context_dict
                        data_modify['s_words'] = []
                        data_modify['insert_context'] = []
                        identify_res.append(data_modify)
                        # 清空正文
                        normal_words, normal_list = [], []
                        # print(data_modify)
                        # print('===============================')
                # 表格结束
                if text.startswith('$$$$'):
                    normal_words, normal_list = [], []
            elif paragraph_style == 'Title':
                if '完井' in text:
                    title_modify['s_words'], have_wj = ['完井.地质.总结'], 1
                elif have_wj == 0:
                    title_modify['s_words'] = ['钻井.井史']
        identify_res.append(title_modify)
        # 保存到mongo
        mongo_obj = MongoDBOP(MongoDBConfig.db_files)
        if identify_res:
            mongo_obj.insert_json_list(file_id+'_knowledge', identify_res)
        else:
            mongo_obj.insert_json_list(file_id + '_knowledge', [{}])


if __name__ == '__main__':
    recognition_obj = IdentifyKnowledge('COZJ_SGN_11_6_H', 'COZJ_11_6_H')
    recognition_obj.docx_handle(r'C:\Users\huzhe\Desktop\坨斜XX井完井地质总结报告_test100_知识点标注.docx', 'abcd')

