#!usr/bin/env python
# -*- coding:utf-8 -*-

"""
@author: wxj
@email: wxj@163.com
@site: https://github.com/
@software: PyCharm & Python 3.7
@file: RequestBuilder.py
@time: 2022/01/07 10:13
"""
from docx import Document
import itertools
from cube.database.mongo.base_func import MongoDBOP
from cube.database.neo4j.base_func import GraPhBase


class DataGraph:

    def __init__(self, ontology_label, semantic_label, download_file_path):
        self.ontology_label = ontology_label
        self.semantic_label = semantic_label
        # 接收到的文件地址
        self.data_path = download_file_path
        # 图库
        self.g = GraPhBase(ontology_label).graph
        # mongo
        mongo_obj = MongoDBOP()
        self.collection_name = ontology_label + '_para_data'
        self.mongo_collection = mongo_obj.db[self.collection_name]

    def read_words(self):
        document = Document(self.data_path)
        style_name_dict = []
        sentence_dict = []
        words_dict = []
        word_dict = {}
        document_dict = {}
        num = -1

        for paragraph in document.paragraphs:
            num = num + 1
            # print(num)
            paragraph_text = paragraph.text
            # print(paragraph_text)
            if paragraph_text == '':
                continue
            style_name = paragraph.style.name
            # print(style_name)
            if style_name == 'Heading 1':
                # document_dict['style_name']=paragraph_text
                style_name_dict.append(style_name)
                sentence_dict.append(paragraph_text)
                document_dict[style_name] = paragraph_text
            elif style_name == 'Heading 2':
                style_name_dict.append(style_name)
                sentence_dict.append(paragraph_text)
                document_dict[style_name] = paragraph_text
            elif style_name == 'Heading 3':

                style_name_dict.append(style_name)
                sentence_dict.append(paragraph_text)
                document_dict[style_name] = paragraph_text
            elif style_name == 'Heading 4':

                style_name_dict.append(style_name)
                sentence_dict.append(paragraph_text)
                document_dict[style_name] = paragraph_text
            elif style_name == 'Normal':

                style_name_dict.append(style_name)
                sentence_dict.append(paragraph_text)
                document_dict[style_name] = paragraph_text
                if paragraph_text in ['', '.||']:
                    continue
                sentences=[]
                # sentences = paragraph_text.split('/jh')
                sentences = paragraph_text.split('/fh')
                style_name_dict_now = []
                l = len(style_name_dict)
                style_name_dict_now.append(style_name_dict[l - 1])

                # 按----照---句号---循环-----处理一段话--------------------------------------------------------------
                # 只处理文章--文本 -----------------------------------
                title_dict = {}
                if style_name_dict_now[0] == 'Normal':
                    # print(document_dict)
                    speech_newwords = {}
                    speech_weight_newwords = {}
                    # 从文本所在的   章节目录  获取
                    sentence_new_dict = []
                    sentence_normal_dict =[]
                    for key, values in document_dict.items():
                        if key in ['Normal']:
                            for item in sentences:
                                sentence_normal_dict.append(item)
                            sentence_new_dict.append(sentence_normal_dict)
                            continue
                        sentence_new_dict.append(values)
                    pp_hword = []
                    newords = []
                    for i in range(len(sentence_new_dict)):
                        # 一句话。 按照 .||  切割后的 list---------------
                        word = []
                        word_dict = {}
                        words_dict = []
                          # 一句话识别出的------可用词且存在--------语义网中-----的list
                        #处理标题的知识点=====================================================
                        if i<len(sentence_new_dict)-1:
                            # title_dict = {}
                            if sentence_new_dict[i] in ['', '.||']:
                                continue
                            word = sentence_new_dict[i].split('.||')
                            # newords = []  # 一句话识别出的------可用词且存在--------语义网中-----的list

                            # 提取一句话中的新词--------------------------------------------------------
                            new_h_word = []
                            for j in range(len(word)):
                                word_class = word[j].split('./')  # ['本井', 'pd.+']
                                # 没有标注的词
                                if len(word_class) < 2:
                                    continue
                                # 'pd'数据,'a_'限定类,'t_'时间类,'l_'空间类,''不处理的词
                                if word_class[1] in ['pd', 'a_', 't_', 'l_', '', 'pd.+', 'a_.+', 't_.+', 'l_.+']:
                                    # word.remove(word[j])
                                    continue
                                if len(word_class[0]) < 2:  # 排除单个字----------------
                                    continue
                                words_class = word_class[0].split('.%')  # ['射孔']
                                words_symbol = word_class[1].split('.')  # ['v_', '+']
                                # if word_class[1] in ['pp', 'pp.+']:
                                #     continue
                                # 判断是否是专业从 根据  .+  判断
                                # if len(words_symbol) > 1 and words_symbol[1] == '+':
                                if len(words_symbol) > 0 and words_symbol[0] in ['b_', 'o_', 'v_', 'po', 'pm','pp']:

                                    if len(words_class) >= 1:
                                        # 判断词在语义网是否存在
                                        num = 0
                                        for new_word in words_class:
                                            num = num + 1
                                            # cql = "MATCH(n1: COJT_SGN_9_4_1:Concept {name:" + "\"" + new_word + "\"" + "}) return n1.name ,n1.major,n1.sum"
                                            cql = "MATCH(n1: %s:Concept {name:" % self.semantic_label + "\"" + new_word + "\"" + "}) return n1.name ,n1.major,n1.sum"
                                            graphdata = self.g.run(cql).data()
                                            if len(graphdata) == 1:
                                                major = graphdata[0]['n1.major']
                                                if major > 0:
                                                    newords.append(new_word)
                                                    new_h_word.append(new_word)
                                                    speech_newwords[words_class[num - 1]] = word_class[
                                                        1]  # {'射孔': 'v_.+'}
                                                    speech_weight_newwords[
                                                        words_class[num - 1]] = major  # {'射孔': 238.29}
                                                    continue
                                                elif major <= 0:
                                                    continue
                                            elif len(graphdata) == 0:
                                                continue
                                    else:
                                        new_h_word.append(word_class[0])
                                        newords.append(word_class[0])
                            title_dict['heading' + str(i)] = new_h_word
                            continue
                        elif i==len(sentence_new_dict)-1:
                            new_dict=sentence_new_dict[i]
                            #根据‘fh’切分后的 短句处理--------------------------------------
                            for item in new_dict:
                                if item in ['', '.||']:
                                    continue
                                word = item.split('.||')
                                # newords = []  # 一句话识别出的------可用词且存在--------语义网中-----的list
                                pp_word = []  # 一句话中从语义网提取出的pp
                                new_text_words=[]
                                # 提取一句话中的新词--------------------------------------------------------
                                for j in range(len(word)):
                                    word_class = word[j].split('./')  # ['本井', 'pd.+']
                                    # 没有标注的词
                                    if len(word_class) < 2:
                                        continue
                                    # 'pd'数据,'a_'限定类,'t_'时间类,'l_'空间类,''不处理的词
                                    if word_class[1] in ['pd', 'a_', 't_', 'l_', '', 'pd.+', 'a_.+', 't_.+', 'l_.+','pd，.']:
                                        # word.remove(word[j])
                                        continue
                                    if len(word_class[0]) < 2:  # 排除单个字----------------
                                        continue
                                    # 只从文本获取----pp--------------------------------------------------------------------------

                                    # if i == len(sentence_new_dict) - 1:
                                    if word_class[0]=='--':
                                            #地质./b_.+.||分层./pm.+.||--./pp，./fh
                                            for key in new_text_words:
                                                pp_word.append(key)
                                            continue
                                    else:
                                        if word_class[1] in ['pp', 'pp.+']:
                                            #['井底.%坐标', 'pp.+']
                                            #'井底.%坐标'
                                            for key in word_class[0].split('.%'):
                                                pp_word.append(key)
                                            continue
                                    words_class = word_class[0].split('.%')  # ['射孔']
                                    words_symbol = word_class[1].split('.')  # ['v_', '+']
                                    # if word_class[1] in ['pp', 'pp.+']:
                                    #     continue
                                    # 判断是否是专业从 根据  .+  判断
                                    # if len(words_symbol) > 1 and words_symbol[1] == '+':
                                    if len(words_symbol) > 0 and words_symbol[0] in ['b_','o_','v_','po','pm']:

                                        if len(words_class) >= 1:
                                            # 判断词在语义网是否存在
                                            num = 0
                                            for new_word in words_class:
                                                num = num + 1
                                                # cql = "MATCH(n1: COJT_SGN_9_4_1:Concept {name:" + "\"" + new_word + "\"" + "}) return n1.name ,n1.major,n1.sum"
                                                cql = "MATCH(n1: %s:Concept {name:" % self.semantic_label + "\"" + new_word + "\"" + "}) return n1.name ,n1.major,n1.sum"
                                                graphdata = self.g.run(cql).data()
                                                if len(graphdata) == 1:
                                                    major = graphdata[0]['n1.major']
                                                    if major > 0:
                                                        new_text_words.append(new_word)
                                                        speech_newwords[words_class[num - 1]] = word_class[1]  # {'射孔': 'v_.+'}
                                                        speech_weight_newwords[words_class[num - 1]] = major  # {'射孔': 238.29}
                                                        continue
                                                    elif major <= 0:
                                                        continue

                                                elif len(graphdata) == 0:
                                                    continue

                                        else:
                                            new_text_words.append(word_class[0])
                                ## 通过语义网查找--------------最佳本体------------------------------------------
                                if len(pp_word) > 0:
                                    data_modify_list = []
                                    node_list = self.get_ontology(newords,new_text_words, pp_word)
                                    if node_list is None or len(node_list) == 0:
                                        continue
                                    rowID_list = []
                                    rowID = node_list[0]
                                    rowID_list.append(rowID)
                                    print(rowID_list)
                                    data_modify = {}
                                    data_modify['rowID'] = rowID_list
                                    # data_modify['s_context'] = sentences[i]
                                    data_modify['s_context'] = document_dict
                                    data_modify['s_words'] = newords
                                    data_modify['insert_context'] = pp_word
                                    data_modify['title_list'] = title_dict
                                    data_modify_list.append(data_modify)
                                    #
                                    self.db.insert(data_modify)
                                    continue
                            continue

            continue
        return 'ok'

    # 查寻本体图谱 是否存在 语义网识别出的 本体   rowID-------------------------------------------------------------------------
    def cographdata(self, co):
        cql = 'match (p:%s:ConceptCO{name:' % self.ontology_label + "\"" + co + "\"" + '}) return p.name , p.rowID'
        # cql = 'match (p:COJT_9_4:ConceptCO{name:' + "\"" + co + "\"" + '}) return p.name , p.rowID'
        print("===================查寻本体图谱 是否存在 语义网识别出的本体===================================")
        print(cql)
        graphdata = self.g.run(cql).data()
        return graphdata

    # 句子--提取语义网存在的词,和不存在的词------------------------------------------------------------------------------------
    def get_phrase_from_sentence(self, sentences):
        words_dict = {}
        for i in range(len(sentences)):

            if sentences[i] in ['', '.||']:
                continue
            # sentence_dict.append(sentences[i])
            word = sentences[i].split('.||')
            words_set = []
            newords = []  # 存放一句话识别出的可用词且存在语义网中
            ontology = []  # 提取出的词
            for j in range(len(word)):
                word_class = word[j].split('./')
                # 没有标注的词
                if len(word_class) < 2:
                    continue
                # 'pd','a_','t_','l_',''不处理的词
                if word_class[1] in ['pd', 'a_', 't_', 'l_', '', 'pd.+', 'a_.+', 't_.+', 'l_.+']:
                    # word.remove(word[j])
                    continue
                if len(word_class[0]) < 2:
                    continue
                words_class = word_class[0].split('.%')
                words_symbol = word_class[1].split('.')
                # 判断是否是专业从 根据  .+  判断
                if len(words_symbol) > 1 and words_symbol[1] == '+':
                    if len(words_class) >= 1:
                        # 判断词在语义网是否存在
                        for new_word in words_class:
                            # cql = "MATCH(n1: COJT_SGN_9_4_1:Concept {name:" + "\"" + new_word + "\"" + "}) return n1.name ,n1.major,n1.sum"
                            cql = "MATCH(n1: %s:Concept {name:" % self.semantic_label + "\"" + new_word + "\"" + "}) return n1.name ,n1.major,n1.sum"
                            graphdata = self.g.run(cql).data()
                            if len(graphdata) == 1:
                                major = graphdata[0]['n1.major']
                                if major > 0:
                                    newords.append(new_word)
                                    continue
                                elif major <= 0:
                                    continue

                            elif len(graphdata) == 0:
                                # 补充本体
                                ontology.append(new_word)
                                # print('补充本体================================')
                                # print(ontology)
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

    # 识别本体===========================================================================================================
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
    #获取本体rowID-----------------------------------------------------------------------------------------
    def get_ontology(self, new_words,new_text_words, pd_words):
        short_words = []
        # new_words=[]
        new_word = []
        test_word=[]
        pd_word=[]
        for item in new_words:
            if new_word.__contains__(item):
                continue
            else:
                new_word.append(item)

        for item in new_text_words:
            if test_word.__contains__(item):
                continue
            else:
                test_word.append(item)
                new_word.append(item)


        for item in pd_words:
            if pd_word.__contains__(item):
                continue
            else:
                pd_word.append(item)
                new_word.append(item)



        for item in new_word:
            if short_words.__contains__(item):
                continue
            else:
                short_words.append(item)
        print("取出重复的排列词==============================================")
        print(short_words)
        # 数组全排列-----------------------------
        l = []
        # l = self.array(short_words)
        l = self.combination(short_words)
        rowId = []
        node_list = {}
        # node_list = self.get_rowId_list(l)
        node_list = self.get_center_rowId_list(l)
        return node_list

    # 获取中心点-----------------------------------------------------------------------------------------
    def get_center_rowId_list(self, array):
        rowID_list = []
        node_name_list = []
        node_list = {}
        l = len(array)
        new_words = []
        for i in range(l):
            words_list = list(array[l - i - 1])
            for key in words_list:
                word_list = list(key)
                if len(word_list) < 2:
                    continue
                # 语义网查询==================================
                nodedata = self.get_center_node(word_list)
                if len(nodedata) == 0:
                    continue
                if len(nodedata) > 0:
                    str = nodedata[0]
                    # rolId = str['p.rowID']
                    nodeName = str['target.name']
                    # 在中心词的基础上+加路径+权重排列
                    word_list.append(nodeName)
                    codata = self.get_co_array(word_list)
                    if codata is None:
                        return rowID_list
                    elif len(codata) > 0:
                        str = codata[-1]
                        rolId = str['p.rowID']
                        nodeName = str['p.name']
                        # node_list[nodeName] = rolId
                        rowID_list.append(rolId)
                        return rowID_list
    #
    def get_co_array(self,array):
        # print(array)
        l = []
        short_words = []
        for item in array:
            if short_words.__contains__(item):
                continue
            else:
                short_words.append(item)
        # 组合========================================================
        l = self.combination(short_words)
        # l = self.array(short_words)
        ls = len(l)
        new_words = []
        for i in range(ls):
            words_list = list(l[ls - i - 1])
            for key in words_list:
                word_list = list(key)
                ls=len(word_list)
                if ls < 2:
                    continue
                for j  in range(len(word_list)):
                    if j==0:
                        nodeName=word_list[0]
                    elif j==ls-1:
                        nodeName=nodeName+'.'+word_list[j]
                    else:
                        nodeName=nodeName+'.'+word_list[j]
                codata = self.cographdata(nodeName)
                if len(codata) > 0:
                    return codata

    def get_center_node(self, list):
        cql = ''
        for i in range(len(list)):
            if i == 0:
                cql = 'MATCH(source: %s{name:' % self.semantic_label + "\"" + list[
                    i] + "\"" + '})-[r] - (target:%s) with target\n' % self.semantic_label
            elif i == len(list) - 1:
                cql = cql + 'MATCH(source: %s{name:' % self.semantic_label + "\"" + list[
                    i] + "\"" + '})-[r] - (target) return target,target.name,target.rowID,target.sum  order by target.major desc \n'
            else:
                cql = cql + 'MATCH(source: %s{name:' % self.semantic_label + "\"" + list[
                    i] + "\"" + '})-[r] - (target:%s) with target\n' % self.semantic_label
        graphdata = self.g.run(cql).data()
        print(graphdata)
        return graphdata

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
                    # rowID_list.append(rolId)
                    # node_name_list.append(nodeName)
        # print(node_list)
        return node_list

    # 数组全排列========================================================================================================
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

    # 数组组合========================================================================================================
    def combination(self, list1):
        list2 = []
        for i in range(1, len(list1) + 1):
            iter = itertools.combinations(list1, i)
            if i > 0:
                list2.append(list(iter))
            elif i == 0:
                continue
        # print(list2)
        return list2

    # 数组排列=======================================================================================================
    def array(self, list1):
        list2 = []
        for i in range(1, len(list1) + 1):
            iter = itertools.permutations(list1, i)
            if i > 1:
                list2.append(list(iter))
            elif i > 1:
                continue
        # print(list2)
        return list2

    def get_whight_sort(self, weight_newwords, short__words):
        # print()
        weight_sort = {}
        array_sort = {}
        # f1 = speech_weight_newwords.index(22)
        sum_weight = 0
        sum_array = 0
        for key in weight_newwords:
            sum_weight = sum_weight + weight_newwords[key]
        for key in short__words:
            sum_array = sum_array + short__words.index(key)
            # f=short__words.index(key)
        # print(sum_weight)
        # print(sum_array)
        # print(short__words)
        # print(weight_newwords)
        for key in short__words:
            if sum_array > 0 and sum_weight > 0:
                weight_sort[key] = (weight_newwords[key] / sum_weight) * 0.6 + (
                        short__words.index(key) / sum_array) * 0.4
        return weight_sort


if __name__ == '__main__':
    handler = DataGraph()
    handler.read_words()
