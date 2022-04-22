#!usr/bin/env python
# -*- coding:utf-8 -*-
"""
@author: msj
@email: mashaojun777@163.com
@site: https://github.com/
@software: PyCharm & Python 3.7
@file: read_word_table.py
@time: 2021/12/31 16:36
2022年3月21日增加修改标识   增加备注
2022年4月8日新增文章元数据的数据源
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
        # print(self.identify_dict_list)
        # 文章元数据
        self.base_message_list = {'井史': ['钻机编号', '钻井队长', '技术负责人', '审查人', '公司'],
                                  '完井': ['施工单位', '负责人', '地质监督', '编写人', '审核人', '公司']}

    def sentence_special(self, sentence, para):
        word_list = sentence.split('.||')
        res_str = ''
        for word in word_list:
            ## # print(word)
            if word.split('./')[0] == para:
                if '+' in word_list[word_list.index(word) - 1]:
                    res_str = word_list[word_list.index(word) - 1].split('./')[0].replace('%', '') + '.' + para
                else:
                    res_str = para
            if '%' in para:
                res_str = para.split('./')[0].replace('%', '')
            # # print(res_str)
            # # print(1)
            return res_str

    def get_data_elem(self, center, para, sentence):
        word = self.sentence_special(sentence, para)
        """获取数据元
        """
        # 1 先用中心词+pp 匹配
        re_str = r'%s==.*%s' % (center, para)
        # # print('match1', re_str)
        data = self.tag_dict_list[self.tag_dict_list.dataMeta.str.contains(re_str, regex=True)]['dataMeta'].to_list()
        # 如果匹配到直接返回
        if len(data) == 1:
            return data[0]
        # 如果没有  说明属性上提  取中心词的父 + pp
        if not data:
            # 2 匹配中心词结尾的
            center_elems = \
            self.tag_dict_list[self.tag_dict_list.dataMeta.str.contains(r'%s$' % center, regex=True)][
                'dataMeta'].to_list()
            # 可能会匹配到多个   切割中中心词的父做拼接
            if center_elems:
                elem_item_record = []
                for center_elem in center_elems:
                    center_elem_split = center_elem.split('==')
                    for index in range(len(center_elem_split) - 1, 1, -1):
                        elem_item = '=='.join(center_elem_split[:index])
                        if elem_item in elem_item_record:
                            continue
                        re_str1 = r'%s==.*%s$' % (elem_item, para)
                        data1 = self.tag_dict_list[self.tag_dict_list.dataMeta.str.contains(re_str1, regex=True)][
                            'dataMeta'].to_list()
                        if len(data1) == 1:
                            return data1[0]
                        elem_item_record.append(elem_item)
        else:
            return data[0]

    def get_para_pp(self, para):
        """获取句子pp
        """
        pp_list = para.split('||')
        match_list = []
        for word in pp_list:
            if "./pp" in word or "./t_" in word:
                # print(word)
                if '--' in word:
                    continue
                else:
                    match_list.append(word.split('./')[0].replace('%', ''))
            else:
                continue
        # print(match_list)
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
        art_type = ''
        for paragraph in document.paragraphs:
            # 按照标题和正文处理
            if paragraph.style.name == "Title":
                art_type = self.remove_punctuation(paragraph.text)
                new_file.add_heading(paragraph.text, level=0)
            elif paragraph.style.name.startswith("Heading"):
                level = int(paragraph.style.name.split(' ')[1])
                new_file.add_heading(paragraph.text, level=level)
            elif paragraph.style.name == "Normal":
                text = paragraph.text.replace(" ", "").replace("\n", "")
                if text == '$$$./pd.||':
                    continue
                if text == '$$$$./pd.||':
                    continue
                sentence_list = []
                for sentence in text.split('。'):
                    # print(sentence)
                    if '井号' in sentence:
                        val_source = '【盆地==构造带==构造.单元==区块==井==井号】'
                        result = paragraph.text.replace('井号', '井号' + val_source)
                        sentence_list.append(result)
                    for val in self.base_message_list.items():
                        for item in val[1]:
                            # if item == '井号':
                            #     val_source = '盆地==构造带==构造.单元==区块==井==井号'
                            #     result = paragraph.text.replace(item, item + val_source)
                            #     sentence_list.append(result)
                            if item in self.remove_punctuation(paragraph.text):
                                para_s = '盆地==构造带==构造.单元==区块==井==井筒.工程==钻井.工程'
                                if val[0] == '井史':
                                    para_source = '钻井井史'
                                    res = '【' + para_s + '==' + para_source + '==' + item + '】'
                                    result = paragraph.text.replace(item[-1], item[-1] + res)
                                    sentence_list.append(result)
                                    continue
                                else:
                                    para_source = '完井总结'
                                    res = '【' + para_s + '==' + para_source + '==' + item + '】'
                                    result = paragraph.text.replace(item[-1], item[-1] + res)
                                    if val[0] in art_type:
                                        sentence_list.append(result)
                                # sentence_list.append(paragraph.text)
                    # 如果识别不结果包含这段话
                    if not self.identify_dict_list:
                        continue
                    for item in self.identify_dict_list:
                        normal = item['s_context']['Normal']
                        none_pd_sentence = re.sub(r'--.*?\./pd', '--./pp.||', sentence)
                        none_pd_res_normal = re.sub(r'--.*?\./pd', '--./pp.||', normal)
                        # 如果匹配到这句话
                        if none_pd_sentence in none_pd_res_normal:
                            # 获取这句话得pp
                            pp_list = self.get_para_pp(sentence)
                            # 循环这句话中的pp
                            replace_dict = {}
                            for word in pp_list:
                                # 如果pp在 res['s_word']
                                if word.split('.')[-1] in item['s_words']:
                                    data_elem = self.get_data_elem(item['name'], word, sentence)
                                    if data_elem:
                                        # sentence = sentence.replace(word.split('.')[-1],
                                        #                         word.split('.')[-1] + '【' + data_elem + '】')
                                        replace_dict[word.split('.')[-1]] = word.split('.')[-1] + '【' + data_elem + '】'
                                else:
                                    continue
                            for replace_word, replace_val in replace_dict.items():
                                sentence = sentence.replace(replace_word, replace_val)
                            break
                        else:
                            continue

                    if sentence not in sentence_list:
                        sentence_list.append(sentence)
                # 写入新文件
                new_file.add_paragraph('。'.join(sentence_list))
        # new_file.save('11.docx')
        output = BytesIO()
        new_file.save(output)
        output.seek(0)
        save_bytes = output.getvalue()
        fast_obj = FastDfsBase(FastDfsConfig.host, FastDfsConfig.port)
        remote_file_id = fast_obj.upload_buffer(save_bytes, 'docx')
        return remote_file_id

    def tagging1(self):
        """打标注
        """
        # 读文件
        document = Document(self.file_path)
        # 新文件实例化
        new_file = docx.Document()
        # 循环标注文档中得每一部分
        identify_res_index = 0
        for paragraph in document.paragraphs:
            # print(paragraph.text)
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
                    none_pd_res_normal = re.sub(r'--.*?\./pd', '--./pp.||', identify_res_normal).replace('-&-$$$$./pd.||', '')
                    # 如果匹配到这句话
                    # print(1, none_pd_sentence)
                    # print(2, none_pd_res_normal)
                    if none_pd_sentence in none_pd_res_normal:
                        # 获取这句话得pp
                        pp_list = self.get_para_pp(sentence)
                        # 循环这句话中的pp
                        replace_dict = {}
                        for word in pp_list:
                            # 如果pp在 res['s_word']
                            if word.split('.')[-1] in identify_res_now['s_words']:
                                data_elem = self.get_data_elem(identify_res_now['name'], word, sentence)
                                if data_elem:
                                    sentence = self.get_identity(sentence, data_elem, word)
                                    if data_elem not in sentence:
                                        replace_dict[word.split('.')[-1]] = word.split('.')[-1] + '【' + data_elem + '】'
                            else:
                                continue
                        for replace_word, replace_val in replace_dict.items():
                            sentence = sentence.replace(replace_word, replace_val)
                    # 添加句子
                    # # print(sentence)
                    sentence_list.append(sentence)
                    # 如果已经将识别结果循环完
                    if identify_res_index == len(self.identify_dict_list) - 1:
                        self.identify_dict_list = []
                        continue
                    # 如果是末尾，下一个字典
                    if none_pd_res_normal.endswith(none_pd_sentence):
                        identify_res_index += 1
                # 写入新文件
                new_file.add_paragraph('。'.join(sentence_list))
        new_file.save('456.docx')
        # output = BytesIO()
        # new_file.save(output)
        # output.seek(0)
        # save_bytes = output.getvalue()
        # fast_obj = FastDfsBase(FastDfsConfig.host, FastDfsConfig.port)
        # remote_file_id = fast_obj.upload_buffer(save_bytes, 'docx')
        # return remote_file_id

    # 去除字符串的标点符号
    def remove_punctuation(self, text):
        punctuation = '!,;:?"\'、，；./+_|opdbmsfh%j【】c'
        text = re.sub(r'[{}]+'.format(punctuation), '', text)
        # print(text.strip())
        return text.strip()

    def get_data(self, sentence, source):
        data_list = sentence.split('||')
        # print(date_list)
        source_index = 0
        pd_index = 0
        data = ''
        for element in data_list:
            if source in element:
                source_index = data_list.index(element)
            if './pd' in element:
                pd_index = data_list.index(element)
                if abs(source_index - pd_index) <= 3:
                    data = element.split('./pd')[0]
                    # print(date)
                    data = re.sub(r'[【](.*?)[】]', '', data)
        return data

    # 去除字符串的标点符号
    def remove_punctuation(self, text):
        punctuation = '!,;:?"\'、，；./+_|opdbmsfh%j【】c'
        text = re.sub(r'[{}]+'.format(punctuation), '', text)
        # print(text.strip())
        return text.strip()

    def get_data(self, sentence, source):
        data_list = sentence.split('||')
        # print(date_list)
        source_index = 0
        pd_index = 0
        data = ''
        for element in data_list:
            if source in element:
                source_index = data_list.index(element)
            if './pd' in element:
                pd_index = data_list.index(element)
                if abs(source_index - pd_index) <= 3:
                    data = element.split('./pd')[0]
                    # print(date)
                    data = re.sub(r'[【](.*?)[】]', '', data)
        return data

    # 去除字符串的标点符号
    def remove_punctuation(self, text):
        punctuation = '!,;:?"\'、，；./+_|opdbmsfh%j【】c'
        text = re.sub(r'[{}]+'.format(punctuation), '', text)
        # print(text.strip())
        return text.strip()

    def get_data(self, sentence, source):
        data_list = sentence.split('||')
        # print(date_list)
        source_index = 0
        pd_index = 0
        data = ''
        for element in data_list:
            if source in element:
                source_index = data_list.index(element)
            if './pd' in element:
                pd_index = data_list.index(element)
                if abs(source_index - pd_index) <= 3:
                    data = element.split('./pd')[0]
                    # print(date)
                    data = re.sub(r'[【](.*?)[】]', '', data)
        return data

    def get_identity(self, sentence, data_elem, word):
        date_list = []
        date = ''
        # # # print(sentence)
        for part in sentence.split('.||'):
            if './pp' in part:
                date_list.append(part.split('./pp')[0].replace('%', ''))
            if './pd' in part:
                date_list.append(part.replace('%', ''))
            if '【' in part:
                date_list.append(part.split('【')[0].replace('%', ''))

        # 获取最近的pd
        # # # print(date_list)
        for element in date_list:
            # print(date_list)
            if word in date_list:
                pp_index = date_list.index(word)
            else:
                continue
            if './pd' in element:
                pd_index = date_list.index(element)
                if abs(pp_index - pd_index) <= 3:
                    date = element.split('./pd')[0]
        # 在标识字典中匹配 看是否是标识类的标注
        for item in self.b_identify_dict_list:
            if data_elem.split('==')[-1] in item['paramName']:
                res = item['dataMeta'].replace(data_elem.split('==')[-1], date)
                # # # print(res + '==' + b.split('==')[-1])
                sentence = sentence.replace(word, word + '【' + res + '==' + data_elem.split('==')[-1] + '】')
        return sentence


if __name__ == '__main__':
    docx_path = r'456.docx'
    major = FourSignTag(docx_path, 'COJT_10_5_Project_1_0_tagging', '88c98242a07640298a050451ef85683c_para')
    major.tagging()
    # a = '阻流环.%深度./pp.+.||--./pp.||，./fh.||403m./pd，./fh.||'  # 句子
    # 传入整句话 返回距离数据源 最近的pd  str
    # b = '盆地==构造带==构造.单元==局部.构造.名称'    # 标注
    # c = '深度'    # pp
    # e = '阻流环.%深度+./pp.+.||--./pp.||，./fh.||403m./pd，./fh.||'  # 距离最近的pd
    # major.get_para_pp(a)
    # major.sentence_special(a, c)v
    # major.identify_res()