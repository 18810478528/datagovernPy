#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# hu zhe
# https://zhuanlan.zhihu.com/p/45745963   http://www.matrix67.com/blog/archives/5044
import json
import re
import math
import pandas as pd

from cube.cube_tools.find_new_words.define_properties import DefineProperties
from cube.cube_tools.find_new_words.func import GetBaseSample, BasePara
from cube.database.mongo.base_func import MongoDBOP
from cube.database.redis.base_func import RedisBaseOP


class ExtractDocxWords(object):
    """发现word文档新词
    """
    def __init__(self, max_len_word, freq, radio):
        self.max_len_word = max_len_word
        self.freq = freq
        self.radio = radio
        self.words = {}
        self.all_freq = 0

    def get_docx_words(self, docx_str):
        """找出所有可能出现的词
        :param docx_str:
        :return:
        """
        # 所有样本n-gram
        with open(BasePara.special_sample_dict_path, 'r', encoding='utf-8') as load_f:
            special_sample_dict = json.load(load_f)
        sample_words = GetBaseSample.n_gram_words(docx_str, special_sample_dict, self.max_len_word)
        # 该文章中的词
        self.all_freq = sample_words['all_freq']
        for word in sample_words:
            if word in docx_str:
                self.words[word] = sample_words[word]

    def get_dop(self):
        """
        计算聚合度
        :return:
        """
        # 计算每一个词频
        for word, attr_dict in self.words.items():
<<<<<<< HEAD
            self.words[word]['freq_radio'] = attr_dict['freq']/self.all_freq
=======
            self.words[word]['freq_radio'] = round(attr_dict['freq']/self.all_freq, 8)
>>>>>>> dev_hu
        # 计算聚合度
        for word, attr_dict in self.words.items():
            dop = []
            word_len = len(word)
            if word_len == 1:
                self.words[word]['dop'] = 0
            else:
                for i in range(1, word_len):
                    word_d = self.words[word[0:i]]['freq_radio']*self.words[word[i:word_len]]['freq_radio']
                    dop.append(word_d)
                dop = sum(dop)
                self.words[word]['dop'] = math.log(self.words[word]['freq_radio']/dop)

    def get_free(self, doc_str, free_type):
        """
        计算左自由度
        :param doc_str:
        :param free_type:
        :return:
        """
        doc_str = doc_str.replace('，', '')
        for word, attr_dict in self.words.items():
            if free_type == 'left':
                left_list = [m.start() for m in re.finditer(word, doc_str) if m.start() != 1]
            else:
                left_list = [m.start() for m in re.finditer(word, doc_str) if m.start() < len(doc_str)-self.max_len_word]
            len_left_list = len(left_list)
            left_item = {}
            for li in left_list:
                if free_type == 'left':
                    index = li-1
                else:
                    index = li + len(word)
                if doc_str[index] in left_item:
                    left_item[doc_str[index]] += 1
                else:
                    left_item[doc_str[index]] = 1
            left = 0
            for _k, _v in left_item.items():
                left += abs((left_item[_k]/len_left_list) * math.log(1/len(left_item)))
            self.words[word][free_type+'_free'] = left

    def get_words_dataframe(self):
        """获取词的得分列表
        :return:
        """
        data = pd.DataFrame(self.words)
        data = data.T
        data['score'] = data['dop'] + data['left_free'] + data['right_free']
        data.index.name = 'word'
        return data

    def words_dataframe_filter(self, data):
        """滤掉一些词
        :return:
        """
        not_words = []
        # 通过词频过滤
        words_freq_dict = data[['freq']].to_dict('dict')['freq']
        for word, frequency in words_freq_dict.items():
            if len(word) < 3:
                continue
            for min_word in (word[:-1], word[1:]):
                if frequency / words_freq_dict.get(min_word, 100000) >= 0.8:
                    not_words.append(min_word)
        data = data[~data.index.isin(not_words)]
        # 通过分值过滤
        data = data[(data['score'] > self.radio) & (data['freq'] >= self.freq)
                    & (data.index.str.len() > 1) &
                    ((data['left_free'] > 1) & (data['right_free'] > 1))
                    & (data.index.str.len() < self.max_len_word)]
        data = data[~((data.index.str.len() <= 3)
                          & (data['score'] < 9)
                          & (abs(data['left_free']-data['right_free']) > 0.5))]
        data = data.sort_values(by=['score'], ascending=False)
        # 通过已有词过滤
        not_words = []
        redis_obj = RedisBaseOP()
        words_dict = redis_obj.get_hash('words_dict', 'base_words')
        # # 新提的两个字的词加入词典
        tow_words = data[data.index.str.len() == 2]
        for word, row in tow_words.iterrows():
            left_free, right_free = row.left_free, row.right_free
            if (words_dict.get(word, None) is None) and (left_free > 1) and (right_free > 1):
                words_dict[word] = ''
            # 两个字再加一点过滤条件：
            if word[0] == word[1]:
                not_words.append(word)
        # # 四个字的词判断两个、三个字的词
        four_words = data[data.index.str.len() == 4].index.to_list()
        for word in four_words:
            if words_dict.get(word[:2], None) and words_dict.get(word[2:], None):
                not_words.extend([word[:2], word[2:], word[:3], word[1:]])
        data = data[~data.index.isin(not_words)]
        return data

    def extract_main(self, docx_str):
        """主函数
        :param docx_str:
        :return:
        """
        self.get_docx_words(docx_str)
        self.get_dop()
        with open(BasePara.special_sample_str_path, 'r', encoding='utf-8') as f:
            sample_str = '，'+f.read()
            docx_str += sample_str
        self.get_free(docx_str, 'left')
        self.get_free(docx_str, 'right')
        data = self.get_words_dataframe()
        filter_data = self.words_dataframe_filter(data)
        return filter_data


