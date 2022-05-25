#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os

import docx
import itertools
import re
import pandas as pd
from docx import Document
from config import BasePathConfig, FastDfsConfig
from cube.database.fast_dfs.dfs_base_func import FastDfsBase
from cube.database.mongo.base_func import MongoDBOP
from cube.utils.para import word_split, type_code_split
from cube.utils.base_func import get_short_uuid


class IndexLabel(object):

    def __init__(self, file_path, file_id):
        # fast_dfs
        self.fast_obj = FastDfsBase(FastDfsConfig.host, FastDfsConfig.port)
        # 文件输入
        self.file_path = file_path
        # uuid
        self.uuid = get_short_uuid()
        # mongo
        mongo_obj = MongoDBOP()
        self.mongo_collection = mongo_obj.db['wells_info']
        self.file_id = str(file_id)

    @staticmethod
    def remove_punctuation(text):
        """去除字符串的标点符号
        """
        punctuation = '!,;:?"\'、，；./+_|opdbmsfh%j【】'
        text = re.sub(r'[{}]+'.format(punctuation), '', text)
        return text.strip()

    @staticmethod
    def get_title(text):
        """获取标题
        """
        g = []
        f = text.replace('.%', '').split('||')
        for i in f:
            g.append(i.split('./')[0])
        res = ''.join(g)
        return res

    @staticmethod
    def get_original(text):
        """获取井号
        """
        my_list = []
        f = text.split('||')
        for i in f:
            my_list.append(i.split('./')[0].replace('\n', '').replace('\t', '').replace('.%', ''))
        res = ''.join(my_list).replace('钻井', '').replace('井史', '').replace('完井', '')\
            .replace('地质', '').replace('总结', '').replace('报告', '').replace('技术', '')
        if res.endswith('井'):
            res = res[:-1]
        return res

    def read_label(self):
        """
        标引主函数
        """
        # 最终结果列表
        result_list = []
        # 标题字符串
        title_str = ''
        document = Document(self.file_path)
        # 记录位置字典
        heading_dict = {}
        # 数据源列表
        my_list = []
        for para in document.paragraphs:
            text = para.text.replace(" ", "").replace("\n", "")
            # 文章标题处理
            if para.style.name == 'Title':
                # 标题中的井号
                title_str = self.get_original(para.text)
                # 位置字典累计
                if heading_dict:
                    heading_dict[para.style.name] = self.get_title(text)
                else:
                    heading_dict[para.style.name] = self.get_title(text)

            # 各级标题处理
            if 'Heading' in para.style.name:
                if heading_dict:
                    heading_dict[para.style.name] = self.get_title(text)
                    heading_copy = heading_dict.copy()
                    for heading in heading_copy:
                        if heading == 'Title':
                            continue
                        if heading > para.style.name:
                            del heading_dict[heading]
                else:
                    heading_dict[para.style.name] = self.get_title(text)

            # 获取每段话的标注
            result_data_source = re.findall(r'[【](.*?)[】]', para.text)
            # print(result_data_source)
            # heading_dict = heading_dict
            if result_data_source:
                for data_source in result_data_source:
                    my_list.append(data_source)
                    res_dict = {}
                    res_dict['数据源'] = data_source.split('【')[0]
                    res_dict['数据'] = self.get_data(para.text, data_source)
                    heading_dict1 = heading_dict.copy()
                    res_dict['位置'] = heading_dict1
                    result_list.append(res_dict)
        new_res = []
        bass = 'error'
        my_insert = {}
        for dict in result_list:
            if len(title_str) > 1:
                bass = title_str
            if dict.get('数据源').endswith('盆地'):
                my_insert['basin'] = dict.get('数据')
            if dict.get('数据源').endswith('构造带'):
                my_insert['buildingZone'] = dict.get('数据')
            if dict.get('数据源').endswith('构造.单元'):
                my_insert['buildingUnit'] = dict.get('数据')
            if dict.get('数据源').endswith('区块'):
                my_insert['block'] = dict.get('数据')
            if '盆地==构造带==构造.单元==区块==井==井号' in dict.get('数据源'):
                bass = dict.get('数据')
                my_insert['wells'] = bass
            else:
                bass = bass
            # print(bass)
            dict['基本信息'] = bass
            new_res.append(dict)
            # file_id
            my_insert['fileid'] = self.file_id
        for item in self.mongo_collection.find():
            if my_insert.get('wells') not in str(item):
                self.mongo_collection.insert_one(my_insert)

        # 输出结果
        fix_dict = {}
        # 为防止识别结果为空添加的井号标引
        if len(new_res) < 1:
            fix_dict['基本信息'] = title_str
            fix_dict['数据源'] = '盆地==构造带==构造.单元==区块==井==井号'
            fix_dict['数据'] = title_str
            fix_dict['位置'] = heading_dict
            new_res.append(fix_dict)
        res = pd.DataFrame(new_res)

        out_clo = ['基本信息', '数据源', '数据', '位置']
        store_path = BasePathConfig.upload_path
        # file_path = 'index2.csv'
        file_path = store_path + self.uuid + 'index.csv'
        res.to_csv(file_path, encoding='utf-8-sig', columns=out_clo, index=False, na_rep='无')
        res_path = self.fast_obj.upload_filename(file_path)
        # 上传完成后删除本地文件
        if os.path.exists(file_path):
            os.remove(file_path)
        return res_path

    @staticmethod
    def get_data(sentence, source):
        """获取距离最近的数据
        """
        data_list = sentence.split('||')
        source_index = 0
        data = ''
        # 找数据源的位置
        for element in data_list:
            if source in element:
                source_index = data_list.index(element)
                break
        # 找数据的位置
        for data_data in data_list:
            if './pd' in data_data:
                pd_index = data_list.index(data_data)
                if 0 < (pd_index - source_index) <= 4:
                    data = data_data.split('./pd')[0]
                    # print(date)
                    data = re.sub(r'[【](.*?)[】]', '', data)
                    return data

    @staticmethod
    def get_title_object(title_text):
        """获取标题对象名
        """
        title_split = title_text.split(word_split)
        if '井./o_.+' not in title_split:
            return None
        object_index = title_split.index('井./o_.+')
        pre_word, words = '', []
        for i in range(1, 4):
            index = object_index - i
            if index == 0:
                break
            word, type_code = title_split[index].split(type_code_split)[0], title_split[index].split(type_code_split)[
                -1]
            if 'pd' in type_code:
                words.append(word)
            elif pre_word.isdigit():
                words.append(word)
            else:
                break
            pre_word = word
        if words:
            words.reverse()
            return ''.join(words)
        return None


if __name__ == '__main__':
    handler = IndexLabel('./result_tagging6.docx')
    handler.read_label()


