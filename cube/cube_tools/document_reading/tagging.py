#!usr/bin/env python
# -*- coding:utf-8 -*-
"""
@author: msj
@email: mashaojun777@163.com
@site: https://github.com/
@software: PyCharm & Python 3.7
@file: read_word_table.py
@time: 2021/12/31 16:36
<<<<<<< HEAD
=======
2022年3月21日增加修改标识   增加备注
"""
from io import BytesIO

import docx
import re
from docx import Document
from config import MongoDBConfig, FastDfsConfig
from cube.database.fast_dfs.dfs_base_func import FastDfsBase
from cube.database.mongo.base_func import MongoDBOP


class FourSignTag(object):

    def __init__(self, file_path, project_label_name, para_label_name):
        # 文件输入
        self.file_path = file_path
        # mongo
        tag_mongo_obj = MongoDBOP()
        # 标识
        b_identify_mongo_obj = MongoDBOP()
        # 识别
        identify_mongo_obj = MongoDBOP(MongoDBConfig.db_files)
        # 标注字典列表
        self.tag_dict_list = tag_mongo_obj.get_to_dataframe(project_label_name, ['dataMeta'])
        # 标识字典列表
        identify_label_name = str(project_label_name).replace(project_label_name.split('_')[-1], 'identity')
        self.b_identify_dict_list = list(b_identify_mongo_obj.get_json_list(identify_label_name, ['paramName', 'dataMeta']))
        # 识别字典列表
        self.identify_dict_list = list(identify_mongo_obj.get_json_list(para_label_name, ['name', 's_context', 's_words']))

    def sentence_special(self, sentence, para):
        word_list = sentence.split('.||')
        res_str = ''
        for word in word_list:
            #print(word)
            if word.split('./')[0] == para:
                if '+' in word_list[word_list.index(word)-1]:
                    res_str = word_list[word_list.index(word)-1].split('./')[0].replace('%', '') + '.' + para
                else:
                    res_str = para
            if '%' in para:
                res_str = para.replace('%', '')
        # print(res_str)
        return res_str

    def get_data_elem(self, center, para, sentence):
        word = self.sentence_special(sentence, para)
        """获取数据元
        """
        # 1 先用中心词+pp 匹配
        re_str = r'%s==.*%s$' % (center, word)
        # print(re_str)
        data = self.tag_dict_list[self.tag_dict_list.dataMeta.str.contains(re_str, regex=True)]['dataMeta'].to_list()
        if len(data) == 1:
            return data[0]
        # print(data)
        # 如果没有  说明属性上提
        if not data:
            # 2 再用 中心词匹配
            center_elem = self.tag_dict_list[self.tag_dict_list.dataMeta.str.contains(r'%s==' % center, regex=True)]['dataMeta'].to_list()
            # print(center_elem)
            # 不可能只有一个 所以不做判断
            # 如果没有 返回 空
            if not center_elem:
                return None
            else:
                center_elem1 = center_elem[0]
                # 3 最后用  pp 匹配
                para_elem = self.tag_dict_list[self.tag_dict_list.dataMeta.str.contains(r'%s' % word, regex=True)]['dataMeta'].to_list()
                # print(para_elem)
                if not para_elem:
                    return None
                else:
                    for min_para_elem in para_elem:
                        min_para_str = '=='.join(min_para_elem.split('==')[:-2])
                        if min_para_str in center_elem1:
                            return min_para_elem
                    return None
        else:
            return data[0]

    def get_para_pp(self, para):
        """获取句子pp
        """
        pp_list = para.split('||')
        match_list = []
        for word in pp_list:
            if "./pp." in word and word != '--./pp.':
                match_list.append(word.split('./')[0].replace('%', ''))
            else:
                continue
        #print(match_list)
        return match_list

    def tagging(self):
        """打标注
        """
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
                sentence_list = []
                for sentence in text.split('。'):
                    # 如果识别结果包含这段话
                    if not self.identify_dict_list:
                        continue
                    identify_res_now = self.identify_dict_list[identify_res_index]
                    identify_res_normal = identify_res_now['s_context']['Normal']
                    none_pd_sentence = re.sub(r'--.*?\./pd', '--./pp.||', sentence)
                    none_pd_res_normal = re.sub(r'--.*?\./pd', '--./pp.||', identify_res_normal)
                    # 如果匹配到这句话
                    if none_pd_sentence in none_pd_res_normal:
                        # 获取这句话得pp
                        pp_list = self.get_para_pp(sentence)
                        # 循环这句话中的pp
                        for word in pp_list:
                            # 如果pp在 res['s_word']
                            if word in identify_res_now['s_words']:
                                data_elem = self.get_data_elem(identify_res_now['name'], word, sentence)
                                if data_elem:
                                    sentence = self.get_identity(sentence, data_elem, word)
                                    if data_elem not in sentence:
                                        sentence = sentence.replace(word, word + '【' + data_elem + '】')
                    # 添加句子
                    sentence_list.append(sentence)
                    # 如果已经将识别结果循环完
                    if identify_res_index == len(self.identify_dict_list)-1:
                        self.identify_dict_list = []
                        continue
                    # 如果是末尾，下一个字典
                    if identify_res_normal.endswith(none_pd_sentence):
                        identify_res_index += 1
                # 写入新文件
                new_file.add_paragraph('。'.join(sentence_list))
        # new_file.save('456.docx')
        output = BytesIO()
        document.save(output)
        output.seek(0)
        save_bytes = output.getvalue()
        fast_obj = FastDfsBase(FastDfsConfig.host, FastDfsConfig.port)
        remote_file_id = fast_obj.upload_buffer(save_bytes, 'docx')
        return remote_file_id

    def get_identity(self, sentence, data_elem, word):
        date_list = []
        date = ''
        # print(sentence)
        for part in sentence.split('.||'):
            if './pp' in part:
                date_list.append(part.split('./pp')[0])
            if './pd' in part:
                date_list.append(part)
            if '【' in part:
                date_list.append(part.split('【')[0])
        # 获取最近的pd
        # print(date_list)
        for element in date_list:
            pp_index = date_list.index(word)
            if './pd' in element:
                pd_index = date_list.index(element)
                if abs(pp_index - pd_index) <= 3:
                    date = element.split('./pd')[0]
        # 在标识字典中匹配 看是否是标识类的标注
        for item in self.b_identify_dict_list:
            if data_elem.split('==')[-1] in item['paramName']:
                res = item['dataMeta'].replace(data_elem.split('==')[-1], date)
                # print(res + '==' + b.split('==')[-1])
                sentence = sentence.replace(word, word + '【' + res + '==' + data_elem.split('==')[-1] + '】')
        return sentence


if __name__ == '__main__':
    docx_path = r'test100_数据标注.docx'
    major = FourSignTag(docx_path, 'COJT_10_2_Project_1_1_tagging', 'abcd_para')
    major.tagging()
    # a = '阻流环.%深度./pp.+.||--./pp.||，./fh.||403m./pd，./fh.||'  # 句子
    # 传入整句话 返回距离数据源 最近的pd  str
    # b = '盆地==构造带==构造.单元==局部.构造.名称'    # 标注
    # c = '深度'    # pp
    # e = '阻流环.%深度+./pp.+.||--./pp.||，./fh.||403m./pd，./fh.||'  # 距离最近的pd
    # major.get_para_pp(a)
    # major.sentence_special(a, c)v
    # major.identify_res()