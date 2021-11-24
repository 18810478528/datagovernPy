from py2neo import Graph

from config import GraphDBConfig, FastDfsConfig
from cube.database.fast_dfs.dfs_base_func import FastDfsBase
from cube.database.mongo.base_func import MongoDBOP
from cube.utils.para import co_head


class GetSubset(object):
    """获取某节点所有相关本体
    """
    def __init__(self, db_name, co_label_name):
        self.co_label_name = co_label_name
        self.graph = Graph(GraphDBConfig.url, name=db_name, auth=GraphDBConfig.auth)

    def get_node_all_related(self, node_name):
        """获取该节点的子节点和父节点
        :param node_name:
        :return:
        """
        # 子节点
        cql = "MATCH p = ((c:{1}{{name:'{0}'}})<-[*]-(a:{1})) " \
              "WITH *, nodes(p) AS res " \
              "UNWIND res AS node " \
              "RETURN collect(node.rowID) as rowID".format(node_name, self.co_label_name)
        row_id_list = self.graph.run(cql).data()
        id_list_sons = [int(i) for i in row_id_list[0]['rowID']]
        # 父节点
        cql = "MATCH p = ((c:{1}{{name:'{0}'}})-[*]->(a:{1})) " \
              "WITH *, nodes(p) AS res " \
              "UNWIND res AS node " \
              "RETURN collect(node.rowID) as rowID".format(node_name, self.co_label_name)
        row_id_list = self.graph.run(cql).data()
        id_list_f = [int(i) for i in row_id_list[0]['rowID']]
        id_list = id_list_f+id_list_sons
        mongo_obj = MongoDBOP()
        data = mongo_obj.get_to_dataframe(self.co_label_name, co_head)
        data = data[data['rowID'].isin(id_list)]
        fast_obj = FastDfsBase(FastDfsConfig.host, FastDfsConfig.port)
        remote_file_id = fast_obj.dataframe_to_fast(data)
        return remote_file_id
