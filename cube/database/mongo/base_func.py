import pandas as pd
from pymongo import MongoClient

from config import MongoDBConfig


class MongoDBOP(object):
    """mongo操作
    """
    def __init__(self, *args):
        db_name = args[0] if args else MongoDBConfig.db
        user_name = MongoDBConfig.user1 if args else MongoDBConfig.user
        pwd = MongoDBConfig.pwd1 if args else MongoDBConfig.pwd
        client = MongoClient(MongoDBConfig.host, int(MongoDBConfig.port))
        self.db = client[db_name]
        self.db.authenticate(user_name, pwd, mechanism='SCRAM-SHA-1')

    def delete_collection_all(self, collection_name):
        """删除集合的所有内容
        :return:
        """
        collection = self.db[collection_name]
        collection.delete_many({})

    def insert_json_list(self, collection_name, json_list, *args, **kwargs):
        """先删除，插入json列表
        :param collection_name:
        :param json_list: dataFrame
        :return:
        """
        collection = self.db[collection_name]
        if args:
            pass
        elif kwargs:
            collection.delete_many(kwargs)
        else:
            collection.delete_many({})
        if json_list:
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

    def insert_dataframe(self, collection_name, data, **kwargs):
        """插入json列表
        :param collection_name:
        :param data: dataFrame
        :return:
        """
        data.fillna('', inplace=True)
        json_list = data.to_dict(orient='records')
        self.insert_json_list(collection_name, json_list, **kwargs)

    def get_to_dataframe(self, collection_name, use_cols):
        """获取数据返回为dataframe
        :return:
        """
        use_cols = {col: 1 for col in use_cols}
        use_cols["_id"] = 0
        json_list = self.get_json_list(collection_name, use_cols)
        data = pd.DataFrame(json_list)
        return data

    def get_one(self, collection_name, condition, use_cols):
        collection = self.db[collection_name]
        data = collection.find_one(condition, use_cols)
        return data

    def get_some(self, collection_name, condition, use_cols, *args):
        collection = self.db[collection_name]
        data = collection.find(condition, use_cols)
        if args:
            data = [i for i in data]
        return data

    def update_one_dict(self, collection_name, condition, data):
        collection = self.db[collection_name]
        collection.update(condition, {"$set": data})

    def insert_one_dict(self, collection_name, data):
        collection = self.db[collection_name]
        collection.insert_one(data)


if __name__ == '__main__':
    # data = pd.read_csv(r'C:\Users\huzhe\Downloads\CO_ontology_补充概念-副本.csv')
    # data.columns = co_head[0:-1]
    # data['update_time'] = ['2021' for i in data['rowID']]
    # mongo_obj = MongoDBOP()
    # # data = mongo_obj.get_to_dataframe('COHU_1', ['概念', '继承'])
    # mongo_obj.insert_dataframe('COHU_1', data)
    # print(data)
    mongo_obj = MongoDBOP()
    res = mongo_obj.get_some('COJT_2_1_report', {"rowID": "127026"}, {'_id': 1}, 1)
    print(res)