import pymongo
import pandas as pd

from config import MongoDBConfig


class MongoDBOP(object):
    """mongo操作
    """
    def __init__(self):
        url = "mongodb://{0}:{1}@{2}:{3}/".format(MongoDBConfig.user, MongoDBConfig.pwd,
                                                  MongoDBConfig.host, MongoDBConfig.port)
        self.client = pymongo.MongoClient(url)
        self.db = self.client[MongoDBConfig.db]

    def insert_json_list(self, collection_name, json_list):
        """插入json列表
        :param collection_name:
        :param json_list:
        :return:
        """
        collection = self.db[collection_name]
        collection.delete_many({})
        collection.insert_many(json_list)

    def get_json_list(self, collection_name, use_cols):
        """获取json列表
        :param collection_name:
        :param use_cols:
        :return:
        """
        use_cols = {col: 1 for col in use_cols}
        use_cols["_id"] = 0
        collection = self.db[collection_name]
        json_list = [x for x in collection.find({}, use_cols)]
        data = pd.DataFrame(json_list)
        return data


if __name__ == '__main__':
    data = pd.read_csv(r'C:\Users\huzhe\Downloads\CO_ontology_补充概念-副本.csv')
    data = data.to_json(orient='records')
    print(data)
    mongo_obj = MongoDBOP()
    mongo_obj.insert_json_list('COHU_1', data)
