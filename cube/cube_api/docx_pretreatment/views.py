#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json
import logging
import os
from flask import request
from config import BasePathConfig, FastDfsConfig
from . import docx_pretreatment_blue

from cube.utils.base_func import InvalidUsage, ResponseJson
from ...cube_tools.docx_pretreatment.authority_file import Pretreatment
from ...database.fast_dfs.dfs_base_func import FastDfsBase


@docx_pretreatment_blue.route('/table', methods=['POST'])
def docx_pretreatment_table():
    """文档预处理
        接受fast dfs地址
    return 处理后的地址
    """
    try:
        # 获取参数
        request_json = request.get_data()
        # 解析参数
        request_dict = json.loads(request_json)
        pretreatment_file = request_dict.get("file_path")
        # 处理文件
        store_path = BasePathConfig.upload_path
        fast_obj = FastDfsBase(FastDfsConfig.host, FastDfsConfig.port)
        first_special_file = pretreatment_file
        # 需要处理的文章
        pretreatment_file_path = store_path + pretreatment_file.split('/')[-1]
        fast_obj.download_file(first_special_file, pretreatment_file_path)
        # 调用预处理功能函数
        pretreatment_file_obj = Pretreatment(pretreatment_file_path)
        pretreatment_file_obj.main_function()
        result = pretreatment_file_obj.main_function()
        # 使用完移除文件
        if os.path.exists(pretreatment_file_path):
            os.remove(pretreatment_file_path)
    except Exception as e:
        logging.error(e, exc_info=True)
        raise InvalidUsage()
    return ResponseJson.to_json({"file_path": result})












