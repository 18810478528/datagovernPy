#!usr/bin/env python
# -*- coding:utf-8 -*-
"""
@author: msj
@email: mashaojun777@163.com
@site: https://github.com/
@software: PyCharm & Python 3.7
@file: read_word_table.py
@time: 2021/12/31 16:36
update HuZhe 2022/05/24
"""
import os
import docx
import re
from docx import Document
from config import MongoDBConfig, FastDfsConfig, BasePathConfig
from cube.cube_tools.document_reading.func import FourSignBaseFunc, IndexingPara
from cube.database.fast_dfs.dfs_base_func import FastDfsBase
from cube.database.mongo.base_func import MongoDBOP
from cube.utils.base_func import get_short_uuid
from cube.utils.base_func1 import HeadingHandle
from cube.utils.para import combine_split, word_split, type_code_split
from cube.utils.re_expression import pattern1


class FourSignTag(FourSignBaseFunc):

    def __init__(self, file_path, project_label_name):
        # 文件输入
        self.file_path = file_path
        # mongo
        mongo_obj = MongoDBOP()
        # 标注字典列表
        self.tag_dict_list = mongo_obj.get_to_dataframe(project_label_name, ['dataMeta'])

    def get_article_metadata(self):
        """对文章元数据进行处理
        """
        document = Document(self.file_path)
        # 文章类型 元数据字典
        art_type, article_meta_dict, have_wj = '', {}, 0
        para_source = IndexingPara.default_elem
        for paragraph in document.paragraphs:
            # 获取文章类型
            if paragraph.style.name == "Title" and have_wj == 0:
                art_type = '完井.地质.总结' if '完井' in paragraph.text else '钻井.井史'
                if art_type == '完井.地质.总结':
                    have_wj = 1
            elif 'Heading' in paragraph.style.name:
                break
            elif paragraph.style.name == 'Normal':
                text = paragraph.text.replace(" ", "").replace("\n", "")
                if not text or '$$$' in text:
                    continue
                # 根据文章类型获取文章源数据
                for word in IndexingPara.article_data_elem:
                    if word in text:
                        if word == '井号':
                            fix = IndexingPara.wells_elem
                        else:
                            fix = para_source + '==' + art_type + '==' + word.replace(combine_split, '.')
                        # 判断该段落是否包含文章源数据
                        tagging_str = text.replace(word, word + '【' + fix + '】')
                        article_meta_dict[text] = tagging_str
        return article_meta_dict, document

    def get_data_elem_min(self, center, pp_list):
        """匹配数据元： 正则查找
        """
        # 先用中心词+pp 匹配, 如果多个，用前面的词过滤。
        pre_data_elem_list, data_elem = [], self.tag_dict_list
        # 将特殊的词做处理, 改变参数词的位置
        pp_list_last = pp_list[-1] if pp_list else ''
        if len(pp_list) > 1 and pp_list_last in ['实际', '设计', '累计', '本井']:
            pp_list.pop()
            pp_list.insert(0, pp_list_last)
        for i in range(1, len(pp_list) + 1):
            pp_word = '.'.join([i.split(type_code_split)[0] for i in pp_list[-i:] if i]).replace(combine_split, '.')
            pp_word = r'[.=]{0,2}'.join(pp_word.split('.'))
            if '==' in center:
                center_re = center
                re_str = r'%s==[^=]*%s$' % (center_re, pp_word)
            else:
                center_re = r'[.=]{0,2}'.join(center.split('.'))
                re_str = r'%s[.=]{0,2}.*%s$' % (center_re, pp_word)
            data_elem = data_elem[data_elem.dataMeta.str.contains(re_str, regex=True)]
            data_elem_list = data_elem['dataMeta'].to_list()
            if len(data_elem_list) == 1:
                return min(data_elem_list, key=len)
            if pre_data_elem_list and not data_elem_list:
                return min(pre_data_elem_list, key=len)
            if not pre_data_elem_list and not data_elem_list:
                break
            if len(pp_list) == 1 and data_elem_list:
                return min(data_elem_list, key=len)
            pre_data_elem_list = data_elem_list
        return None

    def get_data_elem(self, center, pp_word_list):
        """匹配数据元
        :param center: 识别结果的本体
        :param pp_word_list:  参数和它前面的词
        :return: 匹配到的数据元
        """
        # 如果是组合词，先拆分
        pp_list = pp_word_list.copy()
        if len(pp_list) == 1 and combine_split in pp_list[-1]:
            # pp_list = pp_list[-1].split(combine_split)
            pp_list[-1] = pp_list[-1].replace(combine_split, '.')
            if pp_list[-1] in ['构造.名称', '区域.构造.位置', '局部.构造.位置', '构造.位置']:
                pp_list[-1] = '局部.构造.名称'
        data_elem = self.get_data_elem_min(center, pp_list)
        if data_elem:
            return data_elem
        # 如果没有  说明属性上提  取中心词的父 + pp
        # 2 匹配中心词结尾的
        center_elem_list = self.tag_dict_list[self.tag_dict_list.dataMeta.str.contains(r'%s$' % center, regex=True)][
            'dataMeta'].to_list()
        # 可能会匹配到多个   切割中中心词的父做拼接
        if center_elem_list:
            elem_item_record = []
            for center_elem in center_elem_list:
                center_elem_split = center_elem.split('==')
                for index in range(len(center_elem_split) - 1, 1, -1):
                    elem_item = '=='.join(center_elem_split[:index])
                    if elem_item in elem_item_record:
                        continue
                    data_elem = self.get_data_elem_min(elem_item, pp_list)
                    if data_elem:
                        return data_elem
                    elem_item_record.append(elem_item)
        return None

    def normal_add_tagging(self, text, identify_dict_list, is_table):
        """正文添加标注
        """
        # 如果没有识别结果
        if len(identify_dict_list) < 1:
            return text
        if not text or '$$$' in text:
            return text
        identify_dict, min_identify_dict_list = None, []
        # 如果是表格，去掉pd去匹配
        if is_table:
            none_pd_sentence = re.sub(r'--.*?\./pd', '--./pp.||', text)
        else:
            none_pd_sentence = text
        # 匹配识别结果
        for item in identify_dict_list:
            if none_pd_sentence in item.get('normal', ''):
                identify_dict = item
                break
        if not identify_dict:
            return text
        # 循环每小句标注
        for sentence in re.split(pattern1, text):
            raw_sentence = sentence
            # 获取这句话得pp
            pp_words = self.get_para_pp(sentence, is_table)
            # 循环这句话中的pp
            for pp_list in pp_words:
                data_elem = self.get_data_elem(identify_dict['name'], pp_list)
                if data_elem:
                    replace_word = r"\.\/[a-z]{0,2}\.\|\|".join(pp_list)
                    if '】' in sentence:
                        sentence_split = sentence.split('】')
                        min_sentence = sentence_split[-1].replace(replace_word, replace_word + '【' + data_elem + '】')
                        sentence_split[-1] = min_sentence
                        sentence = '】'.join(sentence_split)
                    else:
                        sentence = re.sub(replace_word, '.'.join(pp_list) + '【' + data_elem + '】', sentence)
                        sentence = sentence.replace('】./pd', '】./pp')
            text = text.replace(raw_sentence, sentence)
        return text

    def tagging_main(self, para_label_name):
        """打标注
        """
        article_metadata, raw_document = self.get_article_metadata()
        # 循环标注文档中得每一部分
        # 识别字典列表
        identify_mongo_obj = MongoDBOP(MongoDBConfig.db_files)
        identify_dict_list = list(identify_mongo_obj.get_json_list(para_label_name, ['name', 'head', 'normal']))
        # 新文件实例化
        new_file = docx.Document()
        have_head, heading_dict, head_identify_dict_list = 0, {}, []
        for paragraph in raw_document.paragraphs:
            text = paragraph.text.replace(" ", "").replace("\n", "")
            text = text.replace('【', '[').replace('】', ']')
            style_name = paragraph.style.name
            if not text:
                continue
            # 标题获取文章类型
            if style_name == "Title":
                # 移除标点符号
                # title = self.remove_punctuation(text)
                new_file.add_heading(text, level=0)
            # 等级标题去出标点符号，方便标引时位置列的书写
            if style_name.startswith("Heading"):
                have_head, heading_dict = 1, HeadingHandle.heading_record(style_name, heading_dict, text)
                level = int(style_name.split(' ')[1])
                new_file.add_heading(text, level=level)
                # 用标题筛选识别结果
                head_identify_dict_list = []
                for item in identify_dict_list:
                    if heading_dict == item['head']:
                        head_identify_dict_list.append(item)
            # 正文打标注
            elif style_name == "Normal":
                if article_metadata.get(text, None):
                    tagging_text = article_metadata.get(text)
                else:
                    is_table = 1 if '--./pp' in text else 0
                    res_identify_dict_list = head_identify_dict_list if have_head else identify_dict_list
                    if is_table == 0:
                        # 不是表格用句号切分
                        tagging_sentences = []
                        for sentence in text.split('。'):
                            tagging_sentence = self.normal_add_tagging(sentence, res_identify_dict_list, is_table)
                            tagging_sentences.append(tagging_sentence)
                        tagging_text = '。'.join(tagging_sentences)
                    else:
                        tagging_text = self.normal_add_tagging(text, res_identify_dict_list, is_table)
                new_file.add_paragraph(tagging_text)
        fast_obj = FastDfsBase(FastDfsConfig.host, FastDfsConfig.port)
        store_path = BasePathConfig.upload_path
        # res_tag = 'result_tagging6.docx'
        file_uuid = get_short_uuid()
        res_tag = store_path + file_uuid + 'result_tagging.docx'
        new_file.save(res_tag)
        res = fast_obj.upload_filename(res_tag)
        # 上传完成后删除本地文件
        if os.path.exists(res_tag):
            os.remove(res_tag)
        return res


if __name__ == '__main__':
    docx_path = r'C:\Users\huzhe\Desktop\坨斜XX井完井地质总结报告_test101_数据标注.docx'
    major = FourSignTag(docx_path, 'COZJ_11_7_Project_1_0_tagging')
    major.tagging_main('abcd_para')
    # major.get_date()
