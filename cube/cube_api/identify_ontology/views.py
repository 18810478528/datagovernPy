#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json
import logging
import os
from flask import request
from config import BasePathConfig, FastDfsConfig
from ...cube_tools.identify_ontology.data_element_expend import DataElementTools
from ...cube_tools.identify_ontology.document_to_data_sentence import DataGraph
from ...cube_tools.identify_ontology.document_to_obj_sentence import DataObjGraph
from ...cube_tools.identify_ontology.document_to_sentence import OntologyIdentify
from ...cube_tools.identify_ontology.four_sign import FourSign
from ...cube_tools.identify_ontology.four_sign_label import FourSignLabel
from ...database.fast_dfs.dfs_base_func import FastDfsBase
from cube.cube_api.identify_ontology import identify_ontology_blue
from ...utils.base_func import InvalidUsage, ResponseJson
from ...cube_tools.identify_ontology.four_sign_indexing import FourSignIndexing

@identify_ontology_blue.route('/ontology', methods=['POST'])
def identify_ontology():
    """
    本体识别接口
    接受参数 1本体标签 2 语义网标签 3 fast dfs 文件地址
    返回mongo集合名称
    """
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
        collection_name = OntologyIdentify_obj.read_words()
        # 移除文件
        os.remove(download_file_path)
    except Exception as e:
        logging.error(e, exc_info=True)
        raise InvalidUsage()
    return ResponseJson.to_json({"collection_name": 'fixed_knowledge'})


@identify_ontology_blue.route('/docx_para_data', methods=['POST'])
def identify_docx_para_data():
    """识别docx数据
    :return:
    """
    try:
        # 获取参数
        request_json = request.get_data()
        request_dict = json.loads(request_json)
        mark_file = request_dict.get('mark_file')
        co_uuid = request_dict.get('co_uuid')
        semantic_label = request_dict.get('semantic')
        # 文件处理
        store_path = BasePathConfig.upload_path
        fast_obj = FastDfsBase(FastDfsConfig.host, FastDfsConfig.port)
        download_file_path = store_path + mark_file.split('/')[-1]
        fast_obj.download_file(mark_file, download_file_path)
        # 调用函数
        data_obj = DataGraph(co_uuid, semantic_label, download_file_path)
        collection_name = data_obj.read_words()
        # 移除文件
        os.remove(download_file_path)
    except Exception as e:
        logging.error(e, exc_info=True)
        raise InvalidUsage()
    return ResponseJson.to_json({'collection_name': collection_name})


@identify_ontology_blue.route('/docx_para_obj', methods=['POST'])
def identify_docx_para_obj():
    """识别docx obj
    :return:
    """
    try:
        # 获取参数
        request_json = request.get_data()
        request_dict = json.loads(request_json)
        mark_file = request_dict.get('mark_file')
        co_uuid = request_dict.get('co_uuid')
        semantic_label = request_dict.get('semantic')
        # 文件处理
        store_path = BasePathConfig.upload_path
        fast_obj = FastDfsBase(FastDfsConfig.host, FastDfsConfig.port)
        download_file_path = store_path + mark_file.split('/')[-1]
        fast_obj.download_file(mark_file, download_file_path)
        # 调用函数
        data_obj = DataObjGraph(co_uuid, semantic_label, download_file_path)
        collection_name = data_obj.read_words()
        # 移除文件
        if os.path.exists(download_file_path):
            os.remove(download_file_path)
    except Exception as e:
        logging.error(e, exc_info=True)
        raise InvalidUsage()
    return ResponseJson.to_json({'collection_name': collection_name})


@identify_ontology_blue.route('/get_data_element', methods=['POST'])
def get_data_element():
    """获取数据元
    :return:
    """
    try:
        # 获取参数
        request_json = request.get_data()
        request_dict = json.loads(request_json)
        projection_file = request_dict.get('projection_file')
        # 文件处理
        store_path = BasePathConfig.upload_path
        fast_obj = FastDfsBase(FastDfsConfig.host, FastDfsConfig.port)
        download_file_path = store_path + projection_file.split('/')[-1]
        fast_obj.download_file(projection_file, download_file_path)
        upload_file_path = store_path+'data'+projection_file.split('/')[-1]
        # 调用
        data_tool = DataElementTools(download_file_path, upload_file_path)
        data_tool.deal_excel()
        data_element_file = fast_obj.upload_filename(upload_file_path)
        # 移除文件
        os.remove(download_file_path)
        os.remove(upload_file_path)
    except Exception as e:
        logging.error(e, exc_info=True)
        raise InvalidUsage()
    return ResponseJson.to_json({'data_element': data_element_file})


@identify_ontology_blue.route('/docx_four_sign', methods=['POST'])
def identify_docx_four_sign():
    """识别docx四标
    :return:
    """
    try:
        # 获取参数
        request_json = request.get_data()
        request_dict = json.loads(request_json)
        para_data = request_dict.get('para_data')
        para_obj=request_dict.get('para_obj')
        co_uuid = request_dict.get('co_uuid')
        semantic_label = request_dict.get('projection_name')
        data_element_file = request_dict.get('projection_version')
        # # 文件
        # store_path = BasePathConfig.upload_path
        # fast_obj = FastDfsBase(FastDfsConfig.host, FastDfsConfig.port)
        # download_file_path = store_path + data_element_file.split('/')[-1]
        # fast_obj.download_file(data_element_file, download_file_path)
        # # 四标
        # upload_identification_path = store_path + 'data' + '12345.docx'
        # four_sign_obj = FourSign(co_uuid, download_file_path)
        # four_sign_obj.word_to_list()
        # identification_file = fast_obj.upload_filename(upload_identification_path)
        # indexing_file = ''
    except Exception as e:
        logging.error(e, exc_info=True)
        raise InvalidUsage()
    return ResponseJson.to_json({'file': 'group1/M00/01/43/CgAugmHC24qAbtU6AAViXrV7e0Q84.xlsx'})


@identify_ontology_blue.route('/docx_four_sign_indexing', methods=['POST'])
def identify_docx_four_sign_indexing():
    """四标_标引
    :return:
    """
    try:
        # 获取参数
        request_json = request.get_data()
        request_dict = json.loads(request_json)
        date_label = request_dict.get('date_label')
        ontology_label = request_dict.get('ontology_label')
        FourSignIndexing_obj = FourSignIndexing(date_label, ontology_label)
        file_path = FourSignIndexing_obj.word_to_excel()
    except Exception as e:
        logging.error(e, exc_info=True)
        raise InvalidUsage()
    return ResponseJson.to_json({'file_path': file_path})


@identify_ontology_blue.route('/docx_four_sign_label', methods=['POST'])
def identify_docx_four_sign_label():
    """四标_标签
    :return:
    """
    try:
        # 获取参数
        request_json = request.get_data()
        request_dict = json.loads(request_json)
        date_label = request_dict.get('date_label')
        ontology_label = request_dict.get('ontology_label')
        FourSignLabel_obj = FourSignLabel(date_label, ontology_label)
        file_path = FourSignLabel_obj.word_to_excel()
    except Exception as e:
        logging.error(e, exc_info=True)
        raise InvalidUsage()
    return ResponseJson.to_json({'file_path': file_path})

