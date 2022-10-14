import re

import pandas as pd

from cube.cube_tools.seg_mark.seg_mark import COSegMarkDG
from cube.database.mongo.base_func import MongoDBOP
from cube.database.redis.base_func import RedisBaseOP
from cube.utils.base_func1 import TypeJudgment
from cube.utils.para import co_head, co_branch_split


class CODeconstruct(COSegMarkDG):
    """概念本体用基础词拆解
    """
    def __init__(self):
        super().__init__('seg')

    @staticmethod
    def replace_handle(str_val):
        """处理字符串，替换操作
        :param str_val:
        :return:
        """
        str_val = re.sub(r'▲|;', '', str_val)
        return str_val

    @staticmethod
    def list_duplicate_removal(list_val, which_type):
        """列表去重
        :param list_val:
        :param which_type: 0： 紧挨的重复的去掉;1：所有元素重复的去掉
        :return:
        """
        list_val = [i for i in list_val]
        if which_type == 0:
            res = []
            for val in list_val:
                if val:
                    if (len(res) > 0 and val == res[-1]) or val is None:
                        continue
                    else:
                        res.append(val)
        else:
            res = list(set(list_val))
        return res

    def get_name_type_code(self, word):
        """获取概念类型代码
        :param word:
        :return:
        """
        new_word = word.replace('.', '')
        type_code = self.words_dict.get(new_word, None) \
            if len(new_word) <= 3 else self.combine_words_dict.get(new_word, None)
        return type_code

    def co_deconstruct(self, co_label_name):
        """拆解概念本体，补充继承
        :param co_label_name:
        :return:
        """
        mongo_obj = MongoDBOP()
        data = mongo_obj.get_to_dataframe(co_label_name, co_head)
        cols = data.columns
        for index, row in data.iterrows():
            for col_name in cols:
                concept_val = row['concept']
                col_val = row[col_name]
                # 不做处理的列
                if col_name in ['rowID', "sort_number", 'coding', 'co_type', 'category', 'part_speech', 'importance',
                                'frequency', 'expression', 'source', 'source_code', 'verilog', 'special', 'type_code']:
                    continue
                # 如果不是汉字不做处理
                if pd.isna(col_val) or TypeJudgment.is_chinese(col_val) == 0:
                    continue
                # 概念单独做处理
                elif col_name == 'concept':
                    raw_jc = '' if pd.isna(row['inherit']) else row['inherit']
                    seg_mark_list = []
                    # 获取概念所有基础词
                    for word in concept_val.split('.'):
                        seg_mark_list_min = self.seg_mark(word)
                        seg_mark_list.extend(seg_mark_list_min)
                    # 基础词拆分概念，并补充继承
                    seg_len = len(seg_mark_list)
                    # 包含’井‘的，两个字的，放在继承。
                    if seg_len == 1 and len(concept_val) == 2:
                        if '井' in concept_val:
                            if raw_jc.startswith('井;') == 0:
                                data.loc[index, 'inherit'] = '井' + co_branch_split + raw_jc
                                row['inherit'] = '井' + co_branch_split + raw_jc
                    # 三个字提取
                    elif seg_len == 1 and len(concept_val) == 3:
                        min_word = concept_val[:2]
                        if (self.words_dict.get(min_word, '') in ['b_', 'o_', 'v_', 'po']) \
                                and self.special_words_dict.get(min_word, ''):
                            data.loc[index, 'inherit'] = min_word+co_branch_split+raw_jc
                            row['inherit'] = min_word + co_branch_split + raw_jc
                    else:
                        for min_index in range(seg_len, 1, -1):
                            # 如果基础词个数>1,不是最后一个词，且词性是行业、活动、对象、结构，放继承
                            min_word = '.'.join(seg_mark_list[:min_index-1])
                            cx = self.get_name_type_code(min_word)
                            if cx and (cx in ['b_', 'o_', 'v_', 'po']) and self.combine_words_dict.get(min_word, ''):
                                jc_new_val = min_word+co_branch_split+raw_jc
                                data.loc[index, 'inherit'] = jc_new_val
                                row['inherit'] = jc_new_val
                                break

                    # # 基础词拆分概念
                    concept_new_str = '.'.join(self.list_duplicate_removal(seg_mark_list, 0))
                    data.loc[index, col_name] = concept_new_str
                else:
                    # 单元格拆解
                    col_val = row[col_name]  # 修改后col_val 会改变
                    col_new_list = []
                    if pd.isna(col_val):
                        continue
                    for word in col_val.split(co_branch_split):
                        min_new_list = []
                        for min_word in word.split('.'):
                            seg_mark_list_min = self.seg_mark(min_word)
                            # 如果该词字数>=4, 用.将基础词隔开
                            if len(min_word) >= 4:
                                min_new_list.extend(seg_mark_list_min)
                            else:
                                min_new_list.append(min_word)
                        # 基础词去重
                        min_new_list = self.list_duplicate_removal(min_new_list, 0)
                        min_new_val = self.replace_handle('.'.join(min_new_list))
                        col_new_list.append(min_new_val)
                    col_new_list = self.list_duplicate_removal(col_new_list, 1)
                    col_new_list = [i for i in col_new_list if i != concept_val]
                    data.loc[index, col_name] = co_branch_split.join(col_new_list)
        # 去掉一些符号
        data.replace(r'[(（《].*?[》）)]|\.。|。|\.$|。$', '', regex=True, inplace=True)
        data.replace(r'[.]*、[.]*', '、', regex=True, inplace=True)
        data.replace(r'\.[.]*', '.', regex=True, inplace=True)
        data.replace(r'\.;', co_branch_split, regex=True, inplace=True)
        # 去重
        data.drop_duplicates(subset=["concept", "coding", "co_type", "category", "part_speech", "importance",
                                     "frequency", "synonym", "near", "inherit", "antonym", "range", "condition",
                                     "constraint",
                                     "feature", "expression", "explain", "source", "source_code", "verilog", "special",
                                     "type_code"], keep='first', inplace=True)
        mongo_obj.insert_dataframe(co_label_name, data)
        # words_none = list(set(seg_obj.words_none))
        # with open(r'C:\Users\huzhe\Downloads\words_none.txt', 'w') as f:
        #     f.write(''.join(words_none))

    @staticmethod
    def co_add_cx(co_label_name):
        """概念本体添加词性
        :param co_label_name:
        :return:
        """
        seg_obj = COSegMarkDG('seg')
        mongo_obj = MongoDBOP()
        data = mongo_obj.get_to_dataframe(co_label_name, co_head)
        cols = data.columns
        for index, row in data.iterrows():
            for col_name in cols:
                if row['rowID'] == 150145 and col_name == 'inherit':
                    a = 1
                if col_name in ['rowID', 'coding', 'co_type', 'category', 'part_speech', 'importance',	'frequency',
                                'expression', 'source',	'source_code', 'verilog', 'special', 'type_code']:
                    continue
                concept_val = row[col_name]
                new_val_list = []
                if pd.isna(concept_val):
                    continue
                for word in concept_val.split(co_branch_split):
                    min_word_list = []
                    if word:
                        for min_word in word.split('.'):
                            if min_word:
                                min_word = seg_obj.seg_mark1(min_word, '.')
                                min_word_list.append(min_word)
                        new_val_list.append(''.join(min_word_list))
                # 用分号连接，末尾加;，方便excel搜索
                new_val = co_branch_split.join(new_val_list)
                if new_val and col_name in ['concept', 'inherit', 'condition', 'range', 'constraint', 'feature']:
                    new_val = new_val.strip('.')
                if new_val and col_name in ['inherit', 'condition', 'range', 'constraint', 'feature']:
                    new_val += co_branch_split
                data.loc[index, col_name] = new_val
        mongo_obj.insert_dataframe(co_label_name, data)


