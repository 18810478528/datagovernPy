import re
import time
from datetime import datetime
import random

import pandas as pd

from config import MongoDBConfig
from cube.database.mongo.base_func import MongoDBOP
from cube.utils.base_func1 import TypeJudgment
from cube.utils.para import co_head, word_split, type_code_split, combine_split, special_split, type_code_dict, ontology_word_split

match_brackets = re.compile(r'[(（](.*?)[）)]', re.S)


class ReportsSupplementCO(object):
    """报告补充本体
    """
    def __init__(self, co_label_name, identify_collection):
        self.co_label_name = co_label_name   # 要补充的本体
        self.identify_collection = identify_collection  # 识别结果
        self.now_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        self.random_num = random.randint(0, 50)
        self.type_code_cn = {v: k for k, v in type_code_dict.items()}
        self.co_mongo_obj = MongoDBOP()
        self.para_code = type_code_dict["参数类"]
        self.time_code = type_code_dict["时间类"]

    def get_row_id(self):
        """获取rowid
        """
        row_id = int(time.time())
        row_id = row_id + self.random_num
        self.random_num += 1
        return str(row_id)

    def co_row_val(self, row_id, concept, type_code, inherit, condition, special_val):
        """拼接一行本体
        """
        co_row = {i: '' for i in co_head}
        co_row['rowID'] = row_id
        co_row['concept'] = '--' + concept
        co_row['co_type'] = self.type_code_cn[type_code]
        co_row['inherit'] = inherit
        co_row['condition'] = condition
        co_row["source"] = '报告补充'
        co_row["special"] = special_val
        co_row['type_code'] = type_code
        co_row['update_time'] = self.now_time
        return co_row

    def get_co_row(self,  para_words, name):
        """获取一行本体的值
        """
        row_id = self.get_row_id()
        condition = []
        # 获取概念
        para_words_len = len(para_words)
        # 如果para_words是1个词， concept为本体name该词
        para_words_str = '.'.join(para_words)
        para_words_name = ontology_word_split.join([word.split(type_code_split)[0].replace(combine_split, ontology_word_split)
                                                    for word in para_words])
        if special_split not in para_words_str:
            concept = ontology_word_split.join([name, para_words_name])
        # 如果para_words是多个词，concept为name
        else:
            concept = ontology_word_split.join(
                [word.split(type_code_split)[0].replace(combine_split, ontology_word_split) for word in
                 para_words])
        concept = re.split(r':：', concept)[0]
        # 判断再本体中是否存在
        re_inherit = r'^%s$|^%s;.*|.*;%s;.*|.*;%s$' % (name, name, name, name)
        exist_co = self.co_mongo_obj.get_some(self.co_label_name,
                                              {'concept': concept, 'inherit': {'$regex': re_inherit}},
                                              {'_id': 1}, 1)
        if exist_co or concept == name:
            return []
        # 获取条件
        condition = ''
        if para_words_len > 1:
            # 前一个词是专业词且是重要词
            para_pre_split = para_words[-2].split(type_code_split)
            para_pre_word, para_pre_code = para_pre_split[0], para_pre_split[-1]
            if para_pre_code[-2:] == special_split and para_pre_code[:2] in ['o_', 'po', 'v_', 'pm']:
                condition = para_pre_word.replace(combine_split, ontology_word_split)
        # 一行本体
        type_code = self.para_code
        co_row = self.co_row_val(row_id, concept, type_code, name, condition, 'Y')
        return co_row

    def normal_supplement(self, name, normal_context, is_table):
        """正文补充本体
        """
        normal_context = normal_context.replace('-&-', '，'+word_split)
        co_data = []
        # 表格，不需要判断参数整体是什么
        if is_table:
            # 循环表头
            for min_normal_context in normal_context.split('，'):
                # 表头
                table_col_name = [i for i in min_normal_context.split(word_split) if i.split(type_code_split)[0]]
                table_col_len = len(table_col_name)
                if table_col_len == 0:
                    continue
                last_word = table_col_name[-1]
                last_name, last_type_code = last_word.split(type_code_split)[0], last_word.split(type_code_split)[
                    -1].replace(special_split, '')
                # 遇到pp，判断是否已经存在
                # 如果是pp，或者是t_且是多个字的汉字
                if last_type_code == self.para_code or \
                        (last_type_code == self.time_code and len(last_name) >= 2 and TypeJudgment.is_chinese(last_name)):
                    co_row = self.get_co_row(table_col_name, name)
                    if co_row:
                        co_data.append(co_row)
        else:
            # # 非表格，循环查找pp
            # pre_word, pre_type_code = '', ''
            # # 循环分隔组合词
            # for original_word in normal_context.split(word_split):
            #     # 组合词、词类型
            #     word_code = original_word.split(type_code_split)
            #     word, type_code = word_code[0], word_code[-1].replace(special_split, '')
            #     # # 如果是pp，且最后一个词不在s_words中
            #     # if type_code == is_para and word.split(combine_split)[-1] not in s_words:
            #     # 如果是pp，或者是t_且是多个字的汉字
            #     if type_code == self.para_code or \
            #             (type_code == self.time_code and len(word) >= 2 and TypeJudgment.is_chinese(word)):
            #         # 如果前一个词是专业词
            #         # if pre_word and (special_split in pre_word) and (pre_type_code in ['o_', 'po', 'v_', 'pm']):
            #         if pre_word and (special_split in pre_word):
            #             para_words = [pre_word, original_word]
            #         else:
            #             para_words = [original_word]
            #         co_row = self.get_co_row(para_words, name)
            #         if co_row:
            #             co_data.append(co_row)
            #     pre_word = original_word
            pass
        return co_data

    def heading_supplement(self, title_name, s_context, is_table):
        """补充标题
        """
        co_data = []
        # # 循环标题
        as_name = ''   # 标题作为识别结果
        for head_name, head_context in s_context.items():
            head_context = re.split(r'pd\.\|\|井', head_context)[-1]
            head_context = re.sub(match_brackets, '', head_context)
            head_context = re.split('[:：]', head_context)[0]
            if head_name.startswith('Heading'):
                # word_split切割标题
                head_context_split = [i for i in head_context.split(word_split) if i.split(type_code_split)[0]]
                last_word = head_context_split[-1]
                # 如果标题最后有标点符号
                if last_word.endswith('fh') or last_word.endswith('jh'):
                    last_word = head_context_split[-2]
                    head_context_split = head_context_split[:-1]
                last_type_code = last_word.split(type_code_split)[-1].replace(special_split, '')
                # 将识别结果设置为 标题
                name = ontology_word_split.join(
                    [word.split(type_code_split)[0].replace(combine_split, ontology_word_split)
                     for word in head_context_split])
                type_code = 'po' if last_type_code in ['pp'] else last_type_code
                if last_type_code in ['pp']:
                    name = name+'.数据'
                # 如果是短标题, 可以作为识别结果：标题切割小于等于2，且最后的词的词类型为['o_', 'po', 'v_', 'pm']
                # 或者是表格的标题
                if ((len(head_context_split) <= 2) and last_type_code in ['o_', 'po', 'v_', 'pm']) or is_table:
                    # 如果标题中有专业词
                    if special_split in head_context:
                        as_name = name
                    else:
                        as_name = ontology_word_split.join([title_name, name])
                # 看在本体中是否已经存在
                # re_inherit = r'^%s$|^%s;.*|.*;%s;.*|.*;%s$' % (title_name, title_name, title_name, title_name)
                re_inherit = r'..*?'
                exist_co = self.co_mongo_obj.get_some(self.co_label_name,
                                                      {'concept': name, 'inherit': {'$regex': re_inherit}},
                                                      {'_id': 1}, 1)
                if exist_co or name == title_name:
                    title_name = name
                    continue
                special_val = 'Y' if special_split in head_context else 'N'
                # 一行本体
                row_id = self.get_row_id()
                co_row = self.co_row_val(row_id, name, type_code, title_name, '', special_val)
                if co_row and name not in ['地层', '构造']:
                    co_data.append(co_row)
                title_name = name
        return co_data, as_name

    def report_supplement_co(self, file_id):
        """报告补充主函数
        :return:
        """
        # 获取识别到的知识点和 本体
        mongo_obj = MongoDBOP(MongoDBConfig.db_files)
        identify_data = mongo_obj.get_to_dataframe(self.identify_collection, ['name', 's_context', 's_words'])
        # # 获取文章标题
        title_name = mongo_obj.get_one(self.identify_collection, {"name": "title"}, {'_id': 0, 's_words': 1})
        if title_name:
            title_name = title_name['s_words'][0]
        # 循环知识点
        supplement_co = []
        for index, row in identify_data.iterrows():
            name, s_context, s_words = row['name'], row['s_context'], row['s_words']
            if name == 'title':
                continue
            # 看是不是表格的标题
            is_table = 0
            normal_context = s_context.get('Normal', '')
            if '$$$' in normal_context:
                is_table = 1
            # 标题处理
            as_name = ''   # 标题可以作为识别结果
            if title_name:
                co_data, as_name = self.heading_supplement(title_name, s_context, is_table)
                supplement_co.extend(co_data)
            # 段落处理
            # 如果没有识别结果
            if name == '无':
                # 如果标题作为了本体，补充参数
                if as_name:
                    co_data = self.normal_supplement(as_name, normal_context, is_table)
                    if co_data:
                        supplement_co.extend(co_data)
            # 如果有识别结果，补充参数
            else:
                co_data = self.normal_supplement(name, normal_context, is_table)
                if co_data:
                    supplement_co.extend(co_data)
        # 插入mongo
        data = pd.DataFrame(supplement_co)
        data.drop_duplicates(['concept', 'inherit'], keep='first', inplace=True)
        collection_name = file_id+'_supplement'
        mongo_obj.insert_dataframe(collection_name, data)
        return collection_name


if __name__ == '__main__':
    n_obj = ReportsSupplementCO('COZJ_11_2', 'abcd_knowledge')
    n_obj.report_supplement_co('abcd')


