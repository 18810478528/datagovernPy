import json
import os
import re

import docx
import pandas as pd

from config import BasePathConfig
from cube.cube_tools.find_new_words.constant.stop_words import stop_words
from cube.utils.para import type_code_score, type_code_split, type_code_dict


class BasePara:
    # root_path = r'D:\work\code\v1.0-smart-data-govern-py\\'
    sample_path = BasePathConfig.root_path+r'/cube/cube_tools/find_new_words/constant/'
    special_sample_str_path = sample_path+'special_sample.txt'
    special_sample_dict_path = sample_path+'special_sample.json'
    general_sample_str_path = sample_path+'general_sample.txt'
    general_sample_dict_path = sample_path+'general_sample.json'
    single_words_path = sample_path+'single_words.json'
    word_max_len = 9
    collection_dict = {2: 'new_two_words', 3: 'new_three_words', 4: 'new_four_words', 5: 'new_five_words',
                       6: 'new_six_words', 7: 'new_seven_words', 8: 'new_eight_words'}


class GetBaseSample(object):
    """获取基础样本
    """
    @staticmethod
    def get_docx_paragraph_str(document):
        """
        获取文件所有段落
        :param document:
        :return:
        """
        paragraph_list = []
        for paragraph in document.paragraphs:
            paragraph_list.append(paragraph.text)
        paragraph_str = '，'.join(paragraph_list)
        paragraph_str = paragraph_str.replace(' ', '')
        chinese_list = re.compile('[\u4e00-\u9fff]+').findall(paragraph_str)
        paragraph_str = '，'.join(chinese_list)
        paragraph_str = re.sub(stop_words, '，', paragraph_str)
        return paragraph_str

    @staticmethod
    def get_docx_table_str(document):
        """
        获取文件所有表格字符串
        :param document:
        :return:
        """
        str_list = []
        for table in document.tables:
            for i, row in enumerate(table.rows):
                try:
                    cell_list = row.cells
                except Exception as e:
                    continue
                for cell in row.cells:
                    c = cell.text
                    if c:
                        c = re.sub('[^\u4e00-\u9fff]+', '', c)
                        str_list.append(c)
        return '，'.join(str_list)

    def get_docx_chinese(self, file_path, is_table):
        """获取文章样本
        :param file_path:
        :param is_table:
        :return:
        """
        document = docx.Document(file_path)
        paragraph_str = self.get_docx_paragraph_str(document)
        if is_table == 1:
            table_str = self.get_docx_table_str(document)
            paragraph_str += '，'+table_str
        return paragraph_str

    @staticmethod
    def n_gram_words(docx_str, sample_words, max_len_word):
        """找出所有可能出现的词
        :param docx_str:
        :param sample_words:
        :param max_len_word:
        :return:
        """
        # 所有样本n-gram
        all_freq = sample_words.get('all_freq', 0)
        for sentence_part in docx_str.split('，'):
            sentence_part_len = len(sentence_part)
            for i in range(sentence_part_len):
                max_len = i+max_len_word if max_len_word <= sentence_part_len-i else sentence_part_len
                for j in range(i + 1, max_len+1):
                    word = sentence_part[i:j]
                    all_freq += 1
                    if word in sample_words:
                        sample_words[word]['freq'] += 1
                    else:
                        sample_words[word] = {}
                        sample_words[word]['freq'] = 1
        sample_words['all_freq'] = all_freq
        return sample_words

    def get_special_base_sample(self, base_path, is_special):
        """获取专业文档基础样本
        :return:
        """
        sample_list = []
        for docx_file in os.listdir(base_path):
            file_path = base_path+docx_file
            special_str = self.get_docx_chinese(file_path, 1)
            sample_list.append(special_str)
        sample_str = '，'.join(sample_list)
        sample_str = re.sub('，+', '，', sample_str)
        sample_words = self.n_gram_words(sample_str, {}, BasePara.word_max_len)
        sample_words = json.dumps(sample_words, ensure_ascii=False)
        sample_str_path = BasePara.special_sample_str_path if is_special == 1 else BasePara.general_sample_str_path
        sample_dict_path = BasePara.special_sample_dict_path if is_special == 1 else BasePara.general_sample_dict_path
        with open(sample_str_path, 'w', encoding='utf-8') as f:
            f.write("%s" % sample_str)
        with open(sample_dict_path, 'w', encoding='utf-8') as f:
            f.write(sample_words)

    @staticmethod
    def get_single_words(file_path):
        """获取单个字词典
        :param file_path:
        :return:
        """
        data = pd.read_excel(file_path, engine='openpyxl')
        data = data[['字', '类型']]
        data = data[data['类型'].notna()]
        type_score_dict = {k: type_code_score[type_code_split+v] for k, v in type_code_dict.items()}
        data['类型'] = data['类型'].replace(type_score_dict)
        single_words_dict = data[['字', '类型']].set_index('字').to_dict(orient='dict')['类型']
        single_words_json = json.dumps(single_words_dict, ensure_ascii=False)
        with open(BasePara.single_words_path, 'w', encoding='utf-8') as f:
            f.write(single_words_json)


if __name__ == '__main__':
    sample_obj = GetBaseSample()
    # 石油基础样本
    # sample_obj.get_special_base_sample(r'C:\Users\huzhe\Downloads\原文\石油文档\\', is_special=1)
    # 通用基础样本
    # sample_obj.get_special_base_sample(r'C:\Users\huzhe\Downloads\原文\通用文档\\', is_special=0)
    # 单个字
    # sample_obj.get_single_words(r'C:\Users\huzhe\Downloads\原文\新华字典.xlsx')
