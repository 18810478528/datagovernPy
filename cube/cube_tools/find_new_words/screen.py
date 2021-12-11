#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import pymongo
import pandas as pd
import numpy as np
import docx
import re
from config import BasePathConfig
from cube.database.mongo.base_func import MongoDBOP

class Screening(object):
    def __init__(self, first_file_path, second_file_path, general_file_path, industry_name):
        # 基础类型
        self.sample_type = '/root/data_govern/ontology_data/sample_type.xlsx'
        # self.participles_res = 'participles_res.xlsx'
        self.mongo_obj = MongoDBOP()
        self.collection_two = self.mongo_obj.db['new_two_words']
        self.collection_three = self.mongo_obj.db['new_three_words']
        self.collection_four = self.mongo_obj.db['new_four_words']
        self.collection_five = self.mongo_obj.db['new_five_words']
        self.collection_six = self.mongo_obj.db['new_six_words']
        self.collection_seven = self.mongo_obj.db['new_seven_words']
        self.collection_eight = self.mongo_obj.db['new_eight_words']

        self.mongo_obj = MongoDBOP()
        # 专业文章  石油
        self.first_file_path = first_file_path
        # 另外一个专业文章   医疗
        self.second_file_path = second_file_path
        # 通用文章
        self.general_file_path = general_file_path
        #原有词库文件地址
        self.originally_path = '/root/data_govern/ontology_data/dictionary1.xlsx'
        # 专用库
        mongo_obj_special = MongoDBOP()
        self.special_collection = mongo_obj_special.db['test_special']
        # 通用库
        mongo_obj_general = MongoDBOP()
        self.general_collection = mongo_obj_general.db['test_general']
        # 行业库
        mongo_obj_industry = MongoDBOP()
        self.industry_collection = mongo_obj_industry.db[industry_name]
        # 专业样本库
        mongo_obj_special_sample = MongoDBOP()
        self.special_sample = mongo_obj_special_sample.db['special_sample']
        # 行业样本库
        mongo_obj_industry_sample = MongoDBOP()
        self.industry_sample = mongo_obj_industry_sample.db['industry_sample']
        # 通用样本库
        mongo_obj_general_sample = MongoDBOP()
        self.general_sample = mongo_obj_general_sample.db['general_sample']
    def major(self):

        # 原有词库文件 按照是否专用入库  专用库    test_special    通用库   test_general    行业库  test_industry
        self.put_to_mongo()
        #(1)
        # 对接收到得三篇文章进行分析      专业文章   行业文章   通用文章

    def find_new_words(self):
        store_path = BasePathConfig.upload_path
        # 专用--石油
        special_word_list = self.get_special_word_list(self.first_file_path)
        # 专用--医疗
        material_word_list = self.get_special_word_list(self.second_file_path)
        # 通用--作文
        otherwise_special_list = self.get_special_word_list(self.general_file_path)

        # 专用--石油完整字符串
        special_str = self.get_str(special_word_list)
        #print('专用--石油文章总字数',len(special_str))
        # 专用--医疗完整字符串
        material_str = self.get_str(material_word_list)
        #print('专用--医疗文章总字数',len(material_str))
        # 通用--作文完整字符串
        otherwise_special_str = self.get_str(otherwise_special_list)
        #print('通用--作文总字数',len(otherwise_special_str))

        #去重-----------------------------------------------------------------
        # 专用--石油字组词集合-
        special_words_set = self.get_spcial_words_list(special_word_list)
        special_list = []
        for item in special_words_set:
            special_dict = {}
            special_dict['word'] = item
            special_list.append(special_dict)
        self.special_sample.insert_many(special_list)
        #print('专用--石油总词数', len(special_words_set))
        # 通用医疗---词集合
        material_words_set = self.get_spcial_words_list(material_word_list)
        material_list = []
        for item in material_words_set:
            material_dict = {}
            material_dict['word'] = item
            material_list.append(material_dict)
        self.general_sample.insert_many(material_list)
        # 其他行业---词集合
        other_special_words_set = self.get_spcial_words_list(otherwise_special_list)
        other_list = []
        for item in other_special_words_set:
            other_dict = {}
            other_dict['word'] = item
            other_list.append(other_dict)
        self.industry_collection.insert_many(other_list)
        # 专用--石油----单个字---集合------------去重----------------------
        special_high_set = self.get_oneword_timeset(special_str)
        #专用--医疗  单个字---集合------------去重----------------------
        material_high_set = self.get_oneword_timeset(material_str)
        #通用--作文单个字---集合------------去重----------------------
        otherwise_special_high_set = self.get_oneword_timeset(otherwise_special_str)


        # 均值去噪
        # 专用词频次字典
        special_dict = self.mean_dict(special_words_set,special_str)
        # print('专用词频次字典长度',len(special_dict))
        # 分组
        # 均值去噪
        res_set = set()
        # 不成词得词集合
        remove_set = set()
        res_one = self.mean_dict_grouping(special_dict, 1)
        res_two = self.mean_dict_grouping(special_dict, 2)
        res_three = self.mean_dict_grouping(special_dict, 3)
        res_four = self.mean_dict_grouping(special_dict, 4)
        res_five = self.mean_dict_grouping(special_dict, 5)
        res_six = self.mean_dict_grouping(special_dict, 6)
        res_seven = self.mean_dict_grouping(special_dict, 7)
        res_eight = self.mean_dict_grouping(special_dict, 8)
        res_nine = self.mean_dict_grouping(special_dict, 9)




        # 2-1
        for i in res_two:
            if res_two.get(i) == 1:
                continue
            for j in res_one:
                if j in i:
                    if res_two.get(i) >= 2:#两个字频次大于2 的 保留
                        res_set.add(i)
        # print(res_set)
        # 3-2
        for i in res_three.keys():
            if res_three.get(i) == 1:
                continue
            q = i[:2]
            if res_three.get(i) / res_two.get(q, 100000) >= 0.8:
                res_set.add(i)
                remove_set.add(q)
            p = i[1:]
            if res_three.get(i) / res_two.get(p, 100000) >= 0.8:
                res_set.add(i)
                remove_set.add(p)
        # print(res_set)
        # 4-3
        for i in res_four.keys():
            if res_four.get(i) == 1:
                continue
            q = i[:3]
            if res_four.get(i) / res_three.get(q, 100000) >= 0.8:
                res_set.add(i)
                remove_set.add(q)
            p = i[1:]
            if res_four.get(i) / res_three.get(p, 100000) >= 0.8:
                res_set.add(i)
                remove_set.add(p)
        # print(res_set)
        # 5-4
        for i in res_five.keys():
            if res_five.get(i) == 1:
                continue
            q = i[:4]
            if res_five.get(i) / res_four.get(q, 100000) >= 0.8:
                res_set.add(i)
                remove_set.add(q)
            p = i[1:]
            if res_five.get(i) / res_four.get(p, 100000) >= 0.8:
                res_set.add(i)
                remove_set.add(p)
        # print(res_set)
        # 6-5
        for i in res_six.keys():
            if res_six.get(i) == 1:
                continue
            q = i[:5]
            if res_six.get(i) / res_five.get(q, 100000) >= 0.8:
                res_set.add(i)
                remove_set.add(q)
            p = i[1:]
            if res_six.get(i) / res_five.get(p, 100000) >= 0.8:
                res_set.add(i)
                remove_set.add(p)
        # print(res_set)
        # 7-6
        for i in res_seven.keys():
            if res_seven.get(i) == 1:
                continue
            q = i[:6]
            if res_seven.get(i) / res_six.get(q, 100000) >= 0.8:
                res_set.add(i)
                remove_set.add(q)
            p = i[1:]
            if res_seven.get(i) / res_six.get(p, 100000) >= 0.8:
                res_set.add(i)
                remove_set.add(p)
        # print(res_set)
        # 8-7
        for i in res_eight.keys():
            if res_eight.get(i) == 1:
                continue
            q = i[:7]
            if res_eight.get(i) / res_seven.get(q, 100000) >= 0.8:
                res_set.add(i)
                remove_set.add(q)
            p = i[1:]
            if res_eight.get(i) / res_seven.get(p, 100000) >= 0.8:
                res_set.add(i)
                remove_set.add(p)
        # 9-8
        for i in res_nine.keys():
            if res_nine.get(i) == 1:
                continue
            q = i[:8]
            if res_nine.get(i) / res_eight.get(q, 100000) >= 0.8:
                res_set.add(i)
                remove_set.add(q)
            p = i[1:]
            if res_nine.get(i) / res_eight.get(p, 100000) >= 0.8:
                res_set.add(i)
                remove_set.add(p)
        # print(res_set)
        # print(len(res_set))

        # 专业文章1,2和通用文章-----------交集----------------------------------------
        all_words_set = special_high_set & material_high_set & otherwise_special_high_set
        #print(all_words_set)
        #输出excle------------------------
        # all_file = open('result.xls','w',encoding='utf-8')
        # for item in all_words_set:
        #     times = special_str.count(item)
        #     all_file.write(item)
        #     all_file.write('\t')
        #     all_file.write(str(times))
        #     all_file.write('\n')
        # print('通用文章和专用文章出现字数交集长度：\n',len(all_words_set))
        # 重合的字   在专业1文章中出现次数
        special_result_list = self.get_part(special_str, all_words_set)
        # 重合的字 在专业1文章中出现的次数 排序
        # special_result = sorted(special_result_list.items(), key=lambda x: x[1], reverse=True)
        # 重合的字 在专业2文章中出现的次数
        material_result_list = self.get_part(material_str, all_words_set)
        # 重合的字   在在专业2文章中出现的次数 排序
        # material_result = sorted(material_result_list.items(), key=lambda x: x[1], reverse=True)
        # 重合的字   在通用行业出现次数
        otherwise_special_result_list = self.get_part(otherwise_special_str,all_words_set)
        # 重合的字   在通用文章出现次数 排序
        # otherwise_special_result = sorted(otherwise_special_result_list.items(), key=lambda x: x[1], reverse=True)

        # 定义新字典
        new_result= {}
        # 1.增加权重   1石化：48059  1179 ，2医药： 46453  1530 ，3作文： 85083   2901  -------------------------------------
        porprotion = (len(material_str) + len(otherwise_special_str))/len(special_str)
        for item in all_words_set:
            sum = material_result_list[item] + otherwise_special_result_list[item] - special_result_list[item]\
                  *porprotion
            new_result[item] = sum

        # 增加权重后 排序
        all_result = sorted(new_result.items(), key=lambda x: x[1],reverse=True)
        #输出------单个字最终频次 结果
        # res = open('one_words.xls','w',encoding='utf-8')
        # for item in all_result:
        #     res.write(str(item))
        #     res.write('\n')

        # 2.提取交集后的---前40%   911*.04=364   根据结果继续调整------------------------------------------------------------
        dict_slice_list = list(all_result)[0:int(len(all_result)*0.4)]
        print(dict_slice_list)

        # dict_slice_list_high = list(all_result)[0:int(len(all_result)*0.7)]
        # print('交集前40%高频',len(dict_slice_list))

        # 3.组词，算离散度----------------------------------------------------------------------------------------------
        # 前40%字典
        new_dict = {}
        for item in dict_slice_list:
            times = special_str.count(item[0])
            new_dict[item[0]] = times

        # 移除带有通用字的词

        for one in new_dict.keys():
            for item in res_set:
                if one in item:
                    remove_set.add(item)
        res_set = res_set - remove_set

        # print('交集前40%放入字典',len(new_dict))
        # 前70字典
        # new_dict_seven = {}
        # for item in dict_slice_list_high:
        #     times = special_str.count(item[0])
        #     new_dict_seven[item[0]] = times
        # print(new_dict_seven)
        # print('交集前70%放入字典', len(new_dict_seven))



        # 开始组词==========组2个字的词---------------------------------------------------------------------------------
        #eg: 井筒---井p1,10： 筒p2,20    井筒p3    p1/p3
        two_words = set()
        for item in res_set:
            if len(item) == 2:
                two_words.add(item)
        res = open('first_two_words.xls', 'w', encoding='utf-8')
        for item in two_words:
            res.write(item)
            res.write('\n')
            # 空集合，放离散后的结果
        two_add_set = set()

        for item in two_words:  # 第一次去噪后两个字的结果集合
            # print(item)
            if len(item) == 2:
                # 如果两个字同时存在前40%
                if item[0] in new_dict.keys() and item[1] in new_dict.keys():
                    # 取频次小的字频次 和 两个字在全文中的频次
                    if new_dict.get(item[0]) <= new_dict.get(item[1]):
                        if 0.8< (new_dict.get(item[0])) /(special_str.count(item))<1.5 :
                            # print(new_dict.get(item[0]))
                            # print(special_str.count(item))
                            # 加入新集合
                            two_add_set.add(item)
                    # 走到这说明第二个字频次小
                    elif new_dict.get(item[1]) < new_dict.get(item[0]):
                        if 0.8< (new_dict.get(item[1])) /(special_str.count(item))<1.5:
                            # print(special_str.count(item))
                            # print(new_dict.get(item[1]))
                            # 加入新集合
                            two_add_set.add(item)
                # 如果第一个字存在前40%
                elif item[0] in new_dict.keys():
                    if 0.8 < (new_dict.get(item[0])) / (special_str.count(item)) < 1.5:
                        # print(special_str.count(item))
                        # print(new_dict.get(item[0]))
                        # 加入新集合
                        two_add_set.add(item)
                # 如果第二个字存在前40%
                elif item[1] in new_dict.keys():
                    if 0.8< (new_dict.get(item[1])) /(special_str.count(item))<1.5:
                        # print(special_str.count(item))
                        # print(new_result.get(item[1]))
                        # 加入新集合
                        two_add_set.add(item)
                else:
                    two_add_set.add(item)
        # print('分组后的2个字的长度', len(res_two))
        # print('第一次去噪后2个字长度', len(two_words))
        # print('第二次去噪后的2个字的长度',len(two_add_set))
        res = open('two_result.xls','w',encoding='utf-8')
        new_two_list = []
        for item in two_add_set:
            times = special_str.count(item)
            res.write(item)
            res.write('\t')
            res.write(str(times))
            res.write('\n')
            new_two_dict = {"word": item, 'n': times}
            new_two_list.append(new_two_dict)
            # print(new_two_list)

        # 组3个字的词---------------------------------------------------------------------------------
        # 井筒液---井筒p1,10： 液p2,20    井筒液p3    p1/p3
        three_words = set()
        for item in res_set:
            if len(item) == 3:
                three_words.add(item)
        # res = open('first_three_words.xls', 'w', encoding='utf-8')
        # for item in three_words:
        #     times = special_str.count(item)
        #     res.write(item)
        #     res.write('\t')
        #     res.write(str(times))
        #     res.write('\n')
        # 空集合，放离散后的结果
        three_add_set = set()
        for item in three_words:  # 第一次去噪后3个字的结果集合
            if len(item) == 3:
                # 如果两个词同时存在-  井筒   筒液--------------------------------------------------
                if item[:2] in two_add_set and item[1:] in two_add_set:
                    # 取频次小的词频次 和 三个字在全文中的频次
                    #第一个词频次小
                    if special_str.count(item[:2]) <= special_str.count(item[1:]):
                        if 0.6<special_str.count(item[:2])/(special_str.count(item)) <1.5:
                            three_add_set.add(item)
                    # 第二个词频次小
                    elif special_str.count(item[:2]) > special_str.count(item[1:]):
                        if 0.6<special_str.count(item[1:])/(special_str.count(item)) <1.5:
                            # 加入新集合
                            three_add_set.add(item)
                # 如果第一个词存在-----------前2字组的词和第 3个字 比较频次 取 频次小的------------------------------
                elif item[:2] in two_add_set:
                    if special_str.count(item[:2]) <= special_str.count(item[2]):
                        if 0.6 < special_str.count(item[:2]) / (special_str.count(item)) < 1.5:
                            three_add_set.add(item)
                    elif special_str.count(item[:2]) > special_str.count(item[2]):
                        if 0.6 < special_str.count(item[2]) / (special_str.count(item)) < 1.5:
                            three_add_set.add(item)
                        
>>>>>>> dev
                # 如果第2个词存在-----------前2字组的词和第 3个字 比较频次 取 频次小的------------------------------
                elif item[1:] in two_add_set:
                    # if  0.8<special_str.count(item[1:])/(special_str.count(item)) <1.5:
                    #     # 加入新集合
                    #     three_add_set.add(item)

                    if special_str.count(item[1:]) <= special_str.count(item[0]):
                        if 0.6 < special_str.count(item[1:]) / (special_str.count(item)) < 1.5:
                            three_add_set.add(item)
                    elif special_str.count(item[1:]) > special_str.count(item[0]):
                        if 0.6 < special_str.count(item[0]) / (special_str.count(item)) < 1.5:
                            three_add_set.add(item)
                        
>>>>>>> dev
                #2个字的词不存在 --分成--单个字处理--------------------------------------------------
                elif item[0] in new_dict.keys() and item[1] in new_dict.keys() and item[2] in new_dict.keys():
                    # 取频次小的字频次 和 3个字在全文中的频次
                    if new_dict.get(item[0]) <= new_dict.get(item[1]) and  new_dict.get(item[0]) <= new_dict.get(item[2])   :
                        if 0.6 < (new_dict.get(item[0])) / (special_str.count(item)) < 1.5:
                            three_add_set.add(item)
<<<<<<< HEAD

=======
                        
>>>>>>> dev
                    if new_dict.get(item[1]) <= new_dict.get(item[2]) and new_dict.get(item[1]) <= new_dict.get(item[0]):
                        if 0.6 < (new_dict.get(item[1])) / (special_str.count(item)) < 1.5:
                            # print(new_dict.get(item[0]))
                            # print(special_str.count(item))
                            # 加入新集合
                            three_add_set.add(item)
<<<<<<< HEAD

=======
                        
>>>>>>> dev
                    if new_dict.get(item[2]) <= new_dict.get(item[1]) and new_dict.get(item[2]) <= new_dict.get(item[0]):
                        if 0.6 < (new_dict.get(item[2])) / (special_str.count(item)) < 1.5:
                            # print(new_dict.get(item[0]))
                            # print(special_str.count(item))
                            # 加入新集合
                            three_add_set.add(item)
<<<<<<< HEAD

=======
                        