class ExtractNewWords(object):
    """提取新词
    """
    @staticmethod
    def extract_new_words(docx_path):
        """提取新词
        :param docx_path:
        :return:
        """
        # 提取文档中的新词
        base_func_obj = GetBaseSample()
        docx_str = base_func_obj.get_docx_chinese(docx_path, 0)
        extract_obj = ExtractDocxWords(max_len_word=BasePara.word_max_len, freq=2, radio=6)
        word_df = extract_obj.extract_main(docx_str)
        # 已有词库
        redis_obj = RedisBaseOP()
        words_dict = redis_obj.get_hash('words_dict', 'base_words').keys()
        combine_dict = redis_obj.get_hash('words_dict', 'combine_words').keys()
        # 新词
        now_words = word_df.index.to_list()
        new_words = []
        for word in now_words:
            if ((len(word) <= 3) and (word not in words_dict)) or ((len(word) > 3) and (word not in combine_dict)):
                new_words.append(word)
        data = word_df[word_df.index.isin(new_words)]
        words = data['freq_radio']
        # 定义属性
        special_list = DefineProperties.define_is_special(words)
        co_type_list, type_code_list = DefineProperties.define_co_type(words)
        # 存储
        res_df = pd.DataFrame()
        res_df['概念'] = words.index.to_list()
        res_df['类型'] = co_type_list
        res_df['代码'] = type_code_list
        res_df['专用'] = special_list
        res_df['频次'] = words.to_list()
        mongo_obj = MongoDBOP()
        collection_dict = BasePara.collection_dict
        for i in range(2, 9):
            data = res_df[res_df['概念'].str.len() == i]
            if data.empty:
                pass
            else:
                mongo_obj.insert_dataframe(collection_dict[i], data)
        # res_df.to_csv(r'C:\Users\huzhe\Downloads\test9.csv', encoding='utf-8-sig', index=False)
        # word_df.to_csv(r'C:\Users\huzhe\Downloads\test5.csv', encoding='utf-8-sig')
        return list(collection_dict.values())


if __name__ == '__main__':
    # docx_path = r'C:\Users\huzhe\Downloads\table_mark.docx'
    docx_path = r'C:\Users\huzhe\Downloads\special.docx'
    new_obj = ExtractNewWords()
    new_obj.extract_new_words(docx_path)

