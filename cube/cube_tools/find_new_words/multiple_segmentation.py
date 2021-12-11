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
        print(result)
        print(len(result))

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
        return result
if __name__ == '__main__':
    handler = Part()
    handler.part_word()
