import pandas as pd

from config import FastDfsConfig
from cube.cube_tools.seg_mark.seg_mark import COSegMarkDG
from cube.database.fast_dfs.dfs_base_func import FastDfsBase
from cube.database.mongo.base_func import MongoDBOP
from cube.utils.base_func1 import TypeJudgment
from cube.utils.para import co_branch_split


class ExtractingConceptsWithout(object):
    """石化全本体 提取没有的概念，包括没有继承的概念
    """
    def __init__(self, raw_file):
        mongo_obj = MongoDBOP()
        self.data = mongo_obj.get_to_dataframe(raw_file, ['rowID', 'concept', 'inherit', 'part_speech',
                                                          'condition', 'range', 'constraint', 'feature'])

    def extracting_concept_none(self):
        """概念列中没有的概念
        'inherit', 'condition', 'range', 'constraint', 'feature'中有的概念，查看是否在本体中存在
        :return: 本体里没有定义的概念
        """
        # 'inherit', 'condition', 'range', 'constraint', 'feature'中有的概念，查看是否在本体中存在
        concept_none = []
        cols = ['inherit', 'condition', 'range', 'constraint', 'feature']
        concept_list = self.data['concept'].values.tolist()
        for index, row in self.data.iterrows():
            check_words = []
            # 每列要检查的所有词
            for col_name in cols:
                val = row[col_name]
                if col_name not in cols or pd.isna(val):
                    continue
                check_words.extend(val.split(co_branch_split))
            # 检查
            for check_word in check_words:
                # 现本体中有而
                if check_word in concept_list:
                    pass
                else:
                    concept_none.append(check_word)
        concept_none = list(set(concept_none))
        return concept_none

    def judge_concept(self, none_word, min_word):
        """判断概念在本体中
        :param none_word: 没有的概念
        :param min_word:  没有的概念中包含的概念
        :return: [[none_word, min_word(rowID)]]
        """
        res_data = []
        # 在现本体中有没有
        min_word_data = self.data[self.data['concept'] == min_word]
        if none_word == min_word:
            return [none_word, '']
        elif min_word_data.empty:
            res_data = [none_word, min_word]
        # 本体中有这个概念但这个概念没有继承
        elif len([i for i in min_word_data['inherit'].values if (pd.isna(i) == 0 and str(i).strip())]) == 0:
            res_data = [none_word, '%s(%s)' % (min_word, min_word_data['rowID'].values[0])]
        return res_data

    def concept_none_deconstruct(self, concept_none):
        """概念列中没有的概念进一步拆解查看
        :return:  没有的概念+概念中包含的重要词的情况
        """
        res_data = []
        seg_obj = COSegMarkDG('seg')
        for none_word in concept_none:
            # 不是汉字
            if TypeJudgment.is_chinese(none_word) == 0:
                res_data.append([none_word, ''])
                continue
            # 基础词列表
            min_word_list = [i for i in none_word.split('.')]
            seg_len = len(min_word_list)
            # 3个字的词，判断前2个字
            if seg_len == 1 and len(none_word) == 3:
                min_word = none_word[:2]
                min_cx = seg_obj.seg_mark(min_word).get(min_word, None)
                if min_cx is None:
                    continue
                if min_cx in ['b_', 'o_', 'v_', 'po']:
                    res = self.judge_concept(none_word, min_word)
                    if res:
                        res_data.append(res)
            # 大于三个字的词判断所有包含的重要词
            elif seg_len > 1 and len(none_word) > 3:
                for min_index, min_word in enumerate(min_word_list):
                    # 如果基础词个数>1,不是最后一个词，且词性是行业、活动、对象、结构，判断
                    cx = seg_obj.seg_mark(min_word).get(min_word, None)
                    if cx is None:
                        break
                    min_word_index = min_word_list.index(min_word)
                    if min_index > 0 and cx in ['b_', 'o_', 'v_', 'po']:
                        min_word_new = '.'.join(min_word_list[0:min_word_index+1])
                        res = self.judge_concept(none_word, min_word_new)
                        if res:
                            res_data.append(res)
        return res_data

    def extract_main(self):
        """提取的主函数
        :return: 没有的概念
        """
        # 在条件、继承等出现的概念在概念列没有出现
        concept_none = self.extracting_concept_none()
        # 没有的概念拆解，查看他的父级情况
        res_data = self.concept_none_deconstruct(concept_none)
        # 不存在的本体
        data = pd.DataFrame(res_data, columns=['words', 'father'])
        data.sort_values('words', ascending=True, inplace=True)
        fast_obj = FastDfsBase(FastDfsConfig.host, FastDfsConfig.port)
        remote_file_id = fast_obj.dataframe_to_fast(data)
        return remote_file_id
