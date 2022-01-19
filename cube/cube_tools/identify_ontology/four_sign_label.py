#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import pymongo
import pandas as pd
import re
from config import BasePathConfig, FastDfsConfig
from cube.database.fast_dfs.dfs_base_func import FastDfsBase
from cube.database.mongo.base_func import MongoDBOP


class FourSignLabel(object):

    def __init__(self, date_label, ontology_label):
        # mongo
        self.conn = pymongo.MongoClient("mongodb://admin:Bmzt2016_admin@10.0.46.53:27017/")["data_db_govern"]
        self.data = self.conn[date_label]
        # self.data = self.conn['COJT_ConceptCO_data_test-01-09-001']
        self.fast_obj = FastDfsBase(FastDfsConfig.host, FastDfsConfig.port)
        self.label = self.conn[ontology_label]
        # self.label = self.conn['COJT_10_1_Project_1_0_label']
        # self.fast_obj = FastDfsBase(FastDfsConfig.host, FastDfsConfig.port)

    def word_to_excel(self):
        # 写入excel的列表     {路径号：label_id   对象：label_object+partSpeech   标签：data_insert_context:Normal_pd}
        excel_list = []
        # 查标签集合
        res_label = self.label.find()
        for label_dict in res_label:
            # {'_id': ObjectId('61dd6d3804cb8b24a077cac8'), 'objectRowId': 178524, 'property': ['设计.设计', '完井.报告'], 'partSpeech': 'o_', 'object': '资料'}
            # print(row_dict)
            match_dict = {}
            # for match_item in row_dict['property']:
            match_dict[label_dict['object']] = label_dict['property']
            # 查数据集合
            res_data = self.data.find()
            for data_dict in res_data:
                if set(data_dict['insert_context']).issubset(set(label_dict['property'])):
                    excel_dict = {}
                    # print(data_dict['insert_context'])
                    # print(set(label_dict['property']))
                    excel_dict['路径号'] = label_dict['_id']
                    excel_dict['对象'] = str(label_dict['object']) + str(label_dict['partSpeech'])
                    ex_label_data = ''
                    for item in label_dict['property']:
                        my_dict = {}
                        # print(item)
                        a = self.get_phrase_from_sentence(data_dict['s_context']['Normal'])
                        my_dict[item] = a.get(item)
                        ex_label_data += str(my_dict)
                    excel_dict['标签'] = ex_label_data
                    excel_list.append(excel_dict)

        pf = pd.DataFrame(excel_list)
        order = ['路径号', '对象', '标签']
        pf = pf[order]
        columns_map = {'路径号': '路径号', '对象': '对象', '标签': '标签'}
        pf.rename(columns=columns_map, inplace=True)
        store_path = BasePathConfig.upload_path
        file_path = pd.ExcelWriter(store_path + 'res_label.xlsx')
        pf.to_excel(file_path, encoding='utf-8', index=False)
        file_path.save()
        res = self.fast_obj.upload_filename(store_path + 'res_label.xlsx')
        # print(res)
        return res

    def get_phrase_from_sentence(self, text):
        sentences = text.split('/fh')
        pp_list = []
        pd_list = []
        for item in sentences:
            lem_a = sentences.index(item)
            if (lem_a % 2) == 0:
                pp_list.append(item)
                lem_a = lem_a + 1
            else:
                pd_list.append(item)
                lem_a = lem_a + 1
        # print(pp_list)
        # print(pd_list)
        words_dict = {}
        for i in pp_list:
            pattern = re.compile(u'[^\u4e00-\u9fa5]')
            line = re.sub(pattern, '', i)
            # print(line)
            # print(pp_list.index(i))
            if pp_list.index(i) < len(pp_list) - 1:
                data = pd_list[pp_list.index(i)].split('./')
                # print(data)
                words_dict[line] = data[0]
            else:
                break
        # print(words_dict)
        return words_dict


if __name__ == '__main__':
    handler = FourSignLabel()
    handler.word_to_excel()
    # handler.get_phrase_from_sentence("井位./pp.+.||井口.%坐标./pp.+.||m./pd.||横坐标./pp.||--./pp.||，./fh.||20627178.19./pd，./fh.||井位./pp.+.||井口.%坐标./pp.+.||m./pd.||纵坐标./pp.||--./pp.||，./fh.||4144335.65./pd，./fh.||")