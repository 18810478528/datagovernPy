#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import docx
import itertools
import re
import xlwt
import pandas as pd
from docx import Document
from config import BasePathConfig, FastDfsConfig
from cube.database.fast_dfs.dfs_base_func import FastDfsBase
from cube.database.mongo.base_func import MongoDBOP


class IndexLabel(object):

    def __init__(self, file_path):
        # mongo
        mongo_obj = MongoDBOP()
        # self.identifying_collection_name = ontology_label+'_para_data'
        # fast_dfs
        self.fast_obj = FastDfsBase(FastDfsConfig.host, FastDfsConfig.port)
        # 文件输入
        self.file_path = file_path

    def read_label(self):
        # 标签标引
        result_list = []
        document = Document(self.file_path)
        for para in document.paragraphs:
            # 获取每句话的标识
            result_data_source = re.findall(".*【(.*)】.*", para.text)
            # 有标识的获取pd
            res_dict = {}
            # result_data = re.findall(".*\|\|(.*)./pd.*", para.text)
            result_data = para.text.split('||')
            for source in result_data_source:
                res_dict['基本信息'] = ''
                if '（' in source:
                    res_dict['数据元'] = source.split('（')[0]
                    # print(source.split('（'))
                    res_dict['数据'] = source.split('（')[-1]
                else:
                    res_dict['数据元'] = source
                # if source:
                    # print(result_data)
                    for data in result_data:
                        if source in data:
                            subscript_source = result_data.index(data)
                            # print(subscript_source)
                        if './pd' in data:
                            subscript_data = result_data.index(data)
                            if abs(subscript_source-subscript_data) <= 3:
                                # print(subscript_source)
                                # print(subscript_data)
                                # print(abs(subscript_source-subscript_data))
                                res_dict['数据'] = result_data[subscript_data]
                                if '】' in data:
                                    # print(data)
                                    # print(data.split('】')[-1])
                                    res_dict['数据'] = data.split('】')[-1]
                                elif data == './pd，./fh.':
                                    res_dict['数据'] = ''


                        # else:
                        #     res_dict['数据'] = ''
                # 暂时写死
                res_dict['位置'] = '第二行第一句'
                # 空数据元处理
                if res_dict['数据元'] == '':
                    continue
                else:
                    result_list.append(res_dict)
                #print(res_dict)
            # 第一列特殊处理
            if len(result_list) == 1:
                result_list[0]['基本信息'] = '钻井井史'

        # 写入文件
        #print(result_list)
        res = pd.DataFrame(result_list)
        order = ['基本信息', '数据元', '数据', '位置']
        res = res[order]
        columns_map = {'基本信息': '基本信息', '数据元': '数据元', '数据': '数据', '位置': '位置'}
        res.rename(columns=columns_map, inplace=True)
        # store_path = BasePathConfig.upload_path
        # file_path = pd.ExcelWriter(store_path + 'res.xlsx')
        store_path = BasePathConfig.upload_path
        res_path = pd.ExcelWriter(store_path)
        res.to_excel(res_path, encoding='utf-8', index=False)
        res_path.save()
        res = self.fast_obj.upload_filename(store_path + 'res.xlsx')
        return res


if __name__ == '__main__':
    handler = IndexLabel()
    handler.read_label()
