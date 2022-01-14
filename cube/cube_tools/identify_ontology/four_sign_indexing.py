 #!/usr/bin/env python3
# -*- coding: utf-8 -*-
import pymongo
import pandas as pd
import re
from config import BasePathConfig, FastDfsConfig
from cube.database.fast_dfs.dfs_base_func import FastDfsBase
from cube.database.mongo.base_func import MongoDBOP


class FourSignIndexing(object):

    def __init__(self, date_label, ontology_label):
        # mongo
        self.conn = pymongo.MongoClient("mongodb://admin:Bmzt2016_admin@10.0.46.53:27017/")["data_db_govern"]
        self.db = self.conn[date_label]
        # self.db = self.conn['COJT_ConceptCO_data_test-01-09-001']
        self.db1 = self.conn[ontology_label]
        # self.db1 = self.conn['COZJ_9_7_Project_1_1_tagging']
        self.fast_obj = FastDfsBase(FastDfsConfig.host, FastDfsConfig.port)

    def word_to_excel(self):
        result_list = []
        for item in self.db.find():
            db1_list = []
            #第一步 直接 构造名称 去标注集合模糊匹配  局部构造名称------------------------------------------------------------
            graphdata = ''
            for i in item['insert_context']:
                db1_list.append(i)
                if graphdata == '':
                    graphdata = graphdata + i
                else:
                    graphdata = graphdata + '.' + i
            # print(graphdata)

            for item1 in self.db1.find({"paramName": {"$regex": graphdata}}):
                result = {}
                if item1:
                    result['ID'] = item['_id']
                    result['概念'] = graphdata
                    pattern = re.compile(u'[^\u4e00-\u9fa5]')
                    line = re.sub(pattern, '', graphdata)
                    text = item['s_context']['Normal']
                    # print(text)
                    for key in self.get_phrase_from_sentence(text).keys():
                        if key == line:
                            result['指引'] = item1['dataMeta1'] + self.get_phrase_from_sentence(text)[key]
                    result['路径'] = str(item['s_context'])
                result_list.append(result)
                break
            else:
                # print('列表反向 重新匹配')
                # print(item['insert_context'])
                graphdata1 = ''
                for i in item['insert_context'][::-1]:
                    db2_list = []
                    # 第一步 直接 构造名称 去标注集合模糊匹配  局部构造名称------------------------------------------------------------
                    db2_list.append(i)
                    if graphdata1 == '':
                        graphdata1 = graphdata1 + i
                    else:
                        graphdata1 = graphdata1 + '.' + i

                for item1 in self.db1.find({"paramName": {"$regex": graphdata1}}):
                    result = {}
                    if item1:
                        result['ID'] = item['_id']
                        result['概念'] = graphdata1
                        pattern = re.compile(u'[^\u4e00-\u9fa5]')
                        line = re.sub(pattern, '', graphdata1)
                        text = item['s_context']['Normal']
                        #print(text)
                        for key in self.get_phrase_from_sentence(text).keys():
                            if key == line:
                                result['指引'] = item1['dataMeta1'] + self.get_phrase_from_sentence(text)[key]
                        result['路径'] = str(item['s_context'])
                    result_list.append(result)
                    break
        #print(result_list)
        pf = pd.DataFrame(result_list)
        order = ['ID', '概念', '指引', '路径']
        pf = pf[order]
        columns_map = {'ID':'ID', '概念':'概念', '指引':'指引', '路径':'路径'}
        pf.rename(columns=columns_map, inplace=True)
        store_path = BasePathConfig.upload_path
        file_path = pd.ExcelWriter(store_path + 'res.xlsx')
        pf.to_excel(file_path, encoding='utf-8', index=False)
        file_path.save()
        res = self.fast_obj.upload_filename(store_path + 'res.xlsx')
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
            #print(pp_list.index(i))
            if pp_list.index(i) < len(pp_list) - 1:
                data = pd_list[pp_list.index(i)].split('./')
                #print(data)
                words_dict[line] = data[0]
            else:
                break
        # print(words_dict)
        return words_dict
if __name__ == '__main__':
    handler = FourSignIndexing()
    handler.word_to_excel()
