import json
import logging
import os

from flask import request

from config import BasePathConfig, FastDfsConfig
from cube.cube_api.semantic_recognition import recognition_blue
from cube.cube_tools.semantic_recognition.get_node_related_sum import GetNodeRelatedSum
from cube.cube_tools.semantic_recognition.identify_knowledge import IdentifyKnowledge
from cube.cube_tools.semantic_recognition.identity_para_data import IdentifyParaData
from cube.database.fast_dfs.dfs_base_func import FastDfsBase
from cube.utils.base_func import InvalidUsage, ResponseJson


@recognition_blue.route('/ontology', methods=['POST'])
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
        ontology_label = request_dict.get('ontology_lable')
        semantic_label = request_dict.get('semantic_lable')
        file_path = request_dict.get('filepath')
        file_uuid = request_dict.get('file_id')
        # 文件处理
        store_path = BasePathConfig.upload_path
        fast_obj = FastDfsBase(FastDfsConfig.host, FastDfsConfig.port)
        download_file_path = store_path + file_path.split('/')[-1]
        fast_obj.download_file(file_path, download_file_path)
        # 调用函数
        identify_obj = IdentifyKnowledge(semantic_label, ontology_label)
        identify_obj.docx_handle(download_file_path, file_uuid)
        collection_name = file_uuid+'_knowledge'
        # 移除文件
        if os.path.exists(download_file_path):
            os.remove(download_file_path)
    except Exception as e:
        logging.error(e, exc_info=True)
        raise InvalidUsage()
    return ResponseJson.to_json({"collection_name": collection_name})


@recognition_blue.route('/docx_para_data', methods=['POST'])
def identify_docx_para_data():
    """识别docx数据
    :return:
    """
    try:
        # 获取参数
        request_json = request.get_data()
        request_dict = json.loads(request_json)
        mark_file = request_dict.get('mark_file')
        ontology_label = request_dict.get('co_uuid')
        semantic_label = request_dict.get('semantic')
        file_uuid = request_dict.get('file_id')
        # 文件处理
        # store_path = BasePathConfig.upload_path
        # fast_obj = FastDfsBase(FastDfsConfig.host, FastDfsConfig.port)
        # download_file_path = store_path + mark_file.split('/')[-1]
        # fast_obj.download_file(mark_file, download_file_path)
        download_file_path = r'C:\Users\huzhe\Desktop\abc.docx'
        # 调用函数
        data_obj = IdentifyParaData(semantic_label, ontology_label)
        data_obj.docx_handle(download_file_path, file_uuid)
        collection_name = file_uuid + '_para'
        # 移除文件
        # if os.path.exists(download_file_path):
        #     os.remove(download_file_path)
    except Exception as e:
        logging.error(e, exc_info=True)
        raise InvalidUsage()
    return ResponseJson.to_json({'collection_name': collection_name})


@recognition_blue.route('/get_node_relate_sum', methods=['POST'])
def get_node_relate_sum():
    """语义网节点总关联度
    """
    try:
        # 获取参数
        request_json = request.get_data()
        request_dict = json.loads(request_json)
        co_uuid = request_dict.get('co_uuid')
        semantic = request_dict.get('semantic')
        # 调用函数
        get_obj = GetNodeRelatedSum(semantic)
        get_obj.get_main(co_uuid)
    except Exception as e:
        logging.error(e, exc_info=True)
        raise InvalidUsage()
    return ResponseJson.to_json()

