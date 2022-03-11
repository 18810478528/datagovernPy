#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json
import re

from docx import Document
from py2neo import Graph

from config import GraphDBConfig
from cube.cube_tools.knowledge_learning.semantic_ontology import SemanticWebRelated, FindOntology
from cube.database.redis.base_func import RedisBaseOP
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

    def docx_handle(self, docx_path):
        """识别word文档
        """
        document = Document(docx_path)
        important_words, combine_words = self.get_document_important_words(document)
        relate_obj = SemanticWebRelated(self.semantic)
        ontology_obj = FindOntology(self.co_label_name, None)
        original_words, pre_paragraph = [], ''
        for paragraph in document.paragraphs:
            # 遇到标题重新积累original_words
            if 'Heading' in paragraph.style.name:
                original_words = []
            # 用原文中的基础词去识别
            text = paragraph.text.replace(" ", "").replace("\n", "")
            # 两段相同
            if text == pre_paragraph:
                continue
            pre_paragraph = text
            for sentence in text.split('。'):
                print(sentence)
                for value in re.split(word_combine_split_re, sentence):
                    word = value.split(type_code_split)[0]
                    if len(word) == 1:
                        continue
                    original_words.append(word)
                # 积累了太多的情况
                real_words, center_words = relate_obj.semantic_web_related(original_words, important_words, combine_words)
                print(real_words)
                print(center_words)
                # 如果识别成功，去找本体
                if real_words and center_words:
                    ontology_res = ontology_obj.find_ontology(real_words, center_words)
                    if ontology_res:
                        original_words = []
                        print(ontology_res)
                        print("=======================================================")


class GetNodeRelatedSum(object):
    def __init__(self, semantic):
        self.graph = Graph(GraphDBConfig.url, name=GraphDBConfig.db, auth=GraphDBConfig.auth)
        self.semantic = semantic

    def get_main(self):
        node_score_dict = {}
        cql_str = "match (n:%s) where n.sum>0 return collect(n.name) as name" % self.semantic
        data = self.graph.run(cql_str).data()[0]
        names = data.get('name', [])
        words_dict_obj = RedisBaseOP()
        base_dict = words_dict_obj.get_hash('words_dict', 'base_words')
        for name in names:
            if base_dict.get(name, '') not in ['b_', 'o_', 'po', 'v_', 'pm']:
                continue
            cql_str = "match (s:{0}{{name:'{1}'}})-[r]-(e:{0}) return sum(r.sum) as score".format(self.semantic, name)
            score = self.graph.run(cql_str).data()[0]['score']
            node_score_dict[name] = round(score, 6)
        with open('./node_score.json', 'w', encoding='utf-8') as f:
            json_str = json.dumps(node_score_dict, ensure_ascii=False)
            f.write(json_str)


if __name__ == '__main__':
    recognition_obj = SemanticRecognition('COJT_SGN_10_3_1', 'COJT_10_3')
    recognition_obj.docx_handle(r'C:\Users\huzhe\Desktop\abc.docx')

    # r_obj = GetNodeRelatedSum('COJT_SGN_10_3_1')
    # r_obj.get_main()





