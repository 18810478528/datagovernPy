#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import docx
import itertools
import re
import pandas as pd
from docx import Document
from config import BasePathConfig, FastDfsConfig
from cube.database.fast_dfs.dfs_base_func import FastDfsBase
from cube.utils.para import word_split, type_code_split


class IndexLabel(object):

    def __init__(self, file_path):
        # fast_dfs
        self.fast_obj = FastDfsBase(FastDfsConfig.host, FastDfsConfig.port)
        # 文件输入
        self.file_path = file_path
        # self.file_path = self.fast_obj.download_file(file_path)

    # 去除字符串的标点符号
    def remove_punctuation(self, text):
        punctuation = '!,;:?"\'、，；./+_|opdbmsfh%j【】'
        text = re.sub(r'[{}]+'.format(punctuation), '', text)
        # print(text.strip())
        return text.strip()

    def get_title(self, text):
        g = []
        f = text.replace('.%', '').split('||')
        for i in f:
            g.append(i.split('./')[0])
        res = ''.join(g)
        return res

    def get_original(self, text):
        my_list = []
        f = text.split('||')
        for i in f:
            my_list.append(i.split('./')[0].replace('\n', '').replace('\t', '').replace('.%', ''))
        res = ''.join(my_list).replace('钻井', '').replace('井史', '').replace('完井', '')\
            .replace('地质', '').replace('总结', '').replace('报告', '').replace('技术', '')
        if res.endswith('井'):
            res = res[:-1]
            # print(res)
        return res

    def read_label(self):
        # 标签标引
        result_list = []
        document = Document(self.file_path)
        # 记录位置字典
        heading_dict = {}
        # 标题字符串
        title_str = ''
        # 文章元数据
        base_message = ''
        my_list = []
        for para in document.paragraphs:
            text = para.text.replace(" ", "").replace("\n", "")
            # 文章标题处理
            if para.style.name == 'Title':
                #print(para.text)
                title_object = self.get_title_object(para.text)
                # print(title_object)
                title_str = self.get_original(para.text)
                #print(title_str)
                if '井史' in para.text:
                    title_obj = '钻井井史'
                else:
                    title_obj = '完井报告'
                if title_object is None:
                    continue
                # 位置字典累计
                if heading_dict:
                    heading_dict[para.style.name] = self.get_title(text)
                else:
                    heading_dict[para.style.name] = self.get_title(text)

            # 各级标题处理
            if 'Heading' in para.style.name:
                if heading_dict:
                    heading_dict[para.style.name] = self.get_title(text)
                    heading_copy = heading_dict.copy()
                    for heading in heading_copy:
                        if heading == 'Title':
                            continue
                        if heading > para.style.name:
                            del heading_dict[heading]
                else:
                    heading_dict[para.style.name] = self.get_title(text)

            # 获取每句话的标识
            result_data_source = re.findall(r'[【](.*?)[】]', para.text)
            # print(result_data_source)
            # heading_dict = heading_dict
            if result_data_source:
                #print(123,result_data_source[0])
                if result_data_source[0] == '盆地==构造带==构造.单元==区块==井==井号':
                    base_message = self.get_data(para.text, result_data_source[0])
                    #print(111111,base_message)
                for index, data_source in enumerate(result_data_source):
                    my_list.append(data_source)
                    # print(my_list)
                    res_dict = {}
                    # 元数据获取基本信息
                    if '盆地==构造带==构造.单元==区块==井==井号' in my_list:
                        base_message = base_message
                        res_dict['基本信息'] = base_message
                    # title获取基本信息
                    #print(title_str)
                    elif title_str:
                        #print(title_str)
                        res_dict['基本信息'] = title_str
                    # 特殊文章
                    else:
                        res_dict['基本信息'] = 'error井'
                    res_dict['数据源'] = data_source.split('【')[0]
                    res_dict['数据'] = self.get_data(para.text, data_source)
                    heading_dict1 = heading_dict.copy()
                    res_dict['位置'] = heading_dict1
                    result_list.append(res_dict)
        # print(result_list)
        if len(result_list)>0:
            first_list = {}
            first_list['基本信息'] = result_list[0].get('基本信息')
            first_list['数据源'] = '盆地==构造带==构造.单元==区块==井==井号'
            first_list['数据'] = result_list[0].get('基本信息')
            first_list['位置'] = result_list[0].get('位置')

            if first_list not in result_list:
                result_list.insert(0, first_list)

        # 输出结果
        # print(result_list)
        res = pd.DataFrame(result_list)
        store_path = BasePathConfig.upload_path
        # file_path = 'index4.26.csv'
        # res.to_csv(file_path, encoding='utf-8-sig', index=False, na_rep='无')
        file_path = store_path + 'index.csv'
        res.to_csv(file_path, encoding='utf-8-sig', index=False)
        res_path = self.fast_obj.upload_filename(file_path)
        return res_path

    def get_data(self, sentence, source):
        data_list = sentence.split('||')
        # print(date_list)
        source_index = 0
        pd_index = 0
        data = ''
        for element in data_list:
            if source in element:
                source_index = data_list.index(element)
            if './pd' in element:
                pd_index = data_list.index(element)
                if abs(source_index - pd_index) <= 3:
                    data = element.split('./pd')[0]
                    # print(date)
                    data = re.sub(r'[【](.*?)[】]', '', data)
        return data

    def get_title_object(self, title_text):
        """获取标题对象名
        """
        title_split = title_text.split(word_split)
        if '井./o_.+' not in title_split:
            return None
        object_index = title_split.index('井./o_.+')
        pre_word, words = '', []
        for i in range(1, 4):
            index = object_index - i
            if index == 0:
                break
            word, type_code = title_split[index].split(type_code_split)[0], title_split[index].split(type_code_split)[
                -1]
            if 'pd' in type_code:
                words.append(word)
            elif pre_word.isdigit():
                words.append(word)
            else:
                break
            pre_word = word
        if words:
            words.reverse()
            # print(''.join(words))
            return ''.join(words)
        return None


if __name__ == '__main__':
    handler = IndexLabel('测试_Y_04211_0_四标 (10).docx')
    handler.read_label()
    # handler.get_original('钻\t井./b_.+.||井\n史./pp.+.||样\t例\n井./o_.+.||1./pd.||井./o_.+.||')


