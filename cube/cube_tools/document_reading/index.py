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
        # 文章元数据
        self.base_message_list = ['施工单位', '地质监督', '编写人', '审核人', '设计人', '批准人']

    # 去除字符串的标点符号
    def remove_punctuation(self, text):
        punctuation = '!,;:?"\'、，；./+_|opdbmsfh%j【】'
        text = re.sub(r'[{}]+'.format(punctuation), '', text)
        # print(text.strip())
        return text.strip()

    def get_original(self, text):
        my_list = []
        f = text.split('||')
        for i in f:
            my_list.append(i.split('./')[0])
        return ''.join(my_list)

    def read_label(self):
        # 标签标引
        result_list = []
        document = Document(self.file_path)
        # 记录位置字典
        heading_dict = {}
        # 循环每个段落 每句话
        title_obj = ''
        for para in document.paragraphs:
            # print(para.style.name)
            # if para.style.name == 'Title':
            #     title_object = self.get_title_object(para.text)
            #     if '井史' in para.text:
            #         title_obj = '钻井井史'
            #     else:
            #         title_obj = '完井报告'
            #     if title_object is None:
            #         continue
                # first_dict = {'base_message': self.remove_punctuation(para.text),
                #               'date_source': '盆地==构造带==构造.单元==区块==井==井号',
                #               'date': self.get_title_object(para.text),
                #               'index': self.remove_punctuation(para.text)}
                # result_list.append(first_dict)
            text = para.text.replace(" ", "").replace("\n", "")
            # 遇到标题重新积累original_words
            if 'Title' in para.style.name:
                # print(para.text)
                if heading_dict:
                    heading_dict[para.style.name] = self.get_original(text)
                    heading_copy = heading_dict.copy()
                    for heading in heading_copy:
                        if heading > para.style.name:
                            del heading_dict[heading]
                else:
                    heading_dict[para.style.name] = self.get_original(text)
            if 'Heading' in para.style.name:
                if heading_dict:
                    heading_dict[para.style.name] = self.get_original(text)
                    heading_copy = heading_dict.copy()
                    for heading in heading_copy:
                        if heading > para.style.name:
                            del heading_dict[heading]
                else:
                    heading_dict[para.style.name] = self.get_original(text)
                source = '=='.join(heading_dict.values())
                prefix = '盆地==构造带==构造.单元==区块==井==井筒.工程==钻井.工程=='
                first_dict = {
                              'date_source': prefix + title_obj + '=='+ source,
                              'date': '##',
                              'index': '##'}
                result_list.append(first_dict)

            # 获取每句话的标识
            result_data_source = re.findall(r'[【](.*?)[】]', para.text)
            if result_data_source:
                # print(result_data_source)
                for data_source in result_data_source:
                    if '井号' in data_source:
                        res_dict = {}
                        res_dict['bass_message'] = str([heading_dict.values()][0])
                        res_dict['date_source'] = data_source.split('【')[0]
                        # print(data_source)
                        res_dict['date'] = self.get_data(para.text, data_source)
                        none = none_pd_sentence = re.sub(r'[【](.*?)[】]', '', para.text)
                        res_dict['index'] = str(heading_dict)
                        result_list.append(res_dict)
                    else:
                        res_dict = {}
                        res_dict['date_source'] = data_source.split('【')[0]
                        # print(data_source)
                        res_dict['date'] = self.get_data(para.text, data_source)
                        none = none_pd_sentence = re.sub(r'[【](.*?)[】]', '', para.text)
                        res_dict['index'] = str(heading_dict)
                        result_list.append(res_dict)
                    # 第一列特殊处理
                    # if len(result_list) == 1:
                    #     result_list[0]['base_message'] = '钻井井史'
                    #     result_list[0]['base_message'] = '钻井井史'
        # print(result_list)
        res = pd.DataFrame(result_list)
        order = ['bass_message', 'date_source', 'date', 'index']
        res = res[order]
        columns_map = {'bass_message': '基本信息', 'date_source': '数据元', 'date': '数据', 'index': '位置'}
        res.rename(columns=columns_map, inplace=True)
        store_path = BasePathConfig.upload_path
        # file_path = 'index77.csv'
        # res.to_csv(file_path, encoding='utf-8-sig', index=False)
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
    handler = IndexLabel('11.docx')
    # fast_obj = FastDfsBase(FastDfsConfig.host, FastDfsConfig.port)
    # res = fast_obj.upload_filename('标识标注.docx')
    # print(res)
    handler.read_label()
    # handler.get_index()
    # handler.remove_punctuation('钻井./b_.+.||井史./pp.+.||样例井./o_.+.||1./pd.||井./o_.+.||')
    # handler.get_title_object('钻井./b_.+.||井史./pp.+.||样例井./o_.+.||1./pd.||井./o_.+.||')
    # a = '井别【盆地==构造带==构造.单元==区块==井==井筒.工程==钻井.工程==交井==单井.基础.信息==钻井.地质.信息==设计.井别】./pp.+.||--./pp.||，./fh.||注气井./pd，./fh.||'
    # b = '盆地==构造带==构造.单元==区块==井==井筒.工程==钻井.工程==交井==单井.基础.信息==钻井.地质.信息==设计.井别'
    # handler.get_date(a, b)

