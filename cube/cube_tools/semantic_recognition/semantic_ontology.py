#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import re
from itertools import combinations

from py2neo import Graph

from config import GraphDBConfig
from cube.cube_tools.ontology.produce.subset_to_csv import GetSubset
from cube.cube_tools.semantic_recognition.func import SemanticPara
from cube.database.mongo.base_func import MongoDBOP
from cube.database.redis.base_func import RedisBaseOP
from cube.utils.para import ontology_word_split


class SemanticWebRelated(object):
    """语义网关联相关词
    """
    def __init__(self, semantic):
        mongo_obj = MongoDBOP()
        self.major_dict = mongo_obj.db[semantic+'_node_major'].find_one()
        self.semantic = semantic
        words_dict_obj = RedisBaseOP()
        self.base_dict = words_dict_obj.get_hash('words_dict', 'base_words')
        self.node_relate_score = mongo_obj.db[semantic+'_node_relate'].find_one()

    @staticmethod
    def array_combination(list1):
        """获取列表组合
        """
        now_list = []
        iter_res = combinations(list1, SemanticPara.array_combination_len)
        now_list.extend(iter_res)
        return now_list

    def get_real_words(self, words):
        """获取上语义网的词
        """
        # 在语义网上的点和重度，并排序
        real_words = {}
        for word in words:
            major = self.major_dict.get(word, None)
            # 重度>0,重度<0但词性是pp
            if major:
                if len(word) > 1 and ((major > 0 and self.base_dict.get(word, '') not in ['pd', 'a_'])
                                      or (self.base_dict.get(word, '') in ['pp', 't_'])):
                    real_words[word] = major
        # 必须有至少5个词去
        if len(real_words) < SemanticPara.array_combination_len:
            return None, None, None
        real_words = sorted(real_words.items(), key=lambda kv: (kv[1], kv[0]), reverse=True)
        real_words1 = real_words.copy()
        if len(real_words) >= SemanticPara.real_words_max_len:
            real_words = real_words[:SemanticPara.real_words_max_len]
        real_words_array = self.array_combination([word for word, major in real_words])
        semantic_words_len = len(real_words)
        return real_words1, real_words_array, semantic_words_len

    def related_cql(self, words):
        """关联语句
        """
        cql_list = []
        index = 0
        for word in words:
            cql_min = "MATCH (s: {0}{{name:'{1}'}})-[r]-(t:{0}) with t".format(self.semantic, word)
            cql_list.append(cql_min)
            index += 1
        cql_str = '\n'.join(cql_list) + " return collect(t.name) as name"
        return cql_str

    def related_score_cql(self, center, words):
        """计算关联度语句
        """
        cql_list = []
        index = 0
        for word in words:
            if index == 0:
                if word == center:
                    cql_min = "MATCH (s: {0}{{name:'{1}'}})-[r]-(t:{0}{{name:'{2}'}}) " \
                              "with 0.01 as f".format(self.semantic, word, center)
                else:
                    cql_min = "MATCH (s: {0}{{name:'{1}'}})-[r]-(t:{0}{{name:'{2}'}}) " \
                              "with r.sum as f".format(self.semantic, word, center)
            else:
                if word == center:
                    cql_min = "MATCH (s: {0}{{name:'{1}'}})-[r]-(t:{0}{{name:'{2}'}}) " \
                              "with 0.01+f as f".format(self.semantic, word, center)
                else:
                    cql_min = "MATCH (s: {0}{{name:'{1}'}})-[r]-(t:{0}{{name:'{2}'}}) " \
                              "with r.sum+f as f".format(self.semantic, word, center)
            cql_list.append(cql_min)
            index += 1
        cql_str = '\n'.join(cql_list) + " return f"
        return cql_str

    @staticmethod
    def center_and_original(real_words, center_words):
        """判断关联出的词在不在原文
        """
        original_words = [i[0] for i in real_words]
        for word, score in center_words.items():
            if word in original_words:
                center_words[word] = score+SemanticPara.center_in_origin_score
        return center_words

    @staticmethod
    def special_heading_handle(heading_words):
        """特殊标题处理
        """
        for word in SemanticPara.special_title_words:
            if word in heading_words:
                return [(word, SemanticPara.max_related_score)]
        if '设备' in heading_words and '情况' in heading_words:
            return [('设备', SemanticPara.max_related_score)]
        elif '井口' in heading_words and '装置' in heading_words:
            return [('装置', SemanticPara.max_related_score)]
        elif '稳定器' in heading_words:
            return [('稳定器', SemanticPara.max_related_score)]
        elif '钻具' in heading_words and '组合' in heading_words:
            return [('钻具', SemanticPara.max_related_score)]
        elif '钻头' in heading_words:
            return [('钻头', SemanticPara.max_related_score)]
        return []

    def semantic_web_related(self, original_words, important_words, combine_words):
        """语义网关联相关词
        """
        heading_words, normal_words = original_words.get('heading'), original_words.get('normal')
        words = set(heading_words+normal_words)
        real_words, real_words_array, semantic_words_len = self.get_real_words(words)
        # 有特殊标题，特别处理
        center_words = self.special_heading_handle(heading_words)
        if real_words is None:
            return None, None
        elif center_words:
            return real_words, center_words
        graph = Graph(GraphDBConfig.url, name=GraphDBConfig.db, auth=GraphDBConfig.auth)
        # 递增查看最相关点
        center_words_dict = {}
        for words_array in real_words_array:
            cql_str = self.related_cql(words_array)
            data = graph.run(cql_str).data()[0]
            data = list(set(data['name']))
            # 关联出的点，按关联度排序
            for word in data:
                major = self.major_dict.get(word, 0)
                # 不能作为中心点的词
                # # 指定列表中的词
                if (word in SemanticPara.not_center_words) or (major <= 0) or (len(word) == 1):
                    continue
                # # 没有在原文中出现的词
                if (word not in important_words) and (word not in combine_words):
                    continue
                # # 不是b_、o_、po、v_、pm的词
                if self.base_dict.get(word, '') not in SemanticPara.type_code_list:
                    continue
                # 记录能得到该词的所有点
                words_set = center_words_dict.get(word, None)
                if words_set is None:
                    center_words_dict[word] = set(words_array)
                else:
                    words_set.update(set(words_array))
                    center_words_dict[word] = words_set
        # 计算相关点的相关度
        center_words = {}
        for center_word, words_set in center_words_dict.items():
            # 为了加快查询速度，分两次查
            words_set_len = len(words_set)
            if len(words_set) > 5:
                words_set = list(words_set)
                index = int(words_set_len / 2)
                words_set1, words_set2 = words_set[:index], words_set[index:]
                cql_score = 0
                for words_set_min in (words_set1, words_set2):
                    cql_str = self.related_score_cql(center_word, words_set_min)
                    cql_score += graph.run(cql_str).data()[0]['f']
            else:
                cql_str = self.related_score_cql(center_word, words_set)
                cql_score = graph.run(cql_str).data()[0]['f']
            # 计算最终得分：(关联得分/节点总关联分)*(词数/总词数)
            center_relate_score = self.node_relate_score.get(center_word, None)
            if not center_relate_score:
                continue
            relate_rate = round(cql_score/center_relate_score, 5)
            set_len = round(len(words_set)/semantic_words_len, 3)
            score = round(set_len*relate_rate, 5)
            if score >= SemanticPara.max_related_score:
                center_words[center_word] = score
        # 中心词如果在该句中，分值更高
        if center_words:
            center_words = self.center_and_original(real_words, center_words)
            center_words = sorted(center_words.items(), key=lambda kv: (kv[1], kv[0]), reverse=True)
            return real_words, center_words
        return None, None


