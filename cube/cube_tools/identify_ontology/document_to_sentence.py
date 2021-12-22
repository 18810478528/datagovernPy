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
import itertools

from cube.database.mongo.base_func import MongoDBOP
from cube.database.neo4j.base_func import GraPhBase


class OntologyIdentify(object):

    def __init__(self, ontology_label, semantic_label, download_file_path):
        self.ontology_label = ontology_label
        self.semantic_label = semantic_label
        # 接收到的文件地址
        self.data_path = download_file_path
        # 图库
        self.g = GraPhBase(ontology_label).graph
        # mongo
        mongo_obj = MongoDBOP()
        self.collection_name = ontology_label+'_knowledge'
        self.mongo_collection = mongo_obj.db[self.collection_name]

    def read_words(self):
        document = Document(self.data_path)
        num = 0
        for paragraph in document.paragraphs:
            num=num+1
            print(num)
            # style_name = paragraph.style.name
            # style_name_dict.append(style_name)
            paragraph_text = paragraph.text
            if paragraph_text in ['', '.||']:
                continue
            #一段话------按---照---句号-------分割-------------------------------------------------------------------------
            sentences=[]#句子list
            sentences = paragraph_text.split('/jh')
            # #识别本体存储到mongodb
            # rowID_list=[]#识别出的本体的 id list
            # s_context=sentences #文章中标注后的一句话
            # s_words=[]#一句中筛选完的词 list
            # node_list={}
            # insert_context=[]#需要补充的 词到识别出的本体
            # # print(sentences)

            #按----照---句号---循环-----处理一段话--------------------------------------------------------------
            for i in range(len(sentences)):
                print(sentences)
                # 一句话。 按照 .||  切割后的 list---------------
                word=[]
                word_dict = {}
                words_dict = []
                if sentences[i] in ['', '.||']:
                    continue
                word =sentences[i].split('.||')
                print(word)
                newords = []#一句话识别出的------可用词且存在--------语义网中-----的list
                speech_newwords={}
                speech_weight_newwords={}
                ontology = []#一句话中从语义网提取出的词
                #提取一句话中的新词--------------------------------------------------------
                for j in range(len(word)):
                    word_class =word[j].split('./')#['本井', 'pd.+']
                    #没有标注的词
                    if len(word_class) <2:
                        continue
                    # 'pd'数据,'a_'限定类,'t_'时间类,'l_'空间类,''不处理的词
                    if word_class[1] in ['pd','a_','t_','l_','','pd.+','a_.+','t_.+','l_.+']:
                        #word.remove(word[j])
                        continue
                    # if len(word_class[0]) <2:#排除单个字----------------
                    #     continue
                    words_class=word_class[0].split('.%')#['射孔']
                    words_symbol=word_class[1].split('.')#['v_', '+']
<<<<<<< HEAD
                    #判断是否是专业从 根据  .+  判断
                    # if len(words_symbol)>1 and words_symbol[1]=='+':
                    if len(words_symbol) > 0 and words_symbol[0] in ['b_', 'o_', 'v_', 'po', 'pm', 'pd']:
=======
                    # 判断是否是专业从 根据  .+  判断
                    # if len(words_symbol) > 1 and words_symbol[1] == '+':
                    if len(words_symbol) > 0 and words_symbol[0] in ['b_', 'o_', 'v_', 'po', 'pm','pd']:
