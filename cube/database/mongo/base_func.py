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

    def delete_collection_all(self, collection_name):
        """删除集合的所有内容
        :return:
        """
        collection = self.db[collection_name]
        collection.delete_many({})

    def insert_json_list(self, collection_name, json_list):
        """先删除，插入json列表
        :param collection_name:
        :param json_list: dataFrame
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
        collection = self.db[collection_name]
        json_list = collection.find({}, use_cols)
        return json_list

    def insert_dataframe(self, collection_name, data):
        """插入json列表
        :param collection_name:
        :param data: dataFrame
        :return:
        """
        json_list = data.to_dict(orient='records')
        self.insert_json_list(collection_name, json_list)

    def get_to_dataframe(self, collection_name, use_cols):
        """获取数据返回为dataframe
        :return:
        """
        use_cols = {col: 1 for col in use_cols}
        use_cols["_id"] = 0
        json_list = self.get_json_list(collection_name, use_cols)
        data = pd.DataFrame(json_list)
        return data


if __name__ == '__main__':
    # data = pd.read_csv(r'C:\Users\huzhe\Downloads\CO_ontology_补充概念-副本.csv')
    mongo_obj = MongoDBOP()
    data = mongo_obj.get_to_dataframe('COHU_1', ['概念', '继承'])
    print(data)
