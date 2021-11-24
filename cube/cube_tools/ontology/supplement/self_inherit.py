import re

import pandas as pd
from werkzeug.utils import secure_filename

from cube.cube_tools.seg_mark.seg_mark import COSegMarkDG
from cube.utils.base_func1 import TypeJudgment


class CODeconstruct(object):
    """概念本体用基础词拆解
    """

    @staticmethod
    def replace_handle(str_val):
        """处理字符串，替换操作
        :param str_val:
        :return:
        """
        str_val = re.sub(r'▲|；', '', str_val)
        return str_val

    @staticmethod
    def read_file(co_path):
        """读取csv或xlsx
        :param co_path:
        :return:
        """
        filename = secure_filename(co_path.filename)
        if filename.endswith('csv'):
            data = pd.read_csv(co_path)
        else:
            data = pd.read_excel(co_path)
        return data

    @staticmethod
    def list_duplicate_removal(list_val, which_type):
        """列表去重
        :param list_val:
        :param which_type: 0： 紧挨的重复的去掉；1：所有元素重复的去掉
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

    def co_deconstruct(self, co_path, new_co_path):
        """拆解概念本体，补充继承
        :param co_path:
        :param new_co_path:
        :return:
        """
        seg_obj = COSegMarkDG('seg')
        data = self.read_file(co_path)
        cols = data.columns
        for index, row in data.iterrows():
            for col_name in cols:
                if row['ID'] == 101606 and col_name == '概念':
                    a = 1
                concept_val = row['概念']
                col_val = row[col_name]
                # 不做处理的列
                if col_name in ['ID', '编码', '类型', '类别', '词性', '重要度',	'频度',
                                '表达式', '来源',	'源编码', '源代码', '是否专用', '类型代码']:
                    continue
                # 如果不是汉字不做处理
                if pd.isna(col_val) or TypeJudgment.is_chinese(col_val) == 0:
                    continue
                # 概念单独做处理
                elif col_name == '概念':
                    raw_jc = '' if pd.isna(row['继承']) else row['继承']
                    seg_mark_dict = {}
                    # 获取概念所有基础词和词性
                    for word in concept_val.split('.'):
                        seg_mark_dict_min = seg_obj.seg_mark(word)
                        for min_word, cx in seg_mark_dict_min.items():
                            seg_mark_dict[min_word] = cx
                    # 基础词拆分概念，并补充继承
                    seg_mark_list = list(seg_mark_dict.keys())
                    seg_len = len(seg_mark_list)
                    # 包含’井‘的，两个字的，放在继承。
                    if seg_len == 1 and len(concept_val) == 2:
                        if '井' in concept_val:
                            if raw_jc.startswith('井；') == 0:
                                data.loc[index, '继承'] = '井' + '；' + raw_jc
                                row['继承'] = '井' + '；' + raw_jc
                    # 三个字提取
                    elif seg_len == 1 and len(concept_val) == 3:
                        min_word = concept_val[:2]
                        min_word_dict = seg_obj.seg_mark(min_word)
                        if min_word_dict and (min_word_dict[min_word] in ['b_', 'o_', 'v_', 'po']):
                            data.loc[index, '继承'] = min_word+'；'+raw_jc
                            row['继承'] = min_word + '；' + raw_jc
                    else:
                        for min_index, min_word in enumerate(seg_mark_list[::-1]):
                            # 如果基础词个数>1,不是最后一个词，且词性是行业、活动、对象、结构，放继承
                            cx = seg_mark_dict.get(min_word)
                            min_word_index = seg_mark_list.index(min_word)
                            if min_index > 0 and cx in ['b_', 'o_', 'v_', 'po']:
                                min_word_g = '.'.join(seg_mark_list[0:min_word_index+1])
                                jc_new_val = min_word_g+'；'+raw_jc
                                data.loc[index, '继承'] = jc_new_val
                                row['继承'] = jc_new_val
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
                    for word in col_val.split('；'):
                        min_new_list = []
                        for min_word in word.split('.'):
                            seg_mark_dict = seg_obj.seg_mark(min_word)
                            # 如果该词字数>=4, 用.将基础词隔开
                            if len(min_word) >= 4:
                                min_new_list.extend(list(seg_mark_dict.keys()))
                            else:
                                min_new_list.append(min_word)
                        # 基础词去重
                        min_new_list = self.list_duplicate_removal(min_new_list, 0)
                        min_new_val = self.replace_handle('.'.join(min_new_list))
                        col_new_list.append(min_new_val)
                    col_new_list = self.list_duplicate_removal(col_new_list, 1)
                    col_new_list = [i for i in col_new_list if i != concept_val]
                    data.loc[index, col_name] = '；'.join(col_new_list)
        # 去掉一些符号
        data.replace(r'[(（《].*?[》）)]|\.。|。', '', regex=True, inplace=True)
        data.replace(r'[.]*、[.]*', '、', regex=True, inplace=True)
        data.replace(r'\.[.]*', '.', regex=True, inplace=True)
        data.to_csv(new_co_path, index=False, encoding='utf_8_sig')
        # words_none = list(set(seg_obj.words_none))
        # with open(r'C:\Users\huzhe\Downloads\words_none.txt', 'w') as f:
        #     f.write(''.join(words_none))

    def co_add_cx(self, co_path, new_co_path):
        """概念本体添加词性
        :param co_path:
        :param new_co_path:
        :return:
        """
        seg_obj = COSegMarkDG('seg')
        data = self.read_file(co_path)
        cols = data.columns
        for index, row in data.iterrows():
            for col_name in cols:
                if row['ID'] == 150145 and col_name == '继承':
                    a = 1
                if col_name in ['ID', '编码', '类型', '类别', '词性', '重要度',	'频度',
                                '表达式', '来源',	'源编码', '源代码', '是否专用', '类型代码']:
                    continue
                concept_val = row[col_name]
                new_val_list = []
                if pd.isna(concept_val):
                    continue
                for word in concept_val.split('；'):
                    min_word_list = []
                    if word:
                        for min_word in word.split('.'):
                            if min_word:
                                min_word = seg_obj.seg_mark1(min_word, '.')
                                min_word_list.append(min_word)
                        new_val_list.append(''.join(min_word_list))
                # 用分号连接，末尾加；，方便excel搜索
                new_val = '；'.join(new_val_list)
                if new_val and col_name in ['概念', '继承', '条件', '值域', '约束', '特征']:
                    new_val = new_val.strip('.')
                if new_val and col_name in ['继承', '条件', '值域', '约束', '特征']:
                    new_val += '；'
                data.loc[index, col_name] = new_val
        data.to_csv(new_co_path, index=False, encoding='utf_8_sig')


if __name__ == '__main__':
    raw_path = r'C:\Users\huzhe\Downloads\钻井.xlsx'
    res_path = r'C:\Users\huzhe\Downloads\钻井_res.xlsx'
    co_obj = CODeconstruct()