>>>>>>> dev
                        if len(words_class)>=1 :
                            #判断词在语义网是否存在
                            num=0
                            for new_word in words_class:
                                num=num+1
                                cql ="MATCH(n1: %s:Concept {name:"%self.semantic_label + "\"" +new_word +"\""+ "}) return n1.name ,n1.major,n1.sum"
                                graphdata = self.g.run(cql).data()
                                if len(graphdata)==1:
                                    major=graphdata[0]['n1.major']
                                    if major >0:
                                        newords.append(new_word)
                                        speech_newwords[words_class[num-1]] = word_class[1]#{'射孔': 'v_.+'}
                                        speech_weight_newwords[words_class[num-1]] = major#{'射孔': 238.29}
                                        continue
                                    elif major <=1:
                                        continue
                                elif len(graphdata)==0:
                                    #补充本体
                                    ontology.append(new_word)
                                    print('补充本体======================================================================')
                                    print(ontology)
                        else:
                            newords.append(word_class[0])
                    else:
                        continue
                    continue
                if len(newords) ==0:#没有发现新词-------------------------------------------------------------------------
                    continue
                insert_context = list(set(ontology))
                words_dict.append(newords)
                #需要补充本体的词-----------------------------------------------------------------------------------------
                if len(ontology)>0:
                    #通过语义网查找--------------最佳本体------------------------------------------
                    new_words=[]
                    for item in newords:
                        if new_words.__contains__(item):
                            continue
                        else:
                            new_words.append(item)
                    # if len(new_words)>4:#原句语义网存在的词超过4个 按照 , ; ！ ./fh  切割----------从新处理--------------------
                    # for sentence in sentences[i]:
                    if sentences[i] in ['', '.||']:
                        continue
                    # sentence_short=[]
                    # if len(new_words)<=3:
                    #     sentence_short=sentences
                    # elif len(new_words)>3:
                    #     sentence_short = sentences[i].split('./fh')
                    #一句 ---按照--，分层---短句--list
<<<<<<< HEAD

                    word_dict=self.get_phrase_from_sentence(sentences)
                    if len(word_dict[0])<=2 and len(word_dict)<2:
=======
                    word_dict = {}
                    word_dict=self.get_phrase_from_sentence(sentences[i])
                    if len(word_dict[0])<2:
                        continue
                    if  len(word_dict[0][0])<=2:
>>>>>>> dev
                        continue
                    # short_new_words = []
                    data_modify_list=[]
                    #根据短句  -----------识别本体--------------------------------------------------------------------
                    for key in word_dict:
                        short_words=[]
                        # short_new_words=[]
                        new_words = []
                        new_words=word_dict[key]

                        for item in new_words:
                            if short_words.__contains__(item):
                                continue
                            else:
                                short_words.append(item)
                        if len(short_words)==2 and len(short_words[0])>=2:  #本句子有新词-------------------------------------------------------
<<<<<<< HEAD
                            # for item in  short_words[0]:
                            #     if  item in speech_newwords.keys() and speech_newwords[item] in  ['b_','b_.+','o_','o_.+','v_','v_.+','po','po.+']:
                            #         short_new_words.append(item)
                            #     else:
                            #
                            #         continue
                            #去除重复-----------------------------
                            # short_remova_words = []
                            # for item in short_new_words:
                            #     if short_remova_words.__contains__(item):
                            #         continue
                            #     else:
                            #         short_remova_words.append(item)
                            # # 按照权重重新排序-----------------------
                            # speech_short_weight_newwords=[]
                            # print(sorted(speech_weight_newwords.items(), key=lambda kv: (kv[1], kv[0])))
                            # # speech_short_weight_newwords=sorted(speech_weight_newwords.items(), key=lambda kv: (kv[1], kv[0]))
                            # weight_sort_newwords={}
                            # # short_remova_words
                            # #g根据权重排序
                            # if len(speech_weight_newwords)>0  and len(short_remova_words)>0:
                            #     weight_sort_newwords = self.get_whight_sort(speech_weight_newwords, short_remova_words)
                            #     speech_short_weight_newwords = sorted(weight_sort_newwords.items(),
                            #                                           key=lambda kv: (kv[1], kv[0]))
                            #
                            # else:
                            #     continue
                            #
                            # print(speech_short_weight_newwords)
                            # # 按照权重重新排序
                            # new_weight_words=[]
                            # for key in speech_short_weight_newwords:
                            #     new_weight_words.append(key[0])
                            #
                            # # rowID_list=self.get_ontology(new_weight_words)