>>>>>>> dev
                else:
                    three_add_set.add(item)
        res = open('second_three_words.xls', 'w', encoding='utf-8')
        new_three_list = []
        for item in three_add_set:
            times = special_str.count(item)
            res.write(item)
            res.write('\t')
            res.write(str(times))
            res.write('\n')
            new_three_dict = {"word": item, 'n': times}
            new_three_list.append(new_three_dict)

        # print('分组后的3个字的长度', len(res_three))
        # print('第一次去噪后的两个字的长度', len(three_words))
        # print('第二次去噪后的两个字的长度', len(three_add_set))
        # print(three_add_set)



        # 组4个字的词---------------------------------------------------------------------------------
        # 井筒工程---井筒工p1,10： 筒工程p2,20    井筒工程    p1/p3
        # 需要删除的空集合
        remove_three_set = set()
        # 四个字存放的结果集合
        four_words = set()
        for item in res_set:
            if len(item) == 4:
                four_words.add(item)
        four_add_set = set()
        for item in four_words:  # 第一次去噪后4个字的结果集合
            # 如果两个词同时存在-  井筒工   筒工程----------------0123----------------------------------
            if item[:3] in three_add_set and item[1:] in three_add_set:
                # 取频次小的词频次 和 4个字在全文中的频次
                # 第一个词频次小
                if special_str.count(item[:3]) <= special_str.count(item[1:]):
                    if 0.6 < special_str.count(item[:3]) / (special_str.count(item)) < 1.5:
                        four_add_set.add(item)
                        # 移除三个字的  长词优先原则
                        #remove_three_set.add(item[:3])
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                # 第二个词频次小
                elif special_str.count(item[:3]) > special_str.count(item[1:]):
                    if 0.6 < special_str.count(item[1:]) / (special_str.count(item)) < 1.5:
                        # 加入新集合
                        four_add_set.add(item)
                        # 移除三个字的  长词优先原则
                        #remove_three_set.add(item[2:])
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 如果第一个词存在-----------前3字组的词和第 4个字 比较频次 取 频次小的------0123------------------------
            elif item[:3] in three_add_set:
                if special_str.count(item[:3]) <= special_str.count(item[3]):
                    if 0.6 < special_str.count(item[:3]) / (special_str.count(item)) < 1.5:
                        four_add_set.add(item)
                        # 删除三个字集合中的存在的词
                        # three_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[:3]) > special_str.count(item[3]):
                    if 0.6 < special_str.count(item[3]) / (special_str.count(item)) < 1.5:
                        four_add_set.add(item)
                        # 删除三个字集合中的存在的词
                        # three_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 如果第2个词存在-----------后3字组的词和第 1个字 比较频次 取 频次小的------------------------------
            elif item[1:] in three_add_set:
                # if  0.8<special_str.count(item[1:])/(special_str.count(item)) <1.5:
                #     # 加入新集合
                #     three_add_set.add(item)
                if special_str.count(item[1:]) <= special_str.count(item[0]):
                    if 0.6 < special_str.count(item[1:]) / (special_str.count(item)) < 1.5:
                        four_add_set.add(item)
                        # 删除三个字集合中的存在的词
                        # three_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:]) > special_str.count(item[0]):
                    if 0.6 < special_str.count(item[0]) / (special_str.count(item)) < 1.5:
                        four_add_set.add(item)
                        # 删除三个字集合中的存在的词
                        # three_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 三个字的词不存在   拆成两个字的词
            # 两个字的词同时存在    井筒 工程  筒工  01  12  23
            elif item[:2] in two_add_set and item[2:] in two_add_set and item[1:3] in two_add_set:
                #取频次小的做离散度分析
                if special_str.count(item[2:]) <= special_str.count(item[:2]) and special_str.count(item[2:])<= special_str.count(item[1:3]):
                    if 0.6 < special_str.count(item[2:]) / (special_str.count(item)) < 1.5:
                        four_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[:2]) <= special_str.count(item[1:3]) and  special_str.count(item[:2]) <= special_str.count(item[2:]):
                    if 0.6 < special_str.count(item[:2]) / (special_str.count(item)) < 1.5:
                        four_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:3]) <= special_str.count(item[2:]) and special_str.count(item[1:3]) <= special_str.count(item[:2]):
                    if 0.6 < special_str.count(item[1:3]) / (special_str.count(item)) < 1.5:
                        four_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 第一个词  和第二个词 存在
            elif item[:2] in two_add_set and item[1:3] in two_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[:2]) <= special_str.count(item[1:3]):
                    if 0.6 < special_str.count(item[:2]) / (special_str.count(item)) < 1.5:
                        four_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[:2]) > special_str.count(item[1:3]):
                    if 0.6 < special_str.count(item[1:3]) / (special_str.count(item)) < 1.5:
                        four_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 第一个词和第三个词存在
            elif item[:2] in two_add_set and item[2:] in two_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[:2]) <= special_str.count(item[2:]):
                    if 0.6 < special_str.count(item[:2]) / (special_str.count(item)) < 1.5:
                        four_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[:2]) > special_str.count(item[2:]):
                    if 0.6 < special_str.count(item[2:]) / (special_str.count(item)) < 1.5:
                        four_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 第二个词和第三个词存在
            elif item[1:3] in two_add_set and item[2:] in two_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[1:3]) <= special_str.count(item[2:]):
                    if 0.6 < special_str.count(item[1:3]) / (special_str.count(item)) < 1.5:
                        four_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:3]) > special_str.count(item[2:]):
                    if 0.6 < special_str.count(item[2:]) / (special_str.count(item)) < 1.5:
                        four_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 第一个词存在
            elif item[:2] in two_add_set:
                if 0.6 < special_str.count(item[:2]) / (special_str.count(item)) < 1.5:
                    four_add_set.add(item)
                    # 删除2个字集合中的存在的词
                    # two_add_set.discard(item)
                else:
                    remove_set.add(item)
            # 第二个词存在
            elif item[1:3] in two_add_set:
                if 0.6 < special_str.count(item[1:3]) / (special_str.count(item)) < 1.5:
                    four_add_set.add(item)
                else:
                    remove_set.add(item)
            # 第三个词存在
            elif item[2:] in two_add_set:
                if 0.6 < special_str.count(item[2:]) / (special_str.count(item)) < 1.5:
                    four_add_set.add(item)
                else:
                    remove_set.add(item)
            # 2个字 和 3个字的词不存在 --分成--单个字处理---井 筒 工 程-----------------------------------------------
            elif item[0] in new_dict.keys() and item[1] in new_dict.keys() and item[2] in new_dict.keys() and item[3] in new_dict.keys():
                # 取频次小的字频次 和 4个字在全文中的频次
                if new_dict.get(item[0]) <= new_dict.get(item[1]) and new_dict.get(item[0]) <= new_dict.get(
                        item[2]) and new_dict.get(item[0]) <= new_dict.get(item[3]):
                    if 0.9 < (new_dict.get(item[0])) / (special_str.count(item)) < 1.1:
                        four_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif new_dict.get(item[1]) <= new_dict.get(item[0]) and new_dict.get(item[1]) <= new_dict.get(
                        item[2]) and new_dict.get(item[1]) <= new_dict.get(item[3]):
                    if 0.9 < (new_dict.get(item[1])) / (special_str.count(item)) < 1.1:
                        four_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif new_dict.get(item[2]) <= new_dict.get(item[0]) and new_dict.get(item[2]) <= new_dict.get(
                        item[2]) and new_dict.get(item[1]) <= new_dict.get(item[3]):
                    if 0.9 < (new_dict.get(item[2])) / (special_str.count(item)) < 1.1:
                        # 加入新集合
                        four_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif new_dict.get(item[3]) <= new_dict.get(item[0]) and new_dict.get(item[3]) <= new_dict.get(
                        item[1]) and new_dict.get(item[3]) <= new_dict.get(item[2]):
                    if 0.9 < (new_dict.get(item[3])) / (special_str.count(item)) < 1.1:
                        # 加入新集合
                        four_add_set.add(item)
                        # print(new_dict.get(item[0]))
                        # print(special_str.count(item))
                        # 加入新集合
                    


            else:
                four_add_set.add(item)
        res = open('second_four_words.xls', 'w', encoding='utf-8')
        new_four_list = []
        for item in four_add_set:
            times = special_str.count(item)
            res.write(item)
            res.write('\t')
            res.write(str(times))
            res.write('\n')
            new_four_dict = {"word": item, 'n': times}
            new_four_list.append(new_four_dict)

        # print('分组后的4个字的长度', len(res_four))
        # print('第一次去噪后的4个字的长度', len(four_words))
        # print('第二次去噪后的4个字的长度', len(four_add_set))
        # print(four_add_set)


        # 组5个字的词---------------------------------------------------------------------------------
        # 钻井液密度---钻井液密 p1,10： 井液密度p2,20    钻井液密度    p1/p3
        # 五个字存放的结果集合
        five_words = set()
        for item in res_set:
            if len(item) == 5:
                five_words.add(item)
        five_add_set = set()
        for item in five_words:  # 第一次去噪后5个字的结果集合
            # 如果两个词同时存在-  钻井液密   井液密度---------0123    1234-----------------------------------------
            if item[:4] in four_add_set and item[1:] in four_add_set:
                # 取频次小的词频次 和 5个字在全文中的频次
                # 第一个词频次小
                if special_str.count(item[:4]) <= special_str.count(item[1:]):
                    if 0.6 < special_str.count(item[:4]) / (special_str.count(item)) < 1.5:
                        five_add_set.add(item)
                        # 移除三个字的  长词优先原则
                        #remove_three_set.add(item[:3])
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                # 第二个词频次小
                elif special_str.count(item[:4]) > special_str.count(item[1:]):
                    if 0.6 < special_str.count(item[1:]) / (special_str.count(item)) < 1.5:
                        # 加入新集合
                        five_add_set.add(item)
                        # 移除三个字的  长词优先原则
                        #remove_three_set.add(item[2:])
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 如果第一个词存在-----------前4字组的词和第 5个字 比较频次 取 频次小的----------01234--------------------
            elif item[:4] in four_add_set:
                if special_str.count(item[:4]) <= special_str.count(item[4]):
                    if 0.6 < special_str.count(item[:4]) / (special_str.count(item)) < 1.5:
                        five_add_set.add(item)
                        # 删除三个字集合中的存在的词
                        # three_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[:4]) > special_str.count(item[4]):
                    if 0.6 < special_str.count(item[4]) / (special_str.count(item)) < 1.5:
                        five_add_set.add(item)
                        # 删除三个字集合中的存在的词
                        # three_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 如果第2个词存在-----------后4字组的词和第 1个字 比较频次 取 频次小的------------------------------
            elif item[1:] in four_add_set:
                # if  0.8<special_str.count(item[1:])/(special_str.count(item)) <1.5:
                #     # 加入新集合
                #     three_add_set.add(item)
                if special_str.count(item[1:]) <= special_str.count(item[0]):
                    if 0.6 < special_str.count(item[1:]) / (special_str.count(item)) < 1.5:
                        five_add_set.add(item)
                        # 删除三个字集合中的存在的词
                        # three_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:]) > special_str.count(item[0]):
                    if 0.6 < special_str.count(item[0]) / (special_str.count(item)) < 1.5:
                        five_add_set.add(item)
                        # 删除三个字集合中的存在的词
                        # three_add_set.discard(item)
                    
            # 如果 四个字的词不存在  拆成 三个字   钻井液 :3  井液密 1:4  液密度  2:
            # 如果同时存在
            elif item[:3] in three_add_set and item[1:4] in three_add_set and item[2:] in three_add_set:
                # 取频次小的
                if special_str.count(item[:3]) <= special_str.count(item[1:4]) and special_str.count(item[:3])<= special_str.count(item[2:]):
                    if 0.6 < special_str.count(item[:3]) / (special_str.count(item)) < 1.5:
                        five_add_set.add(item)
<<<<<<< HEAD

                if special_str.count(item[1:4]) <= special_str.count(item[:3]) and special_str.count(item[1:4])<= special_str.count(item[2:]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        five_add_set.add(item)

                if special_str.count(item[:2]) <= special_str.count(item[:3]) and special_str.count(item[:2])<= special_str.count(item[1:4]):
                    if 0.6 < special_str.count(item[:2]) / (special_str.count(item)) < 1.5:
                        five_add_set.add(item)

=======
                    
                if special_str.count(item[1:4]) <= special_str.count(item[:3]) and special_str.count(item[1:4])<= special_str.count(item[2:]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        five_add_set.add(item)
                    
                if special_str.count(item[:2]) <= special_str.count(item[:3]) and special_str.count(item[:2])<= special_str.count(item[1:4]):
                    if 0.6 < special_str.count(item[:2]) / (special_str.count(item)) < 1.5:
                        five_add_set.add(item)
                    
>>>>>>> dev
            # 如果钻井液 :3  井液密 1:4 在
            elif item[:3] in three_add_set and item[1:4] in three_add_set:
                # 取频次小的
                if special_str.count(item[:3]) <= special_str.count(item[1:4]):
                    if 0.6 < special_str.count(item[:3]) / (special_str.count(item)) < 1.5:
                        five_add_set.add(item)
<<<<<<< HEAD

                if special_str.count(item[:3]) > special_str.count(item[1:4]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        five_add_set.add(item)

=======
                    
                if special_str.count(item[:3]) > special_str.count(item[1:4]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        five_add_set.add(item)
                    
>>>>>>> dev
            # 如果 井液密 1:4  液密度  2： 在
            elif item[1:4] in three_add_set and item[2:] in three_add_set:
                # 取频次小的
                if special_str.count(item[1:4]) <= special_str.count(item[2:]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        five_add_set.add(item)
<<<<<<< HEAD

                if special_str.count(item[1:4]) > special_str.count(item[2:]):
                    if 0.6 < special_str.count(item[2:]) / (special_str.count(item)) < 1.5:
                        five_add_set.add(item)

=======
                    
                if special_str.count(item[1:4]) > special_str.count(item[2:]):
                    if 0.6 < special_str.count(item[2:]) / (special_str.count(item)) < 1.5:
                        five_add_set.add(item)
                    
>>>>>>> dev
            # 如果 钻井液 :3  液密度  2： 在
            elif item[:3] in three_add_set and item[2:] in three_add_set:
                # 取频次小的
                if special_str.count(item[:3]) <= special_str.count(item[2:]):
                    if 0.6 < special_str.count(item[:3]) / (special_str.count(item)) < 1.5:
                        five_add_set.add(item)
<<<<<<< HEAD

                if special_str.count(item[:3]) > special_str.count(item[2:]):
                    if 0.6 < special_str.count(item[2:]) / (special_str.count(item)) < 1.5:
                        five_add_set.add(item)

=======
                    
                if special_str.count(item[:3]) > special_str.count(item[2:]):
                    if 0.6 < special_str.count(item[2:]) / (special_str.count(item)) < 1.5:
                        five_add_set.add(item)
                    
>>>>>>> dev
            # 如果钻井液 :3 在
            elif item[:3] in three_add_set :
                if 0.6 < special_str.count(item[:3]) / (special_str.count(item)) < 1.5:
                    five_add_set.add(item)
                else:
                    remove_set.add(item)
            # 如果 井液密 1:4 在
            elif item[1:4] in three_add_set :
                if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                    five_add_set.add(item)
                else:
                    remove_set.add(item)
            # # 如果钻井液 2： 在
            elif item[2:] in three_add_set :
                if 0.6 < special_str.count(item[2:]) / (special_str.count(item)) < 1.5:
                    five_add_set.add(item)
                else:
                    remove_set.add(item)
            # 三个字的词不存在   拆成两个字的词
            # 两个字的词同时存在    钻井  ：2 井液 1:3 液密 2:4 密度3：
            elif item[:2] in two_add_set and item[1:3] in two_add_set and item[2:4]in two_add_set and item[3:] in two_add_set:
                #取频次小的做离散度分析
                if special_str.count(item[:2]) <= special_str.count(item[1:3]) and special_str.count(item[:2])<= special_str.count(item[2:4]) \
                        and special_str.count(item[:2])<= special_str.count(item[2:4]):
                    if 0.6 < special_str.count(item[:2]) / (special_str.count(item)) < 1.5:
                        five_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:3]) <= special_str.count(item[:2]) and  special_str.count(item[1:3]) <= special_str.count(item[2:4]) \
                        and special_str.count(item[1:3])<= special_str.count(item[2:4]):
                    if 0.6 < special_str.count(item[1:3]) / (special_str.count(item)) < 1.5:
                        five_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[2:4]) <= special_str.count(item[:2]) and special_str.count(item[2:4]) <= special_str.count(item[1:3]) \
                        and special_str.count(item[2:4])<= special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[2:4]) / (special_str.count(item)) < 1.5:
                        five_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[3:]) <= special_str.count(item[:2]) and special_str.count(item[3:]) <= special_str.count(item[1:3]) \
                        and special_str.count(item[3:])<= special_str.count(item[2:4]):
                    if 0.6 < special_str.count(item[3:]) / (special_str.count(item)) < 1.5:
                        five_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            #  五个字拆成四个词  如果存在三个   钻井 ：2 井液 1:3 液密 2:4 密度3：
            # 钻井 ：2 井液 1:3 液密 2:4
            elif  item[:2] in two_add_set and item[1:3] in two_add_set and item[2:4]in two_add_set:
                # 取频次小的
                if special_str.count(item[:2]) <= special_str.count(item[1:3]) and special_str.count(
                        item[:2]) <= special_str.count(item[2:4]):
                    if 0.6 < special_str.count(item[:2]) / (special_str.count(item)) < 1.5:
                        five_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                if special_str.count(item[1:3]) <= special_str.count(item[:2]) and special_str.count(
                        item[1:3]) <= special_str.count(item[2:4]):
                    if 0.6 < special_str.count(item[1:3]) / (special_str.count(item)) < 1.5:
                        five_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                if special_str.count(item[2:4]) <= special_str.count(item[:2]) and special_str.count(
                        item[2:4]) <= special_str.count(item[1:3]):
                    if 0.6 < special_str.count(item[2:4]) / (special_str.count(item)) < 1.5:
                        five_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 井液 1:3 液密 2:4 密度3:
            elif  item[1:3] in two_add_set and item[2:4] in two_add_set and item[3:]in two_add_set:
                # 取频次小的
                if special_str.count(item[1:3]) <= special_str.count(item[2:4]) and special_str.count(
                        item[1:3]) <= special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[1:3]) / (special_str.count(item)) < 1.5:
                        five_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                if special_str.count(item[2:4]) <= special_str.count(item[1:3]) and special_str.count(
                        item[2:4]) <= special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[2:4]) / (special_str.count(item)) < 1.5:
                        five_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                if special_str.count(item[3:]) <= special_str.count(item[2:4]) and special_str.count(
                        item[3:]) <= special_str.count(item[1:3]):
                    if 0.6 < special_str.count(item[3:]) / (special_str.count(item)) < 1.5:
                        five_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 钻井 :2 井液 1:3  密度3:
            elif  item[:2] in two_add_set and item[1:3] in two_add_set and item[3:]in two_add_set:
                # 取频次小的
                if special_str.count(item[:2]) <= special_str.count(item[1:3]) and special_str.count(
                        item[:2]) <= special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[:2]) / (special_str.count(item)) < 1.5:
                        five_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                if special_str.count(item[1:3]) <= special_str.count(item[:2]) and special_str.count(
                        item[1:3]) <= special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[1:3]) / (special_str.count(item)) < 1.5:
                        five_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                if special_str.count(item[3:]) <= special_str.count(item[:2]) and special_str.count(
                        item[3:]) <= special_str.count(item[1:3]):
                    if 0.6 < special_str.count(item[3:]) / (special_str.count(item)) < 1.5:
                        five_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 钻井 ：2  液密 2:4 密度3：
            elif  item[:2] in two_add_set and item[3:] in two_add_set and item[2:4]in two_add_set:
                # 取频次小的
                if special_str.count(item[:2]) <= special_str.count(item[2:4]) and special_str.count(
                        item[:2]) <= special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[:2]) / (special_str.count(item)) < 1.5:
                        five_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                if special_str.count(item[2:4]) <= special_str.count(item[:2]) and special_str.count(
                        item[2:4]) <= special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[2:4]) / (special_str.count(item)) < 1.5:
                        five_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                if special_str.count(item[3:]) <= special_str.count(item[:2]) and special_str.count(
                        item[3:]) <= special_str.count(item[2:4]):
                    if 0.6 < special_str.count(item[3:]) / (special_str.count(item)) < 1.5:
                        five_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 五个字拆成四个词  如果存在2个   钻井 ：2 井液 1:3 液密 2:4 密度3：
            # 钻井 ：2 井液 1:3     1
            elif item[:2] in two_add_set and item[1:3] in two_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[:2]) <= special_str.count(item[1:3]):
                    if 0.6 < special_str.count(item[:2]) / (special_str.count(item)) < 1.5:
                        five_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[:2]) > special_str.count(item[1:3]):
                    if 0.6 < special_str.count(item[1:3]) / (special_str.count(item)) < 1.5:
                        five_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 钻井 ：2  液密 2:4    2
            elif item[:2] in two_add_set and item[2:4] in two_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[:2]) <= special_str.count(item[2:4]):
                    if 0.6 < special_str.count(item[:2]) / (special_str.count(item)) < 1.5:
                        five_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[:2]) > special_str.count(item[2:4]):
                    if 0.6 < special_str.count(item[2:4]) / (special_str.count(item)) < 1.5:
                        five_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 钻井 ：2  密度3：    3
            elif item[:2] in two_add_set and item[3:] in two_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[:2]) <= special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[:2]) / (special_str.count(item)) < 1.5:
                        five_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[:2]) > special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[:2]) / (special_str.count(item)) < 1.5:
                        five_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 井液 1:3 液密 2:4    4
            elif item[1:3] in two_add_set and item[2:4] in two_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[1:3]) <= special_str.count(item[2:4]):
                    if 0.6 < special_str.count(item[1:3]) / (special_str.count(item)) < 1.5:
                        five_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:3]) > special_str.count(item[2:4]):
                    if 0.6 < special_str.count(item[2:4]) / (special_str.count(item)) < 1.5:
                        five_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 井液 1:3  密度3：   5
            elif item[1:3] in two_add_set and item[3:] in two_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[1:3]) <= special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[1:3]) / (special_str.count(item)) < 1.5:
                        five_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:3]) > special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[3:]) / (special_str.count(item)) < 1.5:
                        five_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 液密 2:4  密度3：   6
            elif item[2:4] in two_add_set and item[3:] in two_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[2:4]) <= special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[2:4]) / (special_str.count(item)) < 1.5:
                        five_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[2:4]) > special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[3:]) / (special_str.count(item)) < 1.5:
                        five_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
                    


            # 第一个词存在  钻井 ：2 井液 1:3 液密 2:4 密度3：
            elif item[:2] in two_add_set:
                if 0.6 < special_str.count(item[:2]) / (special_str.count(item)) < 1.5:
                    five_add_set.add(item)
                    # 删除2个字集合中的存在的词
                    # two_add_set.discard(item)
                else:
                    remove_set.add(item)
            # 第二个词存在
            elif item[1:3] in two_add_set:
                if 0.6 < special_str.count(item[1:3]) / (special_str.count(item)) < 1.5:
                    five_add_set.add(item)
                else:
                    remove_set.add(item)
            # 第三个词存在
            elif item[2:4] in two_add_set:
                if 0.6 < special_str.count(item[2:4]) / (special_str.count(item)) < 1.5:
                    five_add_set.add(item)
                else:
                    remove_set.add(item)

            # 第四个词存在
            elif item[3:] in two_add_set:
                if 0.6 < special_str.count(item[3:]) / (special_str.count(item)) < 1.5:
                    five_add_set.add(item)
                else:
                    remove_set.add(item)
            else:
                five_add_set.add(item)
        res = open('second_five_words.xls', 'w', encoding='utf-8')
        new_five_list = []
        for item in five_add_set:
            times = special_str.count(item)
            res.write(item)
            res.write('\t')
            res.write(str(times))
            res.write('\n')
            new_five_dict = {"word": item, 'n': times}
            new_five_list.append(new_five_dict)

        # print('分组后的5个字的长度', len(res_five))
        # print('第一次去噪后的5个字的长度', len(five_words))
        # print('第二次去噪后的5个字的长度', len(five_add_set))
        # print(five_add_set)




        # 组6个字的词---------------------------------------------------------------------------------
        # 保证井眼通畅---保证井眼通 p1,10： 证井眼通畅p2,20    保证井眼通 p1/p3
        # 六个字存放的结果集合
        six_words = set()
        for item in res_set:
            if len(item) == 6:
                six_words.add(item)
        six_add_set = set()
        for item in six_words:  # 第一次去噪后6个字的结果集合
            # 如果2个词同时存在-  保证井眼通 证井眼通畅---------01234    12345-----------------------------------------
            if item[:5] in five_add_set and item[1:] in five_add_set:
                # 取频次小的词频次 和 6个字在全文中的频次
                # 第一个词频次小
                if special_str.count(item[:5]) <= special_str.count(item[1:]):
                    if 0.6 < special_str.count(item[:5]) / (special_str.count(item)) < 1.5:
                        six_add_set.add(item)
                        # 移除三个字的  长词优先原则
                        #remove_three_set.add(item[:3])
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                # 第二个词频次小
                elif special_str.count(item[:5]) > special_str.count(item[1:]):
                    if 0.6 < special_str.count(item[1:]) / (special_str.count(item)) < 1.5:
                        # 加入新集合
                        six_add_set.add(item)
                        # 移除三个字的  长词优先原则
                        #remove_three_set.add(item[2:])
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 如果第一个词存在-----------前5字组的词和第 6个字 比较频次 取 频次小的----------012345--------------------
            elif item[:5] in five_add_set:
                if special_str.count(item[:5]) <= special_str.count(item[5]):
                    if 0.6 < special_str.count(item[:5]) / (special_str.count(item)) < 1.5:
                        six_add_set.add(item)
                        # 删除三个字集合中的存在的词
                        # three_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[:5]) > special_str.count(item[5]):
                    if 0.6 < special_str.count(item[5]) / (special_str.count(item)) < 1.5:
                        six_add_set.add(item)
                        # 删除三个字集合中的存在的词
                        # three_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 如果第2个词存在-----------后5字组的词和第 1个字 比较频次 取 频次小的------------------------------
            elif item[1:] in five_add_set:
                # if  0.8<special_str.count(item[1:])/(special_str.count(item)) <1.5:
                #     # 加入新集合
                #     three_add_set.add(item)
                if special_str.count(item[1:]) <= special_str.count(item[0]):
                    if 0.6 < special_str.count(item[1:]) / (special_str.count(item)) < 1.5:
                        six_add_set.add(item)
                        # 删除三个字集合中的存在的词
                        # three_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:]) > special_str.count(item[0]):
                    if 0.6 < special_str.count(item[0]) / (special_str.count(item)) < 1.5:
                        six_add_set.add(item)
                        # 删除三个字集合中的存在的词
                        # three_add_set.discard(item)
                    


            # 如果 5个字的词不存在  拆成 4个字  保证井眼通畅 :    保证井眼 :4  证井眼通  1:5  井眼通畅  2:
            # 如果同时存在
            elif item[:4] in four_add_set and item[1:5] in four_add_set and item[2:] in four_add_set:
                # 取频次小的
                if special_str.count(item[:4]) <= special_str.count(item[1:5]) and special_str.count(item[:4])<= \
                        special_str.count(item[2:]):
                    if 0.6 < special_str.count(item[:3]) / (special_str.count(item)) < 1.5:
                        six_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                if special_str.count(item[1:5]) <= special_str.count(item[:4]) and special_str.count(item[1:5])<= \
                        special_str.count(item[2:]):
                    if 0.6 < special_str.count(item[1:5]) / (special_str.count(item)) < 1.5:
                        six_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                if special_str.count(item[2:]) <= special_str.count(item[:4]) and special_str.count(item[2:])<= \
                        special_str.count(item[1:5]):
                    if 0.6 < special_str.count(item[2:]) / (special_str.count(item)) < 1.5:
                        six_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 如果   保证井眼 :4  证井眼通  1:5 在
            elif item[:4] in four_add_set and item[1:5] in four_add_set:
                # 取频次小的
                if special_str.count(item[:4]) <= special_str.count(item[1:5]):
                    if 0.6 < special_str.count(item[:4]) / (special_str.count(item)) < 1.5:
                        six_add_set.add(item)
