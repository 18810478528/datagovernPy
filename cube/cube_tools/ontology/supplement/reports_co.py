import re
import pandas as pd

from cube.database.mongo.base_func import MongoDBOP
from cube.utils.para import co_head, word_split, type_code_split, type_code_score, pm_score, co_branch_split, \
    combine_split, special_split


class ReportsSupplementCO(object):
    """报告补充本体
    """
    def __init__(self, co_label_name, identify_collection):
        self.co_label_name = co_label_name   # 要补充的本体
        self.identify_collection = identify_collection  # 识别结果
        self.words_dict = {}   # 词性字典
        self.pre_sentence = ''
        self.aft_sentence = ''

    def identify_analysis(self):
        """识别结果补充
        :return:
        """
        pass

    def s_context_analysis(self, sentence, co_concept):
        """原句解析
        :return:
        """
        words = sentence.split(word_split)
        for word in words:
            if type_code_split not in word:
                continue
            word = word.replace(special_split, '')
            type_code = word.split(type_code_split)[-1]
            if type_code in ['pd', 'a_', 't_', 'l_']:
                continue
            word = word.replace(combine_split, '.')
            self.words_dict[word.split(type_code_split)[0]] = type_code_split+type_code
        # 确定前后句
        self.pre_sentence, self.aft_sentence = '', ''
        co_concept_list = co_concept.split('.')
        for num in range(len(co_concept_list), 0, -1):
            re_str = '.*?'.join(co_concept_list[:num])
            s_context_list = re.split(re_str, sentence)
            if len(s_context_list) < 2:
                continue
            self.pre_sentence, self.aft_sentence = s_context_list[0], s_context_list[-1]
            return 1
        # # 本体概念不在句子中
        self.aft_sentence = sentence

    @staticmethod
    def is_insert_context_word(insert_context, word):
        """判断是否是需要补充的词
        :param insert_context:
        :param word:
        :return:
        """
        for insert_word in insert_context:
            if insert_word in word:
                return True
        return False

    @staticmethod
    def update_cell_val(raw_val, word):
        if '--'+word in raw_val.split(co_branch_split):
            return raw_val
        word = '--'+word
        return raw_val + co_branch_split + word

    def report_supplement_co(self):
        """报告补充主函数
        :return:
        """
        # 获取识别到的知识点和 本体
        mongo_obj = MongoDBOP()
        co_data_all = mongo_obj.get_to_dataframe(self.co_label_name, co_head)
        identify_data = mongo_obj.get_to_dataframe(self.identify_collection, ['rowID', 's_context', 'insert_context'])
        identify_id_list = [str(i[0]) for i in identify_data['rowID'].to_list()]
        co_data = co_data_all.loc[co_data_all.rowID.isin(identify_id_list)]
        co_data = co_data.set_index('rowID')
        row_id_list = []
        # 循环知识点
        gu_ding_dict = {}
        for index, row in identify_data.iterrows():
            # 本体id， 语义网词， 补充内容
            row_id, s_context, insert_context = str(row['rowID'][0]), row['s_context']['Normal'], row['insert_context']
            # 解析s_context获取词性和位置
            co_concept = co_data.loc[row_id, 'concept']
            self.s_context_analysis(s_context, co_concept)
            # ====固定=====
            if row_id in ["186654", "134583", "134582", "186654", "134608", "186654", "128081",
                          "129411", "127376", "127307", "128012", "128013", "127307"]:
                for gu_ding_word in insert_context:
                    last_word = gu_ding_word.split('.')[-1]
                    if last_word in ['目的'] or '水泥.外返.深.度' in gu_ding_word or '地质.分层' in gu_ding_word:
                        synonym_val = co_data.loc[row_id, 'synonym'] if pd.isna(co_data.loc[row_id, 'synonym']) == 0 else ''
                        co_data.loc[row_id, 'synonym'] = self.update_cell_val(synonym_val, gu_ding_word)
                    elif '油层.套管' in gu_ding_word:
                        val = ''
                        if '油层.套管' in gu_ding_word:
                            val = '油层.套管'
                        condition_val = co_data.loc[row_id, 'condition'] if pd.isna(
                            co_data.loc[row_id, 'condition']) == 0 else ''
                        co_data.loc[row_id, 'condition'] = self.update_cell_val(condition_val, val)
                    elif '套管鞋' in gu_ding_word:
                        val = ''
                        if '套管鞋' in gu_ding_word:
                            val = '套管鞋'
                        constraint_val = co_data.loc[row_id, 'constraint'] if pd.isna(
                            co_data.loc[row_id, 'constraint']) == 0 else ''
                        co_data.loc[row_id, 'constraint'] = self.update_cell_val(constraint_val, val)
                    else:
                        gu_ding_dict[gu_ding_word] = co_concept
            # ====固定=====
            # 补充本体
            elif self.pre_sentence or self.aft_sentence:
                for word, type_code in self.words_dict.items():
                    # 如果是要插入的词
                    if self.is_insert_context_word(insert_context, word):
                        word_score = type_code_score.get(type_code, None)
                        if word_score is None:
                            continue
                        try:
                            if word in self.pre_sentence:
                                if word_score >= pm_score:
                                    condition_val = co_data.loc[row_id, 'condition'] if pd.isna(co_data.loc[row_id, 'condition']) == 0 else ''
                                    co_data.loc[row_id, 'condition'] = self.update_cell_val(condition_val, word)
                                else:
                                    range_val = co_data.loc[row_id, 'range'] if pd.isna(co_data.loc[row_id, 'range']) == 0 else ''
                                    co_data.loc[row_id, 'range'] = self.update_cell_val(range_val, word)
                            elif word in self.aft_sentence:
                                if word_score >= pm_score:
                                    constraint_val = co_data.loc[row_id, 'constraint'] if pd.isna(co_data.loc[row_id, 'constraint']) == 0 else ''
                                    co_data.loc[row_id, 'constraint'] = self.update_cell_val(constraint_val, word)
                                else:
                                    feature_val = co_data.loc[row_id, 'feature'] if pd.isna(co_data.loc[row_id, 'feature']) == 0 else ''
                                    co_data.loc[row_id, 'feature'] = self.update_cell_val(feature_val, word)
                        except:
                            pass
                row_id_list.append(str(row_id))
        # ====固定=====
        max_row_id = 400000
        gu_ding_list = []
        for gu_ding_word, jc_word in gu_ding_dict.items():
            row_list = []
            max_row_id += 1
            for i in co_head:
                if i == 'rowID':
                    row_list.append(str(max_row_id))
                elif i == 'concept':
                    row_list.append('--'+jc_word+'.'+gu_ding_word)
                elif i == 'inherit':
                    row_list.append(jc_word)
                elif i == 'co_type':
                    row_list.append('参数类')
                elif i == 'type_code':
                    row_list.append('pp')
                elif i == 'type_code':
                    row_list.append('Y')
                else:
                    row_list.append('')
            gu_ding_list.append(row_list)
        gu_ding_data = pd.DataFrame(gu_ding_list, columns=co_head)
        gu_ding_data = gu_ding_data.set_index('rowID')
        co_data = pd.concat([gu_ding_data, co_data])
        # ====固定=====
        co_data.reset_index(level=0, inplace=True)
        collection_name = self.co_label_name+'_report'
        mongo_obj.insert_dataframe(collection_name, co_data)
        return collection_name


if __name__ == '__main__':
    n_obj = ReportsSupplementCO('COJT_9_4', 'fixed_knowledge')
    n_obj.report_supplement_co()

