import re
from itertools import combinations

from cube.utils.base_func1 import TypeJudgment, HeadingHandle
from cube.utils.para import word_split, type_code_split, combine_split, special_split, ontology_word_split
from cube.utils.re_expression import word_combine_split_re


class SemanticPara:
    """语义网识别本体参数
    """
    type_code_list = ['b_', 'o_', 'po', 'v_', 'pm']
    array_combination_len = 5  # 组合元素个数
    real_words_max_len = 10  # 去语义网的词的最大个数
    center_in_origin_score = 0  # 中心词在原文出现的重要度
    center_in_head_score = 0.17   # 中心词在标题中出现的重要度
    max_related_score = 0.009  # 最小关联度
    origin_special_score = 1.2  # 查找本体专业词分数
    origin_general_score = 0.8  # 查找本体通用词分数
    min_contain_num = 4  # 本体需要满足最少包含几个词
    origin_is_head_score = 1.2  # 原文是标题加分
    not_center_words = ['井', '井筒', '深度', '钻井', '测试']
    not_ontology_list = ['井', '井筒', '构造.单元', '开发.单元', '钻井', '定向.钻进', '钻井.地质.设计', '钻头.运行.数据',
                         '钻进', '完钻', '钻井液.完井液.损害.油层.室内.评价', '钻井液.性能.调配.及.固相.控制', "地质.录井"]
    ontology_key_words = [('地层.分层.数据', ['地层', '岩性']), ('设备', ['设备', '情况']), ('井口.装置', ['井口', ' 装置']),
                          ('钻具.组合', ['钻具', '组合']), ('钻具.检查', ['钻具.%检查']), ('钻时.数据', ['钻时', '录井']),
                          ('套管.数据', ['套管', '固井']), ('井斜.数据', ['井斜.%数据']), ('全烃.异常.数据表', ['全烃.%异常']),
                          ('电缆.重复.测试.数据表', ['电缆', '重复'])]
    semantic_head_key_words = [('设备', ['设备', '情况']), ('装置', ['井口', '装置']), ('井身', ['井身', '结构']), ('钻时', ['钻时'])]
    semantic_normal_key_words = [('单井', ['所属', '油田', '质量', '搬迁'])]
    common_base_words = ['基础', '基本', '数据']


class IdentifyBase(object):
    """文档识别公共方法
    """
    @staticmethod
    def get_document_important_words(document, *args):
        """获取文档中所有重要词
           在后面的步骤中，找出中心点后要判断在文中有没有出现过
        """
        all_words = []
        for paragraph in document.paragraphs:
            text = paragraph.text.replace(" ", "").replace("\n", "").replace(special_split, '')
            if args:
                text = re.sub(r'--.*?\./pd', '--./pp.||', text)
            for value in text.split(word_split):
                if type_code_split in value:
                    word, type_code = value.split(type_code_split)[0], value.split(type_code_split)[1]
                    # 组合词中的基础词没有词性，所以特殊处理
                    if combine_split in word:
                        all_words.append(word)
                    elif type_code in SemanticPara.type_code_list:
                        all_words.append(word)
        document_all_words = '.'.join(set(all_words))
        return document_all_words

    @staticmethod
    def get_text_words(text):
        """获取文本基础词
        """
        words = []
        for value in re.split(word_combine_split_re, text):
            value_split = value.split(type_code_split)
            word, type_code = value_split[0], value_split[-1]
            if word == '' or (len(word) == 1) or type_code.replace(combine_split, '') in ['pd', 'a_'] or TypeJudgment.is_chinese(word) == 0 :
                continue
            words.append(word)
        return words

    def heading_handle(self, paragraph_style, heading_dict, text):
        """记录标题 并判断标题是否可以作为识别结果
        """
        heading_dict = HeadingHandle.heading_record(paragraph_style, heading_dict, text)
        # 标题处理
        heading_values = list(heading_dict.values())
        last_heading = heading_values[-1] if heading_values else ''
        heading_ontology = ''
        # 如果有专用词，并且只有一个词的对象或活动; 或最后一个标题是2个词且是专用词的对象或活动
        if special_split in last_heading:
            last_heading_split = [i for i in re.split(word_combine_split_re, last_heading) if i]
            if len(last_heading_split) == 1 and \
                    last_heading_split[-1].split(type_code_split)[-1].replace(special_split, '') in ['o_', 'po', 'v_', 'b_']:
                heading_ontology = '.'.join(self.get_text_words(last_heading))
            elif len(last_heading_split) == 2 and last_heading_split[-1].split(type_code_split)[-1] in ['o_.+', 'v_.+', 'po.+', 'b_.+']:
                heading_ontology = '.'.join(self.get_text_words(last_heading))
        # 用关键词判断
        for key, words in SemanticPara.ontology_key_words:
            if all(i in last_heading for i in words):
                heading_ontology = key
                break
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

    @staticmethod
    def identify_res_row(ontology_res, heading_dict, normal_list, table_mark, s_words):
        """一行识别结果
        """
        data_modify = dict()
        data_modify['name'] = ontology_res[0][0]
        data_modify['head'] = heading_dict.copy()
        if table_mark == 1 and '$$$$./pd.||' not in normal_list:
            normal_list.append('$$$$./pd.||')
        normal_val = '-&-'.join(normal_list)
        data_modify["normal"] = re.sub(r'--.*?\./pd', '--./pp.||', normal_val)
        data_modify['s_words'] = [i for i in s_words.keys()]
        return data_modify


