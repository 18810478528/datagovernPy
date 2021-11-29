import pandas as pd
import numpy as np

from cube.database.mongo.base_func import MongoDBOP
from cube.database.redis.base_func import RedisBaseOP
from cube.utils.para import co_branch_split


class WordsToRedis(object):
    """词典保存到redis
    """
    def __init__(self, co_label_name):
        self.redis_obj = RedisBaseOP()
        mongo_obj = MongoDBOP()
        data = mongo_obj.get_to_dataframe(co_label_name, ['concept', 'type_code', 'special'])
        data.replace(r'[(（《].*?[》）)]', np.nan, regex=True, inplace=True)
        data.replace(r'\.|。|\s|[\r\n]', '', regex=True, inplace=True)
        data.dropna(subset=['concept'], inplace=True)
        data.fillna('', inplace=True)
        self.data = data
        self.hash_name = 'words_dict_test'

    @staticmethod
    def synonym_complement_each_other(synonym, word):
        """同义词互相补充
        :param synonym:
        :param word:
        :return:
        """
        synonym_list = [i for i in synonym.split(co_branch_split) if i]
        if word not in synonym_list:
            synonym_list.append(word)
        return co_branch_split.join(list(set(synonym_list)))

    def type_code_special(self):
        """类型代码，专用
        :return:
        """
        # 基础词
        base_data = self.data[self.data['concept'].apply(lambda x: len(str(x))) <= 3]
        words_dict = base_data.set_index(['concept'])['type_code'].to_dict()
        words_dict['。'] = 'jh'
        self.redis_obj.store_hash(self.hash_name, 'base_words', words_dict)
        del words_dict
        base_data = base_data[base_data['special'] == 'Y']
        words_dict = base_data.set_index(['concept'])['special'].to_dict()
        self.redis_obj.store_hash(self.hash_name, 'base_special_words', words_dict)
        # 组合词
        base_data = self.data[self.data['concept'].apply(lambda x: len(str(x))) > 3]
        words_dict = base_data.set_index(['concept'])['type_code'].to_dict()
        self.redis_obj.store_hash(self.hash_name, 'combine_words', words_dict)
        del words_dict
        base_data = base_data[base_data['special'] == 'Y']
        words_dict = base_data.set_index(['concept'])['special'].to_dict()
        self.redis_obj.store_hash(self.hash_name, 'combine_special_words', words_dict)

    def synonym(self):
        """同义词
        :return:
        """
        data_new = []
        for index, row in self.data.iterrows():
            for word in row['synonym'].split(co_branch_split):
                if word == '':
                    continue
                data1 = self.data[self.data['concept'] == word]
                data1['synonym'] = data1['synonym'].apply(self.synonym_complement_each_other, word=row['概念'])
                data_new.append(data1)
        data_new = pd.concat(data_new)
        data = pd.concat([self.data, data_new])
        data.drop_duplicates(subset=['concept'], keep='last', inplace=True)
        words_dict = data.set_index(['concept'])['synonym'].to_dict()
        self.redis_obj.store_hash(self.hash_name, 'synonym_words', words_dict)

    def words_to_redis(self, dict_type):
        """字典入redis主函数
        :param dict_type:
        :return:
        """
        if 'type_code' in dict_type or 'special' in dict_type:
            self.type_code_special()
        elif 'synonym' in dict_type:
            self.synonym()


if __name__ == '__main__':
    words_tool = RedisBaseOP()
    words = words_tool.get_hash('words_dict_test', 'base_special_words')
    print(words)