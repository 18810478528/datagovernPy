#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import re
import pandas as pd
from docx import Document
from config import BasePathConfig, FastDfsConfig
from cube.database.fast_dfs.dfs_base_func import FastDfsBase


class IndexLabel(object):

    def __init__(self, file_path):
        # fast_dfs
        self.fast_obj = FastDfsBase(FastDfsConfig.host, FastDfsConfig.port)
        # 文件输入
        self.file_path = file_path
        # self.file_path = self.fast_obj.download_file(file_path)


    def read_label(self):
        # 标签标引
        result_list = []
        document = Document(self.file_path)
        for para in document.paragraphs:
            # 获取每句话的标识
            result_data_source = re.findall(".*【(.*)】.*", para.text)
            # 有标识的获取pd
            res_dict = {}
            result_data = para.text.split('||')
            for source in result_data_source:
                # 获取有标识的数据源
                res_dict['基本信息'] = ''
                if '（' in source:
                    res_dict['数据元'] = source.split('（')[0]
                    # print(source.split('（'))
                    res_dict['数据'] = source.split('（')[-1]
                else:
                    res_dict['数据元'] = source
                # 没有标识的数据源  获取数据
                for data in result_data:
                    if source in data:
                        subscript_source = result_data.index(data)
                    if './pd' in data:
                        subscript_data = result_data.index(data)
                        if abs(subscript_source-subscript_data) <= 3:
                            res_dict['数据'] = result_data[subscript_data].split('./')[0]
                            if '】' in data:
                                res_dict['数据'] = data.split('】')[-1]
                                print(data)
                            elif data == './pd，./fh.':
                                res_dict['数据'] = ''

                # 暂时写死
                res_dict['位置'] = '第二行第一句'
                # 空数据元处理
                if res_dict['数据元'] == '':
                    continue
                else:
                    result_list.append(res_dict)
            # 第一列特殊处理
            if len(result_list) == 1:
                result_list[0]['基本信息'] = '钻井井史'

        # 写入文件
        res = pd.DataFrame(result_list)
        order = ['基本信息', '数据元', '数据', '位置']
        res = res[order]
        columns_map = {'基本信息': '基本信息', '数据元': '数据元', '数据': '数据', '位置': '位置'}
        res.rename(columns=columns_map, inplace=True)
        store_path = BasePathConfig.upload_path
        file_path = 'res666.csv'
        res.to_csv(file_path, encoding='utf-8-sig', index=False)
        res_path = self.fast_obj.upload_filename(file_path)
        return res_path


if __name__ == '__main__':
    handler = IndexLabel('标识标注.docx')
    # fast_obj = FastDfsBase(FastDfsConfig.host, FastDfsConfig.port)
    # res = fast_obj.upload_filename('标识标注.docx')
    # print(res)
    handler.read_label()
