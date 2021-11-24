import re

import pandas as pd
from py2neo import Graph

from config import GraphDBConfig
from cube.database.mongo.base_func import MongoDBOP
from cube.utils.para import co_head


class COSupplementPartSpeech(object):
    """补充概念本体
    """
    @staticmethod
    def judge_is_feature(paths, cx_dict):
        """判断是特征还是属性
        :param paths:
        :param cx_dict:
        :return:
        """
        for path in paths:
            for node in path['path']:
                name = node['name']
                cx = cx_dict.get(name, None)
                if cx is None:
                    continue
                if cx == '活动类':
                    return 1
        return 0

    @staticmethod
    def judge_is_relation(is_feature, paths, cx_dict):
        """判断是否是关联特征或属性
        :param is_feature:
        :param paths:
        :param cx_dict:
        :return:
        """
        find_cx = '活动类' if is_feature else '对象类'
        relation_res = '关联特征' if find_cx == '活动类' else '关联属性'
        feature_res = '特征' if find_cx == '活动类' else '属性'
        words, pre_words = [], []
        for path in paths:
            for node in path['path']:
                name = node['name']
                cx = cx_dict.get(name, None)
                if cx is None:
                    continue
                if cx == find_cx:
                    words.append(name)
            # 如果两条路径里有不同的活动或对象，则视为有关联
            if len(words) >= len(pre_words) and (set(words) > set(pre_words)) == 0:
                return relation_res
            elif len(pre_words) > len(words) and (set(pre_words) > set(words)) == 0:
                return relation_res
            # 让包含元素更多的和下一个路径比较
            elif len(words) > len(pre_words):
                pre_words = words
            words = []
        return feature_res

    def supplement_part_of_speech(self, co_label_name):
        """补充词性
        :param co_label_name:
        :return:
        """
        mongo_obj = MongoDBOP()
        data = mongo_obj.get_to_dataframe(co_label_name, co_head)
        # 词性字典
        cx_dict = data.set_index(['概念'])['类型'].to_dict()
        graph = Graph(GraphDBConfig.url, name=GraphDBConfig.db, auth=GraphDBConfig.auth)
        for index, row in data.iterrows():
            if pd.isna(row['类别']) == 0:
                continue
            if row['类型'] == '参数类':
                row_id, name = row['ID'], row['概念']
                cql = "MATCH p=((s{{oType:'{0}'}})<-[*]-(e{{oType:'{0}', rowID:'{1}', name:'{2}'}})) " \
                      "WITH *, nodes(p) AS path RETURN path".format('COJT', row_id, name)
                paths = graph.run(cql).data()
                is_feature = self.judge_is_feature(paths, cx_dict)
                feature_res = self.judge_is_relation(is_feature, paths, cx_dict)
                data.loc[index, '词性'] = feature_res
        mongo_obj.insert_dataframe(co_label_name, data)


class COSupplementOther(object):
    """补充概念本体重度、频度
    """
    @staticmethod
    def supplement_importance(co_label_name):
        """补充重度
        :param co_label_name:
        :return:
        """
        mongo_obj = MongoDBOP()
        data = mongo_obj.get_to_dataframe(co_label_name, co_head)
        for index, row in data.iterrows():
            if pd.isna(row['重要度']) == 0:
                continue
            if (row['词性'] in ['关联属性', '关联特征']) or row['类型'] == '标识信息':
                data.loc[index, '重要度'] = 'M'
        mongo_obj = MongoDBOP()
        mongo_obj.insert_dataframe(co_label_name, data)

    @staticmethod
    def supplement_frequency(co_label_name):
        """补充频度
        :param co_label_name:
        :return:
        """
        frequency_mark = 'n'
        # 概念有时间、空间含义的
        mongo_obj = MongoDBOP()
        data = mongo_obj.get_to_dataframe(co_label_name, co_head)
        screening_conditions = data['概念'].str.contains('日期|时间|年|月|日|.时.')
        data.loc[screening_conditions, '频度'] = frequency_mark
        screening_conditions = data['概念'].str.contains('深')
        data.loc[screening_conditions, '频度'] = frequency_mark
        # 有时间、空间含义的概念的父级
        graph = Graph(GraphDBConfig.url, name=GraphDBConfig.db, auth=GraphDBConfig.auth)
        row_id_list = []
        pattern = re.compile(r'日期|时间|年|月|日|深|\.时\.')
        for index, row in data.iterrows():
            if pattern.search(row['概念']) is None:
                continue
            row_id, name = row['ID'], row['概念']
            cql = "MATCH (s{{oType:'{0}', hType:'Concept', rowID:'{1}', name:'{2}'}})" \
                  "-[r]->(e{{oType:'{0}', hType:'Concept'}})  " \
                  "WITH toInteger(e.rowID) AS rowID " \
                  "RETURN collect(rowID) as res".format('COJT', row_id, name)
            res = graph.run(cql).data()
            if res:
                row_id_list.extend(res[0]['res'])
        data.loc[data['ID'].isin(row_id_list), '频度'] = frequency_mark
        mongo_obj = MongoDBOP()
        mongo_obj.insert_dataframe(co_label_name, data)
