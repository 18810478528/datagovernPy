import re
from itertools import combinations

from cube.utils.base_func1 import TypeJudgment
from cube.utils.para import word_split, type_code_split, combine_split, special_split, ontology_word_split
from cube.utils.re_expression import word_combine_split_re


class SemanticPara:
    """语义网识别本体参数
    """
    type_code_list = ['b_', 'o_', 'po', 'v_', 'pm']
    not_center_words = ['井', '井筒', '深度', '钻井', '测试']
    not_ontology_list = ['井', '井筒', '构造.单元', '开发.单元', '钻井', '定向.钻进', '钻井.地质.设计', '钻头.运行.数据',
                         '钻进', '完钻', '钻井液.完井液.损害.油层.室内.评价', '钻井液.性能.调配.及.固相.控制', "地质.录井",
                         '录井仪.录井.综合.解释', '油气层.综合.解释']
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

    def heading_handle(self, paragraph_style, heading_dict, text):
        heading_dict = self.heading_record(paragraph_style, heading_dict, text)
        # 标题处理
        heading_values = list(heading_dict.values())
        last_heading = heading_values[-1] if heading_values else ''
        heading_ontology = ''
        if special_split in last_heading:
            last_heading_split = [i for i in re.split(word_combine_split_re, last_heading) if i]
            if len(last_heading_split) == 1 and \
                    last_heading_split[-1].split(type_code_split)[-1].replace(special_split, '') in ['o_', 'po', 'v_']:
                heading_ontology = '.'.join(self.get_text_words(last_heading))
        if '地层' in last_heading and '岩性' in last_heading:
            heading_ontology = '地层.分层.数据'
        if '地层' in last_heading and '分层' in last_heading:
            heading_ontology = '地层.分层.数据'
        elif '设备' in last_heading and '情况' in last_heading:
            heading_ontology = '设备'
        elif '井口' in last_heading and '装置' in last_heading:
            heading_ontology = '井口.装置'
        elif '钻具' in last_heading and '组合' in last_heading:
            heading_ontology = '钻具.组合'
        elif '钻具.%检查' in last_heading:
            heading_ontology = '钻具.检查'
        elif '钻时' in last_heading and '录井' not in last_heading:
            heading_ontology = '钻时.数据'
        elif '复杂.%情况' in last_heading:
            heading_ontology = '复杂.情况'
        elif '井./o_.+.||基本.%数据' in last_heading:
            heading_ontology = '单井.基础.数据'
        elif '钻井.%取心' in last_heading:
            heading_ontology = '钻井.取心'
        elif '钻井液' in last_heading and '性能' in last_heading and '分段' in last_heading:
            heading_ontology = '钻井液'
        elif '套管' in last_heading and '固井' in last_heading:
            heading_ontology = '套管.数据'
        elif '井斜.%数据' in last_heading:
            heading_ontology = '井斜.数据'
        heading_text = word_split.join(heading_values)
        heading_words = self.get_text_words(heading_text)
        return heading_dict, heading_words, heading_ontology

    def get_original_words(self, sentence, normal_words, normal_list, *args):
        """获取原文词
        """
        if args:
            none_pd_sentence = re.sub(r'--.*?\./pd', '--./pp.||', sentence)
            sentence_normal_words = self.get_text_words(none_pd_sentence)
        else:
            sentence_normal_words = self.get_text_words(sentence)
        normal_words.extend(sentence_normal_words)
        normal_words = list(set(normal_words))
        if sentence:
            normal_list.append(sentence)
        return normal_words, normal_list


class SemanticWebBase(object):
    @staticmethod
    def array_combination(list1):
        """获取列表组合
        """
        now_list = []
        iter_res = combinations(list1, SemanticPara.array_combination_len)
        now_list.extend(iter_res)
        return now_list

    @staticmethod
    def center_and_original(real_words, center_words):
        """判断关联出的词在不在原文
        """
        original_words = [i[0] for i in real_words]
        for word, score in center_words.items():
            if word in original_words:
                center_words[word] = score + SemanticPara.center_in_origin_score
        return center_words

    @staticmethod
    def special_heading_handle(heading_words):
        """特殊标题处理
        """
        for word in SemanticPara.special_title_words:
            if word in heading_words:
                return [(word, SemanticPara.max_related_score)]
        if '设备' in heading_words and '情况' in heading_words:
            return [('设备', SemanticPara.max_related_score)]
        elif '井口' in heading_words and '装置' in heading_words:
            return [('装置', SemanticPara.max_related_score)]
        elif '井身' in heading_words and '结构' in heading_words:
            return [('井身', SemanticPara.max_related_score)]
        return []


class FindOntologyBase(object):
    @staticmethod
    def judge_is_contain(co_str, word):
        """判断该词是否在本体字符串中
        """
        co_words = re.split("[.;、,]|-", co_str)
        if word in co_words:
            return True
        return False

    @staticmethod
    def get_inherit_score(inherit_original_dict, head_words, center_words):
        """获取涉及到的继承的得分
        """
        # 计算父本体得分，原文词种数+中心词个数
        res_dict = {}
        head_words_len = len(head_words)
        center_words = {k: v for k, v in center_words}
        center_keys = center_words.keys()
        for word, original in inherit_original_dict.items():
            original_len = len(original.keys())
            # 个数必须大于3
            if original_len < SemanticPara.min_contain_num:
                continue
            # 必须有一个专业词
            original_values = original.values()
            if len([i for i in original_values if i == SemanticPara.origin_special_score]) == 0:
                continue
            original_score = sum(original_values)
            # original中有标题里的词+
            for i in original:
                if i in head_words:
                    original_score += round(
                        SemanticPara.origin_is_head_score * (head_words.index(i) + 1 / head_words_len), 3)
            # 本体中有标题里的词+；本体中有中心词里的词+
            for min_word in word.split(ontology_word_split):
                if min_word in center_keys:
                    original_score += round(120 * center_words.get(min_word), 3)
            res_dict[word] = round(original_score, 2)
        res = sorted(res_dict.items(), key=lambda kv: (kv[1], kv[0]), reverse=True)
        return res
