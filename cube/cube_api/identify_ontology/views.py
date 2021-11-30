#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json
import logging
import os
from flask import request
from config import BasePathConfig ,FastDfsConfig
from ...cube_tools.identify_ontology.Documenttosentence import OntologyIdentify
from ...database.fast_dfs.dfs_base_func import FastDfsBase
from cube.cube_api.identify_ontology import identify_ontology_blue
from ...utils.base_func import InvalidUsage, ResponseJson


@identify_ontology_blue.route('/ontology', methods=['POST'])
def identify_ontology():
    '''
    本体识别接口
    接受参数 1本体标签 2 语义网标签 3 fast dfs 文件地址
    返回mongo集合名称
    '''
    try:
        # 获取参数
        request_json = request.get_data()
        request_dict = json.loads(request_json)
        # 本体标签
        ontology_lable = request_dict.get('ontology_lable')
        # 语意网标签
        semantic_lable = request_dict.get('semantic_lable')
        # 文件地址
        file_path = request_dict.get('filepath')
        # 文件处理
        store_path = BasePathConfig.upload_path
        fast_obj = FastDfsBase(FastDfsConfig.host, FastDfsConfig.port)
        download_file_path = store_path + file_path.split('/')[-1]
        fast_obj.download_file(file_path, download_file_path)
        # 调用函数
        OntologyIdentify_obj = OntologyIdentify(ontology_lable,semantic_lable,download_file_path)
        result = OntologyIdentify_obj.read_words()
        # 移除文件
        os.remove(download_file_path)
    except Exception as e:
        logging.error(e, exc_info=True)
        raise InvalidUsage()
    return ResponseJson.to_json({"collection_name": result})