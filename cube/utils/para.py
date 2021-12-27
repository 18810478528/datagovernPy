# -*- coding:utf8 -*-

# 概念本体表头
co_head = ["rowID", "sort_number", "concept", "coding", "co_type", "category", "part_speech", "importance",
           "frequency", "synonym", "near", "inherit", "antonym", "range", "condition", "constraint",
           "feature", "expression", "explain", "source", "source_code", "verilog", "special",
           "type_code", "update_time"]

# 分割词
word_split = '.||'           # w_split1
combine_split = '.%'         # w_split4
# 类型代码标识符
type_code_split = './'       # m_split1
combine_type_split = '@%'   # m_split2
special_split = '.+'
# 标点符号标识符
fh_split = '/100.||'
jh_split = '/101.||'
# 本体符号
co_branch_split = ';'
# 词性重要度排序
type_code_sort = ['b_', 'o_', 'v_', 'm_', 'l_', 'po', 'pm', 'pc', 'ps', 'pp', 't_', 'pd', 'a_']
type_code_sort = [type_code_split+i for i in type_code_sort]
type_code_score = {v: k+1 for k, v in enumerate(list(reversed(type_code_sort)))}
type_code_score[type_code_split+'fh'] = 100
type_code_score[type_code_split+'jh'] = 101
pm_score = type_code_score[type_code_split+'pm']

# 并列符
and_list = ['和', '、', '或', '以及', '及', '与']
# 构建本体时用来判断继承
same_kind_score1 = [type_code_score[i] for i in type_code_score if type_code_score[i] % 2 == 1]
same_kind_score2 = [type_code_score[i] for i in type_code_score if type_code_score[i] % 2 == 0]
# 判断并列句时用
same_kind_score3 = [type_code_score[type_code_split+'b_'],
                    type_code_score[type_code_split+'v_'],
                    type_code_score[type_code_split+'pm']]
same_kind_score4 = [type_code_score[type_code_split+'o_'],
                    type_code_score[type_code_split+'m_'],
                    type_code_score[type_code_split+'po']]
same_kind_score5 = [type_code_score[type_code_split+'pc'],
                    type_code_score[type_code_split+'ps'],
                    type_code_score[type_code_split+'pp'],
                    type_code_score[type_code_split+'t_']]
