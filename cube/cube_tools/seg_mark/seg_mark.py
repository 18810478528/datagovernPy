# 分词脚本，长词优先
import re
from io import BytesIO

import jieba
from docx import Document

from config import FastDfsConfig
from cube.database.fast_dfs.dfs_base_func import FastDfsBase
from cube.database.redis.base_func import RedisBaseOP
from cube.utils.base_func1 import type_judgment, TypeJudgment, jieba_base_word
from cube.utils.para import word_split, type_code_split, combine_split, special_split
from cube.utils.re_expression import pattern3


class SegMark(object):
    """分词标注
       先按正向最大匹配把段落中存在的组合词标注好，然后再将组合词和其他用基本词标注好。
        总之，目的是用基础词标注后，再标记哪些基础词是习惯组合在一起使用的
    """

    def __init__(self):
        self.words_none = []  # 词库中没有的词
        # 加载词库
        self.words_dict_obj = RedisBaseOP()
        self.words_dict = self.words_dict_obj.get_hash('words_dict', 'base_words')
        self.special_words_dict = self.words_dict_obj.get_hash('words_dict', 'base_special_words')
        self.combine_words_dict = self.words_dict_obj.get_hash('words_dict', 'combine_words')
        self.combine_special_words_dict = self.words_dict_obj.get_hash('words_dict', 'combine_special_words')
        # jieba.load_userdict(r'D:\work\code\v1.0-smart-data-govern-py\data\base_words.txt')
        # jieba.load_userdict(r'D:\work\code\v1.0-smart-data-govern-py\data\combine_words.txt')
        # jieba_base_word.load_userdict(r'D:\work\code\v1.0-smart-data-govern-py\data\base_words.txt')

    def record_none_words(self, try_word, text):
        """记录不存在值
        """
        for r_text_min in re.split(r'，|。|；|;|,|！|？', text):
            if try_word in r_text_min:
                # word_none = '%s (%s) ' % (try_word, r_text_min)
                word_none = '%s' % try_word
                self.words_none.append(word_none)
                break

    def base_word_mark(self, cx, try_word, split_fh):
        """基础词标注
        """
        # 基础词词性
        if cx and isinstance(cx, str):
            # 如果是一个字，除了井和a_全是pd
            if len(try_word) == 1 and cx not in ['a_', 'jh', 'fh'] and try_word != '井':
                cx = 'pd'
            is_special = self.special_words_dict.get(try_word)
            try_word += type_code_split + cx
            # 如果是专用词用'+'标记
            if is_special:
                try_word += special_split
        # 识别数字
        elif TypeJudgment.is_chinese(try_word) == 0:
            try_word += type_code_split + 'pd'
        # 如果是两个字以上的基础词，且没有词性
        elif len(try_word) > 1:
            try_word1 = ''
            for single_word in try_word:
                cx = self.words_dict.get(single_word, "")
                try_word1 += self.base_word_mark(cx, single_word, split_fh)
            try_word = try_word1
        return try_word + split_fh

    def double_seg_mark(self, text, split_fh, seg_type):
        """双重分词
           即 用基础词分词标注
        :param text:
        :param split_fh: 分割符
        :param seg_type: 0：组合词分词， 剩余词分词
        :return: 标注好词性的文本
        """
        cx_text, pre_cx = '', ''
        # 4个字的特殊处理
        try_word_list = jieba_base_word.lcut(text)
        for index, word in enumerate(try_word_list):
            if index > 0 and len(word) == 1 and type_judgment.is_chinese2(word) and len(try_word_list[index-1]) == 3:
                pre_word = try_word_list[index-1]
                first_word, second_word = pre_word[:2], pre_word[-1]+word
                if self.words_dict.get(second_word, None) and self.words_dict.get(first_word):
                    try_word_list[index-1], try_word_list[index] = first_word, second_word
        # 循环标注
        for try_word in try_word_list:
            if not try_word:
                continue
            # 如果词库里有词性则加标注
            cx = self.words_dict.get(try_word, "")
            # 如果是一个字，除了井和a_全是pd
            if len(try_word) == 1 and cx not in ['a_', 'jh', 'fh'] and try_word != '井':
                cx = 'pd'
            if seg_type == 1:
                if cx and isinstance(cx, str):
                    is_special = self.special_words_dict.get(try_word)
                    try_word += type_code_split + cx
                    # 如果是专用词用'+'标记
                    if is_special:
                        try_word += special_split
                # 识别数字
                elif TypeJudgment.is_chinese(try_word) == 0:
                    try_word += type_code_split + 'pd'
                cx_text += try_word + split_fh
            else:
                if cx == 'pd' and pre_cx == 'pd':
                    # pd挨着
                    if cx_text.endswith(split_fh):
                        cx_text = cx_text[:-2]
                cx_text += try_word + split_fh
            pre_cx = cx
        return cx_text

    def paragraph_seg_mark(self, text):
        """段落分词标注
           用组合词分词标注
        :param text: 原文
        :return: 标注好词性的段落
        """
        # 去掉段落序号，如（1）
        text = re.sub(pattern3, '', text)
        # 解决单边括号问题
        text = re.sub(re.compile(r'^[0-9][^（(]*?[）,》,),]'), '', text)
        cx_text, not_chinese_str = '', ''
        for try_word in jieba.cut(text):
            if not try_word:
                continue
            # 不是汉字作为一个整体
            if try_word and TypeJudgment.is_chinese2(try_word) == 0:
                not_chinese_str += try_word
                continue
            elif not_chinese_str:
                cx_text += not_chinese_str+type_code_split+'pd'+word_split
                not_chinese_str = ''
            # 基础词处理
            try_word_len = len(try_word)
            if try_word_len <= 3:
                # 如果词库里有词性则加标注
                cx = self.words_dict.get(try_word, "")
                # 将不存在字和所在的位置记录
                if cx == "" and TypeJudgment.is_chinese(try_word):
                    self.record_none_words(try_word, text)
                cx_text += self.base_word_mark(cx, try_word, word_split)
            # 组合词处理
            else:
                cx = self.combine_words_dict.get(try_word, "")
                is_special = self.combine_special_words_dict.get(try_word)
                if cx:
                    # 组合词双重分词
                    try_word = self.double_seg_mark(try_word, combine_split, 0)
                    if try_word.endswith(combine_split):
                        try_word = try_word[:-2]
                    try_word += type_code_split + cx
                    if is_special:
                        try_word += special_split
                    cx_text += try_word + word_split
                else:
                    cx_text += self.double_seg_mark(try_word, word_split, 1)
        if not_chinese_str:
            cx_text += not_chinese_str + type_code_split + 'pd' + word_split
        cx_text = cx_text.replace('.||.||', '.||')
        return cx_text

    def word_file_seg_mark(self, raw_file):
        """
        word文档分词主函数
        :return: 保存标注文件
        """
        suffix = 'docx'
        fast_obj = FastDfsBase(FastDfsConfig.host, FastDfsConfig.port)
        content_buffer = fast_obj.download_buffer(raw_file)
        content = BytesIO(content_buffer)
        document = Document(content)
        for paragraph in document.paragraphs:
            text = paragraph.text.replace(" ", "").replace("\n", "")
            cx_text = self.paragraph_seg_mark(text)
            paragraph.text = cx_text
            # print(paragraph.text)
        document.add_paragraph("不存在词：" + ",".join(self.words_none))
        # 保存
        output = BytesIO()
        document.save(output)
        output.seek(0)
        save_bytes = output.getvalue()
        remote_file_id = fast_obj.upload_buffer(save_bytes, suffix)
        return remote_file_id


