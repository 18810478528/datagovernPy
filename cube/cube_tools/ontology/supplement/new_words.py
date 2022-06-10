import pandas as pd

from cube.cube_tools.find_new_words.func import BasePara
from cube.database.mongo.base_func import MongoDBOP
from cube.utils.para import co_head


class NewWordsSupplementCO(object):
    """新词补充本体
    """
    def __init__(self):
        self.mongo_obj = MongoDBOP()

    def new_words_supplement(self, co_uuid):
        new_word_collection_dict = BasePara.collection_dict
        result = []
        # 获取所有新词后删除
        for new_word_collection in new_word_collection_dict.values():
            mongo_collection = self.mongo_obj.db[new_word_collection]
            result.append(mongo_collection.find())
            # mongo_collection.delete_many({})
        # 获取本体
        co_df = self.mongo_obj.get_to_dataframe(co_uuid, co_head)
        if co_df.empty:
            co_df = pd.DataFrame()
            max_row_id = 0
        else:
            max_row_id = max([int(i) for i in co_df.rowID.to_list()])
        max_row_id = max_row_id if max_row_id > 300000 else 300000
        # 新词本体
        new_words = []
        i = 0
        for words in result:
            for word in words:
                i += 1
                word_row = {'rowID': max_row_id+i, 'concept': word['概念'], 'co_type': word['类型'],
                            'special': word['专用'], 'type_code': word['代码']}
                row_list = []
                for col in co_head:
                    if col in word_row:
                        row_list.append(word_row[col])
                    else:
                        row_list.append('')
                new_words.append(row_list)
        new_words_df = pd.DataFrame(new_words, columns=co_head)
        # 合并去重
        co_df = pd.concat([co_df, new_words_df])
        co_df.drop_duplicates(subset=['concept'], keep='last', inplace=True)
        self.mongo_obj.insert_dataframe(co_uuid, co_df)
        # 删除所有新词
        for new_word_collection in new_word_collection_dict.values():
            mongo_collection = self.mongo_obj.db[new_word_collection]
            mongo_collection.delete_many({})


if __name__ == '__main__':
    # new_obj = NewWordsSupplementCO()
    # new_obj.new_words_supplement('New_words_1_1')

    data = pd.read_csv(r'C:\Users\huzhe\Desktop\新扁桃体炎新词词性.csv', usecols=['词', '词性', '专用性'])
    max_num = 300500
    new_data = []
    for index, row in data.iterrows():
        concept, type_code, is_special = row['词'], row['词性'], row['专用性']
        row_val = []
        for i in co_head:
            if i == 'rowID':
                row_val.append(max_num+index)
            elif i == 'concept':
                row_val.append(concept)
            elif i == 'type_code':
                row_val.append(type_code)
            elif i == 'special':
                row_val.append(is_special)
            else:
                row_val.append('')
        new_data.append(row_val)
    new_data = pd.DataFrame(new_data, columns=co_head)
    mongo_obj = MongoDBOP()
    co_df = mongo_obj.get_to_dataframe('New_words_1_1', co_head)
    co_df = pd.concat([co_df, new_data])
    mongo_obj.insert_dataframe('New_words_1_1', co_df)


