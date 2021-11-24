import pandas as pd

from cube.database.redis.base_func import RedisBaseOP


class WordsToRedis(object):
    """词典保存到redis
    """
    def __init__(self):
        self.redis_obj = RedisBaseOP()

    def words_to_redis(self, words_file):
        data = pd.read_csv(words_file, usecols=['概念', '类型代码', '是否专用'])
        data.replace(r'\.', '', regex=False, inplace=True)
        base_data = data[data['概念'].apply(lambda x: len(str(x))) <= 3]
        type_code_data = base_data.dropna(axis=0, subset=['类型代码'])
        words_dict = type_code_data.set_index(['概念'])['类型代码'].to_dict()
        self.redis_obj.store_hash('words_dict_test', 'base_words', words_dict)
        del words_dict
        base_data = base_data[base_data['是否专用'] == 'Y']
        words_dict = base_data.set_index(['概念'])['是否专用'].to_dict()
        self.redis_obj.store_hash('words_dict_test', 'base_special_words', words_dict)


if __name__ == '__main__':
    words_tool = RedisBaseOP()
    words = words_tool.get_hash('words_dict_test', 'base_special_words')
    print(words)