import json

import redis

from config import RedisConfig


class RedisBaseOP(object):
    """redis 基础操作
    """
    def __init__(self):
        self.redis_store = redis.Redis(host=RedisConfig.host, port=RedisConfig.port,
                                       db=RedisConfig.db, password=RedisConfig.pwd, decode_responses=True)

    def store_hash(self, which_one, key, dict_val):
        """
        存储字典
        :param which_one:
        :param key:
        :param dict_val:
        :return:
        """
        json_val = json.dumps(dict_val)
        self.redis_store.hset(which_one, key, json_val)

    def get_hash(self, which_one, key):
        """
        获取字典
        :param which_one:
        :param key:
        :return:
        """
        json_val = self.redis_store.hget(which_one, key)
        dict_val = json.loads(json_val)
        return dict_val

    def del_hash(self, which_one, key):
        """删除字典
        :param which_one:
        :param key:
        :return:
        """
        self.redis_store.hdel(which_one, key)


if __name__ == '__main__':
    redis_obj = RedisBaseOP()
    # words_dict = redis_obj.get_hash('words_dict', 'combine_words')
    # print(words_dict.get('油层组名称'))
    b = redis_obj.redis_store.hkeys('words_dict')
    for a in b:
        redis_obj.del_hash('words_dict', a)
