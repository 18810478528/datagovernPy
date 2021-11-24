import pandas as pd

from cube.database.mongo.base_func import MongoDBOP


class COTripleJsonRaw(object):
    """概念本体转三元组，不拆概念
    """
    @staticmethod
    def co_to_triple(co_path):
        cols_dict = {'概念': 'Concept', '条件': 'CONDITION', '值域': 'RANGE', '约束': 'CONSTRAINT',
                     '特征': 'FEATURES', "继承": 'INHERIT'}
        data = pd.read_csv(co_path, usecols=list(cols_dict.keys()))
        triple_dict_list = []
        for index, row in data.iterrows():
            concept_val = row['概念']
            if pd.isna(concept_val):
                continue
            row_dict = {}
            for col in cols_dict.keys():
                cell_word = row[col]
                if pd.isna(cell_word):
                    continue
                cell_word = cell_word.strip().replace('；', ';')
                if cell_word:
                    row_dict[col] = cell_word
            concept = row_dict['概念']
            for col, word in row_dict.items():
                if col == '概念':
                    continue
                if col in ['约束', '特征']:
                    dict_val = {"s": word, "rl": cols_dict[col], "e": concept}
                    triple_dict_list.append(dict_val)
                else:
                    dict_val = {"s": concept, "rl": cols_dict[col], "e": word}
                    triple_dict_list.append(dict_val)
        return triple_dict_list


class COTripleJson(object):
    """概念本体转三元组, 拆分；等
    """
    @staticmethod
    def concept_cell_handle(cell_word):
        """概念列单元格处理
        :param cell_word:
        :return:
        """
        # 去掉符号
        # 字典列表，头词，尾词
        dict_list = []
        words = [i for i in cell_word.split('.') if i.strip()]
        len_words = len(words)
        # 一个词的直接返回
        if len_words == 1:
            return dict_list, [words[0], words[0]]
        for index, word in enumerate(words):
            if index == len_words-1:
                break
            dict_val = {"s": words[index+1], "rl": "INHERIT", "e": word}
            dict_list.append(dict_val)
        return dict_list, [words[0], words[-1]]

    @staticmethod
    def attribute_cell_handle(cell_word, col):
        """其他列单元格处理
        :param cell_word:
        :param col:
        :return:
        """
        word_index = 0 if (col in ['约束', '特征']) else -1
        # 去掉符号
        cell_word = cell_word.replace('；', ';')
        # 字典列表，头词，尾词
        dict_list, concept_val = [], []
        words = [i for i in cell_word.split('；') if i]
        for word in words:
            min_words = [i for i in word.split('.') if i.strip()]
            len_words = len(min_words)
            if len_words == 1:
                concept_val.append(min_words[0])
                continue
            elif len_words == 0:
                continue
            for index, min_word in enumerate(min_words):
                if index == len_words - 1:
                    break
                dict_val = {"s": min_words[index + 1], "rl": "INHERIT", "e": min_word}
                dict_list.append(dict_val)
            concept_val.append(min_words[word_index])
        return dict_list, concept_val

    def co_to_triple(self, co_path):
        cols_dict = {'概念': 'Concept', '条件': 'CONDITION', '值域': 'RANGE', '约束': 'CONSTRAINT',
                     '特征': 'FEATURES', "继承": 'INHERIT'}
        data = pd.read_csv(co_path, usecols=list(cols_dict.keys()))
        triple_dict_list = []
        for index, row in data.iterrows():
            concept_val = row['概念']
            if pd.isna(concept_val):
                continue
            row_dict = {}
            for col in cols_dict.keys():
                cell_word = row[col]
                if pd.isna(cell_word):
                    continue
                if col == '概念':
                    dict_list, concept_val = self.concept_cell_handle(cell_word)
                else:
                    dict_list, words = self.attribute_cell_handle(cell_word, col)
                    row_dict[col] = words
                triple_dict_list.extend(dict_list)
            for col, words in row_dict.items():
                if col in ['约束', '特征']:
                    for concept in concept_val:
                        for word in words:
                            dict_val = {"s": word, "rl": cols_dict[col], "e": concept}
                            triple_dict_list.append(dict_val)
                else:
                    for concept in concept_val:
                        for word in words:
                            dict_val = {"s": concept, "rl": cols_dict[col], "e": word}
                            triple_dict_list.append(dict_val)
        return triple_dict_list


if __name__ == '__main__':
    triple_obj = COTripleJson()
    json_list = triple_obj.co_to_triple(r'C:\Users\huzhe\Downloads\井筒工程_频度.csv')
    mongo_obj = MongoDBOP()
    mongo_obj.insert_json_list('COJT', json_list)

    # triple_obj = COTripleJsonRaw()
    # json_list = triple_obj.co_to_triple(r'C:\Users\huzhe\Downloads\井筒工程_频度.csv')
    # mongo_obj = MongoDBOP()
    # mongo_obj.triple_json_to_mongo('COJT_raw', json_list)