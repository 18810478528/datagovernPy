import os

import jieba
import numpy as np
import pandas as pd

from config import BasePathConfig
from cube.database.mongo.base_func import MongoDBOP
from cube.database.redis.base_func import RedisBaseOP
from cube.utils.base_func1 import jieba_base_word
from cube.utils.para import co_branch_split


class WordsToRedis(object):
    """词典保存到redis
    """
    def __init__(self, co_label_name, **kwargs):
        self.redis_obj = RedisBaseOP()
        self.co_label_name = co_label_name
        mongo_obj = MongoDBOP()
        # 是否是初始化过程传入了数据地址
        data_path = kwargs.get('data_path', None)
        if data_path:
            if os.path.exists(data_path) == 0:
                print('没有词库文件')
            self.co_label_name = 'co_dict'
            data = pd.read_csv(data_path, usecols=['concept', 'type_code', 'special', 'category',
                                                   'importance', 'synonym', 'frequency', 'part_speech'])
        else:
            data = mongo_obj.get_to_dataframe(co_label_name, ['concept', 'type_code', 'special', 'category',
                                                              'importance', 'synonym', 'frequency', 'part_speech'])
        data.replace(r'[(（《].*?[》）)]', np.nan, regex=True, inplace=True)
        data.replace(r'\.|。|\s|[\r\n]', '', regex=True, inplace=True)
        data.dropna(subset=['concept'], inplace=True)
        data.fillna('', inplace=True)
        self.data = data
        self.hash_name = 'words_dict'
        self.base_special_words = {}

    def jieba_dict_txt(self, dict_name, words_dict):
        """jieba字典
        """
        txt_path = BasePathConfig.data_path + dict_name + '.txt'
        # 基础词字典设置频度
        if dict_name == 'base_words':
            words = []
            for word in words_dict.keys():
                is_speial = self.base_special_words.get(word, None)
                if len(word) == 2 and is_speial:
                    word += ' 20000'
                words.append(word)
            words_dict_str = '\n'.join(words)
        else:
            words_dict_str = '\n'.join(words_dict.keys())
        # 写入文件
        with open(txt_path, 'w', encoding='utf-8') as f:
            f.write(words_dict_str)
        jieba.load_userdict(txt_path)
        # jieba基础词实例加载
        if dict_name == 'base_words':
            jieba_base_word.load_userdict(txt_path)

    def merge_dict(self, dict_name, words_dict, *args):
        """更新字典
        :param words_dict: 
        :param dict_name:
        :return: 
        """
        if self.co_label_name.startswith('CO_'):
            old_words_dict = {}
        else:
            try:
                old_words_dict = self.redis_obj.get_hash(self.hash_name, dict_name)
            except:
                old_words_dict = {}
        old_words_dict.update(words_dict)
        self.redis_obj.store_hash(self.hash_name, dict_name, old_words_dict)
        # 基础词和组合词字典载入结巴
        if args:
            self.jieba_dict_txt(dict_name, old_words_dict)
        # 基础词专用字典 用于jieba txt
        if dict_name == 'base_special_words':
            self.base_special_words = old_words_dict

    def type_code_special(self):
        """类型代码，专用
        :return:
        """
        # 基础词
        base_data = self.data[self.data['concept'].apply(lambda x: len(str(x))) <= 3]
        base_special_data = base_data[base_data['special'] == 'Y']
        words_dict = base_special_data.set_index(['concept'])['special'].to_dict()
        self.merge_dict('base_special_words', words_dict)
        del words_dict
        words_dict = base_data.set_index(['concept'])['type_code'].to_dict()
        words_dict['。'],  words_dict['，'], words_dict[','], words_dict['、'] = 'jh', 'fh', 'fh', 'a_'
        words_dict['；'], words_dict[';'], words_dict['：'], words_dict[':'] = 'fh', 'fh', 'fh', 'fh'
        self.merge_dict('base_words', words_dict, 1)
        del words_dict
        # 组合词
        base_data = self.data[self.data['concept'].apply(lambda x: len(str(x))) > 3]
        words_dict = base_data.set_index(['concept'])['type_code'].to_dict()
        self.merge_dict('combine_words', words_dict, 1)
        del words_dict
        base_data = base_data[base_data['special'] == 'Y']
        words_dict = base_data.set_index(['concept'])['special'].to_dict()
        self.merge_dict('combine_special_words', words_dict)

    def synonym(self):
        """同义词
        :return:
        """
        words_dict = {}
        data = self.data[['concept', 'synonym']]
        data = data[data['synonym'] != '']
        for index, row in data.iterrows():
            # 循环同义词单元格中的每个词
            concept = row['concept']
            synonym_val = row['synonym']
            if concept == '':
                continue
            synonym_list = [i for i in synonym_val.split(co_branch_split) if i]
            # 同义词
            for word in synonym_list:
                word_synonym_list = [i for i in words_dict.get(word, '').split(co_branch_split) if i]
                word_synonym_list.append(concept)
                word_synonym_list.extend(synonym_list)
                word_synonym_list = list(set(word_synonym_list))
                word_synonym_list.remove(word)
                words_dict[word] = co_branch_split.join(word_synonym_list)
            # 概念
            concept_synonym_list = [i for i in words_dict.get(concept, '').split(co_branch_split) if i]
            concept_synonym_list.extend(synonym_list)
            concept_synonym_list = list(set(concept_synonym_list))
            if concept in concept_synonym_list:
                concept_synonym_list.remove(concept)
            words_dict[concept] = co_branch_split.join(concept_synonym_list)
        self.merge_dict('synonym_words', words_dict)

    def unit_of_measure(self):
        """计量单位
        """
        base_data = self.data[self.data['category'] == '计量单位']
        base_data['type_code'] = 1
        words_dict = base_data.set_index(['concept'])['type_code'].to_dict()
        self.merge_dict('unit_words', words_dict)

    def canonical_words(self):
        """规范值
        """
        base_data = self.data[self.data['category'] == '规范值类']
        base_data['type_code'] = 1
        words_dict = base_data.set_index(['concept'])['type_code'].to_dict()
        self.merge_dict('canonical_words', words_dict)

    def attribute_words_dict(self, attribute):
        """其他属性
        """
        base_data = self.data[self.data[attribute] != '']
        words_dict = base_data.set_index(['concept'])[attribute].to_dict()
        self.merge_dict('%s_words' % attribute, words_dict)

    def words_to_redis(self, dict_type):
        """字典入redis主函数
        :param dict_type:
        :return:
        """
        for attribute in dict_type:
            if attribute == 'type_code' or attribute == 'special':
                self.type_code_special()
            elif attribute == 'synonym':
                self.synonym()
            elif attribute == 'measure_unit':
                self.unit_of_measure()
            elif attribute == 'canonical':
                self.canonical_words()
            else:
                self.attribute_words_dict(attribute)


if __name__ == '__main__':
    words_tool = RedisBaseOP()
    words = words_tool.get_hash('words_dict_test', 'base_special_words')
    print(words)

