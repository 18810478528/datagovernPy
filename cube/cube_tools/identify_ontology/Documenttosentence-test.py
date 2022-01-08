#!usr/bin/env python
# -*- coding:utf-8 -*-

"""
@author: wxj
@email: wxj@163.com
@site: https://github.com/
@software: PyCharm & Python 3.7
@file: RequestBuilder.py
@time: 2021/11/20 19:13
"""

from docx import Document
import os
from py2neo import Graph,Node
from cube.database.mongo.base_func import MongoDBOP
from cube.database.neo4j.base_func import GraPhBase
import itertools

class OntologyIdentify(object):

    def __init__(self,ontology_lable,semantic_lable,download_file_path):

        self.data_path = download_file_path
        #图库
        self.g = GraPhBase(ontology_lable).graph
        # mongo
        mongo_obj = MongoDBOP()
        self.mongo_collection = mongo_obj.db['COJT_ConceptCO_test004']

    def read_words(self):
        document = Document(self.data_path)
        style_name_dict = []
        sentence_dict = []
        num = 0
        for paragraph in document.paragraphs:
            num = num + 1
            print(num)
            paragraph_text = paragraph.text
            if paragraph_text in ['', '.||']:
                continue
            sentences = []  # 句子list
            sentences = paragraph_text.split('/jh')
            for i in range(len(sentences)):
                word = []
                word_dict = {}
                words_dict = []
                if sentences[i] in ['', '.||']:
                    continue
                word = sentences[i].split('.||')
                newords = []
                speech_newwords = {}
                speech_weight_newwords = {}
                ontology = []
                # 提取一句话中的新词--------------------------------------------------------
                for j in range(len(word)):
                    word_class = word[j].split('./')
                    # 没有标注的词
                    if len(word_class) < 2:
                        continue
                    if word_class[1] in ['pd', 'a_', 't_', 'l_', '', 'pd.+', 'a_.+', 't_.+', 'l_.+']:
                        continue
                    if len(word_class[0]) < 2:
                        continue
                    words_class = word_class[0].split('.%')
                    words_symbol = word_class[1].split('.')
                    if len(words_symbol) > 1 and words_symbol[1] == '+':
                        if len(words_class) >= 1:
                            num = 0
                            for new_word in words_class:
                                num = num + 1
                                cql = "MATCH(n1: COJT_SGN_1_1:Concept {name:" + "\"" + new_word + "\"" + "}) return n1.name ,n1.major,n1.sum"
                                graphdata = self.g.run(cql).data()
                                if len(graphdata) == 1:
                                    major = graphdata[0]['n1.major']
                                    if major > 0:
                                        newords.append(new_word)
                                        speech_newwords[words_class[num - 1]] = word_class[1]
                                        speech_weight_newwords[words_class[num - 1]] = major
                                        continue
                                    elif major <= 1:
                                        continue
                                elif len(graphdata) == 0:
                                    ontology.append(new_word)
                                    print('补充本体======================================================================')
                                    print(ontology)
                        else:
                            newords.append(word_class[0])
                    else:
                        continue
                    continue
                if len(newords) == 0:
                    continue
                insert_context = list(set(ontology))
                words_dict.append(newords)
                if len(ontology) > 0:
                    new_words = []
                    for item in newords:
                        if new_words.__contains__(item):
                            continue
                        else:
                            new_words.append(item)
                    if sentences[i] in ['', '.||']:
                        continue
                    sentence_short = sentences[i].split('./fh')
                    word_dict = self.get_phrase_from_sentence(sentence_short)
                    short_new_words = []
                    data_modify_list = []
                    for key in word_dict:
                        short_words = []
                        short_words = word_dict[key]
                        if len(short_words) == 2:  # 本句子有新词-------------------------------------------------------
                            short_remova_words = []
                            for item in short_new_words:
                                if short_remova_words.__contains__(item):
                                    continue
                                else:
                                    short_remova_words.append(item)
                            speech_short_weight_newwords = []
                            print(sorted(speech_weight_newwords.items(), key=lambda kv: (kv[1], kv[0])))
                            weight_sort_newwords = {}
                            if len(speech_weight_newwords) > 0 and len(short_remova_words) > 0:
                                weight_sort_newwords = self.get_whight_sort(speech_weight_newwords, short_remova_words)
                                speech_short_weight_newwords = sorted(weight_sort_newwords.items(),
                                                                      key=lambda kv: (kv[1], kv[0]))
                            else:
                                continue
                            print(speech_short_weight_newwords)
                            new_weight_words = []
                            for key in speech_short_weight_newwords:
                                new_weight_words.append(key[0])
                            node_list = self.get_ontology(new_weight_words)
                            if len(node_list) == 0:
                                continue
                            if len(node_list) > 0 and len(speech_short_weight_newwords) > 0:
                                ontology_word = self.get_new_ontology(node_list, speech_short_weight_newwords)
                            else:
                                continue
                            rowID_list = []
                            rowID_list = node_list[ontology_word[0]]
                            print(rowID_list)
                            data_modify = {}
                            data_modify['rowID'] = rowID_list
                            data_modify['s_context'] = sentences[i]
                            data_modify['s_words'] = short_remova_words
                            data_modify['insert_context'] = short_words[1]
                            data_modify_list.append(data_modify)
                            self.mongo_collection.insert('COJT_ConceptCO_test004', data_modify)
                            continue
                        elif len(short_words) == 1:
                            for item in short_words[0]:
                                if item in speech_newwords.keys() and speech_newwords[item] in ['b_', 'b_.+', 'o_',
                                                                                                'o_.+', 'pp', 'v_',
                                                                                                'v_.+', 'po', 'po.+',
                                                                                                'pp.+']:
                                    short_new_words.append(item)
                                else:
                                    continue
                            continue
                continue
        return 'COJT_ConceptCO_test004'


    def cographdata(self, co):
        cql = 'match (p:COJT_1_1{name:' + "\"" + co + "\"" + '}) return p.name , p.rowID'
        graphdata = self.g.run(cql).data()
        return graphdata


    def get_phrase_from_sentence(self, sentences):
        words_dict = {}
        for i in range(len(sentences)):

            if sentences[i] in ['', '.||']:
                continue
            word = sentences[i].split('.||')
            words_set = []
            newords = []
            ontology = []
            for j in range(len(word)):
                word_class = word[j].split('./')
                if len(word_class) < 2:
                    continue
                if word_class[1] in ['pd', 'a_', 't_', 'l_', '', 'pd.+', 'a_.+', 't_.+', 'l_.+']:
                    continue
                if len(word_class[0]) < 2:
                    continue
                words_class = word_class[0].split('.%')
                words_symbol = word_class[1].split('.')
                if len(words_symbol) > 1 and words_symbol[1] == '+':
                    if len(words_class) >= 1:
                        for new_word in words_class:
                            cql = "MATCH(n1: COJT_SGN_1_1:Concept {name:" + "\"" + new_word + "\"" + "}) return n1.name ,n1.major,n1.sum"
                            graphdata = self.g.run(cql).data()
                            if len(graphdata) == 1:
                                major = graphdata[0]['n1.major']
                                if major > 0:
                                    newords.append(new_word)
                                    continue
                                elif major <= 0:
                                    continue
                            elif len(graphdata) == 0:
                                ontology.append(new_word)
                    else:
                        newords.append(word_class[0])
                else:
                    continue

            if len(newords) > 0:
                words_set.append(newords)
            if len(ontology) > 0:
                words_set.append(ontology)
            words_dict[i] = words_set
        return words_dict


    def get_new_ontology(self, node_list, speech_short_weight_newwords):
        dict_new = {}
        rowID_list = []
        for key in node_list:
            list = key.split('.')
            dict = {}
            for i in range(len(speech_short_weight_newwords)):
                dict[speech_short_weight_newwords[i][0]] = speech_short_weight_newwords[i][1]
            sum = 0
            str = ''
            for i in range(len(list)):
                a = dict[list[i]]
                sum = sum + a
                if i == 0:
                    str = list[i]
                else:
                    str = str + '.' + list[i]
            dict_new[str] = sum
        dict_new = sorted(dict_new.items(), key=lambda kv: (kv[1], kv[0]))
        rowID_list.append(dict_new[len(dict_new) - 1][0])
        return rowID_list

    def get_ontology(self, new_words):
        short_words = []

        l = []
        l = self.array(new_words)
        rowId = []
        node_list = {}
        node_list = self.get_rowId_list(l)
        return node_list

    #
    def get_rowId_list(self, l):
        rowID_list = []
        node_name_list = []
        node_list = {}
        for a in l:
            for j in range(len(a)):
                co = ''
                for k in range(len(a[j])):
                    if k == 0:
                        co = a[j][k]
                    else:
                        co = co + '.' + a[j][k]
                codata = self.cographdata(co)
                if len(codata) > 0:
                    str = codata[0]
                    rolId = str['p.rowID']
                    nodeName = str['p.name']
                    node_list[nodeName] = rolId
        print(node_list)
        return node_list

    def perm(self, l):
        if (len(l) <= 1):
            return [l]
        r = []
        for i in range(len(l)):
            s = l[:i] + l[i + 1:]
            p = self.perm(s)
            for x in p:
                r.append(l[i:i + 1] + x)
        return r

    def combination(self, list1):
        list2 = []
        for i in range(1, len(list1) + 1):
            iter = itertools.combinations(list1, i)
            if i > 0:
                list2.append(list(iter))
            elif i == 0:
                continue
        print(list2)
        return list2

    def array(self, list1):
        list2 = []
        for i in range(1, len(list1) + 1):
            iter = itertools.permutations(list1, i)
            if i > 1:
                list2.append(list(iter))
            elif i > 1:
                continue
        print(list2)
        return list2

    def cographdata(self, co):
        cql = 'match (p:COJT_1_1{name:' + "\"" + co + "\"" + '}) return p.name , p.rowID'
        graphdata = self.g.run(cql).data()
        return graphdata

    def get_whight_sort(self, weight_newwords, short__words):
        print()
        weight_sort = {}
        array_sort = {}
        sum_weight = 0
        sum_array = 0
        for key in weight_newwords:
            sum_weight = sum_weight + weight_newwords[key]
        for key in short__words:
            sum_array = sum_array + short__words.index(key)
        print(sum_weight)
        print(sum_array)
        print(short__words)
        print(weight_newwords)
        for key in short__words:
            if sum_array > 0 and sum_weight > 0:
                weight_sort[key] = (weight_newwords[key] / sum_weight) * 0.6 + (
                            short__words.index(key) / sum_array) * 0.4
        return weight_sort