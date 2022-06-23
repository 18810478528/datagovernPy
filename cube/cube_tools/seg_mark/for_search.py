from cube.cube_tools.seg_mark.seg_mark import SegMark
from cube.cube_tools.seg_mark.seg_mark_pd import SegMarkPD
from cube.utils.para import word_split, type_code_split, special_split, combine_split


class QuestionParsing(object):
    @staticmethod
    def question_parsing(question):
        seg_mark = SegMark()
        seg_mark_pd = SegMarkPD()
        question_seg = seg_mark.paragraph_seg_mark(question)
        question_seg = question_seg.replace(special_split, '')
        question_seg = seg_mark_pd.handle_pd_combine(question_seg)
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
    a = QuestionParsing.question_parsing('四川盆地滨404-斜1井的地理位置')
    print(a)

