#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import re

from docx import Document

from config import MongoDBConfig
from cube.cube_tools.semantic_recognition.func import SemanticPara
from cube.cube_tools.semantic_recognition.semantic_ontology import SemanticWebRelated, FindOntology
from cube.database.mongo.base_func import MongoDBOP
from cube.utils.base_func1 import TypeJudgment
from cube.utils.para import word_split, type_code_split, combine_split, special_split
from cube.utils.re_expression import word_combine_split_re


class IdentifyKnowledge(object):
    """语义识别
    """
    def __init__(self, semantic, co_label_name):
        self.semantic = semantic
        self.co_label_name = co_label_name

    @staticmethod
    def get_document_important_words(document):
        """获取文档中所有重要词
           在后面的步骤中，找出中心点后要判断在文中有没有出现过
        """
        combine_words, important_words = [], []
        for paragraph in document.paragraphs:
            text = paragraph.text.replace(" ", "").replace("\n", "").replace(special_split, '')
            for value in text.split(word_split):
                if type_code_split in value:
                    word, type_code = value.split(type_code_split)[0], value.split(type_code_split)[1]
                    # 组合词中的基础词没有词性，所以特殊处理
                    if combine_split in word:
                        combine_words.append(word)
                    elif type_code in SemanticPara.type_code_list:
                        important_words.append(word)
        combine_words = '.'.join(combine_words)
        important_words = set(important_words)
        return important_words, combine_words

    @staticmethod
    def get_text_words(text):
        """获取文本基础词
        """
        words = []
        for value in re.split(word_combine_split_re, text):
            word = value.split(type_code_split)[0]
            if (len(word) == 1) or TypeJudgment.is_chinese(word) == 0 or word == '':
                continue
            words.append(word)
        return words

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
        normal_words, normal_list, pre_paragraph, heading_dict,  = [], [], '', {}     # 原文档基础词， 前一段内容
        # 每段
        identify_res = []
        table_mark = 0
        for paragraph in document.paragraphs:
            paragraph_style = paragraph.style.name
            text = paragraph.text.replace(" ", "").replace("\n", "")
            # 遇到标题重新积累original_words
            if 'Heading' in paragraph_style:
                normal_words, normal_list = [], []
                if heading_dict:
                    heading_dict[paragraph_style] = text
                    heading_copy = heading_dict.copy()
                    for heading in heading_copy:
                        if heading > paragraph_style:
                            del heading_dict[heading]
                else:
                    heading_dict[paragraph_style] = text
            # 表格标记
            if text.startswith('$$$$'):
                table_mark = 0
            elif text.startswith('$$$'):
                table_mark = 1
                normal_words, normal_list = [], []
                continue
            # 遇到正文
            if paragraph_style == 'Normal':
                # 两段相同
                if text == pre_paragraph:
                    continue
                if '$$$' in text:
                    pass
                else:
                    pre_paragraph = text
                # 每句
                has_ontology = 0   # 有无识别到本体
                for sentence in text.split('。'):
                    sentence_normal_words = self.get_text_words(sentence)
                    normal_words.extend(sentence_normal_words)
                    normal_words = list(set(normal_words))
                    normal_list.append(sentence)
                    heading_text = word_split.join(heading_dict.values())
                    heading_words = self.get_text_words(heading_text)
                    # 语义网识别相关点
                    original_words = {'heading': heading_words, 'normal': normal_words}
                    if table_mark == 1:
                        continue
                    real_words, center_words = relate_obj.semantic_web_related(original_words, important_words, combine_words)
                    # 如果识别成功，去找本体
                    if real_words and center_words:
                        heading_words = [i for i in heading_words if (word_score_dict.get(i) and word_score_dict.get(i) > 0)]
                        ontology_res, s_words = ontology_obj.find_ontology(real_words, center_words, heading_words)
                        if ontology_res:
                            # 保存到mongo
                            data_modify = dict()
                            data_modify['name'] = ontology_res[0][0]
                            s_context_dict = heading_dict.copy()
                            s_context_dict["Normal"] = '-&-'.join(normal_list)
                            data_modify['s_context'] = s_context_dict
                            data_modify['s_words'] = [i for i in s_words.keys()]
                            data_modify['insert_context'] = []
                            identify_res.append(data_modify)
                            has_ontology = 1
                            # 清空正文
                            normal_words, normal_list = [], []
                            # print(s_context_dict)
                            # print('中心点===', center_words)
                            # print('原文===', real_words)
                            # print('本体===', ontology_res)
                            # print('本体包含===', s_words)
                            # print('===============================')
                # 没有找到本体的的情况
                if (text.startswith('$$$$') and has_ontology == 0) or \
                        (normal_list and has_ontology == 0 and
                         (table_mark == 0 and (len(normal_words) > 8 and len(text) > 140))):
                    if normal_list == ['$$$$./pd.||']:
                        pass
                    else:
                        # 保存到mongo
                        data_modify = dict()
                        data_modify['name'] = '无'
                        s_context_dict = heading_dict.copy()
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
        # 保存到mongo
        mongo_obj = MongoDBOP(MongoDBConfig.db_files)
        if identify_res:
            mongo_obj.insert_json_list(file_id+'_knowledge', identify_res)
        else:
            mongo_obj.insert_json_list(file_id + '_knowledge', [{}])


if __name__ == '__main__':
    recognition_obj = IdentifyKnowledge('COJT_SGN_10_3_1', 'COJT_10_3')
    recognition_obj.docx_handle(r'C:\Users\huzhe\Desktop\test.docx', 'first')






