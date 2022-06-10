from concurrent.futures import ThreadPoolExecutor, as_completed

import pandas as pd
import numpy as np

from cube.database.mongo.base_func import MongoDBOP
from cube.database.neo4j.base_func import GraPhBase
from cube.database.redis.base_func import RedisBaseOP
from cube.utils.para import co_branch_split


class CreateCOGraPhBase(GraPhBase):
    """概念本体入图库基类
    """
    def __init__(self, co_label_name):
        super().__init__(co_label_name)
        self.co_label_name = co_label_name
        self.mongo_obj = MongoDBOP()
        self.cols = {'ConceptCO': 'concept', 'ConditionCO': 'condition', 'RangeCO': 'range',
                     'ConstraintCO': 'constraint', 'FeaturesCO': 'feature'}

    @staticmethod
    def split_col_data(data, col_name):
        """切分该列数据
        data： dataframe
        col_name: 列名
        :return:
        """
        data.loc[:, col_name] = data[col_name].str.split(co_branch_split)
        data = data.dropna(axis=0, subset=[col_name])
        res = pd.DataFrame({'rowID': data.rowID.repeat(data[col_name].str.len()),
                            col_name: np.concatenate(data[col_name].values)})
        res = res.to_dict('records')
        return res

    def col_create_node(self, data, col):
        """每列创建节点
        :param data: 该列数据
        :param col:  ConceptCO...
        :return:
        """
        col_name = self.cols[col]
        data = self.split_col_data(data, col_name)
        co_cypher = "UNWIND $data AS row " \
                    "WITH row WHERE row.{0} IS NOT NULL and row.{0} <> '' " \
                    "MERGE (c:{1}:{2}{{rowID: row.rowID, name: row.{0}}}) " \
                    "ON CREATE SET c.label='{2}'".format(col_name, self.co_label_name, col)
        self.graph.run(co_cypher, data=data)

    def col_create_relationship(self, col):
        """每列与核心词的关系
        :param col:
        :return:
        """
        if col in ['ConditionCO', 'RangeCO']:
            direction1, direction2 = '-', '->'
        else:
            direction1, direction2 = '<-', '-'
        upper_col = col.upper()
        cql = "MATCH (n:{0}:ConceptCO) " \
              "MATCH (a:{0}:{1}) WHERE a.rowID=n.rowID " \
              "MERGE (n){2}[:{4}]{3}(a)".format(self.co_label_name, col, direction1, direction2, upper_col)
        self.graph.run(cql)


class CreateCOGraPh(CreateCOGraPhBase):
    """概念本体入图库
    """
    def create_node_main(self):
        """创建节点主函数
        """
        data = self.mongo_obj.get_to_dataframe(self.co_label_name, ['rowID', 'concept', 'condition', 'range', 'constraint', 'feature'])
        data.replace('\\', "\\\\", regex=False, inplace=True)
        with ThreadPoolExecutor(max_workers=5) as t:
            obj_list = []
            for col, col_name in self.cols.items():
                co_data = data[['rowID', col_name]]
                obj = t.submit(self.col_create_node, co_data, col)
                obj_list.append(obj)
            for future in as_completed(obj_list):
                future.result()

    def col_create_relationship_main(self):
        """创建每行关系
        :return:
        """
        for col in self.cols:
            if col == 'ConceptCO':
                continue
            self.col_create_relationship(col)

    def create_inherit_relationship(self):
        """ 创建本体间关系
        :return:
        """
        data = self.mongo_obj.get_to_dataframe(self.co_label_name, ['rowID', 'inherit'])
        data.replace('\\', "\\\\", regex=False, inplace=True)
        data = self.split_col_data(data, 'inherit')
        cql = "UNWIND $data AS row " \
              "WITH row WHERE row.inherit IS NOT NULL " \
              "MATCH (s:{0}:ConceptCO{{rowID: row.rowID}}) " \
              "MATCH (f:{0}:ConceptCO{{name: row.inherit}}) " \
              "MERGE (s)-[:INHERIT]->(f)".format(self.co_label_name)
        self.graph.run(cql, data=data)

    def create_co_graph(self, create_type):
        """创建概念图谱
        :param: create_type: 创建节点 or 关系
        :return:
        """
        if 'node' in create_type:
            # 删除节点
            self.delete_graph()
            # 创建索引
            self.create_index('rowID', 'name')
            # 创建节点
            self.create_node_main()
        if 'relationship' in create_type:
            # 创建行关系
            self.col_create_relationship_main()
            # 创建本体间关系
            self.create_inherit_relationship()


