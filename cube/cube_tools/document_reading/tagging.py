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
import os
import docx
import re
from docx import Document
from config import MongoDBConfig, FastDfsConfig, BasePathConfig
from cube.database.fast_dfs.dfs_base_func import FastDfsBase
from cube.database.mongo.base_func import MongoDBOP
from cube.utils.base_func import get_short_uuid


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
        self.base_message_list = ['钻机.编号', '钻井.队长', '技术.负责人', '审查人', '公司',
                                  '施工.单位', '负责人', '地质.监督', '编写人', '审核人',]
        # self.base_message_list = ['施工.单位', '负责人', '地质.监督', '编写人', '审核人', '公司']
        # 最终结果列表
        self.result_list = []
        # uuid
        self.uuid = get_short_uuid()

    def get_date(self):
        """对文章源数据进行处理
        """
        document = Document(self.file_path)
        # 新文件实例化
        new_file = docx.Document()
        # 文章类型 即拼接数据源继承，钻井井史or完井报告
        art_type = ''
        # 文章原数据前边数据源
        para_source = '盆地==构造带==构造.单元==区块==井==井筒.工程==钻井.工程'
        # 获取文章类型
        for paragraph in document.paragraphs:
            if paragraph.style.name == "Title":
                # 移除标点符号
                title = self.remove_punctuation(paragraph.text)
                new_file.add_heading(paragraph.text, level=0)
                if '井史' in title:
                    art_type = '钻井.井史'
                elif '完井' in title:
                    art_type = '完井.总结'
                else:
                    art_type = '其他'

            if 'Heading' in paragraph.style.name:
                break

            if paragraph.style.name == 'Normal':
                text = paragraph.text.replace(" ", "").replace("\n", "")
                if '$$$' in text:
                    continue
                # 判断文章是否有井号唯一标识
                if '井号' in text:
                    val_source = '【盆地==构造带==构造.单元==区块==井==井号】'
                    sentence_str = text.replace('井号', '井号' + val_source)
                    # new_file.add_paragraph(sentence_str)
                    self.result_list.append(sentence_str)
                # 根据文章类型获取文章源数据
                for word in self.base_message_list:
                    fix = para_source + '==' + art_type + '==' + word
                    # 判断该段落是否包含文章源数据
                    if word in self.base_message_list:
                        sentence_str = text.replace(word, word + '【' + fix + '】')
                        if sentence_str not in self.result_list:
                            self.result_list.append(sentence_str)
                        # new_file.add_paragraph(sentence_str)
                    else:
                        continue

        return self.result_list

    @staticmethod
    def sentence_special(sentence, para):
        """
        """
        word_list = sentence.split('.||')
        res_str = ''
        for word in word_list:
            if word.split('./')[0] == para:
                if '+' in word_list[word_list.index(word) - 1]:
                    res_str = word_list[word_list.index(word) - 1].split('./')[0].replace('%', '') + '.' + para
                else:
                    res_str = para
            if '%' in para:
                res_str = para.split('./')[0].replace('%', '')
            return res_str

    def get_data_elem(self, center, para, sentence):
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

    @staticmethod
    def get_para_pp(para):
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
        for item in self.get_date():
            if '【' in item:
                new_file.add_paragraph(item)

        # 循环标注文档中得每一部分
        for paragraph in document.paragraphs:
            # 标题获取文章类型
            if paragraph.style.name == "Title":
                # 移除标点符号
                title = self.remove_punctuation(paragraph.text)
                new_file.add_heading(title, level=0)

            # 等级标题去出标点符号，方便标引时位置列的书写
            elif paragraph.style.name.startswith("Heading"):
                level = int(paragraph.style.name.split(' ')[1])
                remote = self.remove_punctuation(paragraph.text)
                new_file.add_heading(remote, level=level)

            # 正文打标注
            elif paragraph.style.name == "Normal":
                # print(art_type)
                text = paragraph.text.replace(" ", "").replace("\n", "")
                if '$$$' in paragraph.text:
                    continue
                if paragraph.text == '':
                    continue
                else:
                    sentence = text
                    none_pd_sentence = re.sub(r'--.*?\./pd', '--./pp.||', text)
                    if len(self.identify_dict_list) > 1:
                        for item in self.identify_dict_list:
                            normal = item['s_context']['Normal']
                            none_pd_res_normal = re.sub(r'--.*?\./pd', '--./pp.||', normal)
                            # 如果匹配到这句话
                            if none_pd_sentence in none_pd_res_normal:
                                # 获取这句话得pp
                                pp_list = self.get_para_pp(text)
                                # 循环这句话中的pp
                                replace_dict = {}
                                for word in pp_list:
                                    # 如果pp在 res['s_word']
                                    if word.split('.')[-1] in item['s_words']:
                                        data_elem = self.get_data_elem(item['name'], word, text)
                                        if data_elem:
                                            replace_dict[word.split('.')[-1]] = word.split('.')[-1] + '【' + data_elem + '】'
                                    else:
                                        continue
                                for replace_word, replace_val in replace_dict.items():
                                    sentence = text.replace(replace_word, replace_val)
                                    if len(sentence) == 0:
                                        sentence = text
                        new_file.add_paragraph(sentence)

            else:
                continue
        fast_obj = FastDfsBase(FastDfsConfig.host, FastDfsConfig.port)
        store_path = BasePathConfig.upload_path
        # res_tag = 'result_tagging6.docx'
        res_tag = store_path + self.uuid + 'result_tagging.docx'
        new_file.save(res_tag)
        res = fast_obj.upload_filename(res_tag)
        # print(res)
        # 上传完成后删除本地文件
        if os.path.exists(res_tag):
            os.remove(res_tag)
        return res

    @staticmethod
    def get_word(text):
        res_list = []
        my_list = text.split('||')
        for item in my_list:
            if './pp' or './m' in item:
                if '--' in item:
                    continue
                if '，' in item:
                    continue
                if item == '':
                    continue
                res_list.append(item.split('./')[0].replace('%', ''))
        return res_list


    @staticmethod
    def remove_punctuation(text):
        """
        去除字符串标点符号
        """
        punctuation = '!,;:?"\'、，；./+_|opdbmsfh%j【】c'
        text = re.sub(r'[{}]+'.format(punctuation), '', text)
        # print(text.strip())
        return text.strip()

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
                sentence = sentence.replace(word, word + '【' + res + '==' + data_elem.split('==')[-1] + '】')
        return sentence


if __name__ == '__main__':
    docx_path = r'./滨404-斜1_HU1_数据标注.docx'
    major = FourSignTag(docx_path, 'COZJ_11_1_Project_1_0_tagging', '2e06edb99fd642649021466fb0ae442c_para')
    major.tagging()
    # major.get_date()