=======
>>>>>>> dev
                            print("文本已存在语义网的词：=================================================================")
                            print(short_words[0])
                            print("===================================开始识别本体--------------============----------------")
                            node_list=self.get_ontology(short_words[0])
                            # if len(node_list)==0:
                            #     continue
                            # #本体 按照权重从新排序选择第一条----------------------------------------------
                            # if len(node_list)>0  and len(speech_short_weight_newwords)>0:
                            #     ontology_word = self.get_new_ontology(node_list, speech_short_weight_newwords)
                            #
                            # else:
                            #     continue
                            if node_list is None :
                                continue
                            rowID_list=[]
                            rowID=node_list[0]
                            rowID_list.append(rowID)
                            print(rowID_list)
                            data_modify={}
                            data_modify['rowID'] = rowID_list
                            data_modify['s_context'] = sentences[i]
                            data_modify['s_words'] = short_words[0]
                            data_modify['insert_context'] = short_words[1]
                            data_modify_list.append(data_modify)
                            self.mongo_collection.insert(data_modify)
                            continue
                        # elif len(short_words)==1:#本句子没有新词--------------------------------
                        #     for item in  short_words[0]:
                        #         if  item in speech_newwords.keys() and speech_newwords[item] in  ['b_','b_.+','o_','o_.+','pp','v_','v_.+','po','po.+','pp.+']:
                        #             short_new_words.append(item)
                        #         else:
                        #             #根据当前句子的和前面几句（，）识别本体
                        #             continue
                        #     continue
                    #一句话切分成单个‘，’分句 后的本体data 循环 insert mongodb
                    # for key in data_modify_list:
                    #     self.db.insert(key)
                    #
                continue
        return self.collection_name

    #查寻本体图谱 是否存在 语义网识别出的 本体   rowID-------------------------------------------------------------------------
    def cographdata(self, co):
        cql='match (p:%s:ConceptCO{name:'%self.ontology_label+"\""+co+"\""+'}) return p.name , p.rowID'
        print("===================查寻本体图谱 是否存在 语义网识别出的本体===================================")
        print(cql)
        graphdata = self.g.run(cql).data()
        return graphdata

    # def cographdata(self, co):
    #     cql = 'match (p:COJT_2_1{name:' + "\"" + co + "\"" + '}) return p.name , p.rowID'
    #     graphdata = self.g.run(cql).data()
    #     return graphdata
    #句子--提取语义网存在的词,和不存在的词------------------------------------------------------------------------------------
    def  get_phrase_from_sentence(self,sentences):
        words_dict={}
<<<<<<< HEAD
        for i in range(len(sentences)):

            if sentences[i] in ['', '.||']:
                continue
            # sentence_dict.append(sentences[i])
            word = sentences[i].split('.||')
=======
        senten=[]
        senten.append(sentences)
        for i in range(len(senten)):

            if senten[i] in ['', '.||']:
                continue
            # sentence_dict.append(sentences[i])
            word = senten[i].split('.||')
>>>>>>> dev
            words_set=[]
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
                            cql = "MATCH(n1: %s:Concept {name:"%self.semantic_label + "\"" + new_word + "\"" + "}) return n1.name ,n1.major,n1.sum"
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
            if len(ontology)>0:
                words_set.append(ontology)
            words_dict[i]=words_set
        return words_dict

    #识别本体===========================================================================================================
    def get_new_ontology(self,node_list,speech_short_weight_newwords):
        dict_new = {}
        rowID_list=[]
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
        rowID_list.append(dict_new[len(dict_new)-1][0])
        return rowID_list



    def get_ontology(self,new_words):
        short_words=[]
        new_word=[]
        # for item in short_new_words:
        #     if short_words.__contains__(item):
        #         continue
        #     else:
        #         short_words.append(item)
        # 按照权重重新排序
        # for key in short_new_words:
        #     new_words.append(key[0])
        # short_new_words=new_words.reverse()
        #数组组合------------------------------

        #数组全排列-----------------------------
        for item in new_words:
            if new_word.__contains__(item):
                continue
            else:
                new_word.append(item)
        l=[]
        l=self.combination(new_word)
        rowId=[]
        node_list={}
        # node_list = self.get_rowId_list(l)
        node_list = self.get_center_rowId_list(l)
        # l=self.perm(new_words)
        # print(self.perm(new_words))
        # rowId=[]
        # rowId=self.get_rowId_list(l)
        # if len(rowId) == 0 and len(new_words) >= 2:
        #     # del new_words[len(new_words)-1]
        #     del new_words[0]
        #     # short_words= self.perm(l)
        #     self.get_ontology(new_words)
        return node_list

    #
    def get_rowId_list(self,l):
        rowID_list = []
        node_name_list=[]
        node_list={}
        for a in l:
            for j in range(len(a)):
                co = ''
                for k in range(len(a[j])):
                    if k==0:
                        co=a[j][k]
                    else:
                        co=co+'.'+a[j][k]
                codata = self.cographdata(co)
                if len(codata) > 0:
