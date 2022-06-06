import re

from cube.utils.base_func1 import TypeJudgment
from cube.utils.para import word_split, type_code_split, combine_split, special_split
from cube.utils.re_expression import word_combine_split_re


class SemanticPara:
    """语义网识别本体参数
    """
    type_code_list = ['b_', 'o_', 'po', 'v_', 'pm']
    not_center_words = ['井', '井筒', '深度', '钻井', '测试']
    not_ontology_list = ['井', '井筒', '构造.单元', '开发.单元', '钻井', '定向.钻进', '钻井.地质.设计', '钻头.运行.数据',
                         '钻进', '完钻', '钻井液.完井液.损害.油层.室内.评价', '钻井液.性能.调配.及.固相.控制', "地质.录井"]
    special_title_words = ['日志', '日数据', '月志', '月数据']
    array_combination_len = 5  # 组合元素个数
    real_words_max_len = 10  # 去语义网的词的最大个数
    center_in_origin_score = 0  # 中心词在原文出现的重要度
    max_related_score = 0.009  # 最小关联度
    origin_special_score = 1.2  # 查找本体专业词分数
    origin_general_score = 0.8  # 查找本体通用词分数
    min_contain_num = 4  # 本体需要满足最少包含几个词
    origin_is_head_score = 1.2  # 原文是标题加分


class IdentifyBase(object):
    """文档识别公共方法
    """
    @staticmethod
    def get_document_important_words(document, *args):
        """获取文档中所有重要词
           在后面的步骤中，找出中心点后要判断在文中有没有出现过
        """
        combine_words, important_words = [], []
        for paragraph in document.paragraphs:
            text = paragraph.text.replace(" ", "").replace("\n", "").replace(special_split, '')
            if args:
                text = re.sub(r'--.*?\./pd', '--./pp.||', text)
            for value in text.split(word_split):
                if type_code_split in value:
                    word, type_code = value.split(type_code_split)[0], value.split(type_code_split)[1]
                    # 组合词中的基础词没有词性，所以特殊处理
                    if combine_split in word:
                        combine_words.append(word)
                    elif type_code in SemanticPara.type_code_list:
                        important_words.append(word)
        combine_words = '.'.join(combine_words)
        important_words = set(important_words)
        return important_words, combine_words

    @staticmethod
    def get_text_words(text):
        """获取文本基础词
        """
        words = []
        for value in re.split(word_combine_split_re, text):
            word = value.split(type_code_split)[0]
            if (len(word) == 1) or TypeJudgment.is_chinese(word) == 0 or word == '':
                continue
            words.append(word)
        return words

