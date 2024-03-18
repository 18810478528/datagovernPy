from cube.database.redis.base_func import RedisBaseOP


g_words_dict_obj = RedisBaseOP()
g_words_dict = g_words_dict_obj.get_hash('words_dict', 'base_words')
g_special_words_dict = g_words_dict_obj.get_hash('words_dict', 'base_special_words')
g_combine_words_dict = g_words_dict_obj.get_hash('words_dict', 'combine_words')
g_combine_special_words_dict = g_words_dict_obj.get_hash('words_dict', 'combine_special_words')