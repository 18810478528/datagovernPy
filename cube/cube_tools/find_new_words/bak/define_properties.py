#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import pymongo
import pandas as pd
import numpy as np
import docx
import re
from config import BasePathConfig
from cube.database.mongo.base_func import MongoDBOP


class FindNewWords(object):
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
        # 原有词库文件地址
        self.originally_path = '/root/data_govern/ontology_data/dictionary1.xlsx'
        # 专用库
        self.special_collection = self.mongo_obj.db['test_special']
        # 通用库
        self.general_collection = self.mongo_obj.db['test_general']
        # 行业库
        self.industry_collection = self.mongo_obj.db[industry_name]
        # 专业样本库
        self.special_sample = self.mongo_obj.db['special_sample']
        # 行业样本库
        self.industry_sample = self.mongo_obj.db['industry_sample']
        # 通用样本库
        self.general_sample = self.mongo_obj.db['general_sample']

    def major(self):

        # 原有词库文件 按照是否专用入库  专用库    test_special    通用库   test_general    行业库  test_industry
        self.put_to_mongo()
        # (1)
        # 对接收到得三篇文章进行分析      专业文章   行业文章   通用文章

    def words_features(self):
        # 基本类型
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
        for words in two_res:
            # print(words)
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
                new_dict['专用'] = 'y'
                new_dict['频次'] = words['n']

            # 高位 + 地位     按照高的定
            elif first_type_res[0][0] in features_high and last_type_res[0][0] in features_low:
                new_dict['类型'] = first_type_res[0][0]
                new_dict['代码'] = first_code_res[0][0]
                new_dict['专用'] = 'y'
                new_dict['频次'] = words['n']

            # 高  + 高      按照较低的定
            elif first_type_res[0][0] in features_high and last_type_res[0][0] in features_high:
                if first_severe_res[0][0] >= last_severe_res[0][0]:
                    new_dict['类型'] = last_type_res[0][0]
                    new_dict['代码'] = last_code_res[0][0]
                    new_dict['专用'] = 'y'
                    new_dict['频次'] = words['n']
                else:
                    new_dict['类型'] = first_type_res[0][0]
                    new_dict['代码'] = first_code_res[0][0]
                    new_dict['专用'] = 'y'
                    new_dict['频次'] = words['n']
            # 低  +  低      取低的
            elif first_type_res[0][0] in features_low and last_type_res[0][0] in features_low:
                if first_severe_res[0][0] >= last_severe_res[0][0]:
                    new_dict['类型'] = last_type_res[0][0]
                    new_dict['代码'] = last_code_res[0][0]
                    new_dict['专用'] = 'y'
                    new_dict['频次'] = words['n']
                else:
                    new_dict['类型'] = first_type_res[0][0]
                    new_dict['代码'] = first_code_res[0][0]
                    new_dict['专用'] = 'y'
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
            # print(words)
            new_dict['概念'] = words['word']
            last_type = data.loc[data['概念'] == words['word'][2], ['类型']]
            last_type_res = np.array(last_type).tolist()
            # print(last_type_res)
            new_dict['类型'] = last_type_res[0][0]
            last_code = data.loc[data['概念'] == words['word'][2], ['代码']]
            last_code_res = np.array(last_code).tolist()
            new_dict['代码'] = last_code_res[0][0]
            new_dict['专用'] = 'y'
            new_dict['频次'] = words['n']

            three_result.append(new_dict)
        # print(three_result)
        # print(len(three_result))
        self.export_excel(three_result, 'three')

        # # 4个字的那一列
        four_res = []
        for x in self.collection_four.find({}, {"_id": 0, "word": 1, 'n': 1}):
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
            new_dict['专用'] = 'y'
            new_dict['频次'] = words['n']

            four_result.append(new_dict)
        # print(four_result)
        # print(len(four_result))
        self.export_excel(four_result, 'four')

        # # 5个字的那一列
        five_res = []
        for x in self.collection_five.find({}, {"_id": 0, "word": 1, 'n': 1}):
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
            new_dict['专用'] = 'y'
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
            new_dict['专用'] = 'y'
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
            new_dict['专用'] = 'y'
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
            new_dict['专用'] = 'y'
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
        # print(my_list)
        # print(two_result)
        for item in two_result:
            if item['概念'] in my_list:
                two_result.remove(item)
        for item in three_result:
            if item['概念'] in my_list:
                three_result.remove(item)
        for item in four_result:
            if item['概念'] in my_list:
                four_result.remove(item)
        for item in five_result:
            if item['概念'] in my_list:
                five_result.remove(item)
        for item in six_result:
            if item['概念'] in my_list:
                six_result.remove(item)
        for item in seven_result:
            if item['概念'] in my_list:
                seven_result.remove(item)
        for item in eight_result:
            if item['概念'] in my_list:
                eight_result.remove(item)
        self.mongo_obj.insert_json_list('new_two_words', two_result)
        self.mongo_obj.insert_json_list('new_three_words', three_result)
        self.mongo_obj.insert_json_list('new_four_words', four_result)
        self.mongo_obj.insert_json_list('new_five_words', five_result)
        self.mongo_obj.insert_json_list('new_six_words', six_result)
        self.mongo_obj.insert_json_list('new_seven_words', seven_result)
        self.mongo_obj.insert_json_list('new_eight_words', eight_result)
        # self.major()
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
        # pf.rename()
        file_path = pd.ExcelWriter(long + 'RESULT.xlsx')
        pf.fillna('', inplace=True)
        pf.to_excel(file_path, encoding='utf-8', index=False)
        file_path.save()

        return file_path

    def read_res_to_list(self, line):
        '''
        读取分词excel   得到每列的一个列表
        '''
        df = pd.read_excel(self.participles_res, usecols=[line], names=None, engine='openpyxl')  # 不要列名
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
        # print("最终获取到的数据是：\n{0}".format(test_data))

    def superposition(self, special_set, word_set_res):
        result_res = set()
        for i in special_set:
            if len(i) > 8:
                result_res.add(i)
            # print(i)
            for j in word_set_res:
                # print(j)
                if j in i:
                    result_res.add(i)
        # print(result_res)
        # 叠加去噪结果
        finaly_res = special_set - result_res
        return finaly_res

    def get_part_set(self, res_high_list):
        res_set = set()
        for i in res_high_list:
            res_set.add(i[0])
        return res_set

    def get_part(self, words_str, onewords_set):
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

    def mean_dict_grouping(self, special_dict, long):
        '''
                字典分组
                '''
        my_dict = {}
        for key in special_dict:
            if len(key) == long:
                my_dict[key] = special_dict[key]
        return my_dict

    def mean_dict(self, special_words_set, special_str):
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

    def get_str(self, special_word_list):
        '''
                输入列表  得到完整字  后期记录频次使用
                '''
        words_str = ''
        for i in special_word_list:
            words_str += i
            # 返回完整字符串
        return words_str

    def get_special_word_list(self, filename):
        '''
                输入文件名，得到文件列表
                '''
        res_str = ''
        # fword = docx.Document(filename)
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
        # print(special_words_res)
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