<<<<<<< HEAD

                if special_str.count(item[:4]) > special_str.count(item[1:5]):
                    if 0.6 < special_str.count(item[1:5]) / (special_str.count(item)) < 1.5:
                        six_add_set.add(item)

=======
                    
                if special_str.count(item[:4]) > special_str.count(item[1:5]):
                    if 0.6 < special_str.count(item[1:5]) / (special_str.count(item)) < 1.5:
                        six_add_set.add(item)
                    
>>>>>>> dev
            # 如果 证井眼通  1:5  井眼通畅  2: 在
            elif item[1:5] in four_add_set and item[2:] in four_add_set:
                # 取频次小的
                if special_str.count(item[1:5]) <= special_str.count(item[2:]):
                    if 0.6 < special_str.count(item[1:5]) / (special_str.count(item)) < 1.5:
                        six_add_set.add(item)
<<<<<<< HEAD

                if special_str.count(item[1:5]) > special_str.count(item[2:]):
                    if 0.6 < special_str.count(item[2:]) / (special_str.count(item)) < 1.5:
                        six_add_set.add(item)

=======
                    
                if special_str.count(item[1:5]) > special_str.count(item[2:]):
                    if 0.6 < special_str.count(item[2:]) / (special_str.count(item)) < 1.5:
                        six_add_set.add(item)
                    
>>>>>>> dev
            # 如果 保证井眼 :4  井眼通畅  2:在
            elif item[:4] in four_add_set and item[2:] in four_add_set:
                # 取频次小的
                if special_str.count(item[:4]) <= special_str.count(item[2:]):
                    if 0.6 < special_str.count(item[:4]) / (special_str.count(item)) < 1.5:
                        six_add_set.add(item)
<<<<<<< HEAD

                if special_str.count(item[:4]) > special_str.count(item[2:]):
                    if 0.6 < special_str.count(item[2:]) / (special_str.count(item)) < 1.5:
                        six_add_set.add(item)

=======
                    
                if special_str.count(item[:4]) > special_str.count(item[2:]):
                    if 0.6 < special_str.count(item[2:]) / (special_str.count(item)) < 1.5:
                        six_add_set.add(item)
                    
