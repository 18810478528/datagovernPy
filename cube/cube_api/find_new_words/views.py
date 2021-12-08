#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json
import logging
import os
from flask import request
from config import BasePathConfig, FastDfsConfig
from . import find_word_blue
from ...cube_tools.find_new_words.screen import Screening
from cube.utils.base_func import InvalidUsage, ResponseJson
from ...database.fast_dfs.dfs_base_func import FastDfsBase
from cube.cube_tools.find_new_words.words_features import Features

@find_word_blue.route('/participle', methods=['POST'])
def participle_new_words():
    """文章提取新词
        接受fast dfs地址
    return mongo集合名称
    """
    try:
        # 获取参数
        request_json = request.get_data()
        request_dict = json.loads(request_json)
        special_files = request_dict.get("special")
        other_special_file = request_dict.get('other_special')
        general_files = request_dict.get("general")
        # 新增行业标签
        industry_name = request_dict.get("industry_lable")
        # 处理文件
        store_path = BasePathConfig.upload_path
        fast_obj = FastDfsBase(FastDfsConfig.host, FastDfsConfig.port)
        first_special_file = special_files
        second_special_file = other_special_file
        general_file = general_files
        # 需要分词的文章
        first_file_path = store_path + first_special_file.split('/')[-1]
        fast_obj.download_file(first_special_file, first_file_path)
        # 另一行业专业文章路径
        second_file_path = store_path + second_special_file.split('/')[-1]
        fast_obj.download_file(second_special_file, second_file_path)
        # 通用文章名路径
        general_file_path = store_path + general_file.split('/')[-1]
        fast_obj.download_file(general_file, general_file_path)
        # 调用分词功能函数
        screen_obj = Screening(first_file_path, second_file_path, general_file_path, industry_name)
        screen_obj.find_new_words()
        # 调用标注词性功能函数
        result = screen_obj.words_features()
        # 使用完移除文件
        os.remove(first_file_path)
        os.remove(second_file_path)
        os.remove(general_file_path)

    except Exception as e:
        logging.error(e, exc_info=True)
        raise InvalidUsage()
    return ResponseJson.to_json({"collection_name": result})












