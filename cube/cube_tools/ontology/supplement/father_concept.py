import pandas as pd

from cube.database.mongo.base_func import MongoDBOP
from cube.utils.para import co_head, co_branch_split


class COSupplementConcept(object):
    """业务域本体 补充在石化本体中存在的相关概念
    """
    def supplement_concept_none(self, data, co_concept_list, concept_list,
                                concept_none, co_data, add_list):
        """概念列中没有的概念
        'inherit', 'condition', 'range', 'constraint', 'feature'中有的概念，查看是否在当前本体和原本体中存在
        :param data: 业务域本体
        :param co_concept_list: 原本体所有概念
        :param concept_list:    现本体所有概念
        :param concept_none:    木有的概念
        :param co_data:         原本体
        :param add_list:        添加到现有本体的本体概念
        :return: 直接补充的概念， 所有本体里没有定义的概念
        """
        # 'inherit', 'condition', 'range', 'constraint', 'feature'中有的概念，查看是否在当前本体和原本体中存在
        cols = ['inherit', 'condition', 'range', 'constraint', 'feature']
        add_min_list = []
        for index, row in data.iterrows():
            check_words = []
            # 每列要检查的所有词
            for col_name in cols:
                val = row[col_name]
                if col_name not in cols or pd.isna(val):
                    continue
                check_words.extend(val.split(co_branch_split))
            # 检查
            for check_word in check_words:
                # 现本体中有而
                if check_word in concept_list:
                    pass
                elif check_word in co_concept_list:
                    add_min_list.append(check_word)
                else:
                    concept_none.append(check_word)
        # 新补充的本体的'inherit', 'condition', 'range', 'constraint'中又有新的概念，所以递归查询
        concept_list.extend(add_min_list)
        add_list.extend(add_min_list)
        data = co_data[co_data['concept'].isin(add_min_list)]
        concept_none = list(set(concept_none))
        if add_min_list:
            return self.supplement_concept_none(data, co_concept_list, concept_list,
                                                concept_none, co_data, add_list)
        else:
            return add_list, concept_none

    def supplement_concept(self, co_label_other, co_label_name):
        """补充概念主函数
        :param co_label_other: 所有本体
        :param co_label_name: 目前的本体（如 COJT）
        :return: 没有的概念
        """
        # 全部概念本体
        mongo_obj = MongoDBOP()
        co_data = mongo_obj.get_to_dataframe(co_label_other, co_head)
        co_concept_list = co_data['concept'].values.tolist()
        # 业务域概念本体
        data = mongo_obj.get_to_dataframe(co_label_name, co_head)
        concept_list = data['concept'].values.tolist()
        add_list, concept_none = [], []   # 在原本体有的, 没有的概念
        # 递归获取当前没有而原来本体有的本体， 以及原来也没有的概念
        add_list, concept_none = self.supplement_concept_none(data, co_concept_list, concept_list,
                                                              concept_none, co_data, add_list)
        # 添加原有的本体
        add_data = co_data[co_data['concept'].isin(add_list)]
        data = data.append(add_data)
        mongo_obj.insert_dataframe(co_label_name, data)
