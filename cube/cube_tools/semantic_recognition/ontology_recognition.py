from cube.cube_tools.ontology.produce.subset_to_csv import GetSubset
from cube.cube_tools.semantic_recognition.func import SemanticPara, FindOntologyBase
from cube.database.mongo.base_func import MongoDBOP


class FindOntology(FindOntologyBase):
    """查找本体
    """
    def __init__(self, co_label_name, root_node):
        mongo_obj = MongoDBOP()
        data = mongo_obj.get_to_dataframe(co_label_name,
                                          ['rowID', 'concept', 'inherit', 'condition', 'range', 'constraint',
                                           'feature'])
        if root_node:
            sub_set = GetSubset(co_label_name)
            row_id_list = sub_set.get_node_all_related_min(root_node)
            data = data[data.rowID.isin(row_id_list)]
        data = data.set_index('rowID')
        data.fillna('')
        data['all'] = data['concept'] + '-&-' + data['inherit'] + '-&-' + data['condition'] + '-' + \
                      data['range'] + '-' + data['constraint'] + '-' + data['feature']
        self.data = data['all']

    def get_inherit_contain(self, original_words, center_word):
        """获取涉及到的继承包含了哪些词
        """
        original_words_dict = {k: v for k, v in original_words}
        inherit_original_dict = {}
        for co_str in self.data:
            # 是否存在中心词
            if self.judge_is_contain(co_str, center_word):
                pass
            else:
                continue
            # 该行本体包含的原文词
            contain_words = []
            for word, major in original_words:
                if word == center_word:
                    continue
                if self.judge_is_contain(co_str, word):
                    contain_words.append(word)
            # 每个父级包含的原文的词有多少种
            if contain_words:
                inherit_list = [i for i in co_str.split('-&-')[1].split(';') if i]
                for inherit in inherit_list:
                    if inherit:
                        # 不能作为本体结果
                        if inherit in SemanticPara.not_ontology_list:
                            continue
                        # 记录包含的词
                        for contain_word in contain_words:
                            # 专业词分数更高一点
                            major = original_words_dict.get(contain_word)
                            score = SemanticPara.origin_special_score if major > 0 else SemanticPara.origin_general_score
                            if inherit_original_dict.get(inherit, None):
                                inherit_original_dict[inherit][contain_word] = score
                            else:
                                inherit_original_dict[inherit] = {contain_word: score}
        return inherit_original_dict

    def find_ontology(self, original_words, real_words, center_words, is_table, *args):
        """找本体
        """
        heading_words, normal_words = original_words.get('heading'), original_words.get('normal')
        heading_words = [i for i in heading_words if i in [k[0] for k in real_words]]
        normal_words_len = len(normal_words)
        # 获取本体
        for center_word in center_words:
            # 获取父本体
            inherit_original_dict = self.get_inherit_contain(real_words, center_word[0])
            is_knowledge = 1 if args else None
            ontology_names = self.get_inherit_score(normal_words_len, inherit_original_dict,
                                                    heading_words, center_words, is_table, is_knowledge)
            if ontology_names:
                return ontology_names[:3], inherit_original_dict[ontology_names[0][0]]
        return [], None
