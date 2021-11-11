#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json
import logging
import os
import zipfile
from shutil import rmtree

from flask import render_template, request, redirect, url_for, make_response

from . import admin_blue
from .encrypt import AESEncrypt
from .func import txt_to_dict, model_type_api
from ..database.cube_redis.redis_base_func import RedisBaseOP
from ..database.msyql.business import BusinessSql, WordsDictSql, ModelFileSql
from ..database.msyql.data_init import table_cols_show
from ..utils.base_func import get_short_uuid, InvalidUsage
from config import BasePathConfig, ProjectConfig, MysqlConfig
from ..utils.error_code import error_dict
from ..utils.verification import file_suffix_vf


@admin_blue.route('/')
def home_index():
    """首页
    :return:
    """
    return redirect(url_for('admin_blue.business_admin'))


@admin_blue.route('/test')
def test():
    return render_template('test.html')


@admin_blue.route('/business', methods=['GET', 'POST', 'PUT'])
def business_admin():
    """业务管理
    :return: 业务列表
    """
    db_name = MysqlConfig.db_name
    mysql_obj = BusinessSql(db_name, 'business')
    # 添加任务
    if request.method == 'POST':
        uuid = get_short_uuid()
        r_form = request.form
        name, version, function_type, algorithm_type = \
            r_form.get('name'), r_form.get('version'), r_form.get('function_type'), r_form.get('algorithm_type')
        try:
            mysql_obj.insert_one(name, version, function_type, algorithm_type, uuid)
            mysql_obj.db_commit()
        except Exception as e:
            status_code = '31002'
            logging.error('%s:%s' % (status_code, e))
            raise InvalidUsage(status_code, error_dict.get(status_code))
    # 删除
    if request.args.get('del'):
        # 删除业务
        uuid = request.args.get('uuid')
        mysql_obj.delete_one(uuid)
        mysql_obj.db_commit()
        # 删除字典
        words_dict_obj = WordsDictSql(db_name, 'words_dict1')
        words_dict = words_dict_obj.select_some(uuid)
        for word_dict in words_dict:
            words_dict_obj.delete_one(word_dict['uuid'])
            redis_obj = RedisBaseOP()
            redis_obj.del_hash('words_dict1', word_dict['uuid'])
            txt_path = BasePathConfig.upload_path + 'dict_files/%s%s' % (word_dict['uuid'], '.txt')
            if os.path.exists(txt_path):
                os.remove(txt_path)
        words_dict_obj.db_commit()
        model_files_obj = ModelFileSql(db_name, 'model_files')
        model_files = model_files_obj.select_some(uuid)
        # 删除模型文件
        for model_file in model_files:
            model_files_obj.delete_one(model_file['uuid'])
            model_path = BasePathConfig.upload_path + 'model_files/%s' % uuid
            if os.path.exists(model_path):
                rmtree(path=model_path)
        model_files_obj.db_commit()
    # 任务列表
    data = mysql_obj.select_all()
    mysql_obj.db_close()
    context = {
        'data': data,
        'table_name': 'business',
        'table_cols': table_cols_show['business']
    }
    return render_template('business_admin.html', **context)


@admin_blue.route('/words_dict/<business_uuid>', methods=['GET', 'POST', 'PUT'])
def words_dict_admin(business_uuid):
    """字典管理
    :return: 字典列表
    """
    db_name = MysqlConfig.db_name
    mysql_obj = WordsDictSql(db_name, 'words_dict1')
    suffix = '.txt'
    # 添加任务
    if request.method == 'POST':
        r_form = request.form
        name = r_form.get('name')
        dict_file = request.files.get('file')
        # suffix = os.path.splitext(file_name)[-1]
        file_suffix_vf(dict_file.filename, suffix)
        uuid = get_short_uuid()
        try:
            # 保存字典文件
            txt_path = BasePathConfig.upload_path+'dict_files/%s%s' % (uuid, suffix)
            if os.path.exists(BasePathConfig.upload_path+'dict_files') == 0:
                os.makedirs(BasePathConfig.upload_path+'dict_files')
            dict_file.save(txt_path)
            # mysql记录
            mysql_obj.insert_one(name, uuid, business_uuid)
            mysql_obj.db_commit()
            # 存入redis
            word_dict = txt_to_dict(txt_path)
            redis_obj = RedisBaseOP()
            redis_obj.store_hash('words_dict1', uuid, word_dict)
        except Exception as e:
            status_code = '31001'
            logging.error('%s:%s' % (status_code, e))
            raise InvalidUsage(status_code, error_dict.get(status_code))
    # 删除
    if request.args.get('del'):
        uuid = request.args.get('uuid')
        mysql_obj.delete_one(uuid)
        mysql_obj.db_commit()
        redis_obj = RedisBaseOP()
        redis_obj.del_hash('words_dict1', uuid)
        txt_path = BasePathConfig.upload_path + 'dict_files/%s%s' % (uuid, suffix)
        if os.path.exists(txt_path):
            os.remove(txt_path)
    # 列表
    data = mysql_obj.select_some(business_uuid)
    mysql_obj.db_close()
    context = {
        'data': data,
        'table_name': 'words_dict1',
        'table_cols': table_cols_show['words_dict1'],
        'business_uuid': business_uuid
    }
    return render_template('business_admin.html', **context)


