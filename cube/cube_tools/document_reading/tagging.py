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
from io import BytesIO
import os
import docx
import re
from docx import Document
from config import MongoDBConfig, FastDfsConfig, BasePathConfig
from cube.cube_tools.document_reading.func import FourSignBaseFunc
from cube.database.fast_dfs.dfs_base_func import FastDfsBase
from cube.database.mongo.base_func import MongoDBOP
from cube.utils.base_func import get_short_uuid
from cube.utils.para import combine_split, word_split
from cube.utils.re_expression import pattern1


class FourSignTag(FourSignBaseFunc):

    def __init__(self, file_path, project_label_name):
        # 文件输入
        self.file_path = file_path
        # mongo
        mongo_obj = MongoDBOP()
        # 标注字典列表
        self.tag_dict_list = mongo_obj.get_to_dataframe(project_label_name, ['dataMeta'])
        # 文章元数据
        self.base_message_list = ['钻机.编号', '钻井.队长', '技术.负责人', '审查人', '公司', '施工.单位', '负责人', '地质.监督', '编写人', '审核人']

    def get_article_metadata(self):
        """对文章元数据进行处理
        """
        document = Document(self.file_path)
        # 新文件实例化
        new_file = docx.Document()
        # 文章类型 即拼接数据源继承，钻井井史or完井报告
        art_type = ''
        # 文章原数据前边数据源
        para_source = '盆地==构造带==构造.单元==区块==井==井筒.工程==钻井.工程'
        # 获取文章类型
        metadata_list = []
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
                    metadata_list.append(sentence_str)
                # 根据文章类型获取文章源数据
                for word in self.base_message_list:
                    fix = para_source + '==' + art_type + '==' + word
                    # 判断该段落是否包含文章源数据
                    sentence_str = text.replace(word, word + '【' + fix + '】')
                    if sentence_str not in metadata_list:
                        metadata_list.append(sentence_str)
                    else:
                        continue
        return metadata_list, document

    def get_data_elem(self, center, pp_list):
        """匹配数据元
        :param center: 识别结果的本体
        :param pp_list:  参数和它前面的词
        :return: 匹配到的数据元
        """
        # 1 先用中心词+pp 匹配
        pp_word = pp_list[-1].replace(combine_split, '.')
        re_str = r'%s==.*%s' % (center, pp_word)
        data = self.tag_dict_list[self.tag_dict_list.dataMeta.str.contains(re_str, regex=True)]['dataMeta'].to_list()
        # 如果匹配到直接返回
        if len(data) == 1:
            return data[0]
        # 如果没有  说明属性上提  取中心词的父 + pp
        if not data:
            # 2 匹配中心词结尾的
            center_elems = self.tag_dict_list[self.tag_dict_list.dataMeta.str.contains(r'%s$' % center, regex=True)][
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
                        re_str1 = r'%s==.*%s$' % (elem_item, pp_word)
                        data1 = self.tag_dict_list[self.tag_dict_list.dataMeta.str.contains(re_str1, regex=True)][
                            'dataMeta'].to_list()
                        if len(data1) == 1:
                            return data1[0]
                        elem_item_record.append(elem_item)
        else:
            return data[0]

    def tagging_main(self, para_label_name):
        """打标注
        """
        # 新文件实例化
        new_file = docx.Document()
        article_metadata, raw_document = self.get_article_metadata()
        for item in article_metadata:
            if '【' in item:
                new_file.add_paragraph(item)
        # 循环标注文档中得每一部分
        # 识别字典列表
        identify_mongo_obj = MongoDBOP(MongoDBConfig.db_files)
        identify_dict_list = list(identify_mongo_obj.get_json_list(para_label_name, ['name', 's_context', 's_words']))
        for paragraph in raw_document.paragraphs:
            # 标题获取文章类型
            if paragraph.style.name == "Title":
                # 移除标点符号
                title = self.remove_punctuation(paragraph.text)
                new_file.add_heading(title, level=0)
            # 如果没有识别结果
            if len(identify_dict_list) <= 1:
                break
            # 等级标题去出标点符号，方便标引时位置列的书写
            if paragraph.style.name.startswith("Heading"):
                level = int(paragraph.style.name.split(' ')[1])
                remote = self.remove_punctuation(paragraph.text)
                new_file.add_heading(remote, level=level)
            # 正文打标注
            elif paragraph.style.name == "Normal":
                text = paragraph.text.replace(" ", "").replace("\n", "")
                if not text or '$$$' in paragraph.text:
                    continue
                for sentence in re.split(pattern1, text):
                    raw_sentence = sentence
                    none_pd_sentence = re.sub(r'--.*?\./pd', '--./pp.||', sentence)
                    for item in identify_dict_list:
                        normal = item['s_context']['Normal']
                        none_pd_res_normal = re.sub(r'--.*?\./pd', '--./pp.||', normal)
                        if none_pd_sentence not in none_pd_res_normal:
                            continue
                        # 获取这句话得pp
                        pp_words = self.get_para_pp(sentence)
                        # 循环这句话中的pp
                        for pp_list in pp_words:
                            # 如果pp在 res['s_word']
                            if pp_list[-1].split(combine_split)[-1] in item['s_words']:
                                data_elem = self.get_data_elem(item['name'], pp_list)
                                if data_elem:
                                    replace_word = word_split.join(pp_list)
                                    sentence = sentence.replace(replace_word, replace_word + '【' + data_elem + '】')
                            else:
                                continue
                    text = text.replace(raw_sentence, sentence)
                new_file.add_paragraph(text)
            else:
                continue
        # fast_obj = FastDfsBase(FastDfsConfig.host, FastDfsConfig.port)
        # store_path = BasePathConfig.upload_path
        res_tag = 'result_tagging6.docx'
        file_uuid = get_short_uuid()
        # res_tag = store_path + file_uuid + 'result_tagging.docx'
        new_file.save(res_tag)
        # res = fast_obj.upload_filename(res_tag)
        # print(res)
        # 上传完成后删除本地文件
        # if os.path.exists(res_tag):
        #     os.remove(res_tag)
        # return res


if __name__ == '__main__':
    docx_path = r'C:\Users\huzhe\Desktop\abc.docx'
    major = FourSignTag(docx_path, 'COZJ_10_9_Project_1_1_tagging')
    major.tagging_main('2e06edb99fd642649021466fb0ae442c_para')
    # major.get_date()