>>>>>>> dev
            # 如果  保证井眼 :4 在
            elif item[:4] in four_add_set :
                if 0.6 < special_str.count(item[:4]) / (special_str.count(item)) < 1.5:
                    six_add_set.add(item)
                else:
                    remove_set.add(item)
            # 如果 证井眼通  1:5 在
            elif item[1:5] in four_add_set :
                if 0.6 < special_str.count(item[1:5]) / (special_str.count(item)) < 1.5:
                    six_add_set.add(item)
                else:
                    remove_set.add(item)
            # # 如果井眼通畅  2: 在
            elif item[2:] in four_add_set :
                if 0.6 < special_str.count(item[2:]) / (special_str.count(item)) < 1.5:
                    six_add_set.add(item)
            # 4个字的词不存在   拆成3个字的词    保证井 :3  证井眼 1:4  井眼通 2:5    眼通畅3:
            # 4个字的词同时存在    保证井眼通畅
            elif item[:3] in three_add_set and item[1:4] in three_add_set and item[2:5]in three_add_set and \
                    item[3:] in three_add_set:
                #取频次小的做离散度分析
                if special_str.count(item[:3]) <= special_str.count(item[1:4]) and special_str.count(item[:3])<= \
                        special_str.count(item[2:5]) and special_str.count(item[:3])<= special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[:3]) / (special_str.count(item)) < 1.5:
                        six_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:4]) <= special_str.count(item[:3]) and  special_str.count(item[1:4]) <= \
                        special_str.count(item[2:5])and special_str.count(item[1:4])<= special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        six_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[2:5]) <= special_str.count(item[:3]) and special_str.count(item[2:5]) <= \
                        special_str.count(item[1:4])and special_str.count(item[2:5])<= special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[2:5]) / (special_str.count(item)) < 1.5:
                        six_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[3:]) <= special_str.count(item[:3]) and special_str.count(item[3:]) <= \
                        special_str.count(item[1:4])and special_str.count(item[3:])<= special_str.count(item[2:5]):
                    if 0.6 < special_str.count(item[3:]) / (special_str.count(item)) < 1.5:
                        six_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            #   如果存在三个   保证井 :3  证井眼 1:4  井眼通 2:5

            elif  item[:3] in three_add_set and item[1:4]in three_add_set and item[2:5]in three_add_set:
                # 取频次小的
                if special_str.count(item[:3]) <= special_str.count(item[1:4]) and special_str.count(
                        item[:3]) <= special_str.count(item[2:5]):
                    if 0.6 < special_str.count(item[:3]) / (special_str.count(item)) < 1.5:
                        six_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                if special_str.count(item[1:4]) <= special_str.count(item[:3]) and special_str.count(
                        item[1:4]) <= special_str.count(item[2:5]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        six_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                if special_str.count(item[2:5]) <= special_str.count(item[:3]) and special_str.count(
                        item[2:5]) <= special_str.count(item[1:4]):
                    if 0.6 < special_str.count(item[2:5]) / (special_str.count(item)) < 1.5:
                        six_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            #   如果存在三个 证井眼 1:4  井眼通 2:5    眼通畅3:
            elif  item[1:4] in three_add_set and item[2:5] in three_add_set and item[3:]in three_add_set:
                # 取频次小的
                if special_str.count(item[1:4]) <= special_str.count(item[2:5]) and special_str.count(
                        item[1:4]) <= special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        six_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                if special_str.count(item[2:5]) <= special_str.count(item[1:4]) and special_str.count(
                        item[2:5]) <= special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[2:5]) / (special_str.count(item)) < 1.5:
                        six_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                if special_str.count(item[3:]) <= special_str.count(item[2:5]) and special_str.count(
                        item[3:]) <= special_str.count(item[1:4]):
                    if 0.6 < special_str.count(item[3:]) / (special_str.count(item)) < 1.5:
                        six_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            #   如果存在三个  保证井 :3  证井眼 1:4 眼通畅3:
            elif  item[:3] in three_add_set and item[1:4] in three_add_set and item[3:]in three_add_set:
                # 取频次小的
                if special_str.count(item[:3]) <= special_str.count(item[1:4]) and special_str.count(
                        item[:3]) <= special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[:3]) / (special_str.count(item)) < 1.5:
                        six_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                if special_str.count(item[1:4]) <= special_str.count(item[:3]) and special_str.count(
                        item[1:4]) <= special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        six_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                if special_str.count(item[3:]) <= special_str.count(item[:3]) and special_str.count(
                        item[3:]) <= special_str.count(item[1:4]):
                    if 0.6 < special_str.count(item[3:]) / (special_str.count(item)) < 1.5:
                        six_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 如果存在三个  保证井 :3   井眼通 2:5    眼通畅3:
            elif  item[:3] in three_add_set and item[3:] in three_add_set and item[2:5]in three_add_set:
                # 取频次小的
                if special_str.count(item[:3]) <= special_str.count(item[2:5]) and special_str.count(
                        item[:3]) <= special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[:3]) / (special_str.count(item)) < 1.5:
                        six_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                if special_str.count(item[2:5]) <= special_str.count(item[:3]) and special_str.count(
                        item[2:5]) <= special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[2:4]) / (special_str.count(item)) < 1.5:
                        six_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                if special_str.count(item[3:]) <= special_str.count(item[:3]) and special_str.count(
                        item[3:]) <= special_str.count(item[2:5]):
                    if 0.6 < special_str.count(item[3:]) / (special_str.count(item)) < 1.5:
                        six_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            #  如果存在2个  保证井 :3     证井眼 1:4         1
            elif item[:3] in three_add_set and item[1:4] in three_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[:3]) <= special_str.count(item[1:4]):
                    if 0.6 < special_str.count(item[:3]) / (special_str.count(item)) < 1.5:
                        six_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[:3]) > special_str.count(item[1:4]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        six_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 如果存在2个  保证井 :3  井眼通 2:5   2
            elif item[:3] in three_add_set and item[2:5] in three_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[:3]) <= special_str.count(item[2:5]):
                    if 0.6 < special_str.count(item[:3]) / (special_str.count(item)) < 1.5:
                        six_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[:3]) > special_str.count(item[2:5]):
                    if 0.6 < special_str.count(item[2:4]) / (special_str.count(item)) < 1.5:
                        six_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 如果存在2个  保证井 :3  眼通畅3:    3
            elif item[:3] in three_add_set and item[3:] in three_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[:3]) <= special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[:3]) / (special_str.count(item)) < 1.5:
                        six_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[:3]) > special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[:3]) / (special_str.count(item)) < 1.5:
                        six_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 如果存在2个 证井眼 1:4 井眼通 2:5    4
            elif item[1:4] in three_add_set and item[2:5] in three_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[1:4]) <= special_str.count(item[2:5]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        six_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:4]) > special_str.count(item[2:5]):
                    if 0.6 < special_str.count(item[2:5]) / (special_str.count(item)) < 1.5:
                        six_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 如果存在2个 证井眼 1:4 眼通畅3:  5
            elif item[1:4] in three_add_set and item[3:] in three_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[1:4]) <= special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        six_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:4]) > special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[3:]) / (special_str.count(item)) < 1.5:
                        six_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 如果存在2个  井眼通 2:5 眼通畅3:   6
            elif item[2:5] in three_add_set and item[3:] in three_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[2:5]) <= special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[2:5]) / (special_str.count(item)) < 1.5:
                        six_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[2:5]) > special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[3:]) / (special_str.count(item)) < 1.5:
                        six_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
                    


            # 如果存在1个 保证井 :3  证井眼 1:4  井眼通 2:5    眼通畅3:
            elif item[:3] in three_add_set:
                if 0.6 < special_str.count(item[:3]) / (special_str.count(item)) < 1.5:
                    six_add_set.add(item)
                    # 删除2个字集合中的存在的词
                    # two_add_set.discard(item)
                else:
                    remove_set.add(item)
            # 第二个词存在
            elif item[1:4] in three_add_set:
                if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                    six_add_set.add(item)
                else:
                    remove_set.add(item)
            # 第三个词存在
            elif item[2:3] in three_add_set:
                if 0.6 < special_str.count(item[2:3]) / (special_str.count(item)) < 1.5:
                    six_add_set.add(item)
                else:
                    remove_set.add(item)

            # 第四个词存在
            elif item[3:] in three_add_set:
                if 0.6 < special_str.count(item[3:]) / (special_str.count(item)) < 1.5:
                    six_add_set.add(item)
                else:
                    remove_set.add(item)
            else:
                six_add_set.add(item)
        res = open('second_six_words.xls', 'w', encoding='utf-8')
        new_six_list = []

        for item in six_add_set:
            times = special_str.count(item)
            res.write(item)
            res.write('\t')
            res.write(str(times))
            res.write('\n')
            new_six_dict = {"word": item, 'n': times}
            new_six_list.append(new_six_dict)

        # print('分组后的6个字的长度', len(res_six))
        # print('第一次去噪后的6个字的长度', len(six_words))
        # print('第二次去噪后的6个字的长度', len(six_add_set))
        # print(six_add_set)




        # 组7个字的词---------------------------------------------------------------------------------
        # 硫化氢浓度超标---硫化氢浓度超 p1,10： 化氢浓度超标p2,20    硫化氢浓度超标 p1/p3
        # 六个字存放的结果集合
        seven_words = set()
        for item in res_set:
            if len(item) == 7:
                seven_words.add(item)
        seven_add_set = set()
        for item in seven_words:  # 第一次去噪后7个字的结果集合
            # 如果2个词同时存在-  硫化氢浓度超 p1,10： 化氢浓度超标p2,20---------012345    123456-----------------------------------------
            if item[:6] in six_add_set and item[1:] in six_add_set:
                # 取频次小的词频次 和 6个字在全文中的频次
                # 第一个词频次小
                if special_str.count(item[:6]) <= special_str.count(item[1:]):
                    if 0.6 < special_str.count(item[:6]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
                        # 移除三个字的  长词优先原则
                        # remove_three_set.add(item[:3])
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                # 第二个词频次小
                elif special_str.count(item[:6]) > special_str.count(item[1:]):
                    if 0.6 < special_str.count(item[1:]) / (special_str.count(item)) < 1.5:
                        # 加入新集合
                        seven_add_set.add(item)
                        # 移除三个字的  长词优先原则
                        # remove_three_set.add(item[2:])
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 如果第一个词存在-----------前6字组的词和第 7个字 比较频次 取 频次小的----------0123456--------------------
            elif item[:6] in six_add_set:
                if special_str.count(item[:6]) <= special_str.count(item[6]):
                    if 0.6 < special_str.count(item[:6]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
                        # 删除三个字集合中的存在的词
                        # three_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[:6]) > special_str.count(item[5]):
                    if 0.6 < special_str.count(item[6]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
                        # 删除三个字集合中的存在的词
                        # three_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 如果第2个词存在-----------后6字组的词和第 1个字 比较频次 取 频次小的------------------------------
            elif item[1:] in six_add_set:
                # if  0.8<special_str.count(item[1:])/(special_str.count(item)) <1.5:
                #     # 加入新集合
                #     three_add_set.add(item)
                if special_str.count(item[1:]) <= special_str.count(item[0]):
                    if 0.6 < special_str.count(item[1:]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
                        # 删除三个字集合中的存在的词
                        # three_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:]) > special_str.count(item[0]):
                    if 0.6 < special_str.count(item[0]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
                        # 删除三个字集合中的存在的词
                        # three_add_set.discard(item)
                    
            # 如果 6个字的词不存在  拆成 5个字  硫化氢浓度超标 :    硫化氢浓度 :5  化氢浓度超  1:6  氢浓度超标  2:
            # 如果同时存在
            elif item[:5] in five_add_set and item[1:6] in five_add_set and item[2:] in five_add_set:
                # 取频次小的
                if special_str.count(item[:5]) <= special_str.count(item[1:6]) and special_str.count(item[:5]) <= \
                        special_str.count(item[2:]):
                    if 0.6 < special_str.count(item[:5]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                if special_str.count(item[1:6]) <= special_str.count(item[:5]) and special_str.count(item[1:6]) <= \
                        special_str.count(item[2:]):
                    if 0.6 < special_str.count(item[1:6]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                if special_str.count(item[2:]) <= special_str.count(item[:5]) and special_str.count(item[2:]) <= \
                        special_str.count(item[1:6]):
                    if 0.6 < special_str.count(item[2:]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 如果    硫化氢浓度 :5  化氢浓度超  1:6 在
            elif item[:5] in five_add_set and item[1:6] in five_add_set:
                # 取频次小的
                if special_str.count(item[:5]) <= special_str.count(item[1:6]):
                    if 0.6 < special_str.count(item[:5]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

                if special_str.count(item[:5]) > special_str.count(item[1:6]):
                    if 0.6 < special_str.count(item[1:6]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)

=======
                    
                if special_str.count(item[:5]) > special_str.count(item[1:6]):
                    if 0.6 < special_str.count(item[1:6]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
                    
>>>>>>> dev
            # 如果 化氢浓度超  1:6  氢浓度超标  2: 在
            elif item[1:6] in five_add_set and item[2:] in five_add_set:
                # 取频次小的
                if special_str.count(item[1:6]) <= special_str.count(item[2:]):
                    if 0.6 < special_str.count(item[1:6]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

                if special_str.count(item[1:6]) > special_str.count(item[2:]):
                    if 0.6 < special_str.count(item[2:]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)

=======
                    
                if special_str.count(item[1:6]) > special_str.count(item[2:]):
                    if 0.6 < special_str.count(item[2:]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
                    
>>>>>>> dev
            # 如果  硫化氢浓度 :5  氢浓度超标  2:在
            elif item[:5] in five_add_set and item[2:] in five_add_set:
                # 取频次小的
                if special_str.count(item[:5]) <= special_str.count(item[2:]):
                    if 0.6 < special_str.count(item[:5]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

                if special_str.count(item[:5]) > special_str.count(item[2:]):
                    if 0.6 < special_str.count(item[2:]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)

=======
                    
                if special_str.count(item[:5]) > special_str.count(item[2:]):
                    if 0.6 < special_str.count(item[2:]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
                    
>>>>>>> dev
            # 如果  硫化氢浓度 :5  在
            elif item[:5] in five_add_set:
                if 0.6 < special_str.count(item[:5]) / (special_str.count(item)) < 1.5:
                    seven_add_set.add(item)
                else:
                    remove_set.add(item)
            # 如果 化氢浓度超  1:6 在
            elif item[1:6] in five_add_set:
                if 0.6 < special_str.count(item[1:6]) / (special_str.count(item)) < 1.5:
                    seven_add_set.add(item)
                else:
                    remove_set.add(item)
            # 如果  氢浓度超标  2: 在
            elif item[2:] in five_add_set:
                if 0.6 < special_str.count(item[2:]) / (special_str.count(item)) < 1.5:
                    seven_add_set.add(item)
                else:
                    remove_set.add(item)
            # 5个字的词不存在   拆成4个字的词    硫化氢浓度超标 :    硫化氢浓 :4   化氢浓度 1:5  氢浓度超 2:6  浓度超标3:
            # 4个字的词同时存在
            elif item[:4] in four_add_set and item[1:5] in four_add_set and item[2:6] in four_add_set and \
                    item[3:] in four_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[:4]) <= special_str.count(item[1:5]) and special_str.count(item[:4]) <= \
                        special_str.count(item[2:6]) and special_str.count(item[:4]) <= special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[:4]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:5]) <= special_str.count(item[:4]) and special_str.count(item[1:5]) <= \
                        special_str.count(item[2:6]) and special_str.count(item[1:5]) <= special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[1:5]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[2:6]) <= special_str.count(item[:3]) and special_str.count(item[2:6]) <= \
                        special_str.count(item[1:5]) and special_str.count(item[2:6]) <= special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[2:6]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[3:]) <= special_str.count(item[:4]) and special_str.count(item[3:]) <= \
                        special_str.count(item[1:5]) and special_str.count(item[3:]) <= special_str.count(item[2:6]):
                    if 0.6 < special_str.count(item[3:]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            #   如果存在三个    硫化氢浓 :4   化氢浓度 1:5  氢浓度超 2:6

            elif item[:4] in four_add_set and item[1:5] in four_add_set and item[2:6] in four_add_set:
                # 取频次小的
                if special_str.count(item[:4]) <= special_str.count(item[1:5]) and special_str.count(
                        item[:4]) <= special_str.count(item[2:6]):
                    if 0.6 < special_str.count(item[:4]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                if special_str.count(item[1:5]) <= special_str.count(item[:4]) and special_str.count(
                        item[1:5]) <= special_str.count(item[2:6]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                if special_str.count(item[2:6]) <= special_str.count(item[:4]) and special_str.count(
                        item[2:6]) <= special_str.count(item[1:5]):
                    if 0.6 < special_str.count(item[2:6]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            #   如果存在三个    化氢浓度 1:5  氢浓度超 2:6  浓度超标3:
            elif item[1:5] in four_add_set and item[2:6] in four_add_set and item[3:] in four_add_set:
                # 取频次小的
                if special_str.count(item[1:5]) <= special_str.count(item[2:6]) and special_str.count(
                        item[1:5]) <= special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[1:5]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                if special_str.count(item[2:6]) <= special_str.count(item[1:5]) and special_str.count(
                        item[2:6]) <= special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[2:6]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                if special_str.count(item[3:]) <= special_str.count(item[2:6]) and special_str.count(
                        item[3:]) <= special_str.count(item[1:5]):
                    if 0.6 < special_str.count(item[3:]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            #   如果存在三个   硫化氢浓 :4   化氢浓度 1:5    浓度超标3:
            elif item[:4] in four_add_set and item[1:5] in four_add_set and item[3:] in four_add_set:
                # 取频次小的
                if special_str.count(item[:4]) <= special_str.count(item[1:5]) and special_str.count(
                        item[:4]) <= special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[:4]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                if special_str.count(item[1:5]) <= special_str.count(item[:4]) and special_str.count(
                        item[1:5]) <= special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[1:5]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                if special_str.count(item[3:]) <= special_str.count(item[:4]) and special_str.count(
                        item[3:]) <= special_str.count(item[1:5]):
                    if 0.6 < special_str.count(item[3:]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 如果存在三个  硫化氢浓 :4   氢浓度超 2:6  浓度超标3:
            elif item[:4] in four_add_set and item[3:] in four_add_set and item[2:6] in four_add_set:
                # 取频次小的
                if special_str.count(item[:4]) <= special_str.count(item[2:6]) and special_str.count(
                        item[:4]) <= special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[:4]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                if special_str.count(item[2:6]) <= special_str.count(item[:4]) and special_str.count(
                        item[2:6]) <= special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[2:6]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                if special_str.count(item[3:]) <= special_str.count(item[:4]) and special_str.count(
                        item[3:]) <= special_str.count(item[2:6]):
                    if 0.6 < special_str.count(item[3:]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            #                                                    硫化氢浓 :4   化氢浓度 1:5  氢浓度超 2:6  浓度超标3:
            #  如果存在2个  硫化氢浓 :4   化氢浓度 1:5      1  --------------------------------------
            elif item[:4] in four_add_set and item[1:5] in four_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[:4]) <= special_str.count(item[1:5]):
                    if 0.6 < special_str.count(item[:4]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[:4]) > special_str.count(item[1:5]):
                    if 0.6 < special_str.count(item[1:5]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 如果存在2个  硫化氢浓 :4   氢浓度超 2:6  2    ------------------------------
            elif item[:4] in four_add_set and item[2:6] in four_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[:4]) <= special_str.count(item[2:6]):
                    if 0.6 < special_str.count(item[:4]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[:4]) > special_str.count(item[2:6]):
                    if 0.6 < special_str.count(item[2:6]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 如果存在2个 硫化氢浓 :4  浓度超标3:   3   --------------------------
            elif item[:4] in four_add_set and item[3:] in four_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[:4]) <= special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[:4]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[:4]) > special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[3:]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 如果存在2个 化氢浓度 1:5  氢浓度超 2:6     4  ---------------------
            elif item[1:5] in four_add_set and item[2:6] in four_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[1:5]) <= special_str.count(item[2:6]):
                    if 0.6 < special_str.count(item[1:5]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:5]) > special_str.count(item[2:6]):
                    if 0.6 < special_str.count(item[2:6]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 如果存在2个 化氢浓度 1:5 浓度超标3:   5   --------------------
            elif item[1:5] in four_add_set and item[3:] in four_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[1:5]) <= special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[1:5]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:5]) > special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[3:]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 如果存在2个   氢浓度超 2:6  浓度超标3:   6-----------------------
            elif item[2:6] in four_add_set and item[3:] in four_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[2:6]) <= special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[2:6]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[2:6]) > special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[3:]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 如果存在1个 硫化氢浓 :4   化氢浓度 1:5  氢浓度超 2:6  浓度超标3:
            elif item[:4] in four_add_set:
                if 0.6 < special_str.count(item[:4]) / (special_str.count(item)) < 1.5:
                    seven_add_set.add(item)
                    # 删除2个字集合中的存在的词
                    # two_add_set.discard(item)
                else:
                    remove_set.add(item)
            # 第二个词存在
            elif item[1:5] in four_add_set:
                if 0.6 < special_str.count(item[1:5]) / (special_str.count(item)) < 1.5:
                    seven_add_set.add(item)
                else:
                    remove_set.add(item)
            # 第三个词存在
            elif item[2:6] in four_add_set:
                if 0.6 < special_str.count(item[2:6]) / (special_str.count(item)) < 1.5:
                    seven_add_set.add(item)
                else:
                    remove_set.add(item)

            # 第四个词存在
            elif item[3:] in four_add_set:
                if 0.6 < special_str.count(item[3:]) / (special_str.count(item)) < 1.5:
                    seven_add_set.add(item)
                else:
                    remove_set.add(item)
            # 四个字的词都不存在   拆成三个字   硫化氢浓度超标
            #     硫化氢 :3  化氢浓 1:4  氢浓度 2:5    浓度超3:6  度超标4：
            # 如果同时存在
            elif item[:3] in three_add_set and item[1:4] in three_add_set and item[2:5] in three_add_set and \
                    item[3:6] in three_add_set and item[4:] in three_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[:3]) <= special_str.count(item[1:4]) and special_str.count(item[:3]) <= \
                        special_str.count(item[2:5]) and special_str.count(item[:3]) <= special_str.count(item[3:6]) and \
                        special_str.count(item[:3]) <= special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[:3]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:4]) <= special_str.count(item[:3]) and special_str.count(item[1:4]) <= \
                        special_str.count(item[2:5]) and special_str.count(item[1:4]) <= special_str.count(
                    item[3:6]) and special_str.count(item[1:4]) <= special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
                    # 删除2个字集合中的存在的词
                    # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[2:5]) <= special_str.count(item[:3]) and special_str.count(item[2:5]) <= \
                        special_str.count(item[1:4]) and special_str.count(item[2:5]) <= special_str.count(
                    item[3:6]) and special_str.count(item[2:5]) <= special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[2:5]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
                    # 删除2个字集合中的存在的词
                    # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[3:6]) <= special_str.count(item[:3]) and special_str.count(item[3:6]) <= \
                        special_str.count(item[2:5]) and special_str.count(item[3:6]) <= special_str.count(
                    item[1:4]) and special_str.count(item[3:6]) <= special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[3:6]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
                    # 删除2个字集合中的存在的词
                    # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[4:]) <= special_str.count(item[:3]) and special_str.count(item[4:]) <= \
                        special_str.count(item[2:5]) and special_str.count(item[4:]) <= special_str.count(
                    item[3:6]) and special_str.count(item[4:]) <= special_str.count(item[1:4]):
                    if 0.6 < special_str.count(item[4:]) / (special_str.count(item)) < 1.5:
                        six_add_set.add(item)
                    # 删除2个字集合中的存在的词
                    # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 拆成三个字的  五个词  如果存在四个   四种情况       # 硫化氢 :3  化氢浓 1:4  氢浓度 2:5    浓度超3:6   度超标4:


            # 硫化氢 :3  化氢浓 1:4  氢浓度 2:5    浓度超3:6
            elif item[:3] in three_add_set and item[1:4] in three_add_set and item[2:5] in three_add_set and \
                    item[3:6] in three_add_set :
                # 取频次小的做离散度分析
                if special_str.count(item[:3]) <= special_str.count(item[1:4]) and special_str.count(item[:3]) <= \
                        special_str.count(item[2:5]) and special_str.count(item[:3]) <= special_str.count(item[3:6]):
                    if 0.6 < special_str.count(item[:3]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:4]) <= special_str.count(item[:3]) and special_str.count(item[1:4]) <= \
                        special_str.count(item[2:5]) and special_str.count(item[1:4]) <= special_str.count(item[3:6]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
                    # 删除2个字集合中的存在的词
                    # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[2:5]) <= special_str.count(item[:3]) and special_str.count(item[2:5]) <= \
                        special_str.count(item[1:4]) and special_str.count(item[2:5]) <= special_str.count(item[3:6]):
                    if 0.6 < special_str.count(item[2:5]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
                    # 删除2个字集合中的存在的词
                    # two_add_set.discard(item).
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[3:6]) <= special_str.count(item[:3]) and special_str.count(item[3:6]) <= \
                        special_str.count(item[2:5]) and special_str.count(item[3:6]) <= special_str.count(
                    item[1:4]) and special_str.count(item[3:6]) <= special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[3:6]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
                    # 删除2个字集合中的存在的词
                    # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 硫化氢 :3  化氢浓 1:4  氢浓度 2:5    度超标4:
            elif item[:3] in three_add_set and item[1:4] in three_add_set and item[2:5] in three_add_set and \
                    item[4:] in three_add_set :
                # 取频次小的做离散度分析
                if special_str.count(item[:3]) <= special_str.count(item[1:4]) and special_str.count(item[:3]) <= \
                        special_str.count(item[2:5]) and special_str.count(item[:3]) <= special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[:3]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:4]) <= special_str.count(item[:3]) and special_str.count(item[1:4]) <= \
                        special_str.count(item[2:5]) and special_str.count(item[1:4]) <= special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
                    # 删除2个字集合中的存在的词
                    # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[2:5]) <= special_str.count(item[:3]) and special_str.count(item[2:5]) <= \
                        special_str.count(item[1:4]) and special_str.count(item[2:5]) <= special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[2:5]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
                    # 删除2个字集合中的存在的词
                    # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[4:]) <= special_str.count(item[:3]) and special_str.count(item[4:]) <= \
                        special_str.count(item[2:5]) and special_str.count(item[4:]) <= special_str.count(
                    item[1:4]) and special_str.count(item[4:]) <= special_str.count(item[3:6]):
                    if 0.6 < special_str.count(item[3:6]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
                    # 删除2个字集合中的存在的词
                    # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 化氢浓 1:4  氢浓度 2:5  浓度超3:6   度超标4:
            elif item[4:] in three_add_set and item[1:4] in three_add_set and item[2:5] in three_add_set and \
                    item[3:6] in three_add_set :
                # 取频次小的做离散度分析
                if special_str.count(item[3:6]) <= special_str.count(item[1:4]) and special_str.count(item[3:6]) <= \
                        special_str.count(item[2:5]) and special_str.count(item[3:6]) <= special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[3:6]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:4]) <= special_str.count(item[3:6]) and special_str.count(item[1:4]) <= \
                        special_str.count(item[2:5]) and special_str.count(item[1:4]) <= special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
                    # 删除2个字集合中的存在的词
                    # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[2:5]) <= special_str.count(item[3:6]) and special_str.count(item[2:5]) <= \
                        special_str.count(item[1:4]) and special_str.count(item[2:5]) <= special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[2:5]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
                    # 删除2个字集合中的存在的词
                    # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[4:]) <= special_str.count(item[3:6]) and special_str.count(item[4:]) <= \
                        special_str.count(item[2:5]) and special_str.count(item[4:]) <= special_str.count(
                    item[1:4]) and special_str.count(item[4:]) <= special_str.count(item[3:6]):
                    if 0.6 < special_str.count(item[4:]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
                    # 删除2个字集合中的存在的词
                    # two_add_set.discard(item)
            # 硫化氢 :3  化氢浓 1:4  浓度超3:6   度超标4:
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            elif item[:3] in three_add_set and item[1:4] in three_add_set and item[4:] in three_add_set and \
                    item[3:6] in three_add_set :
                # 取频次小的做离散度分析
                if special_str.count(item[3:6]) <= special_str.count(item[1:4]) and special_str.count(item[3:6]) <= \
                        special_str.count(item[:3]) and special_str.count(item[3:6]) <= special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[3:6]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:4]) <= special_str.count(item[3:6]) and special_str.count(item[1:4]) <= \
                        special_str.count(item[:3]) and special_str.count(item[1:4]) <= special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[:3]) <= special_str.count(item[3:6]) and special_str.count(item[:3]) <= \
                        special_str.count(item[1:4]) and special_str.count(item[:3]) <= special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[:3]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[4:]) <= special_str.count(item[3:6]) and special_str.count(item[4:]) <= \
                        special_str.count(item[1:4]) and special_str.count(item[4:]) <= special_str.count(item[:3]) :
                    if 0.6 < special_str.count(item[4:]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev

            # 拆成三个字的   5个词    如果存在三个   六种情况
            # 硫化氢 :3  化氢浓 1:4  氢浓度 2:5
            elif item[:3] in three_add_set and item[1:4] in three_add_set and item[2:5] in three_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[2:5]) <= special_str.count(item[1:4]) and special_str.count(item[2:5]) <= \
                        special_str.count(item[:3]) :
                    if 0.6 < special_str.count(item[2:5]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:4]) <= special_str.count(item[2:5]) and special_str.count(item[1:4]) <= \
                        special_str.count(item[:3]) :
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[:3]) <= special_str.count(item[2:5]) and special_str.count(item[:3]) <= \
                        special_str.count(item[1:4]) :
                    if 0.6 < special_str.count(item[:3]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 硫化氢 :3  化氢浓 1:4   浓度超3:6
            elif item[:3] in three_add_set and item[1:4] in three_add_set and item[3:6] in three_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[3:6]) <= special_str.count(item[1:4]) and special_str.count(item[3:6]) <= \
                        special_str.count(item[:3]):
                    if 0.6 < special_str.count(item[3:6]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:4]) <= special_str.count(item[3:6]) and special_str.count(item[1:4]) <= \
                        special_str.count(item[:3]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[:3]) <= special_str.count(item[3:6]) and special_str.count(item[:3]) <= \
                        special_str.count(item[1:4]):
                    if 0.6 < special_str.count(item[:3]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 硫化氢 :3  化氢浓 1:4   度超标4:
            elif item[:3] in three_add_set and item[1:4] in three_add_set and item[4:] in three_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[4:]) <= special_str.count(item[1:4]) and special_str.count(item[4:]) <= \
                        special_str.count(item[:3]):
                    if 0.6 < special_str.count(item[4:]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:4]) <= special_str.count(item[4:]) and special_str.count(item[1:4]) <= \
                        special_str.count(item[:3]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[:3]) <= special_str.count(item[4:]) and special_str.count(item[:3]) <= \
                        special_str.count(item[1:4]):
                    if 0.6 < special_str.count(item[:3]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 化氢浓 1:4  氢浓度 2:5   浓度超3:6
            elif item[2:5] in three_add_set and item[1:4] in three_add_set and item[3:6] in three_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[2:5]) <= special_str.count(item[1:4]) and special_str.count(item[2:5]) <= \
                        special_str.count(item[3:6]):
                    if 0.6 < special_str.count(item[2:5]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:4]) <= special_str.count(item[2:5]) and special_str.count(item[1:4]) <= \
                        special_str.count(item[3:6]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[3:6]) <= special_str.count(item[2:5]) and special_str.count(item[3:6]) <= \
                        special_str.count(item[1:4]):
                    if 0.6 < special_str.count(item[3:6]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 化氢浓 1:4  氢浓度 2:5   度超标4:
            elif item[2:5] in three_add_set and item[1:4] in three_add_set and item[4:] in three_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[2:5]) <= special_str.count(item[1:4]) and special_str.count(item[2:5]) <= \
                        special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[2:5]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:4]) <= special_str.count(item[2:5]) and special_str.count(item[1:4]) <= \
                        special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[4:]) <= special_str.count(item[2:5]) and special_str.count(item[4:]) <= \
                        special_str.count(item[1:4]):
                    if 0.6 < special_str.count(item[3:6]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 氢浓度 2:5    浓度超3:6   度超标4:
            elif item[2:5] in three_add_set and item[4:] in three_add_set and item[3:6] in three_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[2:5]) <= special_str.count(item[3:6]) and special_str.count(item[2:5]) <= \
                        special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[2:5]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[3:6]) <= special_str.count(item[2:5]) and special_str.count(item[3:6]) <= \
                        special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[3:6]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[4:]) <= special_str.count(item[2:5]) and special_str.count(item[4:]) <= \
                        special_str.count(item[3:6]):
                    if 0.6 < special_str.count(item[4:]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev

            # 拆成三个字的   5个词    如果存在二个   十种情况
            # 硫化氢 :3  化氢浓 1:4
            elif item[:3] in three_add_set and item[1:4] in three_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[:3]) <= special_str.count(item[1:4]):
                    if 0.6 < special_str.count(item[2:5]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[:3]) > special_str.count(item[1:4]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
            # 硫化氢 :3   氢浓度 2:5
            elif item[:3] in three_add_set and item[2:5] in three_add_set :
                # 取频次小的做离散度分析
                if special_str.count(item[:3]) <= special_str.count(item[2:5]):
                    if 0.6 < special_str.count(item[:3]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[:3]) > special_str.count(item[2:5]):
                    if 0.6 < special_str.count(item[2:5]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
            # 硫化氢 :3   浓度超3:6
            elif item[:3] in three_add_set and item[3:6] in three_add_set :
                # 取频次小的做离散度分析
                if special_str.count(item[:3]) <= special_str.count(item[3:6]):
                    if 0.6 < special_str.count(item[:3]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[:3]) > special_str.count(item[3:6]):
                    if 0.6 < special_str.count(item[3:6]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
            # 硫化氢 :3    度超标4:
            elif item[:3] in three_add_set and item[4:] in three_add_set :
                # 取频次小的做离散度分析
                if special_str.count(item[:3]) <= special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[:3]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[:3]) > special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[4:]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
            # 化氢浓 1:4  氢浓度 2:5
            elif item[1:4] in three_add_set and item[2:5] in three_add_set :
                # 取频次小的做离散度分析
                if special_str.count(item[1:4]) <= special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:4]) > special_str.count(item[2:5]):
                    if 0.6 < special_str.count(item[2:5]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
            # 化氢浓 1:4   浓度超3:6
            elif item[3:6] in three_add_set and item[1:4] in three_add_set :
                # 取频次小的做离散度分析
                if special_str.count(item[1:4]) <= special_str.count(item[3:6]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:4]) > special_str.count(item[3:6]):
                    if 0.6 < special_str.count(item[3:6]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
            # 化氢浓 1:4    度超标4:
            elif item[4:] in three_add_set and item[1:4] in three_add_set :
                # 取频次小的做离散度分析
                if special_str.count(item[1:4]) <= special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:4]) > special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[4:]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
            # 氢浓度 2:5    浓度超3:6
            elif item[2:5] in three_add_set and item[3:6] in three_add_set :
                # 取频次小的做离散度分析
                if special_str.count(item[2:5]) <= special_str.count(item[3:6]):
                    if 0.6 < special_str.count(item[2:5]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[2:5]) > special_str.count(item[3:6]):
                    if 0.6 < special_str.count(item[3:6]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
            # 氢浓度 2:5    度超标4:
            elif item[2:5] in three_add_set and item[4:] in three_add_set :
                # 取频次小的做离散度分析
                if special_str.count(item[2:5]) <= special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[2:5]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

                elif special_str.count(item[2:5]) > special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[4:]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)

=======
                    
                elif special_str.count(item[2:5]) > special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[4:]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
                    
