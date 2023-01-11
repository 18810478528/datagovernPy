import jieba

from config import BasePathConfig
from .para import same_kind_score1, same_kind_score2, word_split, type_code_split, and_list, type_code_score


def judge_same_kind(score1, score2):
    """
    比较是不是同类词
    :param score1: 被比较词重度
    :param score2: 比较词重度
    :return: fool
    """
    res = 0
    if (((score1 in same_kind_score1) and (score2 in same_kind_score1))
            or ((score1 in same_kind_score2) and (score2 in same_kind_score2))):
        res = 1
    return res


def is_father_center(jc_dict, now_jc_col, word):
    """是父级核心词
    :param jc_dict:
    :param now_jc_col:
    :param word:
    :return:
    """
    is_father = 0
    for c_col in jc_dict:
        if c_col <= now_jc_col:
            if word == jc_dict[c_col]:
                is_father = 1
                break
    return is_father


def is_and_sentence(sentence):
    """是否是并列句子
    :param sentence:
    :return:
    """
    for and_word in and_list:
        if and_word in sentence:
            return True
    return False


class TypeJudgment:
    @staticmethod
    def is_chinese(string):
        """检查整个字符串是否包含中文, for find_bt_words
        :param string: 需要检查的字符串
        :return: bool
        """
        for ch in string:
            if u'\u4e00' <= ch <= u'\u9fff':
                return True
        return False

    @staticmethod
    def is_all_chinese(string):
        """检查整个字符串是否包含中文, for find_bt_words
        :param string: 需要检查的字符串
        :return: bool
        """
        for ch in string:
            if u'\u4e00' <= ch <= u'\u9fff':
                continue
            return False
        return True

    @staticmethod
    def is_chinese1(string):
        """检查整个字符串是否包含中文, for SimpleOntology
        :param string: 需要检查的字符串
        :return: bool
        """
        if '（' in string or '）' in string:
            return True
        if '《' in string or '》' in string:
            return True
        for ch in string:
            if u'\u4e00' <= ch <= u'\u9fff':
                return True
        return False

    @staticmethod
    def is_chinese2(string):
        """检查整个字符串是否包含中文, 包括中文标点符号 for SegMark
        :param string: 需要检查的字符串
        :return: bool
        """
        for ch in string:
            if u'\u4e00' <= ch <= u'\u9fff':
                return True
            if ch in ['，', '。', '？', '！', '；', '：', '、', ',', ':']:
                return True
        return False

    @staticmethod
    def fun_isdigit(string):
        """判断是否为数值， for SimpleOntology
        :param string:
        :return:
        """
        try:
            float(string)
            return True
        except ValueError:
            return False


class GetWordScore:
    @staticmethod
    def get_word_score(word, split_):
        """重度标注获取词重度
        :param word: 词
        :param split_: 重度标记
        :return: 重度
        """
        if split_ not in word:
            return 2
        score = word.split(split_)[-1]
        try:
            score = int(score)
        except:
            score = 2
        return score

    def get_combine_score(self, word):
        """获取组合词重度
        :param word:
        :return:
        """
        score_lit = []
        for min_word in word.split(word_split):
            min_word_score = self.get_word_score(min_word, type_code_split)
            score_lit.append(min_word_score)
        max_score = max(score_lit)
        return max_score

    @staticmethod
    def get_word_score1(word):
        """词性标注获取词的重度
        :param word: 词
        :return: 重度
        """
        cx = word[-2:]
        if cx in ['t_', 'bd']:
            cx = 'pd'
        score = 0
        try:
            score = type_code_score[type_code_split+cx]
        except Exception as e:
            print(word, e)
        return score

    def mark_to_score(self, text):
        """标注转为重度
        :param text: 标注文本
        :return: 重度标注文本
        """
        new_text = ''
        words = text.split(word_split)
        for word in words:
            # 如果没有词性，过
            if type_code_split not in word:
                new_text += word + word_split
                continue
            # 获取词性、重度
            score = self.get_word_score1(word)
            new_text += word[0:-3]
            new_text += type_code_split + str(round(score, 2)) + word_split
        return new_text


class HeadingHandle:
    @staticmethod
    def heading_record(paragraph_style, heading_dict, text):
        """标题记录
        """
        # 标题记录
        if heading_dict:
            heading_dict[paragraph_style] = text
            heading_copy = heading_dict.copy()
            for heading in heading_copy:
                if heading > paragraph_style:
                    del heading_dict[heading]
        else:
            heading_dict[paragraph_style] = text
        return heading_dict


type_judgment = TypeJudgment()
get_score = GetWordScore()
jieba_dict_path = r'/home/bmsmart/lxxtest/v1.0-smart-data-govern-py/data/jieba_dict.txt'
# jieba_dict_path = BasePathConfig.data_path+'jieba_dict.txt'
jieba_base_word = jieba.Tokenizer(dictionary=jieba_dict_path)
