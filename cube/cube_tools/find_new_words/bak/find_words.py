#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import pandas as pd
import numpy as np
from cube.cube_tools.find_new_words.func import NewWordsBaseFunc
from cube.database.mongo.base_func import MongoDBOP


class FindNewWords(object):
    def __init__(self, special_path, other_special_path, general_file_path, industry_name):
        # 基础类型
        self.single_word_file = '/root/data_govern/ontology_data/sample_type.xlsx'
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
        self.special_path = special_path
        # 另外一个专业文章   医疗
        self.other_special_path = other_special_path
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

    def find_new_words(self):
        """发现新词
        :return: 
        """
        # 获取文章汉字部分
        base_func_obj = NewWordsBaseFunc()
        special_word_list = base_func_obj.get_docx_chinese_list(self.special_path)
        material_word_list = base_func_obj.get_docx_chinese_list(self.other_special_path)
        general_word_list = base_func_obj.get_docx_chinese_list(self.general_file_path)
        special_str = ''.join(special_word_list)
        material_str = ''.join(material_word_list)
        general_str = ''.join(general_word_list)
        # 获取专业文章所有字的组合
        special_words_set = base_func_obj.chinese_list_to_words(special_word_list)
        # 单个字集合
        special_single_word = base_func_obj.get_single_word_set(special_str)
        material_single_word = base_func_obj.get_single_word_set(material_str)
        general_single_word = base_func_obj.get_single_word_set(general_str)
        # 石油词频次字典
        special_frequency_dict = base_func_obj.get_word_frequency(special_words_set, special_str)
        # 按字数分组
        words_group_dict = {i: base_func_obj.get_words_grouping(special_frequency_dict, 1) for i in [1,2,3,4,5,6,7,8,9]}

        # 提取正确的新词
        """
        一、均值去噪
        拿出所有的组合情况，
        两个字：频次>2保留
        三个字：频次/两个字频次>0.8
        四个字：频次/三个字频次>0.8
        """
        res_set = set()
        remove_set = set()
        for key, group_dict in words_group_dict.items():
            if key == 1:
                continue
            elif key == 2:
                for word, frequency in group_dict.items:
                    if frequency == 1:
                        continue
                    res_set.add(word)
            else:
                for word, frequency in group_dict.items():
                    if frequency == 1:
                        continue
                    for min_word in (word[:-1], word[1:]):
                        if frequency / words_group_dict[key-1].get(min_word, 100000) >= 0.8:
                            res_set.add(word)
                            remove_set.add(min_word)
        res_set = res_set - remove_set

        # 找停用词
        collective_single_word = special_single_word & material_single_word & general_single_word
        collective_single_word_frequency = base_func_obj.get_single_word_frequency(
            special_str, material_str, general_str, collective_single_word)
        all_result = sorted(collective_single_word_frequency.items(), key=lambda x: x[1], reverse=True)
        collective_single_word_list = list(all_result)[0:int(len(all_result) * 0.4)]
        stop_words_dict = {word: frequency for word, frequency in collective_single_word_list}
        # 利用离散情况判断词
        two_add_set = set()
        for word, frequency in words_group_dict[2].items():
            if word not in res_set:
                continue
            min_words = [i for i in (word[0], word[1]) if i in stop_words_dict]
            if min_words:
                rate = min([special_str.count(min_word)/frequency for min_word in min_words])
                if abs(rate) - 1 > 0.2:
                    continue
            two_add_set.add(word)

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
        df = pd.read_excel(self.single_word_file, engine='openpyxl')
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