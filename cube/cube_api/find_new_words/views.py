#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json
import logging
import os
from flask import request
from config import BasePathConfig, FastDfsConfig
from . import find_word_blue
from cube.utils.base_func import InvalidUsage, ResponseJson
from ...cube_tools.find_new_words.extract_new_words import ExtractNewWords
from ...database.fast_dfs.dfs_base_func import FastDfsBase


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
        special_file = request_dict.get("special")
        # 处理文件
        store_path = BasePathConfig.upload_path
        fast_obj = FastDfsBase(FastDfsConfig.host, FastDfsConfig.port)
        # 需要分词的文章
        special_file_path = store_path + special_file.split('/')[-1]
        fast_obj.download_file(special_file, special_file_path)
        # 提取新词
        new_obj = ExtractNewWords()
        result = new_obj.extract_new_words(special_file_path)
        # 使用完移除文件
        os.remove(special_file_path)
    except Exception as e:
        logging.error(e, exc_info=True)
        raise InvalidUsage()
    return ResponseJson.to_json({"collection_name": result})