<<<<<<< HEAD
                    str = codata[0]
=======
                    str = codata[-1]
>>>>>>> dev
                    rolId = str['p.rowID']
                    nodeName=str['p.name']
                    node_list[nodeName]=rolId
                    # rowID_list.append(rolId)
                    # node_name_list.append(nodeName)
        print(node_list)
        return node_list
    #获取中心点-----------------------------------------------------------------------------------------
    def get_center_rowId_list(self,array):
        rowID_list = []
        node_name_list=[]
        node_list={}
        l=len(array)
        new_words=[]
        for i in range(l):
            words_list=list(array[l-i-1])
            for key in words_list:
                word_list=list(key)
                if len(word_list)<2:
                    continue

                nodedata=self.get_center_node(word_list)
                if len(nodedata)==0:
                    continue
                if len(nodedata) > 0:
                    str = nodedata[0]
                    # rolId = str['p.rowID']
                    nodeName = str['target.name']
                    codata = self.cographdata(nodeName)
                    if len(codata) > 0:
<<<<<<< HEAD
                        str = codata[0]
=======
                        str = codata[-1]
>>>>>>> dev
                        rolId = str['p.rowID']
                        nodeName = str['p.name']
                        # node_list[nodeName] = rolId
                        rowID_list.append(rolId)
                        return    rowID_list



    def get_center_node(self,list):
        cql=''
        for i  in range(len(list)):
            if i==0:
                cql = 'MATCH(source: %s{name:'%self.semantic_label + "\"" + list[i] + "\"" + '})-[r] - (target:%s) with target\n'%self.semantic_label
            elif i==len(list)-1:
                cql=cql+ 'MATCH(source: %s{name:'%self.semantic_label + "\"" + list[i] + "\"" + '})-[r] - (target) return target,target.name,target.rowID \n'
            else:
                cql=cql+'MATCH(source: %s{name:'%self.semantic_label + "\"" + list[i] + "\"" + '})-[r] - (target:%s) with target\n'%self.semantic_label
        graphdata = self.g.run(cql).data()
        print(graphdata)
        return  graphdata
    #数组全排列========================================================================================================
    def perm(self,l):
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
    def combination(self,list1):
        list2 = []
        for i in range(1, len(list1) + 1):
            iter = itertools.combinations(list1, i)
            if i>0:
                list2.append(list(iter))
            elif i==0:
                continue
        print(list2)
        return  list2

    # 数组排列=======================================================================================================
    def array(self,list1):
        list2 = []
        for i in range(1, len(list1) + 1):
            iter = itertools.permutations(list1, i)
            if i>1:
                list2.append(list(iter))
            elif i>1:
                continue
        print(list2)
        return list2
    # def get_ontology(self, short_new_words):
    #     rowID_list=[]
    #     array_list=[]
    #     array_list=self.perm(short_new_words)
    #
    #
    #     return rowID_list

    # 查寻本体图谱 是否存在 语义网识别出的 本体   rowID-------------------------------------------------------------------------
    # def cographdata(self, co):
    #     cql = 'match (p:COJT_2_1{name:' + "\"" + co + "\"" + '}) return p.name , p.rowID'
    #     graphdata = self.g.run(cql).data()
    #     return graphdata

    def get_whight_sort(self,weight_newwords,short__words):
        print()
        weight_sort={}
        array_sort={}
        # f1 = speech_weight_newwords.index(22)
        sum_weight=0
        sum_array=0
        for key in weight_newwords:
            sum_weight=sum_weight+weight_newwords[key]
        for key in  short__words:
            sum_array=sum_array+short__words.index(key)
            # f=short__words.index(key)
        print(sum_weight)
        print(sum_array)
        print(short__words)
        print(weight_newwords)
        for key in short__words:
            if sum_array>0 and sum_weight>0:
                weight_sort[key]=(weight_newwords[key]/sum_weight)*0.6 + (short__words.index(key)/sum_array)*0.4
        return weight_sort
if __name__ == '__main__':
    handler = OntologyIdentify()
    handler.read_words()