>>>>>>> dev
            # 浓度超3:6   度超标4:
            elif item[3:6] in three_add_set and item[4:] in three_add_set :
                # 取频次小的做离散度分析
                if special_str.count(item[3:6]) <= special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[3:6]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[3:6]) > special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[4:]) / (special_str.count(item)) < 1.5:
                        seven_add_set.add(item)
                    



            # 拆成三个字的   5个词    如果存在1个   五种情况      # 硫化氢 :3  化氢浓 1:4  氢浓度 2:5    浓度超3:6   度超标4:
            # 硫化氢 :3
            elif item[:3] in three_add_set :
                if 0.6 < special_str.count(item[:3]) / (special_str.count(item)) < 1.5:
                    seven_add_set.add(item)
                else:
                    remove_set.add(item)
            #  化氢浓 1:4
            elif item[1:4] in three_add_set :
                if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                    seven_add_set.add(item)
                else:
                    remove_set.add(item)
            #  氢浓度 2:5
            elif item[2:5] in three_add_set :
                if 0.6 < special_str.count(item[2:5]) / (special_str.count(item)) < 1.5:
                    seven_add_set.add(item)
                else:
                    remove_set.add(item)
            #  浓度超3:6
            elif item[3:6] in three_add_set :
                if 0.6 < special_str.count(item[3:6]) / (special_str.count(item)) < 1.5:
                    seven_add_set.add(item)
                else:
                    remove_set.add(item)
            #  度超标4:
            elif item[4:] in three_add_set :
                if 0.6 < special_str.count(item[4:]) / (special_str.count(item)) < 1.5:
                    seven_add_set.add(item)
                else:
                    remove_set.add(item)

            else:
                seven_add_set.add(item)
        res = open('second_seven_words.xls', 'w', encoding='utf-8')
        new_seven_list = []

        for item in seven_add_set:
            times = special_str.count(item)
            res.write(item)
            res.write('\t')
            res.write(str(times))
            res.write('\n')
            new_seven_dict = {"word": item, 'n': times}
            new_seven_list.append(new_seven_dict)

        # print('分组后的7个字的长度', len(res_seven))
        # print('第一次去噪后的7个字的长度', len(seven_words))
        # print('第二次去噪后的7个字的长度', len(seven_add_set))
        # print(seven_add_set)



        # 组8个字的词---------------------------------------------------------------------------------
        # 控制电缆起下速度---控制电缆起下速 p1,10： 制电缆起下速度p2,20    控制电缆起下速度 p1/p3
        # 六个字存放的结果集合
        eight_words = set()
        for item in res_set:
            if len(item) == 8:
                eight_words.add(item)
        eight_add_set = set()
        for item in eight_words:  # 第一次去噪后8个字的结果集合
            # 如果2个词同时存在-  控制电缆起下速 p1,10： 制电缆起下速度p2,20---------0123456    1234567-----------------------------------------
            if item[:7] in seven_add_set and item[1:] in seven_add_set:
                # 取频次小的词频次 和 6个字在全文中的频次
                # 第一个词频次小
                if special_str.count(item[:6]) <= special_str.count(item[1:]):
                    if 0.6 < special_str.count(item[:7]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                        # 移除三个字的  长词优先原则
                        # remove_three_set.add(item[:3])
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                # 第二个词频次小
                elif special_str.count(item[:7]) > special_str.count(item[1:]):
                    if 0.6 < special_str.count(item[1:]) / (special_str.count(item)) < 1.5:
                        # 加入新集合
                        eight_add_set.add(item)
                        # 移除三个字的  长词优先原则
                        # remove_three_set.add(item[2:])
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 如果第一个词存在-----------前7字组的词和第 8 比较频次 取 频次小的----------0123456--------------------
            elif item[:7] in seven_add_set:
                if special_str.count(item[:7]) <= special_str.count(item[7]):
                    if 0.6 < special_str.count(item[:7]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                        # 删除三个字集合中的存在的词
                        # three_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[:7]) > special_str.count(item[7]):
                    if 0.6 < special_str.count(item[7]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                        # 删除三个字集合中的存在的词
                        # three_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 如果第2个词存在-----------后7字组的词和第 1个字 比较频次 取 频次小的------------------------------
            elif item[1:] in seven_add_set:
                # if  0.8<special_str.count(item[1:])/(special_str.count(item)) <1.5:
                #     # 加入新集合
                #     three_add_set.add(item)
                if special_str.count(item[1:]) <= special_str.count(item[0]):
                    if 0.6 < special_str.count(item[1:]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                        # 删除三个字集合中的存在的词
                        # three_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:]) > special_str.count(item[0]):
                    if 0.6 < special_str.count(item[0]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                        # 删除三个字集合中的存在的词
                        # three_add_set.discard(item)
                    
            # 如果 7个字的词不存在  拆成 6个字  控制电缆起下速度 :    控制电缆起下 :6  制电缆起下速  1:7  电缆起下速度  2:
            # 如果同时存在
            elif item[:6] in six_add_set and item[1:7] in six_add_set and item[2:] in six_add_set:
                # 取频次小的
                if special_str.count(item[:6]) <= special_str.count(item[1:7]) and special_str.count(item[:6]) <= \
                        special_str.count(item[2:]):
                    if 0.6 < special_str.count(item[:6]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                if special_str.count(item[1:7]) <= special_str.count(item[:6]) and special_str.count(item[1:7]) <= \
                        special_str.count(item[2:]):
                    if 0.6 < special_str.count(item[1:7]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                if special_str.count(item[2:]) <= special_str.count(item[:6]) and special_str.count(item[2:]) <= \
                        special_str.count(item[1:7]):
                    if 0.6 < special_str.count(item[2:]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 如果    控制电缆起下 :6  制电缆起下速  1:7 在
            elif item[:6] in six_add_set and item[1:7] in six_add_set:
                # 取频次小的
                if special_str.count(item[:7]) <= special_str.count(item[1:6]):
                    if 0.6 < special_str.count(item[:5]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

                if special_str.count(item[:6]) > special_str.count(item[1:7]):
                    if 0.6 < special_str.count(item[1:7]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)

=======
                    
                if special_str.count(item[:6]) > special_str.count(item[1:7]):
                    if 0.6 < special_str.count(item[1:7]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                    
>>>>>>> dev
            # 如果 制电缆起下速  1:7  电缆起下速度  2: 在
            elif item[1:6] in six_add_set and item[2:] in six_add_set:
                # 取频次小的
                if special_str.count(item[1:7]) <= special_str.count(item[2:]):
                    if 0.6 < special_str.count(item[1:7]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

                if special_str.count(item[1:7]) > special_str.count(item[2:]):
                    if 0.6 < special_str.count(item[2:]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)

=======
                    
                if special_str.count(item[1:7]) > special_str.count(item[2:]):
                    if 0.6 < special_str.count(item[2:]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                    
>>>>>>> dev
            # 如果 控制电缆起下 :6    电缆起下速度  2:
            elif item[:6] in six_add_set and item[2:] in six_add_set:
                # 取频次小的
                if special_str.count(item[:6]) <= special_str.count(item[2:]):
                    if 0.6 < special_str.count(item[:6]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

                if special_str.count(item[:6]) > special_str.count(item[2:]):
                    if 0.6 < special_str.count(item[2:]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)

=======
                    
                if special_str.count(item[:6]) > special_str.count(item[2:]):
                    if 0.6 < special_str.count(item[2:]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                    
>>>>>>> dev
            # 如果  控制电缆起下 :6   在
            elif item[:6] in six_add_set:
                if 0.6 < special_str.count(item[:6]) / (special_str.count(item)) < 1.5:
                    eight_add_set.add(item)
                else:
                    remove_set.add(item)
            # 如果 制电缆起下速  1:7 在
            elif item[1:7] in six_add_set:
                if 0.6 < special_str.count(item[1:7]) / (special_str.count(item)) < 1.5:
                    eight_add_set.add(item)
                else:
                    remove_set.add(item)
            # 如果  电缆起下速度  2: 在
            elif item[2:] in six_add_set:
                if 0.6 < special_str.count(item[2:]) / (special_str.count(item)) < 1.5:
                    eight_add_set.add(item)
                else:
                    remove_set.add(item)
            # 6个字的词不存在   拆成5个字的词   控制电缆起下速度 :   控制电缆起 :5  制电缆起下 1:6  电缆起下速 2:7  缆起下速度3:
            # 5个字的词同时存在
            elif item[:5] in five_add_set and item[1:6] in five_add_set and item[2:7] in five_add_set and \
                    item[3:] in five_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[:5]) <= special_str.count(item[1:6]) and special_str.count(item[:5]) <= \
                        special_str.count(item[2:7]) and special_str.count(item[:5]) <= special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[:5]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:6]) <= special_str.count(item[:5]) and special_str.count(item[1:6]) <= \
                        special_str.count(item[2:7]) and special_str.count(item[1:6]) <= special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[1:6]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[2:7]) <= special_str.count(item[:3]) and special_str.count(item[2:7]) <= \
                        special_str.count(item[1:6]) and special_str.count(item[2:7]) <= special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[2:7]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[3:]) <= special_str.count(item[:5]) and special_str.count(item[3:]) <= \
                        special_str.count(item[1:6]) and special_str.count(item[3:]) <= special_str.count(item[2:7]):
                    if 0.6 < special_str.count(item[3:]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            #   如果存在三个    控制电缆起 :5  制电缆起下 1:6  电缆起下速 2:7
            elif item[:5] in five_add_set and item[1:6] in five_add_set and item[2:7] in five_add_set:
                # 取频次小的
                if special_str.count(item[:5]) <= special_str.count(item[1:6]) and special_str.count(
                        item[:5]) <= special_str.count(item[2:7]):
                    if 0.6 < special_str.count(item[:5]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                if special_str.count(item[1:6]) <= special_str.count(item[:5]) and special_str.count(
                        item[1:6]) <= special_str.count(item[2:7]):
                    if 0.6 < special_str.count(item[1:6]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                if special_str.count(item[2:7]) <= special_str.count(item[:5]) and special_str.count(
                        item[2:7]) <= special_str.count(item[1:6]):
                    if 0.6 < special_str.count(item[2:7]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            #   如果存在三个    制电缆起下 1:6  电缆起下速 2:7  缆起下速度3:
            elif item[1:6] in five_add_set and item[2:7] in five_add_set and item[3:] in five_add_set:
                # 取频次小的
                if special_str.count(item[1:6]) <= special_str.count(item[2:7]) and special_str.count(
                        item[1:6]) <= special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[1:6]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                if special_str.count(item[2:7]) <= special_str.count(item[1:5]) and special_str.count(
                        item[2:7]) <= special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[2:7]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                if special_str.count(item[3:]) <= special_str.count(item[2:7]) and special_str.count(
                        item[3:]) <= special_str.count(item[1:6]):
                    if 0.6 < special_str.count(item[3:]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            #   如果存在三个    控制电缆起 :5   制电缆起下 1:6   缆起下速度3:
            elif item[:5] in five_add_set and item[1:6] in five_add_set and item[3:] in five_add_set:
                # 取频次小的
                if special_str.count(item[:5]) <= special_str.count(item[1:6]) and special_str.count(
                        item[:4]) <= special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[:4]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                if special_str.count(item[1:6]) <= special_str.count(item[:5]) and special_str.count(
                        item[1:6]) <= special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[1:6]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                if special_str.count(item[3:]) <= special_str.count(item[:5]) and special_str.count(
                        item[3:]) <= special_str.count(item[1:6]):
                    if 0.6 < special_str.count(item[3:]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 如果存在三个  控制电缆起 :5   电缆起下速 2:7  缆起下速度3:
            elif item[:5] in five_add_set and item[3:] in five_add_set and item[2:7] in five_add_set:
                # 取频次小的
                if special_str.count(item[:5]) <= special_str.count(item[2:7]) and special_str.count(
                        item[:5]) <= special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[:5]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                if special_str.count(item[2:7]) <= special_str.count(item[:5]) and special_str.count(
                        item[2:7]) <= special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[2:6]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                if special_str.count(item[3:]) <= special_str.count(item[:4]) and special_str.count(
                        item[3:]) <= special_str.count(item[2:6]):
                    if 0.6 < special_str.count(item[3:]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 控制电缆起 :5  制电缆起下 1:6  电缆起下速 2:7  缆起下速度3:
            #  如果存在2个  控制电缆起 :5  制电缆起下 1:6      1  --------------------------------------
            elif item[:5] in five_add_set and item[1:6] in five_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[:5]) <= special_str.count(item[1:6]):
                    if 0.6 < special_str.count(item[:5]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[:5]) > special_str.count(item[1:6]):
                    if 0.6 < special_str.count(item[1:6]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 如果存在2个  控制电缆起 :5   电缆起下速 2:7      2    ------------------------------
            elif item[:5] in five_add_set and item[2:7] in five_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[:5]) <= special_str.count(item[2:7]):
                    if 0.6 < special_str.count(item[:5]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[:5]) > special_str.count(item[2:7]):
                    if 0.6 < special_str.count(item[2:7]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 如果存在2个 控制电缆起 :5   缆起下速度3:   3   --------------------------
            elif item[:4] in five_add_set and item[3:] in five_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[:5]) <= special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[:5]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[:5]) > special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[3:]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 如果存在2个 制电缆起下 1:6  电缆起下速 2:7     4  ---------------------
            elif item[1:6] in five_add_set and item[2:7] in five_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[1:6]) <= special_str.count(item[2:7]):
                    if 0.6 < special_str.count(item[1:6]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:6]) > special_str.count(item[2:7]):
                    if 0.6 < special_str.count(item[2:7]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 如果存在2个 制电缆起下 1:6  缆起下速度3:   5   --------------------
            elif item[1:6] in five_add_set and item[3:] in five_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[1:6]) <= special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[1:6]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:6]) > special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[3:]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 如果存在2个   电缆起下速 2:7  缆起下速度3:  6-----------------------
            elif item[2:6] in five_add_set and item[3:] in five_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[2:7]) <= special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[2:7]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[2:7]) > special_str.count(item[3:]):
                    if 0.6 < special_str.count(item[3:]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 如果存在1个  控制电缆起 :5  制电缆起下 1:6  电缆起下速 2:7  缆起下速度3:
            elif item[:5] in five_add_set:
                if 0.6 < special_str.count(item[:5]) / (special_str.count(item)) < 1.5:
                    eight_add_set.add(item)
                    # 删除2个字集合中的存在的词
                    # two_add_set.discard(item)
                else:
                    remove_set.add(item)
            # 第二个词存在
            elif item[1:6] in five_add_set:
                if 0.6 < special_str.count(item[1:6]) / (special_str.count(item)) < 1.5:
                    eight_add_set.add(item)
                else:
                    remove_set.add(item)
            # 第三个词存在
            elif item[2:7] in five_add_set:
                if 0.6 < special_str.count(item[2:7]) / (special_str.count(item)) < 1.5:
                    eight_add_set.add(item)

                else:
                    remove_set.add(item)
            # 第四个词存在
            elif item[3:] in four_add_set:
                if 0.6 < special_str.count(item[3:]) / (special_str.count(item)) < 1.5:
                    eight_add_set.add(item)

                else:
                    remove_set.add(item)

            # 5个字的词都不存在   拆成4个字   控制电缆起下速度 01234567
            #     控制电缆 :4 制电缆起 1:5  电缆起下 2:6    缆起下速 3:7  起下速度  4:
            # 如果同时存在
            elif item[:4] in four_add_set and item[1:5] in four_add_set and item[2:6] in four_add_set and \
                    item[3:7] in four_add_set and item[4:] in four_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[:4]) <= special_str.count(item[1:5]) and special_str.count(item[:4]) <= \
                        special_str.count(item[2:6]) and special_str.count(item[:4]) <= special_str.count(item[3:7]) and \
                        special_str.count(item[:4]) <= special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[:4]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
                elif special_str.count(item[1:5]) <= special_str.count(item[:4]) and special_str.count(item[1:5]) <= \
                        special_str.count(item[2:6]) and special_str.count(item[1:5]) <= special_str.count(
                    item[3:7]) and special_str.count(item[1:5]) <= special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[1:5]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                    # 删除2个字集合中的存在的词
                    # two_add_set.discard(item)
                elif special_str.count(item[2:6]) <= special_str.count(item[:4]) and special_str.count(item[2:6]) <= \
                        special_str.count(item[1:5]) and special_str.count(item[2:6]) <= special_str.count(
                    item[3:7]) and special_str.count(item[2:6]) <= special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[2:6]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[3:7]) <= special_str.count(item[:4]) and special_str.count(item[3:7]) <= \
                        special_str.count(item[2:6]) and special_str.count(item[3:7]) <= special_str.count(
                    item[1:5]) and special_str.count(item[3:7]) <= special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[3:7]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[4:]) <= special_str.count(item[:4]) and special_str.count(item[4:]) <= \
                        special_str.count(item[2:6]) and special_str.count(item[4:]) <= special_str.count(
                    item[3:7]) and special_str.count(item[4:]) <= special_str.count(item[1:4]):
                    if 0.6 < special_str.count(item[4:]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev


            # 拆成4个字的  五个词  如果存在四个   四种情况
            # 控制电缆 :4 制电缆起 1:5  电缆起下 2:6    缆起下速 3:7  起下速度  4:

            # 控制电缆 :4 制电缆起 1:5  电缆起下 2:6    缆起下速 3:7
            elif item[:4] in four_add_set and item[1:5] in four_add_set and item[2:6] in four_add_set and \
                    item[3:7] in four_add_set :
                # 取频次小的做离散度分析
                if special_str.count(item[:4]) <= special_str.count(item[1:5]) and special_str.count(item[:4]) <= \
                        special_str.count(item[2:6]) and special_str.count(item[:4]) <= special_str.count(item[3:7]):
                    if 0.6 < special_str.count(item[:4]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:5]) <= special_str.count(item[:4]) and special_str.count(item[1:5]) <= \
                        special_str.count(item[2:6]) and special_str.count(item[1:5]) <= special_str.count(item[3:7]):
                    if 0.6 < special_str.count(item[1:5]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[2:6]) <= special_str.count(item[:4]) and special_str.count(item[2:6]) <= \
                        special_str.count(item[1:5]) and special_str.count(item[2:6]) <= special_str.count(item[3:7]):
                    if 0.6 < special_str.count(item[2:6]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                    # 删除2个字集合中的存在的词
                    # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[3:7]) <= special_str.count(item[:4]) and special_str.count(item[3:7]) <= \
                        special_str.count(item[2:6]) and special_str.count(item[3:7]) <= special_str.count(item[1:5]):
                    if 0.6 < special_str.count(item[3:7]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 控制电缆 :4 制电缆起 1:5  电缆起下 2:6   起下速度  4:
            elif item[:4] in four_add_set and item[1:5] in four_add_set and item[2:6] in four_add_set and \
                    item[4:] in four_add_set :
                # 取频次小的做离散度分析
                if special_str.count(item[:4]) <= special_str.count(item[1:5]) and special_str.count(item[:4]) <= \
                        special_str.count(item[2:6]) and special_str.count(item[:4]) <= special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[:4]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:5]) <= special_str.count(item[:4]) and special_str.count(item[1:5]) <= \
                        special_str.count(item[2:6]) and special_str.count(item[1:5]) <= special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[1:5]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[2:6]) <= special_str.count(item[:4]) and special_str.count(item[2:6]) <= \
                        special_str.count(item[1:5]) and special_str.count(item[2:6]) <= special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[2:6]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[4:]) <= special_str.count(item[:4]) and special_str.count(item[4:]) <= \
                        special_str.count(item[2:6]) and special_str.count(item[4:]) <= special_str.count(item[1:5]):
                    if 0.6 < special_str.count(item[4:]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 制电缆起 1:5  电缆起下 2:6    缆起下速 3:7  起下速度  4:
            elif item[4:] in four_add_set and item[1:5] in four_add_set and item[2:6] in four_add_set and \
                    item[3:7] in four_add_set :
                # 取频次小的做离散度分析
                if special_str.count(item[3:7]) <= special_str.count(item[1:5]) and special_str.count(item[3:7]) <= \
                        special_str.count(item[2:6]) and special_str.count(item[3:7]) <= special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[3:7]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:5]) <= special_str.count(item[3:7]) and special_str.count(item[1:5]) <= \
                        special_str.count(item[2:6]) and special_str.count(item[1:5]) <= special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[1:5]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[2:6]) <= special_str.count(item[3:7]) and special_str.count(item[2:6]) <= \
                        special_str.count(item[1:5]) and special_str.count(item[2:6]) <= special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[2:6]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[4:]) <= special_str.count(item[3:7]) and special_str.count(item[4:]) <= \
                        special_str.count(item[2:6]) and special_str.count(item[4:]) <= special_str.count(item[1:5]):
                    if 0.6 < special_str.count(item[4:]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 控制电缆 :4 制电缆起 1:5      缆起下速 3:7  起下速度  4:
            elif item[:4] in four_add_set and item[1:5] in four_add_set and item[4:] in four_add_set and \
                    item[3:7] in four_add_set :
                # 取频次小的做离散度分析
                if special_str.count(item[3:7]) <= special_str.count(item[1:5]) and special_str.count(item[3:7]) <= \
                        special_str.count(item[:4]) and special_str.count(item[3:7]) <= special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[3:7]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:5]) <= special_str.count(item[3:7]) and special_str.count(item[1:5]) <= \
                        special_str.count(item[:4]) and special_str.count(item[1:5]) <= special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[1:5]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[:4]) <= special_str.count(item[3:7]) and special_str.count(item[:4]) <= \
                        special_str.count(item[1:5]) and special_str.count(item[:4]) <= special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[:4]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[4:]) <= special_str.count(item[3:7]) and special_str.count(item[4:]) <= \
                        special_str.count(item[1:5]) and special_str.count(item[4:]) <= special_str.count(item[:3]) :
                    if 0.6 < special_str.count(item[4:]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev

            # 拆成4个字的   5个词    如果存在三个   六种情况
            # 控制电缆 :4 制电缆起 1:5  电缆起下 2:6
            elif item[:4] in four_add_set and item[1:5] in four_add_set and item[2:6] in four_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[2:6]) <= special_str.count(item[1:5]) and special_str.count(item[2:6]) <= \
                        special_str.count(item[:4]) :
                    if 0.6 < special_str.count(item[2:6]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:5]) <= special_str.count(item[2:6]) and special_str.count(item[1:5]) <= \
                        special_str.count(item[:4]) :
                    if 0.6 < special_str.count(item[1:5]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[:4]) <= special_str.count(item[2:6]) and special_str.count(item[:4]) <= \
                        special_str.count(item[1:5]) :
                    if 0.6 < special_str.count(item[:4]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 控制电缆 :4 制电缆起 1:5  缆起下速 3:7
            elif item[:4] in four_add_set and item[1:5] in four_add_set and item[3:7] in four_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[3:7]) <= special_str.count(item[1:5]) and special_str.count(item[3:7]) <= \
                        special_str.count(item[:4]):
                    if 0.6 < special_str.count(item[3:7]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:5]) <= special_str.count(item[3:7]) and special_str.count(item[1:5]) <= \
                        special_str.count(item[:4]):
                    if 0.6 < special_str.count(item[1:5]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[:4]) <= special_str.count(item[3:7]) and special_str.count(item[:4]) <= \
                        special_str.count(item[1:5]):
                    if 0.6 < special_str.count(item[:4]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 控制电缆 :4 制电缆起 1:5    起下速度  4:
            elif item[:4] in four_add_set and item[1:5] in four_add_set and item[4:] in four_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[4:]) <= special_str.count(item[1:5]) and special_str.count(item[4:]) <= \
                        special_str.count(item[:4]):
                    if 0.6 < special_str.count(item[4:]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:5]) <= special_str.count(item[4:]) and special_str.count(item[1:5]) <= \
                        special_str.count(item[:4]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                    # 删除2个字集合中的存在的词
                    # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[:4]) <= special_str.count(item[4:]) and special_str.count(item[:4]) <= \
                        special_str.count(item[1:5]):
                    if 0.6 < special_str.count(item[:4]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 制电缆起 1:5  电缆起下 2:6    缆起下速 3:7
            elif item[2:6] in four_add_set and item[1:5] in four_add_set and item[3:7] in four_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[2:6]) <= special_str.count(item[1:5]) and special_str.count(item[2:6]) <= \
                        special_str.count(item[3:7]):
                    if 0.6 < special_str.count(item[2:6]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:5]) <= special_str.count(item[2:6]) and special_str.count(item[1:5]) <= \
                        special_str.count(item[3:7]):
                    if 0.6 < special_str.count(item[1:5]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[3:7]) <= special_str.count(item[2:6]) and special_str.count(item[3:7]) <= \
                        special_str.count(item[1:5]):
                    if 0.6 < special_str.count(item[3:7]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 制电缆起 1:5  电缆起下 2:6   起下速度  4:
            elif item[2:6] in four_add_set and item[1:5] in four_add_set and item[4:] in four_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[2:6]) <= special_str.count(item[1:5]) and special_str.count(item[2:6]) <= \
                        special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[2:6]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:5]) <= special_str.count(item[2:6]) and special_str.count(item[1:5]) <= \
                        special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[1:5]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[4:]) <= special_str.count(item[2:6]) and special_str.count(item[4:]) <= \
                        special_str.count(item[1:5]):
                    if 0.6 < special_str.count(item[4:]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 电缆起下 2:6    缆起下速 3:7  起下速度  4:
            elif item[2:6] in four_add_set and item[4:] in four_add_set and item[3:7] in four_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[2:6]) <= special_str.count(item[3:7]) and special_str.count(item[2:5]) <= \
                        special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[2:6]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[3:7]) <= special_str.count(item[2:6]) and special_str.count(item[3:7]) <= \
                        special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[3:7]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[4:]) <= special_str.count(item[2:6]) and special_str.count(item[4:]) <= \
                        special_str.count(item[3:7]):
                    if 0.6 < special_str.count(item[4:]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev

            # 拆成4个字的   5个词    如果存在二个   十种情况
            # 控制电缆 :4 制电缆起 1:5  电缆起下 2:6    缆起下速 3:7  起下速度  4:
            # 控制电缆 :4 制电缆起 1:5
            elif item[:4] in four_add_set and item[1:5] in four_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[:4]) <= special_str.count(item[1:5]):
                    if 0.6 < special_str.count(item[1:5]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[:4]) > special_str.count(item[1:5]):
                    if 0.6 < special_str.count(item[1:5]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
            # 控制电缆 :4   电缆起下 2:6
            elif item[:4] in four_add_set and item[2:6] in four_add_set :
                # 取频次小的做离散度分析
                if special_str.count(item[:4]) <= special_str.count(item[2:6]):
                    if 0.6 < special_str.count(item[:4]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[:4]) > special_str.count(item[2:6]):
                    if 0.6 < special_str.count(item[2:6]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
            # 控制电缆 :4    缆起下速 3:7
            elif item[:4] in four_add_set and item[3:7] in four_add_set :
                # 取频次小的做离散度分析
                if special_str.count(item[:4]) <= special_str.count(item[3:7]):
                    if 0.6 < special_str.count(item[:4]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[:4]) > special_str.count(item[3:7]):
                    if 0.6 < special_str.count(item[3:7]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
            # 控制电缆 :4    起下速度  4:
            elif item[:4] in four_add_set and item[4:] in four_add_set :
                # 取频次小的做离散度分析
                if special_str.count(item[:4]) <= special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[:4]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[:4]) > special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[4:]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
            # 制电缆起 1:5   电缆起下 2:6
            elif item[1:5] in four_add_set and item[2:6] in four_add_set :
                # 取频次小的做离散度分析
                if special_str.count(item[1:5]) <= special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[1:5]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

                elif special_str.count(item[1:5]) > special_str.count(item[2:6]):
                    if 0.6 < special_str.count(item[2:6]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)

=======
                    
                elif special_str.count(item[1:5]) > special_str.count(item[2:6]):
                    if 0.6 < special_str.count(item[2:6]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                    
>>>>>>> dev
            # 制电缆起 1:5  缆起下速 3:7
            elif item[3:7] in four_add_set and item[1:5] in four_add_set :
                # 取频次小的做离散度分析
                if special_str.count(item[1:5]) <= special_str.count(item[3:7]):
                    if 0.6 < special_str.count(item[1:5]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:4]) > special_str.count(item[3:7]):
                    if 0.6 < special_str.count(item[3:7]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
            # 制电缆起 1:5   起下速度  4:
            elif item[4:] in four_add_set and item[1:5] in four_add_set :
                # 取频次小的做离散度分析
                if special_str.count(item[1:5]) <= special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[1:5]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

                elif special_str.count(item[1:5]) > special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[4:]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)

=======
                    
                elif special_str.count(item[1:5]) > special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[4:]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                    
>>>>>>> dev
            # 电缆起下 2:6    缆起下速 3:7
            elif item[2:6] in four_add_set and item[3:7] in four_add_set :
                # 取频次小的做离散度分析
                if special_str.count(item[2:6]) <= special_str.count(item[3:7]):
                    if 0.6 < special_str.count(item[2:6]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

                elif special_str.count(item[2:6]) > special_str.count(item[3:7]):
                    if 0.6 < special_str.count(item[3:7]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)

=======
                    
                elif special_str.count(item[2:6]) > special_str.count(item[3:7]):
                    if 0.6 < special_str.count(item[3:7]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                    
>>>>>>> dev
            # 电缆起下 2:6    起下速度  4:
            elif item[2:6] in four_add_set and item[4:] in four_add_set :
                # 取频次小的做离散度分析
                if special_str.count(item[2:6]) <= special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[2:6]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                        # 删除2个字集合中的存在的词
                        # two_add_set.discard(item)
<<<<<<< HEAD

                elif special_str.count(item[2:6]) > special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[4:]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)

=======
                    
                elif special_str.count(item[2:6]) > special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[4:]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                    
>>>>>>> dev
            # 缆起下速 3:7  起下速度  4:
            elif item[3:7] in four_add_set and item[4:] in four_add_set :
                # 取频次小的做离散度分析
                if special_str.count(item[3:7]) <= special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[3:7]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[3:7]) > special_str.count(item[4:]):
                    if 0.6 < special_str.count(item[4:]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                    


            # 拆成4个字的   5个词    如果存在1个   五种情况
            #  控制电缆 :4 制电缆起 1:5  电缆起下 2:6    缆起下速 3:7  起下速度  4:
            # 控制电缆 :4
            elif item[:4] in four_add_set :
                if 0.6 < special_str.count(item[:4]) / (special_str.count(item)) < 1.5:
                    eight_add_set.add(item)
                else:
                    remove_set.add(item)
            #  制电缆起 1:5
            elif item[1:5] in four_add_set :
                if 0.6 < special_str.count(item[1:5]) / (special_str.count(item)) < 1.5:
                    eight_add_set.add(item)
                else:
                    remove_set.add(item)
            #  电缆起下 2:6
            elif item[2:6] in four_add_set :
                if 0.6 < special_str.count(item[2:6]) / (special_str.count(item)) < 1.5:
                    eight_add_set.add(item)
                else:
                    remove_set.add(item)
            #  缆起下速 3:7
            elif item[3:7] in four_add_set :
                if 0.6 < special_str.count(item[3:7]) / (special_str.count(item)) < 1.5:
                    eight_add_set.add(item)
                else:
                    remove_set.add(item)
            #  起下速度  4:
            elif item[4:] in four_add_set :
                if 0.6 < special_str.count(item[4:]) / (special_str.count(item)) < 1.5:
                    eight_add_set.add(item)
                else:
                    remove_set.add(item)



            #
            # 4个字的词都不存在   拆成3个字   控制电缆起下速度 01234567
            #     控制电 :3 制电缆 1:4  电缆起 2:5    缆起下 3:6  起下速 4:7  下速度5:              6
            # 如果同时存在
            elif item[:3] in three_add_set and item[1:4] in three_add_set and item[2:5] in three_add_set and \
                    item[3:6] in three_add_set and item[4:7] in three_add_set and item[5:] in three_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[:3]) <= special_str.count(item[1:4]) and special_str.count(item[:3]) <= \
                        special_str.count(item[2:5]) and special_str.count(item[:3]) <= special_str.count(item[3:6]) \
                        and special_str.count(item[:3]) <= special_str.count(item[4:7])and special_str.count(item[:3]) \
                        <= special_str.count(item[5:]):
                    if 0.6 < special_str.count(item[:3]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:4]) <= special_str.count(item[:3]) and special_str.count(item[1:4]) <= \
                        special_str.count(item[2:5]) and special_str.count(item[1:4]) <= special_str.count(item[3:6]) \
                        and special_str.count(item[1:4]) <= special_str.count(item[4:7])and special_str.count(item[1:4]) \
                        <= special_str.count(item[5:]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                    # 删除2个字集合中的存在的词
                    # two_add_set.discard(item)
                elif special_str.count(item[2:5]) <= special_str.count(item[1:4]) and special_str.count(item[2:5]) <= \
                        special_str.count(item[:3]) and special_str.count(item[2:5]) <= special_str.count(item[3:6]) \
                        and special_str.count(item[2:5]) <= special_str.count(item[4:7])and special_str.count(item[2:5]) \
                        <= special_str.count(item[5:]):
                    if 0.6 < special_str.count(item[2:5]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[3:6]) <= special_str.count(item[1:4]) and special_str.count(item[3:6]) <= \
                        special_str.count(item[2:5]) and special_str.count(item[3:6]) <= special_str.count(item[:3]) \
                        and special_str.count(item[3:6]) <= special_str.count(item[4:7])and special_str.count(item[3:6]) \
                        <= special_str.count(item[5:]):
                    if 0.6 < special_str.count(item[3:6]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[5:]) <= special_str.count(item[1:4]) and special_str.count(item[5:]) <= \
                        special_str.count(item[2:5]) and special_str.count(item[5:]) <= special_str.count(item[3:6]) \
                        and special_str.count(item[5:]) <= special_str.count(item[4:7])and special_str.count(item[5:]) \
                        <= special_str.count(item[:3]):
                    if 0.6 < special_str.count(item[5:]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[4:7]) <= special_str.count(item[1:4]) and special_str.count(item[4:7]) <= \
                        special_str.count(item[2:5]) and special_str.count(item[4:7]) <= special_str.count(item[3:6]) \
                        and special_str.count(item[4:7]) <= special_str.count(item[:3])and special_str.count(item[4:7]) \
                        <= special_str.count(item[5:]):
                    if 0.6 < special_str.count(item[4:7]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev

            #  控制电 :3 制电缆 1:4  电缆起 2:5    缆起下 3:6  起下速 4:7  下速度5:
            # 拆成3个字的  6个词  如果存在5个   3种情况
            # 控制电 :3 制电缆 1:4  电缆起 2:5    缆起下 3:6  起下速 4:7
            elif item[:3] in three_add_set and item[1:4] in three_add_set and item[2:5] in three_add_set and \
                    item[3:6] in three_add_set and item[4:7] in three_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[:3]) <= special_str.count(item[1:4]) and special_str.count(item[:3]) <= \
                        special_str.count(item[2:5]) and special_str.count(item[:3]) <= special_str.count(
                    item[3:6]) and special_str.count(item[:3]) <= special_str.count(item[4:7]):
                    if 0.6 < special_str.count(item[:3]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:4]) <= special_str.count(item[:3]) and special_str.count(item[1:4]) <= \
                        special_str.count(item[2:5]) and special_str.count(item[1:4]) <= special_str.count(
                    item[3:6]) and special_str.count(item[1:4]) <= special_str.count(item[4:7]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[2:5]) <= special_str.count(item[1:4]) and special_str.count(item[2:5]) <= \
                        special_str.count(item[2:5]) and special_str.count(item[2:5]) <= special_str.count(
                    item[:3]) and special_str.count(item[2:5]) <= special_str.count(item[4:7]):
                    if 0.6 < special_str.count(item[2:5]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[3:6]) <= special_str.count(item[1:4]) and special_str.count(item[3:6]) <= \
                        special_str.count(item[2:5]) and special_str.count(item[3:6]) <= special_str.count(
                    item[:3]) and special_str.count(item[3:6]) <= special_str.count(item[4:7]):
                    if 0.6 < special_str.count(item[3:6]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[4:7]) <= special_str.count(item[1:4]) and special_str.count(item[4:7]) <= \
                        special_str.count(item[2:5]) and special_str.count(item[4:7]) <= special_str.count(
                    item[:3]) and special_str.count(item[4:7]) <= special_str.count(item[3:6]):
                    if 0.6 < special_str.count(item[4:7]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 控制电 :3 制电缆 1:4  电缆起 2:5    缆起下 3:6   下速度5:
            elif item[:3] in three_add_set and item[1:4] in three_add_set and item[2:5] in three_add_set and \
                    item[3:6] in three_add_set and item[5:] in three_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[:3]) <= special_str.count(item[1:4]) and special_str.count(item[:3]) <= \
                        special_str.count(item[2:5]) and special_str.count(item[:3]) <= special_str.count(
                    item[3:6]) and special_str.count(item[:3]) <= special_str.count(item[5:]):
                    if 0.6 < special_str.count(item[:3]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:4]) <= special_str.count(item[:3]) and special_str.count(item[1:4]) <= \
                        special_str.count(item[2:5]) and special_str.count(item[1:4]) <= special_str.count(
                    item[3:6]) and special_str.count(item[1:4]) <= special_str.count(item[5:]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[2:5]) <= special_str.count(item[1:4]) and special_str.count(item[2:5]) <= \
                        special_str.count(item[2:5]) and special_str.count(item[2:5]) <= special_str.count(
                    item[:3]) and special_str.count(item[2:5]) <= special_str.count(item[5:]):
                    if 0.6 < special_str.count(item[2:5]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[5:]) <= special_str.count(item[1:4]) and special_str.count(item[5:]) <= \
                        special_str.count(item[2:5]) and special_str.count(item[3:6]) <= special_str.count(
                    item[:3]) and special_str.count(item[5:]) <= special_str.count(item[4:7]):
                    if 0.6 < special_str.count(item[5:]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[4:7]) <= special_str.count(item[1:4]) and special_str.count(item[4:7]) <= \
                        special_str.count(item[2:5]) and special_str.count(item[4:7]) <= special_str.count(
                    item[:3]) and special_str.count(item[4:7]) <= special_str.count(item[3:6]):
                    if 0.6 < special_str.count(item[4:7]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 制电缆 1:4  电缆起 2:5    缆起下 3:6  起下速 4:7  下速度5:
            elif item[1:4] in three_add_set and item[2:5] in three_add_set and item[3:6] in three_add_set and \
                    item[5:] in three_add_set and item[4:7] in three_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[1:4]) <= special_str.count(item[4:7]) and special_str.count(item[1:4]) <= \
                        special_str.count(item[2:5]) and special_str.count(item[1:4]) <= special_str.count(
                    item[3:6]) and special_str.count(item[1:4]) <= special_str.count(item[5:]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[4:7]) <= special_str.count(item[1:4]) and special_str.count(item[4:7]) <= \
                        special_str.count(item[2:5]) and special_str.count(item[4:7]) <= special_str.count(
                    item[3:6]) and special_str.count(item[4:7]) <= special_str.count(item[5:]):
                    if 0.6 < special_str.count(item[4:7]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                    # 删除2个字集合中的存在的词
                    # two_add_set.discard(item)
                elif special_str.count(item[2:5]) <= special_str.count(item[1:4]) and special_str.count(item[2:5]) <= \
                        special_str.count(item[2:5]) and special_str.count(item[2:5]) <= special_str.count(
                    item[4:7]) and special_str.count(item[2:5]) <= special_str.count(item[5:]):
                    if 0.6 < special_str.count(item[2:5]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[3:6]) <= special_str.count(item[1:4]) and special_str.count(item[3:6]) <= \
                        special_str.count(item[2:5]) and special_str.count(item[3:6]) <= special_str.count(
                    item[4:7]) and special_str.count(item[3:6]) <= special_str.count(item[5:]):
                    if 0.6 < special_str.count(item[3:6]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[5:]) <= special_str.count(item[1:4]) and special_str.count(item[5:]) <= \
                        special_str.count(item[5:]) and special_str.count(item[5:]) <= special_str.count(
                    item[4:7]) and special_str.count(item[5:]) <= special_str.count(item[2:5]):
                    if 0.6 < special_str.count(item[5:]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev


            # 拆成3个字的   6个词    如果存在4个   六种情况
            # 控制电 :3 制电缆 1:4  电缆起 2:5    缆起下 3:6
            elif item[:3] in three_add_set and item[1:4] in three_add_set and item[2:5] in three_add_set and item[3:6] in three_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[:3]) <= special_str.count(item[1:4]) and special_str.count(item[:3]) <= \
                        special_str.count(item[2:5])and special_str.count(item[:3]) <= special_str.count(item[3:6]):
                    if 0.6 < special_str.count(item[:3]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:4]) <= special_str.count(item[:3]) and special_str.count(item[1:4]) <= \
                        special_str.count(item[2:5])and special_str.count(item[1:4]) <= special_str.count(item[3:6]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[3:6]) <= special_str.count(item[1:4]) and special_str.count(item[3:6]) <= \
                        special_str.count(item[2:5])and special_str.count(item[3:6]) <= special_str.count(item[:3]):
                    if 0.6 < special_str.count(item[3:6]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[2:5]) <= special_str.count(item[1:4]) and special_str.count(item[2:5]) <= \
                        special_str.count(item[:3])and special_str.count(item[2:5]) <= special_str.count(item[3:6]):
                    if 0.6 < special_str.count(item[2:5]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 控制电 :3 制电缆 1:4  电缆起 2:5    起下速 4:7
            elif item[:3] in three_add_set and item[1:4] in three_add_set and item[2:5] in three_add_set and item[4:7] in three_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[:3]) <= special_str.count(item[1:4]) and special_str.count(item[:3]) <= \
                        special_str.count(item[2:5])and special_str.count(item[:3]) <= special_str.count(item[4:7]):
                    if 0.6 < special_str.count(item[:3]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:4]) <= special_str.count(item[:3]) and special_str.count(item[1:4]) <= \
                        special_str.count(item[2:5])and special_str.count(item[1:4]) <= special_str.count(item[4:7]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[4:7]) <= special_str.count(item[1:4]) and special_str.count(item[4:7]) <= \
                        special_str.count(item[2:5])and special_str.count(item[4:7]) <= special_str.count(item[:3]):
                    if 0.6 < special_str.count(item[4:7]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[2:5]) <= special_str.count(item[1:4]) and special_str.count(item[2:5]) <= \
                        special_str.count(item[:3])and special_str.count(item[2:5]) <= special_str.count(item[4:7]):
                    if 0.6 < special_str.count(item[2:5]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 控制电 :3 制电缆 1:4  电缆起 2:5    下速度5:
            elif item[:3] in three_add_set and item[1:4] in three_add_set and item[2:5] in three_add_set and item[5:] in three_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[:3]) <= special_str.count(item[1:4]) and special_str.count(item[:3]) <= \
                        special_str.count(item[2:5])and special_str.count(item[:3]) <= special_str.count(item[5:]):
                    if 0.6 < special_str.count(item[:3]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:4]) <= special_str.count(item[:3]) and special_str.count(item[1:4]) <= \
                        special_str.count(item[2:5])and special_str.count(item[1:4]) <= special_str.count(item[5:]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[5:]) <= special_str.count(item[1:4]) and special_str.count(item[5:]) <= \
                        special_str.count(item[2:5])and special_str.count(item[5:]) <= special_str.count(item[:3]):
                    if 0.6 < special_str.count(item[5:]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[2:5]) <= special_str.count(item[1:4]) and special_str.count(item[2:5]) <= \
                        special_str.count(item[:3])and special_str.count(item[2:5]) <= special_str.count(item[5:]):
                    if 0.6 < special_str.count(item[2:5]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 制电缆 1:4  电缆起 2:5   缆起下 3:6  起下速 4:7
            elif item[3:6] in three_add_set and item[1:4] in three_add_set and item[2:5] in three_add_set and item[4:7] in three_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[3:6]) <= special_str.count(item[1:4]) and special_str.count(item[3:6]) <= \
                        special_str.count(item[2:5])and special_str.count(item[3:6]) <= special_str.count(item[4:7]):
                    if 0.6 < special_str.count(item[3:6]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:4]) <= special_str.count(item[3:6]) and special_str.count(item[1:4]) <= \
                        special_str.count(item[2:5])and special_str.count(item[1:4]) <= special_str.count(item[4:7]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[4:7]) <= special_str.count(item[1:4]) and special_str.count(item[4:7]) <= \
                        special_str.count(item[2:5])and special_str.count(item[4:7]) <= special_str.count(item[3:6]):
                    if 0.6 < special_str.count(item[4:7]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[2:5]) <= special_str.count(item[1:4]) and special_str.count(item[2:5]) <= \
                        special_str.count(item[3:6])and special_str.count(item[2:5]) <= special_str.count(item[4:7]):
                    if 0.6 < special_str.count(item[2:5]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 制电缆 1:4  电缆起 2:5   缆起下 3:6   下速度5:
            elif item[3:6] in three_add_set and item[1:4] in three_add_set and item[2:5] in three_add_set and item[5:] in three_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[3:6]) <= special_str.count(item[1:4]) and special_str.count(item[3:6]) <= \
                        special_str.count(item[2:5])and special_str.count(item[3:6]) <= special_str.count(item[5:]):
                    if 0.6 < special_str.count(item[3:6]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:4]) <= special_str.count(item[3:6]) and special_str.count(item[1:4]) <= \
                        special_str.count(item[2:5])and special_str.count(item[1:4]) <= special_str.count(item[5:]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[5:]) <= special_str.count(item[1:4]) and special_str.count(item[5:]) <= \
                        special_str.count(item[2:5])and special_str.count(item[5:]) <= special_str.count(item[3:6]):
                    if 0.6 < special_str.count(item[5:]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[2:5]) <= special_str.count(item[1:4]) and special_str.count(item[2:5]) <= \
                        special_str.count(item[3:6])and special_str.count(item[2:5]) <= special_str.count(item[5:]):
                    if 0.6 < special_str.count(item[2:5]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            #  电缆起 2:5    缆起下 3:6  起下速 4:7  下速度5:
            elif item[3:6] in three_add_set and item[2:5] in three_add_set and item[4:7] in three_add_set and item[5:] in three_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[3:6]) <= special_str.count(item[2:5]) and special_str.count(item[3:6]) <= \
                        special_str.count(item[2:5])and special_str.count(item[3:6]) <= special_str.count(item[5:]):
                    if 0.6 < special_str.count(item[3:6]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[2:5]) <= special_str.count(item[3:6]) and special_str.count(item[2:5]) <= \
                        special_str.count(item[4:7])and special_str.count(item[4:7]) <= special_str.count(item[5:]):
                    if 0.6 < special_str.count(item[2:5]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[5:]) <= special_str.count(item[4:7]) and special_str.count(item[5:]) <= \
                        special_str.count(item[2:5])and special_str.count(item[5:]) <= special_str.count(item[3:6]):
                    if 0.6 < special_str.count(item[5:]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[4:7]) <= special_str.count(item[1:4]) and special_str.count(item[4:7]) <= \
                        special_str.count(item[3:6])and special_str.count(item[4:7]) <= special_str.count(item[5:]):
                    if 0.6 < special_str.count(item[4:7]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev

            # 拆成3个字的   6个词    如果存在3个   十种情况
            # 控制电 :3 制电缆 1:4  电缆起 2:5    缆起下 3:6  起下速 4:7  下速度5:
            # 控制电 :3 制电缆 1:4  电缆起 2:5
            elif item[:3] in three_add_set and item[1:4] in three_add_set and item[2:5] in three_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[:3]) <= special_str.count(item[1:4]) and special_str.count(item[:3]) <= \
                        special_str.count(item[2:5]):
                    if 0.6 < special_str.count(item[:3]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:4]) <= special_str.count(item[:3]) and special_str.count(item[1:4]) <= \
                        special_str.count(item[2:5]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[2:5]) <= special_str.count(item[:3]) and special_str.count(item[2:5]) <= \
                        special_str.count(item[1:4]):
                    if 0.6 < special_str.count(item[2:5]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 控制电 :3 制电缆 1:4    缆起下 3:6
            elif item[:3] in three_add_set and item[1:4] in three_add_set and item[3:6] in three_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[:3]) <= special_str.count(item[1:4]) and special_str.count(item[:3]) <= \
                        special_str.count(item[3:6]):
                    if 0.6 < special_str.count(item[:3]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:4]) <= special_str.count(item[:3]) and special_str.count(item[1:4]) <= \
                        special_str.count(item[3:6]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[3:6]) <= special_str.count(item[:3]) and special_str.count(item[3:6]) <= \
                        special_str.count(item[1:4]):
                    if 0.6 < special_str.count(item[3:6]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 控制电 :3 制电缆 1:4    起下速 4:7
            elif item[:3] in three_add_set and item[1:4] in three_add_set and item[4:7] in three_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[:3]) <= special_str.count(item[1:4]) and special_str.count(item[:3]) <= \
                        special_str.count(item[4:7]):
                    if 0.6 < special_str.count(item[:3]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:4]) <= special_str.count(item[:3]) and special_str.count(item[1:4]) <= \
                        special_str.count(item[4:7]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[4:7]) <= special_str.count(item[:3]) and special_str.count(item[4:7]) <= \
                        special_str.count(item[1:4]):
                    if 0.6 < special_str.count(item[4:7]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 控制电 :3 制电缆 1:4    下速度5:
            elif item[:3] in three_add_set and item[1:4] in three_add_set and item[5:] in three_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[:3]) <= special_str.count(item[1:4]) and special_str.count(item[:3]) <= \
                        special_str.count(item[5:]):
                    if 0.6 < special_str.count(item[:3]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:4]) <= special_str.count(item[:3]) and special_str.count(item[1:4]) <= \
                        special_str.count(item[5:]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[5:]) <= special_str.count(item[:3]) and special_str.count(item[5:]) <= \
                        special_str.count(item[1:4]):
                    if 0.6 < special_str.count(item[5:]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 制电缆 1:4  电缆起 2:5    缆起下 3:6
            elif item[2:5] in three_add_set and item[1:4] in three_add_set and item[3:6] in three_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[2:5]) <= special_str.count(item[1:4]) and special_str.count(item[2:5]) <= \
                        special_str.count(item[3:6]):
                    if 0.6 < special_str.count(item[2:5]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:4]) <= special_str.count(item[3:6]) and special_str.count(item[1:4]) <= \
                        special_str.count(item[2:5]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[3:6]) <= special_str.count(item[1:4]) and special_str.count(item[3:6]) <= \
                        special_str.count(item[2:5]):
                    if 0.6 < special_str.count(item[3:6]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 制电缆 1:4  电缆起 2:5  起下速 4:7
            elif item[2:5] in three_add_set and item[1:4] in three_add_set and item[4:7] in three_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[2:5]) <= special_str.count(item[1:4]) and special_str.count(item[2:5]) <= \
                        special_str.count(item[4:7]):
                    if 0.6 < special_str.count(item[2:5]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:4]) <= special_str.count(item[4:7]) and special_str.count(item[1:4]) <= \
                        special_str.count(item[2:5]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[4:7]) <= special_str.count(item[1:4]) and special_str.count(item[4:7]) <= \
                        special_str.count(item[2:5]):
                    if 0.6 < special_str.count(item[4:7]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 制电缆 1:4  电缆起 2:5   下速度5:
            elif item[2:5] in three_add_set and item[1:4] in three_add_set and item[5:] in three_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[2:5]) <= special_str.count(item[1:4]) and special_str.count(item[2:5]) <= \
                        special_str.count(item[5:]):
                    if 0.6 < special_str.count(item[2:5]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[1:4]) <= special_str.count(item[5:]) and special_str.count(item[1:4]) <= \
                        special_str.count(item[2:5]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[5:]) <= special_str.count(item[1:4]) and special_str.count(item[5:]) <= \
                        special_str.count(item[2:5]):
                    if 0.6 < special_str.count(item[5:]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 电缆起 2:5    缆起下 3:6  起下速 4:7
            elif item[2:5] in three_add_set and item[3:6 ] in three_add_set and item[4:7] in three_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[2:5]) <= special_str.count(item[4:7]) and special_str.count(item[2:5]) <= \
                        special_str.count(item[3:6]):
                    if 0.6 < special_str.count(item[2:5]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[3:6]) <= special_str.count(item[4:7]) and special_str.count(item[3:6]) <= \
                        special_str.count(item[2:5]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[4:7]) <= special_str.count(item[3:6]) and special_str.count(item[4:7]) <= \
                        special_str.count(item[2:5]):
                    if 0.6 < special_str.count(item[4:7]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 电缆起 2:5    缆起下 3:6   下速度5:
            elif item[2:5] in three_add_set and item[3:6 ] in three_add_set and item[5:] in three_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[2:5]) <= special_str.count(item[5:]) and special_str.count(item[2:5]) <= \
                        special_str.count(item[3:6]):
                    if 0.6 < special_str.count(item[2:5]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[3:6]) <= special_str.count(item[5:]) and special_str.count(item[3:6]) <= \
                        special_str.count(item[2:5]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[5:]) <= special_str.count(item[3:6]) and special_str.count(item[5:]) <= \
                        special_str.count(item[2:5]):
                    if 0.6 < special_str.count(item[5:]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
            # 缆起下 3:6  起下速 4:7  下速度5:
            elif item[4:7] in three_add_set and item[3:6 ] in three_add_set and item[5:] in three_add_set:
                # 取频次小的做离散度分析
                if special_str.count(item[4:7]) <= special_str.count(item[5:]) and special_str.count(item[4:7]) <= \
                        special_str.count(item[3:6]):
                    if 0.6 < special_str.count(item[4:7]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[3:6]) <= special_str.count(item[5:]) and special_str.count(item[3:6]) <= \
                        special_str.count(item[4:7]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev
                elif special_str.count(item[5:]) <= special_str.count(item[3:6]) and special_str.count(item[5:]) <= \
                        special_str.count(item[4:7]):
                    if 0.6 < special_str.count(item[5:]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

=======
                    
>>>>>>> dev

            # 拆成3个字的   6个词    如果存在2个   15种情况
            # 控制电 :3 制电缆 1:4  电缆起 2:5    缆起下 3:6  起下速 4:7  下速度5:
            # 控制电 :3 制电缆 1:4
            elif item[:3] in three_add_set and item[1:4] in three_add_set:
                if special_str.count(item[:3]) <= special_str.count(item[1:4]):
                    if 0.6 < special_str.count(item[:3]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

                elif special_str.count(item[:3]) > special_str.count(item[1:4]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)

=======
                    
                elif special_str.count(item[:3]) > special_str.count(item[1:4]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                    
>>>>>>> dev
            # 控制电 :3  电缆起 2:5
            elif item[:3] in three_add_set and item[2:5] in three_add_set:
                if special_str.count(item[:3]) <= special_str.count(item[2:5]):
                    if 0.6 < special_str.count(item[:3]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

                elif special_str.count(item[:3]) > special_str.count(item[2:5]):
                    if 0.6 < special_str.count(item[2:5]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)

=======
                    
                elif special_str.count(item[:3]) > special_str.count(item[2:5]):
                    if 0.6 < special_str.count(item[2:5]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                    
>>>>>>> dev
            # 控制电 :3  缆起下 3:6
            elif item[:3] in three_add_set and item[3:6] in three_add_set:
                if special_str.count(item[:3]) <= special_str.count(item[3:6]):
                    if 0.6 < special_str.count(item[:3]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

                elif special_str.count(item[:3]) > special_str.count(item[3:6]):
                    if 0.6 < special_str.count(item[3:6]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)

=======
                    
                elif special_str.count(item[:3]) > special_str.count(item[3:6]):
                    if 0.6 < special_str.count(item[3:6]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                    
>>>>>>> dev
            # 控制电 :3  起下速 4:7
            elif item[:3] in three_add_set and item[4:7] in three_add_set:
                if special_str.count(item[:3]) <= special_str.count(item[4:7]):
                    if 0.6 < special_str.count(item[:3]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

                elif special_str.count(item[:3]) > special_str.count(item[4:7]):
                    if 0.6 < special_str.count(item[4:7]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)

=======
                    
                elif special_str.count(item[:3]) > special_str.count(item[4:7]):
                    if 0.6 < special_str.count(item[4:7]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                    
>>>>>>> dev
            # 控制电 :3  下速度 5:
            elif item[:3] in three_add_set and item[5:] in three_add_set:
                if special_str.count(item[:3]) <= special_str.count(item[5:]):
                    if 0.6 < special_str.count(item[:3]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

                elif special_str.count(item[:3]) > special_str.count(item[5:]):
                    if 0.6 < special_str.count(item[5:]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)

=======
                    
                elif special_str.count(item[:3]) > special_str.count(item[5:]):
                    if 0.6 < special_str.count(item[5:]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                    
>>>>>>> dev
            #制电缆 1:4  电缆起 2:5
            elif item[1:4] in three_add_set and item[2:5] in three_add_set:
                if special_str.count(item[1:4]) <= special_str.count(item[2:5]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

                elif special_str.count(item[1:4]) > special_str.count(item[2:5]):
                    if 0.6 < special_str.count(item[2:5]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)

=======
                    
                elif special_str.count(item[1:4]) > special_str.count(item[2:5]):
                    if 0.6 < special_str.count(item[2:5]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                    
>>>>>>> dev
            # 制电缆 1:4  缆起下 3:6
            elif item[1:4] in three_add_set and item[3:6] in three_add_set:
                if special_str.count(item[1:4]) <= special_str.count(item[3:6]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

                elif special_str.count(item[1:4]) > special_str.count(item[3:6]):
                    if 0.6 < special_str.count(item[3:6]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)

=======
                    
                elif special_str.count(item[1:4]) > special_str.count(item[3:6]):
                    if 0.6 < special_str.count(item[3:6]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                    
>>>>>>> dev
            # 制电缆 1:4  起下速 4:7
            elif item[1:4] in three_add_set and item[4:7] in three_add_set:
                if special_str.count(item[1:4]) <= special_str.count(item[4:7]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

                elif special_str.count(item[1:4]) > special_str.count(item[4:7]):
                    if 0.6 < special_str.count(item[4:7]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)

=======
                    
                elif special_str.count(item[1:4]) > special_str.count(item[4:7]):
                    if 0.6 < special_str.count(item[4:7]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                    
>>>>>>> dev
            # 制电缆 1:4   下速度5:
            elif item[1:4] in three_add_set and item[5:] in three_add_set:
                if special_str.count(item[1:4]) <= special_str.count(item[5:]):
                    if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

                elif special_str.count(item[1:4]) > special_str.count(item[5:]):
                    if 0.6 < special_str.count(item[5:]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)

=======
                    
                elif special_str.count(item[1:4]) > special_str.count(item[5:]):
                    if 0.6 < special_str.count(item[5:]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                    
>>>>>>> dev
            # 电缆起 2:5  缆起下 3:6
            elif item[3:6] in three_add_set and item[2:5] in three_add_set:
                if special_str.count(item[3:6]) <= special_str.count(item[2:5]):
                    if 0.6 < special_str.count(item[3:6]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

                elif special_str.count(item[3:6]) > special_str.count(item[2:5]):
                    if 0.6 < special_str.count(item[2:5]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)

=======
                    
                elif special_str.count(item[3:6]) > special_str.count(item[2:5]):
                    if 0.6 < special_str.count(item[2:5]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                    
>>>>>>> dev
            # 电缆起 2:5   起下速 4:7
            elif item[4:7] in three_add_set and item[2:5] in three_add_set:
                if special_str.count(item[4:7]) <= special_str.count(item[2:5]):
                    if 0.6 < special_str.count(item[4:7]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

                elif special_str.count(item[4:7]) > special_str.count(item[2:5]):
                    if 0.6 < special_str.count(item[2:5]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)

=======
                    
                elif special_str.count(item[4:7]) > special_str.count(item[2:5]):
                    if 0.6 < special_str.count(item[2:5]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                    
>>>>>>> dev
            # 电缆起 2:5   下速度5:
            elif item[5:] in three_add_set and item[2:5] in three_add_set:
                if special_str.count(item[5:]) <= special_str.count(item[2:5]):
                    if 0.6 < special_str.count(item[5:]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

                elif special_str.count(item[5:]) > special_str.count(item[2:5]):
                    if 0.6 < special_str.count(item[2:5]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)

=======
                    
                elif special_str.count(item[5:]) > special_str.count(item[2:5]):
                    if 0.6 < special_str.count(item[2:5]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                    
>>>>>>> dev
            # 缆起下 3:6   起下速 4:7
            elif item[4:7] in three_add_set and item[3:6] in three_add_set:
                if special_str.count(item[4:7]) <= special_str.count(item[3:6]):
                    if 0.6 < special_str.count(item[4:7]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

                elif special_str.count(item[4:7]) > special_str.count(item[3:6]):
                    if 0.6 < special_str.count(item[3:6]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)

=======
                    
                elif special_str.count(item[4:7]) > special_str.count(item[3:6]):
                    if 0.6 < special_str.count(item[3:6]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                    
>>>>>>> dev
            # 缆起下 3:6   下速度5:
            elif item[5:] in three_add_set and item[3:6] in three_add_set:
                if special_str.count(item[5:]) <= special_str.count(item[3:6]):
                    if 0.6 < special_str.count(item[5:]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

                elif special_str.count(item[5:]) > special_str.count(item[3:6]):
                    if 0.6 < special_str.count(item[3:6]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)

=======
                    
                elif special_str.count(item[5:]) > special_str.count(item[3:6]):
                    if 0.6 < special_str.count(item[3:6]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                    
>>>>>>> dev
            # 起下速 4:7  下速度5:
            elif item[5:] in three_add_set and item[4:7] in three_add_set:
                if special_str.count(item[5:]) <= special_str.count(item[4:7]):
                    if 0.6 < special_str.count(item[5:]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
<<<<<<< HEAD

                elif special_str.count(item[5:]) > special_str.count(item[4:7]):
                    if 0.6 < special_str.count(item[4:7]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)

=======
                    
                elif special_str.count(item[5:]) > special_str.count(item[4:7]):
                    if 0.6 < special_str.count(item[4:7]) / (special_str.count(item)) < 1.5:
                        eight_add_set.add(item)
                    
>>>>>>> dev

            # 拆成3个字的   6个词    如果存在1个   6种情况
            #  控制电 :3 制电缆 1:4  电缆起 2:5    缆起下 3:6  起下速 4:7  下速度5:
            # 控制电 :3
            elif item[:3] in three_add_set:
                if 0.6 < special_str.count(item[:3]) / (special_str.count(item)) < 1.5:
                    eight_add_set.add(item)
                else:
                    remove_set.add(item)
            #  制电缆 1:4
            elif item[1:4] in three_add_set:
                if 0.6 < special_str.count(item[1:4]) / (special_str.count(item)) < 1.5:
                    eight_add_set.add(item)
                else:
                    remove_set.add(item)
            #  电缆起 2:5
            elif item[2:5] in three_add_set:
                if 0.6 < special_str.count(item[2:5]) / (special_str.count(item)) < 1.5:
                    eight_add_set.add(item)
                else:
                    remove_set.add(item)
            # 缆起下 3:6
            elif item[3:6] in three_add_set:
                if 0.6 < special_str.count(item[3:6]) / (special_str.count(item)) < 1.5:
                    eight_add_set.add(item)
                else:
                    remove_set.add(item)
            #   起下速 4:7
            elif item[4:7] in three_add_set:
                if 0.6 < special_str.count(item[4:7]) / (special_str.count(item)) < 1.5:
                    eight_add_set.add(item)
                else:
                    remove_set.add(item)
            #  下速度5:
            elif item[5:] in three_add_set:
                if 0.6 < special_str.count(item[5:]) / (special_str.count(item)) < 1.5:
                    eight_add_set.add(item)
                else:
                    remove_set.add(item)

            else:
                eight_add_set.add(item)
        res = open('second_eight_words.xls', 'w', encoding='utf-8')
        new_eight_list = []

        for item in eight_add_set:
            times = special_str.count(item)
            res.write(item)
            res.write('\t')
            res.write(str(times))
            res.write('\n')
            new_eight_dict = {"word": item, 'n': times}
            new_eight_list.append(new_eight_dict)


        # 入库
        self.mongo_obj.insert_json_list('new_two_words', new_two_list)
        self.mongo_obj.insert_json_list('new_three_words', new_three_list)
        self.mongo_obj.insert_json_list('new_four_words', new_four_list)
        self.mongo_obj.insert_json_list('new_five_words', new_five_list)
        self.mongo_obj.insert_json_list('new_six_words', new_six_list)
        self.mongo_obj.insert_json_list('new_seven_words', new_seven_list)
        self.mongo_obj.insert_json_list('new_eight_words', new_eight_list)
        # 无用词入库
        remove_list = []
        for item in remove_set:
            times = special_str.count(item)
            res.write(item)
            res.write('\t')
            res.write(str(times))
            res.write('\n')
            remove_dict = {"word": item, 'n': times}
            remove_list.append(remove_dict)
        self.mongo_obj.insert_json_list('error_words', remove_list)

        return ['new_two_words', 'new_three_words', 'new_four_words', 'new_five_words',
                'new_six_words', 'new_seven_words', 'new_eight_words', ]

    def words_features(self):
        # 基本类型
        sample = self.read_sample_to_dict()
        two_result = []
        three_result = []
        four_result = []
        five_result = []
        six_result = []
        seven_result = []
        eight_result = []
        features_high = ['业务类', '对象类', '活动类', '参与者', '时间类', '结构类', '方法类']
        features_low = ['状态类', '参数类', '数值类', '特性类', '限定类']
        data = pd.read_excel(self.sample_type, engine='openpyxl')
        # 两个字结果集  在mongo中读取
        two_res = []
        for x in self.collection_two.find({}, {"_id": 0, "word": 1, 'n': 1}):
            two_res.append(x)

        # print(two_res)

        # 分词结果
<<<<<<< HEAD
        otherwise_special_list = self.get_special_word_list(self.general_file_path)
        material_str = self.get_str(otherwise_special_list)
=======
>>>>>>> dev
        for words in two_res:
            #print(words)
            new_dict = {}
            new_dict['概念'] = words['word']
            first_type = data.loc[data['概念'] == words['word'][0], ['类型']]
            first_type_res = np.array(first_type).tolist()
            last_type = data.loc[data['概念'] == words['word'][1], ['类型']]
            last_type_res = np.array(last_type).tolist()
            first_severe = data.loc[data['概念'] == words['word'][0], ['重度']]
            first_severe_res = np.array(first_severe).tolist()
            last_severe = data.loc[data['概念'] == words['word'][1], ['重度']]
            last_severe_res = np.array(last_severe).tolist()
            first_code = data.loc[data['概念'] == words['word'][0], ['代码']]
            first_code_res = np.array(first_code).tolist()
            last_code = data.loc[data['概念'] == words['word'][1], ['代码']]
            last_code_res = np.array(last_code).tolist()

            # 低位 + 高位     按照低的定
            if first_type_res[0][0] in features_low and last_type_res[0][0] in features_high:
                new_dict['类型'] = first_type_res[0][0]
                new_dict['代码'] = first_code_res[0][0]
<<<<<<< HEAD
                # 专业性判断
                if words['n'] / (1+int(material_str.count(words['word']))) >5:
                    new_dict['专用'] = 'y'
                else:
                    new_dict['专用'] = 'n'
=======
                new_dict['专用'] = 'y'
>>>>>>> dev
                new_dict['频次'] = words['n']

            # 高位 + 地位     按照高的定
            elif first_type_res[0][0] in features_high and last_type_res[0][0] in features_low:
<<<<<<< HEAD
                new_dict['类型'] = last_type_res[0][0]
                new_dict['代码'] = last_code_res[0][0]
                # 专业性判断
                if words['n'] / (1 + int(material_str.count(words['word']))) > 5:
                    new_dict['专用'] = 'y'
                else:
                    new_dict['专用'] = 'n'
=======
                new_dict['类型'] = first_type_res[0][0]
                new_dict['代码'] = first_code_res[0][0]
                new_dict['专用'] = 'y'
>>>>>>> dev
                new_dict['频次'] = words['n']

            # 高  + 高      按照较低的定
            elif first_type_res[0][0] in features_high and last_type_res[0][0] in features_high:
<<<<<<< HEAD
                # 临时增加判断
                if first_type_res[0][0] == '方法类' and last_type_res[0][0] == '结构类':
                    new_dict['类型'] = last_type_res[0][0]
                    new_dict['代码'] = last_code_res[0][0]
                    # 专业性判断
                    if words['n'] / (1 + int(material_str.count(words['word']))) > 5:
                        new_dict['专用'] = 'y'
                    else:
                        new_dict['专用'] = 'n'
                    new_dict['频次'] = words['n']
                elif first_severe_res[0][0] >= last_severe_res[0][0]:
                    new_dict['类型'] = last_type_res[0][0]
                    new_dict['代码'] = last_code_res[0][0]
                    # 专业性判断
                    if words['n'] / (1 + int(material_str.count(words['word']))) > 5:
                        new_dict['专用'] = 'y'
                    else:
                        new_dict['专用'] = 'n'
                    new_dict['频次'] = words['n']

                else:
                    # 临时增加判断
                    if first_type_res[0][0] == '方法类' and last_type_res[0][0] == '结构类':
                        new_dict['类型'] = last_type_res[0][0]
                        new_dict['代码'] = last_code_res[0][0]
                        # 专业性判断
                        if words['n'] / (1 + int(material_str.count(words['word']))) > 5:
                            new_dict['专用'] = 'y'
                        else:
                            new_dict['专用'] = 'n'
                        new_dict['频次'] = words['n']
                    new_dict['类型'] = first_type_res[0][0]
                    new_dict['代码'] = first_code_res[0][0]
                    # 专业性判断
                    if words['n'] / (1 + int(material_str.count(words['word']))) > 5:
                        new_dict['专用'] = 'y'
                    else:
                        new_dict['专用'] = 'n'
=======
                if first_severe_res[0][0] >= last_severe_res[0][0]:
                    new_dict['类型'] = last_type_res[0][0]
                    new_dict['代码'] = last_code_res[0][0]
                    new_dict['专用'] = 'y'
                    new_dict['频次'] = words['n']
                else:
                    new_dict['类型'] = first_type_res[0][0]
                    new_dict['代码'] = first_code_res[0][0]
                    new_dict['专用'] = 'y'
>>>>>>> dev
                    new_dict['频次'] = words['n']
            # 低  +  低      取低的
            elif first_type_res[0][0] in features_low and last_type_res[0][0] in features_low:
                if first_severe_res[0][0] >= last_severe_res[0][0]:
                    new_dict['类型'] = last_type_res[0][0]
                    new_dict['代码'] = last_code_res[0][0]
<<<<<<< HEAD
                    # 专业性判断
                    if words['n'] / (1 + int(material_str.count(words['word']))) > 5:
                        new_dict['专用'] = 'y'
                    else:
                        new_dict['专用'] = 'n'
=======
                    new_dict['专用'] = 'y'
>>>>>>> dev
                    new_dict['频次'] = words['n']
                else:
                    new_dict['类型'] = first_type_res[0][0]
                    new_dict['代码'] = first_code_res[0][0]
<<<<<<< HEAD
                    # 专业性判断
                    if words['n'] / (1 + int(material_str.count(words['word']))) > 5:
                        new_dict['专用'] = 'y'
                    else:
                        new_dict['专用'] = 'n'
=======
                    new_dict['专用'] = 'y'
>>>>>>> dev
                    new_dict['频次'] = words['n']


            two_result.append(new_dict)
        # print(two_result)
        # print(len(two_result))
        self.export_excel(two_result, 'two')

        # # 三个字的那一列
        three_res = []
        for x in self.collection_three.find({}, {"_id": 0, "word": 1, 'n': 1}):
            three_res.append(x)
        # print(three_res)
        for words in three_res:
            new_dict = {}
            #print(words)
            new_dict['概念'] = words['word']
            last_type = data.loc[data['概念'] == words['word'][2], ['类型']]
            last_type_res = np.array(last_type).tolist()
            #print(last_type_res)
            new_dict['类型'] = last_type_res[0][0]
            last_code = data.loc[data['概念'] == words['word'][2], ['代码']]
            last_code_res = np.array(last_code).tolist()
            new_dict['代码'] = last_code_res[0][0]
<<<<<<< HEAD
            # 专业性判断
            if words['n'] / (1 + int(material_str.count(words['word']))) > 5:
                new_dict['专用'] = 'y'
            else:
                new_dict['专用'] = 'n'
=======
            new_dict['专用'] = 'y'
>>>>>>> dev
            new_dict['频次'] = words['n']



            three_result.append(new_dict)
        # print(three_result)
        # print(len(three_result))
        self.export_excel(three_result, 'three')

        # # 4个字的那一列
        four_res = []
        for x in self.collection_four.find({}, {"_id": 0, "word": 1, 'n':1}):
            four_res.append(x)
        for words in four_res:
            new_dict = {}
            new_dict['概念'] = words['word']
            last_type = data.loc[data['概念'] == words['word'][3], ['类型']]
            last_type_res = np.array(last_type).tolist()
            new_dict['类型'] = last_type_res[0][0]
            last_code = data.loc[data['概念'] == words['word'][3], ['代码']]
            last_code_res = np.array(last_code).tolist()
            new_dict['代码'] = last_code_res[0][0]
<<<<<<< HEAD
            # 专业性判断
            if words['n'] / (1 + int(material_str.count(words['word']))) > 5:
                new_dict['专用'] = 'y'
            else:
                new_dict['专用'] = 'n'
=======
            new_dict['专用'] = 'y'
>>>>>>> dev
            new_dict['频次'] = words['n']

            four_result.append(new_dict)
        # print(four_result)
        # print(len(four_result))
        self.export_excel(four_result, 'four')

        # # 5个字的那一列
        five_res = []
        for x in self.collection_five.find({}, {"_id": 0, "word": 1, 'n':1}):
            five_res.append(x)
        for words in five_res:
            new_dict = {}
            new_dict['概念'] = words['word']
            last_type = data.loc[data['概念'] == words['word'][4], ['类型']]
            last_type_res = np.array(last_type).tolist()
            new_dict['类型'] = last_type_res[0][0]
            last_code = data.loc[data['概念'] == words['word'][4], ['代码']]
            last_code_res = np.array(last_code).tolist()
            new_dict['代码'] = last_code_res[0][0]
<<<<<<< HEAD
            # 专业性判断
            if words['n'] / (1 + int(material_str.count(words['word']))) > 5:
                new_dict['专用'] = 'y'
            else:
                new_dict['专用'] = 'n'
=======
            new_dict['专用'] = 'y'
>>>>>>> dev
            new_dict['频次'] = words['n']

            five_result.append(new_dict)
        # print(five_result)
        # print(len(five_result))
        self.export_excel(five_result, 'five')

        # # 6个字的那一列
        six_res = []
        for x in self.collection_six.find({}, {"_id": 0, "word": 1, 'n': 1}):
            six_res.append(x)
        for words in six_res:
            new_dict = {}
            new_dict['概念'] = words['word']
            last_type = data.loc[data['概念'] == words['word'][5], ['类型']]
            last_type_res = np.array(last_type).tolist()
            new_dict['类型'] = last_type_res[0][0]
            last_code = data.loc[data['概念'] == words['word'][5], ['代码']]
            last_code_res = np.array(last_code).tolist()
            new_dict['代码'] = last_code_res[0][0]
<<<<<<< HEAD
            # 专业性判断
            if words['n'] / (1 + int(material_str.count(words['word']))) > 5:
                new_dict['专用'] = 'y'
            else:
                new_dict['专用'] = 'n'
=======
            new_dict['专用'] = 'y'
>>>>>>> dev
            new_dict['频次'] = words['n']
            six_result.append(new_dict)
        # print(six_result)
        # print(len(six_result))
        self.export_excel(six_result, 'six')

        # # 7个字的那一列
        seven_res = []
        for x in self.collection_seven.find({}, {"_id": 0, "word": 1, 'n': 1}):
            seven_res.append(x)
        for words in seven_res:
            new_dict = {}
            new_dict['概念'] = words['word']
            last_type = data.loc[data['概念'] == words['word'][6], ['类型']]
            last_type_res = np.array(last_type).tolist()
            new_dict['类型'] = last_type_res[0][0]
            last_code = data.loc[data['概念'] == words['word'][6], ['代码']]
            last_code_res = np.array(last_code).tolist()
            new_dict['代码'] = last_code_res[0][0]
<<<<<<< HEAD
            # 专业性判断
            if words['n'] / (1 + int(material_str.count(words['word']))) > 5:
                new_dict['专用'] = 'y'
            else:
                new_dict['专用'] = 'n'
=======
            new_dict['专用'] = 'y'
>>>>>>> dev
            new_dict['频次'] = words['n']

            seven_result.append(new_dict)
        # print(seven_result)
        # print(len(seven_result))
        self.export_excel(seven_result, 'seven')

        # # 8个字的那一列
        eight_res = []
        for x in self.collection_eight.find({}, {"_id": 0, "word": 1, 'n': 1}):
            eight_res.append(x)
        for words in eight_res:
            new_dict = {}
            new_dict['概念'] = words['word']
            last_type = data.loc[data['概念'] == words['word'][7], ['类型']]
            last_type_res = np.array(last_type).tolist()
            new_dict['类型'] = last_type_res[0][0]
            last_code = data.loc[data['概念'] == words['word'][7], ['代码']]
            last_code_res = np.array(last_code).tolist()
            new_dict['代码'] = last_code_res[0][0]
<<<<<<< HEAD
            # 专业性判断
            if words['n'] / (1 + int(material_str.count(words['word']))) > 5:
                new_dict['专用'] = 'y'
            else:
                new_dict['专用'] = 'n'
=======
            new_dict['专用'] = 'y'
>>>>>>> dev
            new_dict['频次'] = words['n']

            eight_result.append(new_dict)
        # print(eight_result)
        # print(len(eight_result))
        self.export_excel(eight_result, 'eight')
        # 入库
        # 增加判断  如果在本体库中没有  加入新库 展示在页面上  增加到本体
        # 在专用本体库中读取所有概念  放入列表
        my_list = []
        for x in self.special_collection.find({}, {"_id": 0, "概念": 1}):
            my_list.append(x['概念'])
<<<<<<< HEAD
        for y in self.general_collection.find({}, {"_id": 0, "概念": 1}):
            my_list.append(y['概念'])
        #print(my_list)
        # print(two_result)

        self.mongo_obj.insert_json_list('new_two_words', two_result)
        # for item in two_result:
        #     if item['概念']  in my_list:
                #two_result.remove(item)
                #self.collection_two.delete_one({'概念':item['概念']})
        self.mongo_obj.insert_json_list('new_three_words', three_result)
        # for item in three_result:
        #     if item['概念']  in my_list:
        #         #three_result.remove(item)
        #         self.collection_three.delete_one({'概念':item['概念']})
        self.mongo_obj.insert_json_list('new_four_words', four_result)
        # for item in four_result:
        #     if item['概念']  in my_list:
        #         #four_result.remove(item)
        #         self.collection_four.delete_one({'概念': item['概念']})
        self.mongo_obj.insert_json_list('new_five_words', five_result)
        # for item in five_result:
        #     if item['概念']  in my_list:
        #         ##five_result.remove(item)
        #         self.collection_five.delete_one({'概念': item['概念']})
        self.mongo_obj.insert_json_list('new_six_words', six_result)
        # for item in six_result:
        #     if item['概念']  in my_list:
        #         #six_result.remove(item)
        #         self.collection_six.delete_one({'概念': item['概念']})
        self.mongo_obj.insert_json_list('new_seven_words', seven_result)
        # for item in seven_result:
        #     if item['概念']  in my_list:
        #         #seven_result.remove(item)
        #         self.collection_seven.delete_one({'概念': item['概念']})
        self.mongo_obj.insert_json_list('new_eight_words', eight_result)
        # for item in eight_result:
        #     if item['概念']  in my_list:
        #         #eight_result.remove(item)
        #         self.collection_eight.delete_one({'概念': item['概念']})

=======
        # print(my_list)
        # print(two_result)
        for item in two_result:
            if item['概念']  in my_list:
                two_result.remove(item)
        for item in three_result:
            if item['概念'] in my_list:
                three_result.remove(item)
        for item in four_result:
            if item['概念']  in my_list:
                four_result.remove(item)
        for item in five_result:
            if item['概念']  in my_list:
                five_result.remove(item)
        for item in six_result:
            if item['概念']  in my_list:
                six_result.remove(item)
        for item in seven_result:
            if item['概念']  in my_list:
                seven_result.remove(item)
        for item in eight_result:
            if item['概念']  in my_list:
                eight_result.remove(item)
        self.mongo_obj.insert_json_list('new_two_words', two_result)
        self.mongo_obj.insert_json_list('new_three_words', three_result)
        self.mongo_obj.insert_json_list('new_four_words', four_result)
        self.mongo_obj.insert_json_list('new_five_words', five_result)
        self.mongo_obj.insert_json_list('new_six_words', six_result)
        self.mongo_obj.insert_json_list('new_seven_words', seven_result)
        self.mongo_obj.insert_json_list('new_eight_words', eight_result)
        #self.major()
        return ['new_two_words', 'new_three_words', 'new_four_words', 'new_five_words',
                'new_six_words', 'new_seven_words', 'new_eight_words', ]

    def export_excel(self, result, long):
        '''
        字典列表写入excel
        '''
        # 字典列表转换dataframe
        pf = pd.DataFrame(result)
        # 指定字段顺序
        order = ['概念', '类型', '代码', '重度']
        #pf.rename()
        file_path = pd.ExcelWriter(long + 'RESULT.xlsx')
        pf.fillna('',inplace=True)
        pf.to_excel(file_path,encoding='utf-8',index=False)
        file_path.save()

        return file_path

    def read_res_to_list(self, line):
        '''
        读取分词excel   得到每列的一个列表
        '''
        df = pd.read_excel(self.participles_res, usecols=[line], names=None, engine='openpyxl')  #不要列名
        df_li = df.values.tolist()
        result = []
        for s_li in df_li:
            result.append(s_li[0])

        return result

    def read_sample_to_dict(self):
        df = pd.read_excel(self.sample_type, engine='openpyxl')
        test_data = []
        for i in df.index.values:  # 获取行号的索引，并对其进行遍历：
            # 根据i来获取每一行指定的数据 并利用to_dict转成字典
            row_data = df.iloc[i, [0, 1, 2, 3]].to_dict()
            test_data.append(row_data)
        #print("最终获取到的数据是：\n{0}".format(test_data))

    def superposition(self, special_set, word_set_res):
        result_res = set()
        for i in special_set:
            if len(i) >8:
                result_res.add(i)
            #print(i)
            for j in word_set_res:
                #print(j)
                if j in i:
                    result_res.add(i)
        #print(result_res)
        # 叠加去噪结果
        finaly_res = special_set - result_res
        return finaly_res

    def get_part_set(self,res_high_list):
        res_set = set()
        for i in res_high_list:
            res_set.add(i[0])
        return res_set

    def get_part(self,words_str,onewords_set):
        '''
                输入 字符串 ,该字符串集合
                输出  高频字列表
                '''
        res_high_dict = {}
        for i in set(onewords_set):
            res_time = words_str.count(i)
            res_high_dict[i] = res_time
        # 匿名函数进行排序
        # res_high_list.sort(key=lambda x: int(x[1]))
        # res_high_list.reverse()
        # res_len = len(res_high_list) * 1
        # res_high_list = res_high_list[0:int(res_len)]
        return res_high_dict

    def get_oneword_timeset(self, words_str):
        onewords_set = set()
        for i in words_str:
            onewords_set.add(i)
        return onewords_set

    def mean_dict_grouping(self,special_dict,long):
        '''
                字典分组
                '''
        my_dict = {}
        for key in special_dict:
            if len(key) == long:
                my_dict[key] = special_dict[key]
        return my_dict

    def mean_dict(self,special_words_set,special_str):
        '''
                集合放入字典{k:word ,v:times}
                '''
        my_dict = {}
        for i in special_words_set:
            if len(i) > 9:
                continue
            times = special_str.count(i)
            my_dict[i] = times
        return my_dict

    def get_spcial_words_list(self, special_word_list):
        '''
                输入专用字列表，得到专用组词集合（含通用词）
                '''
        all_words_set = set()
        for j in special_word_list:
            for k in (range(1, len(j) + 1)):
                for h in range(len(j)):
                    if h > len(j) - k:
                        break
                    res = j[h:h + k]
                    # 返回集合
                    all_words_set.add((res))
        return all_words_set

    def get_str(self,special_word_list):
        '''
                输入列表  得到完整字  后期记录频次使用
                '''
        words_str = ''
        for i in special_word_list:
            words_str += i
            # 返回完整字符串
        return words_str

    def get_special_word_list(self,filename):
        '''
                输入文件名，得到文件列表
                '''
        res_str = ''
        #fword = docx.Document(filename)
        fword = docx.Document(filename)
        for part in fword.paragraphs:
            res_str += part.text
        res_list = re.compile('[\u4e00-\u9fff]+').findall(res_str)
        return res_list

    def put_to_mongo(self):
        '''
        读原有词库文件插入mongo
        '''
        data = pd.read_excel(self.originally_path, engine='openpyxl')
        special_words = data.loc[data['是否专用'] == 'y']
        special_words_res = np.array(special_words).tolist()
        #print(special_words_res)
        special_list = []
        for item in special_words_res:
            special_dict = {}
            special_dict['概念'] = item[0]
            special_dict['类型'] = item[1]
            special_dict['同义词'] = item[2]
            special_dict['代码'] = item[3]
            special_dict['是否专用'] = item[4]
            special_dict['频次'] = 1
            special_list.append(special_dict)
        self.special_collection.insert_many(special_list)
        general_words = data.loc[data['是否专用'] == 'n']
        general_words_res = np.array(general_words).tolist()
        general_list = []
        for item in general_words_res:
            general_dict = {}
            general_dict['概念'] = item[0]
            general_dict['类型'] = item[1]
            general_dict['同义词'] = item[2]
            general_dict['代码'] = item[3]
            general_dict['是否专用'] = item[4]
            general_dict['频次'] = 1
            general_list.append(general_dict)
        self.general_collection.insert_many(general_list)





# if __name__ == '__main__':
#     handler =
#     handler.major()
#     #handler.put_to_mongo()
#     handler.find_new_words()
#     handler.words_features()