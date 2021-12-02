import re

from cube.utils.base_func1 import get_score
from cube.utils.para import word_split, type_code_split, combine_type_split, and_list, same_kind_score3, \
    same_kind_score4, same_kind_score5, type_code_score, type_code_sort, special_split
from cube.cube_tools.seg_mark.word_score_file import ScoreConversion
from cube.utils.re_expression import pattern12


class PhraseAndSentence(object):
    """解析并列句
    """
    def __init__(self, sentence):
        qualifier = type_code_split + str(type_code_score[type_code_split + 'a_'])
        self.and_list = [i+qualifier for i in and_list]
        self.sentences = [sentence]  # 存储并列句
        self.res_sentences = []  # 存储结果，非并列句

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
    def judge_same_kind(score1, score2):
        """
        比较是不是同类词
        :param score1: 被比较词重度
        :param score2: 比较词重度
        :return: fool
        """
        res = 0
        if (((score1 in same_kind_score3) and (score2 in same_kind_score3))
                or ((score1 in same_kind_score4) and (score2 in same_kind_score4))
                or ((score1 in same_kind_score5) and (score2 in same_kind_score5))):
            res = 1
        return res

    def get_stop_sign_index(self, words, and_split):
        """并列符开始和结尾的index
        :param words:
        :param and_split:
        :return:
        """
        stop_sign_index = []
        for index, val in enumerate(words):
            if val == and_split:
                stop_sign_index.append(index)
            else:
                if val in self.and_list:
                    break
        return stop_sign_index

    def sentence_phrase(self, sentence, and_split):
        """断句
        规则	:以最高词性为主
        规则:低高且低<pm高>=pm时分割
        :param sentence: 原句子
        :param and_split: 并列符
        :return: 词组列表
        """
        word_split3 = '.|||'
        sentence = sentence.replace('。', '')
        words = sentence.split(word_split)
        # 切割
        # # 多个顿号，顿号中间不断句
        stop_sign_index = self.get_stop_sign_index(words, and_split)
        pre_score, score_list, sentence = 20, [], ''
        len_word = len(words) - 1
        # 如果为空返回
        if len_word == -1:
            return words
        for index, word in enumerate(words):
            # 获取词重度
            score = get_score.get_word_score(word, type_code_split)
            # 判断是否切分。遇到低高（低为数值除外）切分，遇到限定词切分。 两个顿号中间的不切分
            is_split = 0
            if stop_sign_index and (stop_sign_index[0] <= index <= stop_sign_index[-1]):
                pass
            elif (index > 0 and (((score > pre_score) and pre_score > 2)
                                 or (score == 1) or (pre_score == 1 and score > 1))):
                is_split = 1
            # 如果切分，给前面词组定重度，重新定义重度列表、前一个词重度
            pre_score = score
            phrase_cx, max_score = '', max(score_list) if score_list else score
            if is_split:
                phrase_cx = combine_type_split + str(max_score) + word_split3
                score_list = []
            score_list.append(score)
            sentence += phrase_cx + word + word_split
            # 如果是最后一个词,加词性
            if index == len_word:
                max_score = max(score_list) if score_list else score
                if score > max_score:
                    max_score = score
                sentence += combine_type_split + str(max_score)
        words = sentence.split(word_split3)
        if words and (combine_type_split+type_code_split+'1' == words[0]):
            words.pop(0)
        return words

    def phrase_and_part(self, words, and_split):
        """解析并列成分
        :param words:
        :param and_split:
        :return:
        """
        # 并列符的位置
        and_index = 0
        for index, word in enumerate(words):
            if self.is_and_sentence(word):
                and_index = index
                break
        and_part = words[and_index]
        and_part_next = words[and_index+1]
        # 并列词列表
        and_split_fh = word_split+and_split+word_split
        and_part_list = [i for i in and_part.split(combine_type_split)[0].split(and_split_fh) if i]
        # 找最后一个并列词
        # # 先看词性和数量是不是都一致
        score_find = 0
        main_score = get_score.get_word_score(and_part_list[0], type_code_split)
        main_num = len(and_part_list[0].split(word_split))
        next_and_word = [i for i in and_part_next.split(combine_type_split)[0].split(word_split) if i][:main_num]
        score = get_score.get_word_score(next_and_word[-1], type_code_split)
        if self.judge_same_kind(main_score, score):
            score_find = 1
        # # 词性一致
        if score_find == 0:
            next_and_word = []
            for next_word in and_part_next.split(combine_type_split)[0].split(word_split):
                score = get_score.get_word_score(next_word, type_code_split)
                if self.judge_same_kind(main_score, score):
                    score_find = 1
                    next_and_word.append(next_word)
                    break
                next_and_word.append(next_word)
        # # 词数一致
        if score_find == 0:
            next_and_word = and_part_next.split(combine_type_split)[0].split(word_split)[:main_num]
        # 最后一个并列词拼到并列成分上
        and_part_next = and_part_next.replace(word_split.join(next_and_word), '')
        and_part_list.append(word_split.join(next_and_word))
        words[and_index+1] = and_part_next
        words = [i.split(combine_type_split)[0] for i in words]
        return words, and_part_list, and_index

    def and_sentence_handle(self):
        """并列句拆分成多个句子
        :return:
        """
        # 递归直到没有并列句子
        if not self.sentences:
            return self.res_sentences
        for sentence in self.sentences:
            # 并列句拆分
            and_split = self.is_and_sentence(sentence)
            if and_split:
                # # 拆分一个删除一个
                self.sentences.remove(sentence)
                # # 断句
                words = self.sentence_phrase(sentence, and_split)
                # # 并列成分，位置
                words, and_part_list, and_index = self.phrase_and_part(words, and_split)
                # # 并列成分 分为单独一句；拆分完的新句加在列表中
                for and_part in and_part_list:
                    words_copy = words.copy()
                    words_copy[and_index] = and_part
                    new_sentence = re.sub(pattern12, word_split, word_split.join(words_copy))
                    self.sentences.append(new_sentence)
                return self.and_sentence_handle()
            # 不是并列句就添加到结果列表
            if sentence not in self.res_sentences:
                self.res_sentences.append(sentence)