class FindOntology(object):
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

    @staticmethod
    def judge_is_contain(co_str, word):
        """判断该词是否在本体字符串中
        """
        co_words = re.split("[.;、,]|-", co_str)
        if word in co_words:
            return True
        return False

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

    @staticmethod
    def get_inherit_score(inherit_original_dict, head_words, center_words):
        """获取涉及到的继承的得分
        """
        # 计算父本体得分，原文词种数+中心词个数
        res_dict = {}
        head_words_len = len(head_words)
        center_words = {k: v for k, v in center_words}
        center_keys = center_words.keys()
        for word, original in inherit_original_dict.items():
            original_len = len(original.keys())
            # 个数必须大于3
            if original_len < SemanticPara.min_contain_num:
                continue
            # 必须有一个专业词
            original_values = original.values()
            if len([i for i in original_values if i == SemanticPara.origin_special_score]) == 0:
                continue
            original_score = sum(original_values)
            # original中有标题里的词+
            for i in original:
                if i in head_words:
                    original_score += round(SemanticPara.origin_is_head_score*(head_words.index(i)+1/head_words_len), 3)
            # 本体中有标题里的词+；本体中有中心词里的词+
            for min_word in word.split(ontology_word_split):
                if min_word in center_keys:
                    original_score += round(120*center_words.get(min_word), 3)
            res_dict[word] = round(original_score, 2)
        res = sorted(res_dict.items(), key=lambda kv: (kv[1], kv[0]), reverse=True)
        return res

    def find_ontology(self, original_words, center_words, head_words):
        """找本体
        """
        # 获取本体
        for center_word in center_words:
            # 获取父本体
            inherit_original_dict = self.get_inherit_contain(original_words, center_word[0])
            ontology_names = self.get_inherit_score(inherit_original_dict, head_words, center_words)
            if ontology_names:
                return ontology_names[:3], inherit_original_dict[ontology_names[0][0]]
        return [], None
