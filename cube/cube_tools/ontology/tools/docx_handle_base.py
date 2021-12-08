import re

from docx import Document

from cube.utils.para import word_split
from cube.utils.re_expression import pattern4, pattern2


class DocxHandleBase(object):
    @staticmethod
    def file_heading_text(file_path):
        """
        获取文档的结构和文本
        :param file_path: 文档路径
        :return: 文档的结构和文本
        """
        document = Document(file_path)
        heading_styles = document.styles
        heading_styles_dict = {}
        n = 1
        for s in heading_styles:
            style_name = s.name
            if 'Heading' in style_name:
                heading_styles_dict[style_name] = n
                n += 1
            elif 'Title' in style_name:
                heading_styles_dict[style_name] = 1
        file_text = document.paragraphs
        return heading_styles_dict, file_text

    @staticmethod
    def special_char_handle(sentence):
        """
        特殊字符处理：括号间括号，标题序号
        :param sentence: 原句
        :return: 处理后的句子，特殊字符
        """
        # 括号中的词放其他列，sentence1为了保留原文
        # # 句子中的括号
        other_val = ''
        other_words = re.findall(pattern2, sentence)
        b_split = '%%' if len(other_words) > 1 else ''
        for other_word in other_words:
            other_val += other_word + b_split
            sentence = sentence.replace(other_word, '')
        if sentence.startswith(word_split[1:]):
            sentence = sentence[2:]
        return sentence, other_val

    @staticmethod
    def special_char_handle1(paragraph_text):
        paragraph_text = re.sub(pattern4, '', paragraph_text)
        return paragraph_text