class PhraseAndSentenceMain(object):
    """解析并列句并返回需要的格式
    """
    @staticmethod
    def phrase_and_sentence(sentence):
        """输入类型标识并列句返回简单句列表
        :param sentence:
        :return:
        """
        res = []
        score_obj = ScoreConversion()
        score_sentence = score_obj.mark_to_score(sentence).replace('..', '.')
        and_obj = PhraseAndSentence(score_sentence)
        and_obj.and_sentence_handle()
        special_dict = score_obj.file_special_words_dict
        for and_sentence in and_obj.res_sentences:
            new_words = []
            for word in and_sentence.split(word_split):
                if word:
                    word_list = word.split(type_code_split)
                    try:
                        type_code_index = -int(word_list[-1])
                        type_code = type_code_split+type_code_sort[type_code_index]
                    except:
                        type_code = ''
                    is_special = special_split if special_dict.get(word, None) else ''
                    new_words.append(word_split[0]+type_code+is_special)
            new_sentence = word_split.join(new_words)
            res.append(new_sentence)
        return res


if __name__ == '__main__':
    sentence11 = '由于/a_.||设计/v_.||中/pd.||未能/pc.||给出/pp.||扫塞/pm.||、/a_.||' \
               '提钻/po.||等第/po.||一/pd.||步/po.||施工/v_.||设计/v_.||时间/t_.||，/fh.||'
    sentence2 = '.||无论/a_.||油压/pp.||、/a_.||套压/pp.||、/a_.||日产.%油量/pp.||、/a_.||日产.%气量/pp.||以及/a_' \
                '.||原油/o_.||综合.%含水/pp.||基本/pd.||能/pd.||保持/ps.||相对/pd.||稳定/ps.||'
    sentence5 = '日产油/pp.||、/a_.||水量/pp.||随/ps.||排液.%时间/pp.||的/a_.||变化/ps.||曲线/po.||'
    sentence6 = '/fh.||沙/po.||四下/l_.||、/a_.||孔/po.||店/o_.||组/po.||'
    sentence7 = '/jh.||完钻/v_.||测井/b_.||、/a_.||井壁/po.||取心/pm.||后/t_.||'
    sentence8 = '该/a_.||井/o_.||在/a_.||钻井/b_.||过程/pc.||中/pd.||曾/a_.||发生/ps.||槽面.%显示/pp.||、/a_' \
                '.||溢流/ps.||等/a_.||复杂/pd.||情况/pp.||'
    sentence9 = '本井/pd.||自/a_.||井深/pp.||开始/t_.||进行/a_.||气测/v_.||、/a_.||钻井液/po.||、/a_.||工程/b_.||参数/pp' \
                '.||异常/ps.||的/a_.||全程/pc.||监控/ps.||工作/ps.||'

    '溢流情况：2010年7月12日～23日，钻井过程中分别在井深1980.00m 、井深2215.22m、井深2218.00m、井深2269.00m、井段2369.00～2371.00m、井深2651.00m处发生溢流'

    sentence3 = '.||集中/pm.||整理/pm.||了/a_.||井口/po.||及/a_.||完井/b_.||管串/po.||数据表/po.||、/a_.||井口.%装置/po' \
                '.||示意图/po.||、/a_.||井身.%结构/po.||及/a_.||管串/po.||示意图/po.||、/a_.||试压/v_.||报告单/po' \
                '.||、/a_.||油管/o_.||数据表/po.||等/a_'

    sentence4 = '在/a_.||施工/v_.||过程/pc.||中/pd.||按照/a_.||地质/b_.||设计/v_.||要求/pp.||及/a_.||甲方/m_.||指令/pp.||进行/a_.||了/a_' \
                '.||岩屑/o_.||、/a_.||荧光/po.||、/a_.||井壁/po.||取心/pm.||、/a_.||钻井液/po.||、/a_.||岩石/o_.||热解/pm.||地化/pm.||、/a_' \
                '.||二维/b_.||定量/pd.||荧光/po.||、/a_.||氯离子/po.||滴定/pm.||、/a_.||罐顶气/o_.||轻烃.%气相.%色谱.%分析/po.||、/a_' \
                '.||地球.%物理.%测井/b_.||、/a_.||岩矿.%鉴定/v_.||、/a_.||孢粉/po.||化石/o_.||分析/pm.||、/a_.||核磁.%共振/pm.||、/a_' \
                '.||介形虫/po.||分析/pm.||等/a_.||各项/pd.||录井/b_.||工作/ps.||'
    for s in PhraseAndSentenceMain.phrase_and_sentence(sentence11):
        print(s)
