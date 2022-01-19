#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json

from cube.cube_tools.find_new_words.func import BasePara
from cube.database.redis.base_func import RedisBaseOP
from cube.utils.para import type_code_dict, pm_score


class DefineProperties(object):
    """自动定义词性和专用
    """
    @staticmethod
    def define_is_special(word_data):
<<<<<<< HEAD
=======
        """
        定义是否是专用
        :param word_data:
        :return:
        """
        # 获取通用样本
>>>>>>> dev_hu
        with open(BasePara.general_sample_dict_path, 'r', encoding='utf-8') as f:
            general_sample_dict = json.load(f)
        general_len = general_sample_dict.get('all_freq')
        special_list = []
<<<<<<< HEAD
=======
        # 通用频率为0 为专用
>>>>>>> dev_hu
        for word, freq_radio in word_data.items():
            word_general = general_sample_dict.get(word, {})
            general_freq = word_general.get('freq', 0)
            general_freq_radio = general_freq/general_len
            # 判断为专用  通用文章概率为0；专用概率/通用概率>5
            # if general_freq_radio == 0 or (freq_radio/general_freq_radio > 5):
            if general_freq_radio == 0:
                special_list.append('Y')
            else:
                special_list.append('N')
        return special_list

    @staticmethod
    def define_co_type(word_data):
<<<<<<< HEAD
=======
        """定义词类型
        :param word_data:
        :return:
        """
        # 获取字库
>>>>>>> dev_hu
        with open(BasePara.single_words_path, 'r', encoding='utf-8') as f:
            single_words_dict = json.load(f)
        words_dict_obj = RedisBaseOP()
        words_dict = words_dict_obj.get_hash('words_dict', 'base_words')
        co_type_list = []
        type_code_list = []
        co_type_dict = dict([(value, key) for (key, value) in type_code_dict.items()])
        for word in word_data.index.to_list():
<<<<<<< HEAD
            # 两个字的 都高取低
=======
            # 两个字的 有高取低，否则取高
>>>>>>> dev_hu
            if len(word) == 2:
                pre_score, aft_score = single_words_dict.get(word[0], 0), single_words_dict.get(word[0], 0)
                if pre_score >= pm_score or aft_score >= pm_score:
                    score = min(pre_score, aft_score)
                else:
                    score = max(pre_score, aft_score)
                co_type = list(type_code_dict.keys())[-score] if score > 0 else ''
                type_code = type_code_dict.get(co_type, '')
                co_type_list.append(co_type)
                type_code_list.append(type_code)
                words_dict[word] = co_type
<<<<<<< HEAD
            # 其他取最后一个字
=======
            # 其他取最后一个词
>>>>>>> dev_hu
            else:
                co_type, type_code = '', ''
                for i in range(3, 0, -1):
                    if i == 1:
                        score = single_words_dict.get(word[-1], 0)
                        if score > 0:
                            co_type = list(type_code_dict.keys())[-single_words_dict.get(word[-1], 1)]
                            type_code = type_code_dict.get(co_type, '')
                    else:
                        type_code = words_dict.get(word[-i:], '')
                        co_type = co_type_dict.get(type_code, '')
                    if co_type:
<<<<<<< HEAD
                        continue
=======
                        break
>>>>>>> dev_hu
                co_type_list.append(co_type)
                type_code_list.append(type_code)
        return co_type_list, type_code_list