class SemanticWebBase(object):
    """语义网识别基础方法
    """
    @staticmethod
    def array_combination(list1, combination_len):
        """获取列表组合
        """
        now_list = []
        iter_res = combinations(list1, combination_len)
        now_list.extend(iter_res)
        return now_list

    @staticmethod
    def special_heading_handle(heading_words):
        """特殊标题处理
        """
        for key, words in SemanticPara.semantic_head_key_words:
            if all(i in heading_words for i in words):
                return [(key, SemanticPara.max_related_score)]
        return []

    @staticmethod
    def special_normal_handle(normal_words):
        """特殊正文关键字处理
        """
        for key, words in SemanticPara.semantic_normal_key_words:
            if all(i in normal_words for i in words):
                return [(key, SemanticPara.max_related_score)]
        return []

    def key_words_identification(self, heading_words, normal_words):
        """不需要语义网识别的情况：一部分是关键字判断，一部分是语义网识别还不准确，先用关键字判断
        """
        center_words = self.special_heading_handle(heading_words)
        if center_words:
            return center_words
        center_words = self.special_normal_handle(normal_words)
        return center_words

    @staticmethod
    def related_cql(words, semantic):
        """关联语句
        """
        cql_list = []
        index = 0
        for word in words:
            cql_min = "MATCH (s: {0}{{name:'{1}'}})-[r]-(t:{0}) with t".format(semantic, word)
            cql_list.append(cql_min)
            index += 1
        cql_str = '\n'.join(cql_list) + " return collect(t.name) as name"
        return cql_str

    @staticmethod
    def related_score_cql(center, words, semantic):
        """计算关联度语句
        """
        cql_list = []
        index = 0
        for word in words:
            if index == 0:
                if word == center:
                    cql_min = "MATCH (s: {0}{{name:'{1}'}})-[r]-(t:{0}{{name:'{2}'}}) " \
                              "with 0.01 as f".format(semantic, word, center)
                else:
                    cql_min = "MATCH (s: {0}{{name:'{1}'}})-[r]-(t:{0}{{name:'{2}'}}) " \
                              "with r.sum as f".format(semantic, word, center)
            else:
                if word == center:
                    cql_min = "MATCH (s: {0}{{name:'{1}'}})-[r]-(t:{0}{{name:'{2}'}}) " \
                              "with 0.01+f as f".format(semantic, word, center)
                else:
                    cql_min = "MATCH (s: {0}{{name:'{1}'}})-[r]-(t:{0}{{name:'{2}'}}) " \
                              "with r.sum+f as f".format(semantic, word, center)
            cql_list.append(cql_min)
            index += 1
        cql_str = '\n'.join(cql_list) + " return f"
        return cql_str


class FindOntologyBase(object):
    """查找本体基础方法
    """
    @staticmethod
    def judge_is_contain(co_str, word):
        """判断该词是否在本体字符串中
        """
        co_words = re.split("[.;、,]|-", co_str)
        if word in co_words:
            return True
        return False

    @staticmethod
    def get_inherit_score(normal_words_len, inherit_original_dict, head_words, center_words, table_end, *args):
        """获取涉及到的继承的得分
        """
        # 计算父本体得分，原文词种数+中心词个数
        res_dict = {}
        head_words_len = len(head_words)
        center_words = {k: v for k, v in center_words}
        center_keys = center_words.keys()
        # 个数必须大于等于4，如果是表格且原词小于6,则必须大于等于3
        min_contain_num = SemanticPara.min_contain_num
        if table_end and 3 <= normal_words_len < 6:
            min_contain_num = 3
        elif args[0] and normal_words_len > 10:
            min_contain_num = normal_words_len/2
        for word, original in inherit_original_dict.items():
            original_len = len(original.keys())
            if original_len < min_contain_num:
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
                        SemanticPara.origin_is_head_score * ((head_words.index(i) + 1) / head_words_len), 3)
            # 本体中有中心词里的词+；本体中有标题里的词+
            for min_word in word.split(ontology_word_split):
                if (min_word in center_keys) or (min_word in head_words):
                    # original_score += round(120 * center_words.get(min_word), 3)
                    original_score += SemanticPara.origin_is_head_score
            res_dict[word] = round(original_score, 2)
        res = sorted(res_dict.items(), key=lambda kv: (kv[1], kv[0]), reverse=True)
        return res
