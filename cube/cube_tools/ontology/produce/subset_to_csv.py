from py2neo import Graph
import pandas as pd

from config import GraphDBConfig


class GetSubset(object):
    """获取某节点所有相关本体
    """
    def __init__(self, db_name, ontology_type):
        self.ontology_type = ontology_type
        self.graph = Graph(GraphDBConfig.url, name=db_name, auth=GraphDBConfig.auth)

    def get_node_all_related(self, node_name, raw_path, res_path):
        """获取该节点的子节点和父节点
        :param node_name:
        :param raw_path:
        :param res_path:
        :return:
        """
        # 子节点
        cql = "MATCH p = ((c:{1}{{name:'{0}'}})<-[*]-(a:{1})) " \
              "WITH *, nodes(p) AS res " \
              "UNWIND res AS node " \
              "RETURN collect(node.rowID) as rowID".format(node_name, self.ontology_type)
        row_id_list = self.graph.run(cql).data()
        id_list_sons = [int(i) for i in row_id_list[0]['rowID']]
        # 父节点
        cql = "MATCH p = ((c:{1}{{name:'{0}'}})-[*]->(a:{1})) " \
              "WITH *, nodes(p) AS res " \
              "UNWIND res AS node " \
              "RETURN collect(node.rowID) as rowID".format(node_name, self.ontology_type)
        row_id_list = self.graph.run(cql).data()
        id_list_f = [int(i) for i in row_id_list[0]['rowID']]
        id_list = id_list_f+id_list_sons
        data = pd.read_csv(raw_path, encoding='utf_8_sig')
        data = data[data['ID'].isin(id_list)]
        data.to_csv(res_path, index=False, encoding='utf_8_sig')