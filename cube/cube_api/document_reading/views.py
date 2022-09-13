import json
import logging
import os

from flask import request

from config import BasePathConfig, FastDfsConfig
from cube.cube_api.document_reading import reading_blue
from cube.cube_tools.document_reading.index import FourSignIndex
from cube.cube_tools.document_reading.tagging import FourSignTag
from cube.database.fast_dfs.dfs_base_func import FastDfsBase
from cube.utils.base_func import InvalidUsage, ResponseJson


@reading_blue.route('/docx_four_sign', methods=['POST'])
def identify_docx_four_sign():
    """识别docx四标
    :return:
    """
    try:
        # 获取参数
        request_json = request.get_data()
        request_dict = json.loads(request_json)
        para_data = request_dict.get('para_data')
        co_uuid = request_dict.get('co_uuid')
        projection_version = request_dict.get('projection_version')
        file_path = request_dict.get('file_path')
        # # 文件
        store_path = BasePathConfig.upload_path
        fast_obj = FastDfsBase(FastDfsConfig.host, FastDfsConfig.port)
        download_file_path = store_path + file_path.split('/')[-1]
        fast_obj.download_file(file_path, download_file_path)
        project_label_name = co_uuid+'_Project_'+projection_version+'_tagging'
        four_sign_obj = FourSignTag(download_file_path, project_label_name)
        remote_id = four_sign_obj.tagging_main(para_data)
        if os.path.exists(download_file_path):
            os.remove(download_file_path)
    except Exception as e:
        logging.error(e, exc_info=True)
        raise InvalidUsage()
    return ResponseJson.to_json({'file': remote_id})


@reading_blue.route('/docx_four_sign_indexing', methods=['POST'])
def identify_docx_four_sign_indexing():
    """四标_标引
    :return:
    """
    try:
        # 获取参数
        request_json = request.get_data()
        request_dict = json.loads(request_json)
        file_path = request_dict.get('file_path')
        file_id = request_dict.get('file_id')
        file_name = request_dict.get('file_name')
        store_path = BasePathConfig.upload_path
        fast_obj = FastDfsBase(FastDfsConfig.host, FastDfsConfig.port)
        download_file_path = store_path + file_path.split('/')[-1]
        fast_obj.download_file(file_path, download_file_path)
        res_obj = FourSignIndex(download_file_path)
        res_path, art_type, art_labels, wells_info, drilling_fluid_info_list = res_obj.indexing_main(file_id, file_name)
        if os.path.exists(download_file_path):
            os.remove(download_file_path)
    except Exception as e:
        logging.error(e, exc_info=True)
        raise InvalidUsage(e)
    return ResponseJson.to_json({'file_path': res_path, 'art_type': art_type, 'art_labels': art_labels,
                                 'wells_info': wells_info, 'drilling_fluid_info': drilling_fluid_info_list})
