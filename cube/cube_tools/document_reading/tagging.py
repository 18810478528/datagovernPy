#!usr/bin/env python
# -*- coding:utf-8 -*-
"""
@author: msj
@email: mashaojun777@163.com
@site: https://github.com/
@software: PyCharm & Python 3.7
@file: read_word_table.py
@time: 2021/12/31 16:36
"""
import docx
import itertools
import re
from docx import Document
from config import BasePathConfig, FastDfsConfig, MongoDBConfig
from cube.database.fast_dfs.dfs_base_func import FastDfsBase
from cube.database.mongo.base_func import MongoDBOP


class FourSignTag(object):

    def __init__(self):
        # 文件输入
        self.file_path = './test.docx'
        # mongo
        tag_mongo_obj = MongoDBOP()
        self.tag_dict_list = 'COJT_10_2_Project_1_1_tagging'
        self.tag_dict_list = list(tag_mongo_obj.get_json_list('COJT_10_2_Project_1_1_tagging', ['paramName', 'dataMeta']))

        identify_mongo_obj = MongoDBOP(MongoDBConfig.db_files)
        self.identify_dict_list = list(identify_mongo_obj.get_json_list('abcd_para', ['name', 's_context', 's_words']))
        # fast_dfs
        self.fast_obj = FastDfsBase(FastDfsConfig.host, FastDfsConfig.port)

    def tagging(self):
        # 读文件
        document = Document(self.file_path)
        # 新文件实例化
        new_file = docx.Document()
        # 循环标注文档中得每一部分
        identify_res_index = 0
        for paragraph in document.paragraphs:
            # print(para.text)
            # 按照标题和正文处理
            if paragraph.style.name == "Title":
                new_file.add_heading(paragraph.text, level=0)
            elif paragraph.style.name.startswith("Heading"):
                level = int(paragraph.style.name.split(' ')[1])
                new_file.add_heading(paragraph.text, level=level)
            elif paragraph.style.name == "Normal":
                text = paragraph.text.replace(" ", "").replace("\n", "")
                if text == '$$$./pd.||':
                    continue
                for sentence in text.split('。'):
                    # 如果识别结果包含这段话
                    if not self.identify_dict_list:
                        continue
                    identify_res_now = self.identify_dict_list[identify_res_index]
                    identify_res_normal = identify_res_now['s_context']['Normal']
                    none_pd_sentence = re.sub(r'--.*?\./pd', '--./pp.||', sentence)
                    qu = re.sub(r'--.*?\./pd', '--./pp.||', identify_res_normal)
                    if none_pd_sentence in qu:
                        # 获取这句话得pp
                        pp_list = self.get_para_pp(paragraph)
                        # 循环这句话中的pp
                        for word in pp_list:
                            # 如果pp在 res['s_word']
                            if word in identify_res_now['s_words']:
                                data_source = self.tag_dict_list
                                res_source = {}
                                mid_source = []
                                for item in data_source:
                                    # 获取组后一级是该匹配得数据源
                                    if item['paramName'] == word:
                                        my_dict = {word: item['dataMeta']}
                                        res_source[word] = item['dataMeta']
                                        #res_source.append(item['dataMeta'])
                                for item in data_source:
                                    # 匹配包含"中心词=="得数据源  如果匹配上  拼接数据源
                                    if identify_res_now['name'] + '==' in item['dataMeta']:
                                        mid_source.append(mid_source)
                                for word in res_source.keys():
                                    # if word in sentence:
                                    sentence = sentence.replace(word, word + '【' + res_source[word] + '】')
                                    new_file.add_paragraph(sentence)
                            else:
                                new_file.add_paragraph(sentence)

                    # 不包含直接写入新文件
                    else:
                        new_file.add_paragraph(sentence)
                    # 如果是末尾，下一个字典
                    if identify_res_index == len(self.identify_dict_list)-1:
                        self.identify_dict_list = []
                        continue
                    if identify_res_normal.endswith(none_pd_sentence):
                        identify_res_index += 1
        new_file.save('./tagging.docx')

    def match(self, pp_list):
        pass

    def get_para_pp(self, para):
        pp_list = para.text.split('||')
        match_list = []
        for word in pp_list:
            if "./pp." in word and word != '--./pp.':
                match_list.append(word.split('./')[0].replace('%', ''))
            else:
                continue
        return match_list


if __name__ == '__main__':
    major = FourSignTag()
    major.tagging()
    # major.get_pp_list()
    # major.get_tag_dict()
    # major.identify_res()