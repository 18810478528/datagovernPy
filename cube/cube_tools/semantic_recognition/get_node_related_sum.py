import json

from py2neo import Graph

from config import GraphDBConfig
from cube.cube_tools.semantic_recognition.func import SemanticPara
from cube.database.mongo.base_func import MongoDBOP
from cube.database.redis.base_func import RedisBaseOP


class GetNodeRelatedSum(object):
    """获取节点在语义网上总相关度
    """
    def __init__(self, semantic):
        self.graph = Graph(GraphDBConfig.url, name=GraphDBConfig.db, auth=GraphDBConfig.auth)
        self.semantic = semantic

    def get_main(self):
        node_score_dict = {}
        cql_str = "match (n:%s) where n.sum>0 return collect(n.name) as name" % self.semantic
        data = self.graph.run(cql_str).data()[0]
        names = data.get('name', [])
        words_dict_obj = RedisBaseOP()
        base_dict = words_dict_obj.get_hash('words_dict', 'base_words')
        for name in names:
            if base_dict.get(name, '') not in SemanticPara.type_code_list:
                continue
            cql_str = "match (s:{0}{{name:'{1}'}})-[r]-(e:{0}) return sum(r.sum) as score".format(self.semantic, name)
            score = self.graph.run(cql_str).data()[0]['score']
            node_score_dict[name] = round(score, 6)
        # with open('./node_score.json', 'w', encoding='utf-8') as f:
        #     json_str = json.dumps(node_score_dict, ensure_ascii=False)
        #     f.write(json_str)
        mongo_obj = MongoDBOP()
        # mongo_obj.insert_json_list(self.semantic+'_node_relate', [node_score_dict])
        print(node_score_dict)


if __name__ == '__main__':
    r_obj = GetNodeRelatedSum('COZJ_SGN_10_9_1')
    r_obj.get_main()
