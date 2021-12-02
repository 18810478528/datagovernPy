import re
from io import BytesIO, StringIO

import pandas as pd

from config import FastDfsConfig
from cube.cube_tools.ontology.tools.coordinate_sentences import PhraseAndSentenceMain
from cube.cube_tools.ontology.tools.docx_handle_base import DocxHandleBase
from cube.database.fast_dfs.dfs_base_func import FastDfsBase
from cube.utils.para import type_code_split, and_list, word_split
from cube.utils.re_expression import pattern1


class ReportsKnowledge(object):
    """报告文档处理
    """
    def __init__(self):
        qualifier = type_code_split + 'a_'
        self.and_list = [i + qualifier for i in and_list]

    def is_and_sentence(self, sentence):
        """判断是否是并列句, 返回第一个并列符号
        :param sentence:
        :return:
        """
        for word in sentence.split(word_split):
            if word and word in self.and_list:
                return word
        return False

    @staticmethod
    def get_pre_col_words(col_num, now_head_num, now_dict):
        """前面的层的词
        :param col_num:
        :param now_head_num:
        :param now_dict:
        :return:
        """
        if col_num:
            pre_col = col_num-1
            pre_words = now_dict.get(pre_col) if now_dict.get(pre_col, None) else []
        else:
            pre_words = now_dict[now_head_num]
        return pre_words

    @staticmethod
    def sentence_handle(sentence, pre_col_words):
        """处理每句
        :return:
        """
        data = []
        word_cx_dict = {}
        for word in sentence.split(word_split):
            # 词性不是 'a_', 'pd' 先添加到列表
            word_list = word.split(type_code_split)
            if word and len(word_list) > 1:
                type_code = word_list[1]
                if type_code not in ['a_', 'pd', 'fh', 'jh']:
                    word_cx_dict[word] = type_code
        # 词列表用pc、ps、pp切分一下
        for word, cx in word_cx_dict.items():
            if cx in ['pc', 'ps', 'pp', 'l_', 't_']:
                res_words = pre_col_words.copy()
                res_words.append(word)
                data.append(word_split.join(res_words))
            else:
                if word in pre_col_words:
                    word_index = pre_col_words.index(word)
                    pre_col_words = pre_col_words[:word_index]
                pre_col_words.append(word)
        data.append(word_split.join(pre_col_words))
        return data

    def reports_handle(self, raw_file):
        """报告处理
        :param raw_file:
        :return:
        """
        now_dict = {}   # 记录当前层的值
        data = []       # 记录提取的知识
        now_head_num = 0  # 标题等级
        # 获取文档标题结构，文档内容
        docx_obj = DocxHandleBase()
        phrase_and_phrase = PhraseAndSentenceMain()
        # 获取文件
        fast_obj = FastDfsBase(FastDfsConfig.host, FastDfsConfig.port)
        content_buffer = fast_obj.download_buffer(raw_file)
        content = BytesIO(content_buffer)
        heading_styles_dict, file_text = docx_obj.file_heading_text(content)
        for paragraph in file_text:
            paragraph_text = paragraph.text
            style_name = paragraph.style.name
            # 第几层，即1级标题，2级标题
            col_num = heading_styles_dict.get(style_name, None)
            if col_num:
                now_head_num = col_num
            # 前面层的词
            pre_col_words = self.get_pre_col_words(col_num, now_head_num, now_dict)
            # 去掉空行
            if paragraph_text in ['', word_split]:
                continue
            # 去掉 （*，*）这种情况，避免之后分句错误
            paragraph_text = docx_obj.special_char_handle1(paragraph_text)
            sentences = re.split(pattern1, paragraph_text)

            for sentence in sentences:
                sentence = sentence.replace(word_split+word_split, word_split)
                # 特殊字符处理
                sentence, other_val = docx_obj.special_char_handle(sentence)
                # 每句话处理
                if self.is_and_sentence(sentence):
                    for and_sentence in phrase_and_phrase.phrase_and_sentence(sentence):
                        sentence_data = self.sentence_handle(and_sentence, pre_col_words.copy())
                        data.extend(sentence_data)
                        if col_num and sentence_data:
                            now_dict[col_num] = sentence_data[-1].split(word_split)
                else:
                    sentence_data = self.sentence_handle(sentence, pre_col_words.copy())
                    data.extend(sentence_data)
                    if col_num and sentence_data:
                        now_dict[col_num] = sentence_data[-1].split(word_split)
        df = pd.DataFrame(data, columns=['解析内容'])
        # 保存
        suffix = 'csv'
        output = StringIO()
        df.to_csv(output, index=False, encoding='utf-8-sig')
        output.seek(0)
        save_bytes = output.getvalue().encode('utf-8-sig')
        remote_file_id = fast_obj.upload_buffer(save_bytes, suffix)
        return remote_file_id