class ParameterPlusObject(object):
    """参数开头补充条件中的对象，为了投影中提公因式
    """
    @staticmethod
    def parameter_concept_handle(x):
        """参数 的 概念处理
        :param x: （条件，概念）
        :return:
        """
        condition = x[0]
        concept = x[1]
        if pd.isna(condition):
            return concept
        if len(condition.split(co_branch_split)) > 1:
            return concept
        if condition in concept.split('.'):
            return concept
        return condition + concept

    def parameter_plus_object(self, co_label_name):
        """参数开头加对象
        :param co_label_name:
        :return:
        """
        mongo_obj = MongoDBOP()
        data = mongo_obj.get_to_dataframe(co_label_name, co_head)
        data = data[['concept', 'co_type', 'condition']]
        data = data[data['co_type'] == '参数类']
        data.replace(r'\.', '', regex=True, inplace=True)
        data.fillna('', inplace=True)
        if data.concept.empty:
            pass
        else:
            data['new_concept'] = data.loc[:, ['condition', 'concept']].apply(self.parameter_concept_handle, axis=1)
            words_dict = data.set_index(['concept'])['new_concept'].to_dict()
            words_dict_new = dict(zip(words_dict.values(), words_dict.keys()))
            redis_obj = RedisBaseOP()
            redis_obj.store_hash('words_dict_test', 'para_concept_condition_dict', words_dict)
            redis_obj.store_hash('words_dict_test', 'para_condition_concept_dict', words_dict_new)


if __name__ == '__main__':
    a = r'C:\Users\huzhe\Desktop\test.csv'
    test_obj = CODeconstruct()
    test_obj.co_deconstruct(a)