@admin_blue.route('/model_files/<business_uuid>', methods=['GET', 'POST', 'PUT'])
def model_files_admin(business_uuid):
    """模型文件管理
    :return: 模型文件列表
    """
    db_name = MysqlConfig.db_name
    mysql_obj = ModelFileSql(db_name, 'model_files')
    # 添加任务
    if request.method == 'POST':
        suffix = '.zip'
        r_form = request.form
        name = r_form.get('name')
        dict_file = request.files.get('file')
        # suffix = os.path.splitext(file_name)[-1]
        file_suffix_vf(dict_file.filename, suffix)
        uuid = get_short_uuid()
        try:
            # 保存字典文件
            model_path = BasePathConfig.upload_path+'model_files/%s%s' % (uuid, suffix)
            if os.path.exists(BasePathConfig.upload_path+'model_files') == 0:
                os.makedirs(BasePathConfig.upload_path+'model_files')
            dict_file.save(model_path)
            with zipfile.ZipFile(model_path, 'r') as f:
                for fn in f.namelist():
                    f.extract(fn, path=BasePathConfig.upload_path+'model_files/%s/' % uuid)
            os.remove(model_path)
            # mysql记录
            mysql_obj.insert_one(name, uuid, business_uuid)
            mysql_obj.db_commit()
        except Exception as e:
            status_code = '31001'
            logging.error('%s:%s' % (status_code, e))
            raise InvalidUsage(status_code, error_dict.get(status_code))
    # 删除
    if request.args.get('del'):
        suffix = '.bin'
        uuid = request.args.get('uuid')
        # mysql中删除
        mysql_obj.delete_one(uuid)
        mysql_obj.db_commit()
        # 文件删除
        model_path = BasePathConfig.upload_path + 'model_files/%s' % uuid
        if os.path.exists(model_path):
            rmtree(path=model_path)

    # 列表
    data = mysql_obj.select_some(business_uuid)
    mysql_obj.db_close()
    context = {
        'data': data,
        'table_name': 'model_files',
        'table_cols': table_cols_show['model_files'],
        'business_uuid': business_uuid
    }
    return render_template('business_admin.html', **context)


@admin_blue.route('/module/<uuid>')
def module_download(uuid):
    """模型文件下载
    :return:
    """
    module_dict = {"modelId": {}}
    # 业务表相关信息
    db_name = MysqlConfig.db_name
    mysql_obj = BusinessSql(db_name, 'business')
    res = mysql_obj.select_one(uuid)
    mysql_obj.db_close()
    module_dict['businessType'] = res['name']
    module_dict['modelType'] = res['function_type']
    module_dict['algorithmType'] = res['algorithm_type']
    module_dict['currentVersion'] = res['version']
    exe_url = "http://"+ProjectConfig.host+":"+ProjectConfig.port+model_type_api[res['function_type']]
    module_dict['exeUrl'] = exe_url
    # 字典表uuid
    mysql_obj = WordsDictSql(db_name, 'words_dict1')
    words_dict = mysql_obj.select_some(uuid)
    mysql_obj.db_close()
    for word_dict in words_dict:
        if word_dict['name'] == '实例':
            module_dict['modelId']['user_ner_dict_id'] = word_dict['uuid']
        elif word_dict['name'] == '分词':
            module_dict['modelId']['user_seg_dict_id'] = word_dict['uuid']
        elif word_dict['name'] == '概念':
            module_dict['modelId']['entity_concept_dict_id'] = word_dict['uuid']

        elif word_dict['name'] == '正则表达式':
            module_dict['modelId']['regex_dict_id'] = word_dict['uuid']
        elif word_dict['name'] == '分段标题':
            module_dict['modelId']['split_paragraph_dict_id'] = word_dict['uuid']

        elif word_dict['name'] == '分类模型':
            module_dict['modelId']['classify_bert_model_id'] = word_dict['uuid']
        elif word_dict['name'] == '分类类别':
            module_dict['modelId']['classify_concept_id'] = word_dict['uuid']

    mysql_obj = ModelFileSql(db_name, 'model_files')
    model_files = mysql_obj.select_some(uuid)
    mysql_obj.db_close()
    for model_file in model_files:
        if model_file['name'] == 'ner模型':
            module_dict['modelId']['lstm_crf_wlf_model_id'] = model_file['uuid']
    json_str = json.dumps(module_dict, ensure_ascii=False)
    aes_encrypt = AESEncrypt()
    encrypt_json = aes_encrypt.encrypt(json_str)
    response = make_response(encrypt_json)
    response.headers['Content-Type'] = 'application/json'
    response.headers['Content-Disposition'] = 'attachment; filename=%s' % uuid+'.model'
    return response


@admin_blue.route('/aes/<is_encrypt>', methods=['GET', 'POST'])
def aes_encrypt_de(is_encrypt):
    if request.method == 'POST':
        raw_file = request.files.get('file')
        content = raw_file.stream.read().decode()
        aes_encrypt = AESEncrypt()
        if is_encrypt == '1':
            file_suffix_vf(raw_file.filename, '.txt')
            res = aes_encrypt.encrypt(content)
            filename = 'aes.model'
        else:
            file_suffix_vf(raw_file.filename, '.model')
            res = aes_encrypt.decrypt(content)
            filename = 'aes.txt'
        response = make_response(res)
        response.headers['Content-Type'] = 'application/json'
        response.headers['Content-Disposition'] = 'attachment; filename=%s' % filename
        return response
    return render_template('aes_encrypt.html')
