import pandas as pd

from cube.database.mongo.base_func import MongoDBOP
from cube.database.redis.base_func import RedisBaseOP


class WordsToRedis(object):
    """词典保存到redis
    """
    def __init__(self):
        self.redis_obj = RedisBaseOP()

    def words_to_redis(self, words_file):
        mongo_obj = MongoDBOP()
        data = mongo_obj.get_to_dataframe(words_file, ['concept', 'type_code', 'special'])
        data.replace(r'\.', '', regex=False, inplace=True)
        # 基础词
        # # 类型代码
        base_data = data[data['concept'].apply(lambda x: len(str(x))) <= 3]
        type_code_data = base_data.dropna(axis=0, subset=['type_code'])
        words_dict = type_code_data.set_index(['concept'])['type_code'].to_dict()
        self.redis_obj.store_hash('words_dict_test', 'base_words', words_dict)
        # # 专用
        base_data = base_data[base_data['special'] == 'Y']
        words_dict = base_data.set_index(['concept'])['special'].to_dict()
        self.redis_obj.store_hash('words_dict_test', 'base_special_words', words_dict)
        del words_dict,
        # 组合词
        # # 类型代码
        combine_data = data[data['concept'].apply(lambda x: len(str(x))) > 3]
        type_code_data = combine_data.dropna(axis=0, subset=['type_code'])
        words_dict = type_code_data.set_index(['concept'])['type_code'].to_dict()
        self.redis_obj.store_hash('words_dict_test', 'combine_words', words_dict)
        # # 专用
        combine_data = combine_data[combine_data['special'] == 'Y']
        words_dict = combine_data.set_index(['concept'])['special'].to_dict()
        self.redis_obj.store_hash('words_dict_test', 'combine_special_words', words_dict)


if __name__ == '__main__':
    words_tool = RedisBaseOP()
    words = words_tool.get_hash('words_dict_test', 'base_special_words')
    print(words)