class COSegMark(object):
    """专为概念本体分词（只用基本词分词）
    """
    def __init__(self):
        words_dict_obj = RedisBaseOP()
        self.words_dict = words_dict_obj.get_hash('words_dict', 'base_words')

    def seg_mark(self, text, split_fh):
        # 设置长词最大长度
        max_length = 4
        cx_text = ''
        if isinstance(text, str) == 0:
            return ''
        len_now = len(text)
        while len_now > 0:
            try_word = text[0:max_length]
            # 正向缩短匹配长度，直到只剩一个字符，或全是非中文，结束该轮匹配
            while self.words_dict.get(try_word, "") == '':
                if len(try_word) == 1 or type_judgment.is_chinese2(try_word) == 0:
                    break
                try_word = try_word[0:len(try_word) - 1]
            # 截取剩余文本
            text = text[len(try_word):]
            len_now = len(text)
            # 1个字的去掉
            if len(try_word) == 1:
                continue
            # 如果词库里有词性则加标注
            cx = self.words_dict.get(try_word, "")
            if cx and isinstance(cx, str):
                try_word += type_code_split + cx
            # 识别数字
            elif type_judgment.fun_isdigit(try_word):
                try_word += type_code_split + 'pd'
            cx_text += try_word + split_fh
        return cx_text


class COSegMarkDG(SegMark):
    """专为数据治理概念本体分词（只用基本词分词）
    """
    def __init__(self, for_what):
        self.words_dict_obj = RedisBaseOP()
        self.words_dict = self.words_dict_obj.get_hash('words_dict', 'base_words')
        self.words_none = []
        self.for_what = for_what  # seg：为了拆解本体， find_word: 找不存在的基础词

    def seg_mark(self, text, *args):
        """给 概念本体分基础词用
        :param text:
        :param args: 不存在词在哪个句子中
        :return:
        """
        # 设置长词最大长度
        raw_text = ''
        if args:
            raw_text = args[0]
        cx_text = []
        if isinstance(text, str) == 0:
            return ''
        seg_str = self.double_seg_mark(text, combine_split, 0)
        for try_word in seg_str.split(combine_split):
            if not try_word:
                continue
            # 1个字的去掉
            if len(try_word) == 1:
                if len(raw_text) < 10:
                    self.words_none.append(try_word + '(%s)\n' % raw_text)
                if self.for_what == 'find_word':
                    continue
            # 如果词库里有词性则加标注
            cx = self.words_dict.get(try_word, "")
            if cx and isinstance(cx, str):
                cx_text.append(try_word)
            # 识别数字
            elif type_judgment.fun_isdigit(try_word):
                cx_text.append(try_word)
            else:
                if len(raw_text) < 10:
                    self.words_none.append(try_word+'(%s)\n' % raw_text)
                if self.for_what == 'seg':
                    cx_text.append(try_word)
        return cx_text

    def seg_mark1(self, text, split_fh):
        """给 拆解后的概念本体标词性用
        :param text:
        :param split_fh:
        :return:
        """
        # 设置长词最大长度
        cx_text = ''
        if isinstance(text, str) == 0:
            return ''
        seg_str = self.double_seg_mark(text, combine_split, 0)
        for try_word in seg_str.split(combine_split):
            if not try_word:
                continue
            # 如果词库里有词性则加标注
            cx = self.words_dict.get(try_word, "")
            if cx and isinstance(cx, str):
                try_word += type_code_split + cx
            # 识别数字
            elif type_judgment.fun_isdigit(try_word):
                try_word += type_code_split + 'pd'
            cx_text += try_word + split_fh
        return cx_text


if __name__ == "__main__":
    raw_filename = r'C:\Users\huzhe\Desktop\abc.docx'
    # seg_obj = SegMark()
    # seg_obj.word_file_seg_mark(raw_filename)
