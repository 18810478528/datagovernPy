import numpy as np

from config import FastDfsConfig
from cube.database.fast_dfs.dfs_base_func import FastDfsBase
from cube.database.mongo.base_func import MongoDBOP
from cube.database.neo4j.base_func import GraPhBase
from cube.utils.para import co_head


class GetSubset(GraPhBase):
    """获取某节点所有相关本体
    """
    def __init__(self, co_label_name):
        super().__init__(co_label_name)
        self.co_label_name = co_label_name

    def get_node_all_related_min(self, node_name):
        """获取该节点的子节点和父节点的rowID
        :param node_name:
        :return:
        """
        # 子节点
        id_list_sons = []
        max_num = 8
        for i in range(1, max_num):
            cql = "MATCH p = ((c:{1}{{name:'{0}'}})<-[*{2}]-(a:{1})) " \
                  "RETURN collect(a.rowID) as rowID".format(node_name, self.co_label_name, i)
            row_id_list = self.graph.run(cql).data()
            id_list_res = [i for i in row_id_list[0]['rowID']]
            id_list_sons.extend(id_list_res)
        cql = "MATCH p = ((c:{1}{{name:'{0}'}})<-[*{2}]-(a:{1})) " \
              "RETURN collect(a.name) as name".format(node_name, self.co_label_name, max_num - 1)
        row_id_list = self.graph.run(cql).data()
        id_list_sons_name = []
        for id_list_son_name in row_id_list[0]['name']:
            if id_list_son_name in id_list_sons_name:
                continue
            id_list_sons_name.append(id_list_son_name)
        for id_son_name in id_list_sons_name:
            id_son_name = id_son_name.replace('\\', r'\\')
            cql = "MATCH p = ((c:{1}{{name:'{0}'}})<-[*]-(a:{1})) " \
                  "RETURN collect(a.rowID) as rowID".format(id_son_name, self.co_label_name)
            row_id_list = self.graph.run(cql).data()
            id_list_sons_min = [i for i in row_id_list[0]['rowID']]
            id_list_sons.extend(id_list_sons_min)
        id_list_sons = list(set(id_list_sons))
        # 父节点
        cql = "MATCH p = ((c:{1}{{name:'{0}'}})-[*]->(a:{1})) " \
              "RETURN collect(a.rowID) as rowID".format(node_name, self.co_label_name)
        row_id_list = self.graph.run(cql).data()
        id_list_f = [i for i in row_id_list[0]['rowID']]
        id_list = id_list_f + id_list_sons
        id_list = list(set(id_list))
        return id_list

    def get_node_all_related(self, node_name):
        """获取该节点的子节点和父节点
        :param node_name:
        :return:
        """
        id_list1 = self.get_node_all_related_min(node_name)
        id_list2 = self.get_node_all_related_min('井设计')
        if node_name == '钻井.工程':
            id_list3 = self.get_node_all_related_min('地质.录井')
        else:
            id_list3 = []
        id_list = list(set(id_list1+id_list2+id_list3))
        # 插入
        mongo_obj = MongoDBOP()
        data = mongo_obj.get_to_dataframe(self.co_label_name, co_head)
        data = data[data['rowID'].isin(id_list)]
        del data['update_time']
        fast_obj = FastDfsBase(FastDfsConfig.host, FastDfsConfig.port)
        remote_file_id = fast_obj.dataframe_to_fast(data)
        return remote_file_id

    def get_by_source(self, contain, not_contain):
        """通过来源获取
        :param contain:
        :param not_contain:
        :return:
        """
        mongo_obj = MongoDBOP()
        data = mongo_obj.get_to_dataframe(self.co_label_name, co_head)
        data = data.dropna(axis=0, subset=['source'])
        data1 = data[data['source'].str.contains(contain)]
        data1 = data1.drop(data[data['source'].str.contains(not_contain)].index)
        data1.replace(r'\s|[\r\n]', np.nan, regex=True, inplace=True)
        del data['update_time']
        fast_obj = FastDfsBase(FastDfsConfig.host, FastDfsConfig.port)
        remote_file_id = fast_obj.dataframe_to_fast(data)
        return remote_file_id
