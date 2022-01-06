 #!/usr/bin/env python3
# -*- coding: utf-8 -*-



import re
from io import BytesIO

import docx
import pandas as pd
import pymongo
from docx import Document
import os
from py2neo import Graph,Node

from cube.database.mongo.base_func import MongoDBOP


class FourSign(object):

    def __init__(self, ontology_label, download_file_path):
        self.ontology_label = ontology_label
        # 接收到的文件地址
        self.data_path = download_file_path
        self.data_to_path = download_file_path
        # mongo
        mongo_obj = MongoDBOP()
        self.collection_name = ontology_label+'_para_data'
        self.mongo_collection = mongo_obj.db[self.collection_name]

    # 1找标题title——list 倒叙  加入列表
    def word_to_list(self):
        context_list=[]
        co_concept_list = []
        insert_con_list=[]
        for item in self.mongo_collection.find({}, {"_id": 1, 'rowID': 1, 'title_list': 1, 's_context':1, 'insert_context': 1}):
            #print(item)
            data_dict = {}
            data_dict = item['title_list']

            context_dict=item['s_context']
            context_list.append(context_dict)

            insert_con_dict=item['insert_context']
            insert_con_list.append(insert_con_dict)
            for i in range(len(data_dict)):
                #print(i)
                if i < 1:
                    data_list = []
                    data_contest_list=[]
                    # handing0=========================
                    for j in range(len(data_dict['heading0'])):
                        data_list.append(data_dict['heading0'][i-j-1][0])
                    # handing1==========================
                    for k in range(len(data_dict['heading1'])):
                        # 分两种情况 =================================================================第一种
                        if k==0:
                            data_list.append(data_dict['heading1'][i - k - 1][0])
                            rowID=item['rowID'][0]
                            graphdata = self.get_graphdata(rowID)
                            if graphdata != None:
                                data_list.append(graphdata['n.name'])
                    # insert_context *************************************************************分两种
                        for l in range(len(item['insert_context'])):
                            # ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** *第一种
                            if l == 0:
                                data_contest_list=data_list.copy()
                                data_contest_list.append(item['insert_context'][l])
                                #print(l)
                                co_concept_list.append(data_contest_list)
                            # ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** ** *第一种
                            else:
                                data_contest_list = data_list.copy()
                                # data_contest_list.remove(data_contest_list[len(data_contest_list)-1])
                                data_contest_list.append(item['insert_context'][l])
                                co_concept_list.append(data_contest_list)

        new_words = []
        for item in co_concept_list:
            if new_words.__contains__(item):
                continue
            else:
                new_words.append(item)
        data = pd.read_excel(self.data_path, usecols=['data', 'para', 'sign'],engine='openpyxl')
        for index, row in data.iterrows():
            onepoint = row['data']
            # print(onepoint)
        out_list=[]
        out_dict={}
        num=0
        head_list = []
        document = docx.Document()
        for keys in new_words:
            # print('\n')
            num=num+1
            print(keys)
            # onepoint=''
            sign_node = ''
            for index, row in data.iterrows():
                onepoint = row['data']
                # print(onepoint)
                lead_node=row['para']
                sign_node=row['sign']
                # print(keys)
                # for key1 in keys:
                #     print(onepoint)
                    # for key in onepoint:
                # for num in range(len(keys), 0, -1):
                # re_str = '.*?'.join(keys[:num])
                re_str = '.*?'.join(keys[:len(keys)])
                s_context_list = re.search(re_str, onepoint)
                print(s_context_list)
                if s_context_list is not None:
                    out_list.append(s_context_list)
                    out_dict[s_context_list]=sign_node
                if s_context_list:
                   break
            #     print("===================*************************************=====================")
            #     print("识别出的 --==============pp")
            #     print(keys)
            #     print("数据元=======")
            #     print(onepoint)
            #     if len(out_list)>0:
            #         print("匹配到的结果================================================================")
            # print(out_list)
            #文中的具体位置-----------------------------------------
            elem_text = '【%s】' % sign_node
            for text_style, text in context_list[num-1].items():
                if text_style == 'Normal':
                    for para in insert_con_list[num-1]:
                        text = text.replace(para + './pp.||', para + './pp.||' + elem_text)
                    document.add_paragraph(text)
                elif text not in head_list:
                    p = document.add_paragraph('')
                    p.add_run(text, style=text_style + ' Char')
                    head_list.append(text)
        document.save(self.data_to_path)




if __name__ == '__main__':
    handler = FourSign()
    handler.word_to_list()