class CreateCOGraPhAttribute(object):
    """创建概念图谱属性
    """
    def __init__(self, co_label_name):
        self.co_label_name = co_label_name
        self.graph_obj = GraPhBase(self.co_label_name)
        self.mongo_obj = MongoDBOP()

    def get_all_name_type_code(self):
        """获取所有概念及其属性
        :return:
        """
        """获取概念对应属性
        :return:
        """
        data = self.mongo_obj.get_to_dataframe(self.co_label_name, ['concept', 'condition', 'range', 'constraint', 'feature'])
        # 获取所有概念为一列
        name_data = pd.concat([data['concept'], data['condition'], data['range'], data['constraint'], data['feature']])
        name_data.drop_duplicates(inplace=True)
        # 概念列用；分割
        data = pd.DataFrame()
        data.loc[:, 'temporary'] = np.array([1 for i in range(len(name_data))])
        data.loc[:, 'name'] = name_data.values
        data.loc[:, 'name'] = data['name'].str.split(co_branch_split)
        data.dropna(axis=0, subset=['name'], inplace=True)
        data = pd.DataFrame({'temporary': data.temporary.repeat(data['name'].str.len()),
                             'name': np.concatenate(data['name'].values)})
        data.drop_duplicates(subset=['name'], inplace=True)
        data.dropna(axis=0, subset=['name'], inplace=True)
        # 获取概念属性列
        words_tool = RedisBaseOP()
        words_dict = words_tool.get_hash('words_dict', 'base_words')
        combine_words_dict = words_tool.get_hash('words_dict', 'combine_words')
        data.loc[:, 'attribute'] = data.name.apply(self.get_name_type_code,
                                                   words_dict=words_dict, combine_words_dict=combine_words_dict)
        data = data[['name', 'attribute']]
        data.replace('\\', "\\\\", regex=False, inplace=True)
        return data.to_dict('records')

    @staticmethod
    def get_name_type_code(word, words_dict, combine_words_dict):
        new_word = word.replace('.', '')
        type_code = words_dict.get(new_word, None) if len(new_word) <= 3 else combine_words_dict.get(new_word, None)
        if type_code is None:
            new_word = word.split('.')[-1]
            type_code = words_dict.get(new_word, '')
        return type_code

    def get_all_name_attribute(self, attribute):
        """获取所有概念及其属性
        :return:
        """
        """获取概念对应属性
        :return:
        """
        data = self.mongo_obj.get_to_dataframe(self.co_label_name, ['concept', attribute])
        data.rename(columns={"concept": 'name', attribute: 'attribute'}, inplace=True)
        data.dropna(axis=0, subset=['name'], inplace=True)
        data['attribute'].replace('', np.nan, inplace=True)
        data.dropna(axis=0, subset=['attribute'], inplace=True)
        # data.to_csv('test.csv', index=False, encoding='utf8')
        data.drop_duplicates(subset=['name'], inplace=True)
        data.replace('\\', "\\\\", regex=False, inplace=True)
        return data.to_dict('records')

    def create_node_attribute(self, attribute):
        """节点添加属性
        :return:
        """
        if attribute == 'type_code':
            data = self.get_all_name_type_code()
            co_cypher = "UNWIND $data AS row " \
                        "WITH row WHERE row.name IS NOT NULL and row.name <> '' " \
                        "MATCH (c:{0}{{name: row.name}}) " \
                        "SET c.typeCode=row.attribute".format(self.co_label_name)
        else:
            data = self.get_all_name_attribute(attribute)
            co_cypher = "UNWIND $data AS row " \
                        "WITH row WHERE row.name IS NOT NULL and row.name <> '' " \
                        "MATCH (c:{0}{{name: row.name}}) " \
                        "SET c.{1}=row.attribute".format(self.co_label_name, attribute)
        self.graph_obj.graph.run(co_cypher, data=data)

    def create_attribute_main(self):
        """图谱添加属性主函数
        :return:
        """
        attr_list = ["sort_number", 'type_code', 'category', 'part_speech']
        # with ThreadPoolExecutor(max_workers=len(attr_list)) as t:
        #     obj_list = []
        #     for attribute in attr_list:
        #         obj = t.submit(self.create_node_attribute, attribute)
        #         obj_list.append(obj)
        #     for future in as_completed(obj_list):
        #         future.result()
        for attribute in attr_list:
            self.create_node_attribute(attribute)


if __name__ == '__main__':
    c_obj = CreateCOGraPhAttribute('COJT_9_4')
    c_obj.create_attribute_main()

