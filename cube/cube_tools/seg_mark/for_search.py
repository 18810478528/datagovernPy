import re

from cube.cube_tools.seg_mark.seg_mark import SegMark
from cube.cube_tools.seg_mark.seg_mark_pd import SegMarkPD
from cube.utils.para import word_split, type_code_split, special_split, combine_split
from cube.utils.re_expression import word_combine_split_re


class QuestionParsing(object):
    @staticmethod
    def question_parsing(question):
        # 分词标注
        seg_mark = SegMark()
        seg_mark_pd = SegMarkPD()
        question_seg = seg_mark.paragraph_seg_mark(question)
        question_seg = question_seg.replace(special_split, '')
        question_seg = seg_mark_pd.handle_pd_combine(question_seg)
        # 处理括号内容
        if '(' in question_seg or '（' in question_seg:
            brackets_str = re.search('[(（].*?[）)]', question_seg)
            if brackets_str:
                brackets_str = brackets_str.group()
                brackets_str_new = ''.join([i.split(type_code_split)[0] for i in re.split(word_combine_split_re, brackets_str)])
                question_seg = question_seg.replace(brackets_str, brackets_str_new)
        # 获取井号 关键词
        well_id, key_words, pre_min_word, pre_type_code = '', [], '', ''
        for word in question_seg.split(word_split):
            if not word:
                continue
            min_word_split = word.split(type_code_split)
            min_word, type_code = min_word_split[0], min_word_split[-1]
            if type_code not in ['a_', 'pd']:
                min_key_words = min_word.split(combine_split)
                key_words.extend(min_key_words)
            if min_word == '井' and pre_type_code == 'pd':
                well_id = pre_min_word.replace(combine_split, '')
            pre_min_word, pre_type_code = min_word, type_code
        return {'well_id': well_id, 'words': key_words}


if __name__ == '__main__':
    a = QuestionParsing.question_parsing('滨182-斜17（第一井眼）井')
    print(a)

