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


class OntologyIdentify(object):

    def __init__(self,ontology_lable,semantic_lable,download_file_path):
        #cur_dir = '/'.join(os.path.abspath(__file__).split('/')[:-1])
        # 接收到的文件地址
        self.data_path = download_file_path
        # self.g = Graph(
        #     host="10.0.46.53",  # neo4j 搭载服务器的ip地址，ifconfig可获取到
        #     port=7687,  # neo4j 服务器监听的端口号
        #     user="neo4j",  # 数据库user name，如果没有更改过，应该是neo4j
        #     password="root")
        #图库
        self.g = GraPhBase(ontology_lable).graph
        # mongo
        mongo_obj = MongoDBOP()
        self.mongo_collection = mongo_obj.db['COJT_ConceptCO_test004']

    def read_words(self):
        document = Document(self.data_path)
        style_name_dict = []
        sentence_dict = []
        words_dict = []
        word_dict ={}
        num =0
        for paragraph in document.paragraphs:
            num=num+1
            # print(num)
            style_name = paragraph.style.name
            style_name_dict.append(style_name)
            paragraph_text = paragraph.text
            if paragraph_text in ['', '.||']:
                continue
            sentences = paragraph_text.split('/jh')
            #识别本体存储到mongodb
            rowID_list=[]#识别出的本体的 id list
            s_context=sentences #文章中标注后的一句话
            s_words=[]#一句中筛选完的词 list
            insert_context=[]#需要补充的 词到识别出的本体
            # print(sentences)
            for i in range(len(sentences)):
                data_modify = {}#单句分析完识别出的本体--集合
                if sentences[i] in ['', '.||']:
                    continue
                sentence_dict.append(sentences[i])
                word =sentences[i].split('.||')
                newords = []#存放一句话识别出的可用词且存在语义网中
                ontology = []#提取出的词
                for j in range(len(word)):
                    word_class =word[j].split('./')
                    #没有标注的词
                    if len(word_class) <2:
                        continue
                    # 'pd','a_','t_','l_',''不处理的词
                    if word_class[1] in ['pd','a_','t_','l_','','pd.+','a_.+','t_.+','l_.+']:
                        #word.remove(word[j])
                        continue
                    if len(word_class[0]) <2:
                        continue
                    words_class=word_class[0].split('.%')
                    words_symbol=word_class[1].split('.')
                    #判断是否是专业从 根据  .+  判断
                    if len(words_symbol)>1 and words_symbol[1]=='+':
                        if len(words_class)>=1 :
                            #判断词在语义网是否存在
                            for new_word in words_class:
                                cql ="MATCH(n1: Concept {name:" + "\"" +new_word +"\""+ "}) return n1.name ,n1.major,n1.sum"
                                graphdata = self.g.run(cql).data()
                                if len(graphdata)==1:
                                    major=graphdata[0]['n1.major']
                                    if major >1:
                                        newords.append(new_word)
                                        continue
                                    elif major <=1:
                                        continue

                                elif len(graphdata)==0:
                                    #补充本体
                                    ontology.append(new_word)
                                    # print('补充本体================================')
                                    # print(ontology)
                        else:
                            newords.append(word_class[0])
                    else:
                        continue
                if len(newords) ==0:
                    continue
                # insert_context=ontology
                insert_context = list(set(ontology))
                words_dict.append(newords)
                #需要补充本体的词
                if len(ontology)>0:
                    #通过语义网查找--------------最佳本体
                    newords=list(set(newords))
                    s_words = newords
                    #从新组合，开始节点
                    # for l in range(len(newords)):
                        # node=newords[l]
                    node = newords[0]
                    # print(node)
                    data=self.spanningTree(node,newords)
                    node_ids = []
                    new_nodes = []
                    new_links = []
                    #最小生成树的起点到个点的path 处理
                    for a in data:
                        #查寻本体去本体图谱 match (p:COJT:ConceptCO{name:"完井.设计"}) return p.name , p.rowID
                        #{"RANGE", "CONDITION"} s-e
                        #{"INHERIT","CONSTRAINT","FEATURES"} e-s
                        # if len(new_nodes)>0:#有两个以上的节点 去查寻本体
                        for b in range(len(new_nodes)-1):#next
                            #过滤掉重要度低的词去本体图谱查询
                            start_major=new_nodes[b]['major']
                            end_major=new_nodes[b + 1]['major']
                            if start_major<1 and end_major<1:
                                continue
                            for c in range(len(new_links)):
                                rel=new_links[c]
                                rel_list=rel['name'].split(',')
                                for d in range(len(rel_list)):
                                    if rel_list[d] in ['RANGE','CONDITION']:
                                        starnode = new_nodes[b]['name']
                                        endnode = new_nodes[b + 1]['name']
                                        co = starnode + '.' + endnode
                                        codata = self.cographdata(co)
                                        if len(codata) > 0:
                                            str =codata[0]
                                            rolId=str['p.rowID']
                                            rowID_list.append(rolId)
                                    elif rel_list[d] in ['INHERIT','CONSTRAINT','FEATURES']:
                                        starnode=new_nodes[b+1]['name']
                                        endnode=new_nodes[b]['name']
                                        co=starnode+'.'+endnode
                                        codata=self.cographdata(co)
                                        if len(codata)>0:
                                            str = codata[0]
                                            rolId = str['p.rowID']
                                            rowID_list.append(rolId)
                        for tk, tv in a.items():
                            nodes = tv.nodes
                            relations = tv.relationships
                            for n in nodes:
                                if n.identity in node_ids:
                                    continue
                                obj = {}
                                obj["id"] = n.identity
                                obj["label"] = []
                                if n.labels is not None:
                                    for la in n.labels:
                                        obj["label"].append(la)
                                for k, v in n.items():
                                    obj[k] = v
                                node_ids.append(n.identity)
                                new_nodes.append(obj)
                            for r in relations:
                                if r.identity in node_ids:
                                    continue
                                li = {}
                                li["id"] = r.identity
                                if r.types() is not None:
                                    li["label"] = []
                                    for la in r.types():
                                        li["label"].append(la)
                                li["source"] = r.start_node.identity
                                li["target"] = r.end_node.identity
                                for k, v in r.items():
                                    li[k] = v
                                node_ids.append(r.identity)
                                new_links.append(li)
                            result1 = {}
                            result1["nodes"] = new_nodes
                            result1["links"] = new_links
                            # print(result1)
                    result = {}
                    result["nodes"] = new_nodes
                    result["links"] = new_links
                    # print(result)
                else:
                    continue
                if     len(rowID_list)>0:
                    rowID_list = list(set(rowID_list))
                    data_modify['rowID']=rowID_list
                    data_modify['s_context']=s_context
                    data_modify['s_words']=s_words
                    data_modify['insert_context']=insert_context
                    self.mongo_collection.insert('COJT_ConceptCO_test004', data_modify)
                    # print(data_modify)
            # print(sentence_dict)
        return 'COJT_ConceptCO_test004'

    #根据最小生成树查找（扩展从起始节点到遵循标签过滤器的最大级别的可到达的生成树）
    def spanningTree(self,node,newords):
        for l in range(len(newords)):
            startNode=node
            list_word = newords.copy()
            del list_word[l]
            # print(list_word)
            y = ""
            for m in range(len(list_word)):
                if m == 0:
                    y = "\"" + list_word[m] + "\""
                elif 0 < m < len(list_word) - 1:
                    y = y + ",\"" + list_word[m] + "\""
                elif m == len(list_word) - 1:
                    y = y + ",\"" + list_word[m] + "\""
            cql = 'MATCH(p: Concept{name:' + "\"" + startNode + "\"" + '})\n'
            cql = cql + 'MATCH(end: Concept)\n'
            cql = cql + 'WHERE end.name  IN [' + y + ']\n'
            cql = cql + 'WITH  p, collect(end)  AS   endNodes \n'
            cql = cql + 'CALL apoc.path.spanningTree(p, { \n'
            cql = cql + '    minLevel: 1,\n'
            cql = cql + '    maxLevel: 3,\n'
            cql = cql + '    endNodes: endNodes \n'
            cql = cql + '})\n'
            cql = cql + 'YIELD path\n'
            cql = cql + 'RETURN path;'
            graphdata = self.g.run(cql).data()
            return graphdata

    #查寻本体图谱 是否存在 语义网识别出的 本体   rowID
    def cographdata(self, co):
        cql='match (p:COJT1:ConceptCO{name:'+"\""+co+"\""+'}) return p.name , p.rowID'
        graphdata = self.g.run(cql).data()
        return graphdata


# if __name__ == '__main__':
#     handler = OntologyIdentify()
#     handler.read_words()
