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
            mongo_collection.delete_many({})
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

