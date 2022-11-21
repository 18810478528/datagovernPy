#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from py2neo import Graph

from config import GraphDBConfig
from cube.cube_tools.semantic_recognition.func import SemanticPara, SemanticWebBase
from cube.database.mongo.base_func import MongoDBOP
from cube.database.redis.base_func import RedisBaseOP


class SemanticWebRelated(SemanticWebBase):
    """语义网关联相关词
    """
    def __init__(self, semantic):
        mongo_obj = MongoDBOP()
        self.major_dict = mongo_obj.db[semantic+'_node_major'].find_one()
        self.semantic = semantic
        words_dict_obj = RedisBaseOP()
        self.base_dict = words_dict_obj.get_hash('words_dict', 'base_words')
        self.node_relate_score = mongo_obj.db[semantic+'_node_relate'].find_one()
        self.graph = Graph(GraphDBConfig.url, name=GraphDBConfig.db, auth=GraphDBConfig.auth)

    def get_real_words(self, words, heading_words, combination_len):
        """获取上语义网的词
        """
        # 在语义网上的点和重度，并排序
        real_words = {}
        for word in words:
            major, word_type_code = self.major_dict.get(word, None), self.base_dict.get(word, '')
            # 重度>0,重度<0但词性是pp, 或在标题里但不
            if major and len(word) > 1 and word_type_code not in ['a_'] and \
                    (major > 0 or (word_type_code in ['pp', 't_']) or
                     (word in heading_words and word not in SemanticPara.common_base_words)):
                real_words[word] = major
        # 必须有至少5个词去
        if len(real_words) < combination_len:
            return None, None, None
        # 词数超过10个只取前10个
        real_words = sorted(real_words.items(), key=lambda kv: (kv[1], kv[0]), reverse=True)
        real_words1 = real_words.copy()
        if len(real_words) >= SemanticPara.real_words_max_len:
            real_words = real_words[:SemanticPara.real_words_max_len]
        # 词分组
        real_words_array = self.array_combination([word for word, major in real_words], combination_len)
        semantic_words_len = len(real_words)
        return real_words1, real_words_array, semantic_words_len

    def get_related_words(self, real_words_array, document_all_words):
        """获取所有相关词
        """
        center_words_dict = {}
        for words_array in real_words_array:
            cql_str = self.related_cql(words_array, self.semantic)
            data = self.graph.run(cql_str).data()[0]
            data = list(set(data['name']))
            # 筛选关联出的点并记录
            for word in data:
                major = self.major_dict.get(word, 0)
                # 不能作为中心点的词
                # # 指定列表中的词
                if (word in SemanticPara.not_center_words) or (major <= 0) or (len(word) == 1):
                    continue
                # # 没有在原文中出现的词
                if word == '单井':
                    pass
                elif word not in document_all_words:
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
        return center_words_dict

    def get_related_words_score(self, center_words_dict, semantic_words_len, heading_words):
        """获取关联词相关度
        """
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
                    cql_str = self.related_score_cql(center_word, words_set_min, self.semantic)
                    cql_score += self.graph.run(cql_str).data()[0]['f']
            else:
                cql_str = self.related_score_cql(center_word, words_set, self.semantic)
                cql_score = self.graph.run(cql_str).data()[0]['f']
            # 计算最终得分：(关联得分/节点总关联分)*(词数/总词数)
            center_relate_score = self.node_relate_score.get(center_word, None)
            if not center_relate_score:
                continue
            relate_rate = round(cql_score / center_relate_score, 5)
            set_len = round(len(words_set) / semantic_words_len, 3)
            if set_len < 1 and relate_rate < SemanticPara.max_related_score:
                continue
            score = round(set_len * relate_rate, 5)
            if center_word in heading_words:
                score += SemanticPara.center_in_head_score
            # if set_len == 1 or score >= SemanticPara.max_related_score:
            center_words[center_word] = score
        return center_words

    def semantic_web_related(self, original_words, document_all_words, is_table):
        """语义网关联相关词
        """
        heading_words, normal_words = original_words.get('heading'), original_words.get('normal')
        words = set(heading_words+normal_words)
        # 最少几个词一组，必须有至少5个词去， 如果是表格且正文词<=6, 3个词一组
        combination_len = SemanticPara.array_combination_len
        if is_table and len(normal_words) <= 6:
            combination_len = 3
        # 筛选词
        real_words, real_words_array, semantic_words_len = self.get_real_words(words, heading_words, combination_len)
        # 关键字识别
        center_words = self.key_words_identification(heading_words, normal_words)
        if real_words is None:
            return None, None
        elif center_words:
            return real_words, center_words
        # 关联词
        center_words_dict = self.get_related_words(real_words_array, document_all_words)
        center_words = self.get_related_words_score(center_words_dict, semantic_words_len, heading_words)
        # 中心词如果在该句中，分值更高
        if center_words:
            center_words = sorted(center_words.items(), key=lambda kv: (kv[1], kv[0]), reverse=True)
            return real_words, center_words
        return None, None
