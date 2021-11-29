import pandas as pd

from cube.database.mongo.base_func import MongoDBOP
from cube.utils.para import co_branch_split


class COTripleJsonRaw(object):
    """概念本体转三元组，不拆概念
    """
    @staticmethod
    def co_to_triple(co_label_name):
        cols_dict = {'concept': 'Concept', 'condition': 'CONDITION', 'range': 'RANGE', 'constraint': 'CONSTRAINT',
                     'feature': 'FEATURES', 'inherit': 'INHERIT'}
        mongo_obj = MongoDBOP()
        data = mongo_obj.get_to_dataframe(co_label_name, list(cols_dict.keys()))
        triple_dict_list = []
        for index, row in data.iterrows():
            concept_val = row['concept']
            if pd.isna(concept_val):
                continue
            row_dict = {}
            for col in cols_dict.keys():
                cell_word = row[col]
                if pd.isna(cell_word):
                    continue
                cell_word = cell_word.strip().replace('；', co_branch_split)
                if cell_word:
                    row_dict[col] = cell_word
            concept = row_dict['concept']
            for col, word in row_dict.items():
                if col == 'concept':
                    continue
                if col in ['constraint', 'feature']:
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
        word_index = 0 if (col in ['constraint', 'feature']) else -1
        # 去掉符号
        cell_word = cell_word.replace('；', co_branch_split)
        # 字典列表，头词，尾词
        dict_list, concept_val = [], []
        words = [i for i in cell_word.split(co_branch_split) if i]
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

    def co_to_triple(self, co_label_name):
        cols_dict = {'concept': 'Concept', 'condition': 'CONDITION', 'range': 'RANGE', 'constraint': 'CONSTRAINT',
                     'feature': 'FEATURES', 'inherit': 'INHERIT'}
        mongo_obj = MongoDBOP()
        data = mongo_obj.get_to_dataframe
        data = mongo_obj.get_to_dataframe(co_label_name, list(cols_dict.keys()))
        triple_dict_list = []
        for index, row in data.iterrows():
            concept_val = row['concept']
            if pd.isna(concept_val):
                continue
            row_dict = {}
            for col in cols_dict.keys():
                cell_word = row[col]
                if pd.isna(cell_word):
                    continue
                if col == 'concept':
                    dict_list, concept_val = self.concept_cell_handle(cell_word)
                else:
                    dict_list, words = self.attribute_cell_handle(cell_word, col)
                    row_dict[col] = words
                triple_dict_list.extend(dict_list)
            for col, words in row_dict.items():
                if col in ['constraint', 'feature']:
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
