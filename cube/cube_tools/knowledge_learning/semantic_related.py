#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import re

from docx import Document

from cube.cube_tools.knowledge_learning.semantic_ontology import SemanticWebRelated, FindOntology
from cube.utils.para import word_split, type_code_split, combine_split, special_split
from cube.utils.re_expression import word_combine_split_re


class SemanticRecognition(object):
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
                    elif type_code in ['b_', 'o_', 'po', 'v_', 'pm']:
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
            if len(word) == 1:
                continue
            words.append(word)
        return words

    def docx_handle(self, docx_path):
        """识别word文档
        """
        # 准备工作
        document = Document(docx_path)
        important_words, combine_words = self.get_document_important_words(document)
        relate_obj = SemanticWebRelated(self.semantic)
        ontology_obj = FindOntology(self.co_label_name, None)
        # 识别
        normal_words, pre_paragraph, heading_dict = [], '', {}    # 原文档基础词， 前一段内容
        # 每段
        for paragraph in document.paragraphs:
            paragraph_style = paragraph.style.name
            text = paragraph.text.replace(" ", "").replace("\n", "")
            # 遇到标题重新积累original_words
            if 'Heading' in paragraph_style:
                normal_words = []
                if heading_dict:
                    heading_dict[paragraph_style] = text
                    heading_copy = heading_dict.copy()
                    for heading in heading_copy:
                        if heading > paragraph_style:
                            del heading_dict[heading]
                else:
                    heading_dict[paragraph_style] = text
            # 遇到正文
            if paragraph_style == 'Normal':
                # 两段相同
                if text == pre_paragraph:
                    continue
                pre_paragraph = text
                # 每句
                for sentence in text.split('。'):
                    print(sentence)
                    normal_words = self.get_text_words(sentence)
                    normal_words.extend(normal_words)
                    heading_text = word_split.join(heading_dict.values())
                    heading_words = self.get_text_words(heading_text)
                    # 语义网识别相关点
                    original_words = {'heading': heading_words, 'normal': normal_words}
                    real_words, center_words = relate_obj.semantic_web_related(original_words, important_words, combine_words)
                    print(real_words)
                    print(center_words)
                    # 如果识别成功，去找本体
                    if real_words and center_words:
                        ontology_res = ontology_obj.find_ontology(real_words, center_words, heading_words)
                        if ontology_res:
                            normal_words = []
                            print(ontology_res)
                            print("=======================================================")


if __name__ == '__main__':
    recognition_obj = SemanticRecognition('COJT_SGN_10_3_1', 'COJT_10_3')
    recognition_obj.docx_handle(r'C:\Users\huzhe\Desktop\test.docx')






