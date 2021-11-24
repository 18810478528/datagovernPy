from py2neo import Graph

from config import GraphDBConfig


class GraPhBase(object):
    """概念本体入图库基类
    """
    def __init__(self, label_name):
        self.label_name = label_name
        self.graph = Graph(GraphDBConfig.url, name=GraphDBConfig.db, auth=GraphDBConfig.auth)

    def create_index(self, *args):
        for attribute in args:
            try:
                cql = 'CREATE INDEX ON :{0}({1})'.format(self.label_name, attribute)
                self.graph.run(cql)
            except Exception as e:
                pass

    def drop_index(self, *args):
        for attribute in args:
            try:
                cql = 'DROP INDEX ON :{0}({1})'.format(self.label_name, attribute)
                self.graph.run(cql)
            except Exception as e:
                pass

    def delete_graph(self):
        """删除该类本体
        :return:
        """
        cql = "match (n:{0}) " \
              "detach delete n".format(self.label_name)
        self.graph.run(cql)
