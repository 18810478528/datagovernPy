#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import pandas as pd
import numpy as np
import docx
import re


class Part(object):
    def __init__(self):
        # 词库文件
        self.dic = './dic.xlsx'
        # 输入文件
        self.sample = './tast2.docx'
    def part_word(self):

        # 读词库
        dic_list = self.read_res_to_list(0)
        #print(dic_list)
        # 读文件
        sample_set = self.read_file_to_list(self.sample)
        #print(sample_set)
        result = []
        for item in sample_set:
            if item in dic_list:
                result.append(item)
        # print(result)
        # print(len(result))
        #多重替换
        repalce_dict = {}
        words = []
        for i in result:
            repalce_dict[i] = [i for i in dic_list if i in result]
        print(repalce_dict)


    def read_file_to_list(self, filename):
        res_str = ''
        fword = docx.Document(filename)
        for part in fword.paragraphs:
            res_str += part.text
        res_list = re.compile('[\u4e00-\u9fff]+').findall(res_str)
        result = set()
        for j in res_list:
            for k in (range(1, len(j) + 1)):
                for h in range(len(j)):
                    if h > len(j) - k:
                        break
                    res = j[h:h + k]
                    # 返回集合
                    result.add((res))
        return result
    def read_res_to_list(self, line):
        '''
        读取分词excel   得到每列的一个列表
        '''
        df = pd.read_excel(self.dic, usecols=[line], names=None, engine='openpyxl')  # 不要列名
        df_li = df.values.tolist()
        result = []
        for s_li in df_li:
            result.append(s_li[0])

        def check_and_change(document, replace_dict):
            """遍历word中的所有 paragraphs，在每一段中发现含有key 的内容，就替换为 value 。
            （key 和 value 都是replace_dict中的键值对。）"""
            for para in document.paragraphs:
                for i in range(len(para.runs)):
                    for key, value in replace_dict.items():
                        if key in para.runs[i].text:
                            print(key + "-->" + value)

                        para.runs[i].text = para.runs[i].text.replace(key, value)

            return document


if __name__ == '__main__':
    handler = Part()
    handler.part_word()
