#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import datetime
from cube.database.mongo.base_func import MongoDBOP


class NewWordsSupplementCO(object):
    """新词补充本体
    """

    def __init__(self):
        self.mongo_obj = MongoDBOP()
        self.collection_two = self.mongo_obj.db['new_two_words']
        self.collection_three = self.mongo_obj.db['new_three_words']
        self.collection_four = self.mongo_obj.db['new_four_words']
        self.collection_five = self.mongo_obj.db['new_five_words']
        self.collection_six = self.mongo_obj.db['new_six_words']
        self.collection_seven = self.mongo_obj.db['new_seven_words']
        self.collection_eight = self.mongo_obj.db['new_eight_words']

    def new_words_supplement(self, co_uuid):
        # 读所有库得词  加入新的库
        mongo_obj = MongoDBOP()
        collection_new = mongo_obj.db[co_uuid]
        result = []
        for item in self.collection_two.find():
            result.append(item)
        for item in self.collection_three.find():
            result.append(item)
        for item in self.collection_four.find():
            result.append(item)
        for item in self.collection_five.find():
            result.append(item)
        for item in self.collection_six.find():
            result.append(item)
        for item in self.collection_seven.find():
            result.append(item)
        for item in self.collection_eight.find():
            result.append(item)
        # 加入本体库
        my_ontology = []
        for item in result:
            my_dict = {'rowID': 300000 + result.index(item), 'concept': item['概念'], 'coding': '', 'co_type': item['类型'],
                       'category': '', 'part_speech': '', 'importance': '', 'frequency': '', 'synonym': '', 'near': '',
                       'inherit': '', 'antonym': '', 'range': '', 'condition': '', 'constraint': '', 'feature': '',
                       'expression': '', 'explain': '', 'source': '', 'source_code': '', 'verilog': '',
                       'special': item['专用'], 'type_code': item['代码'], 'update_time': datetime.datetime.now()}
            my_ontology.append(my_dict)
        collection_new.insert_many(my_ontology)

