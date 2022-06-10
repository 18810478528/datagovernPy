import re

from cube.utils.para import type_code_split, word_split, combine_split


class FourSignBaseFunc(object):
    @staticmethod
    def get_para_pp(sentence):
        """获取句子pp
        """
        words, match_list, pp_list = sentence.split(word_split), [], []
        for word in words:
            if '--' in word or './fh' in word or './jh' in word:
                continue
            if "pp" in word or "t_" in word:
                if combine_split in word:
                    match_list.append([word.split(type_code_split)[0]])
                else:
                    pp_list.append(word.split(type_code_split)[0])
                    match_list.append(pp_list)
                pp_list = []
            else:
                pp_list.append(word)
                if len(pp_list) == 3:
                    pp_list = []
        return match_list

    @staticmethod
    def remove_punctuation(text):
        """
        去除字符串标点符号
        """
        punctuation = '!,;:?"\'、，；./+_|opdbmsfh%j【】c'
        text = re.sub(r'[{}]+'.format(punctuation), '', text)
        return text.strip()

    @staticmethod
    def get_title(text):
        """获取标题
        """
        text_split = text.replace(combine_split, '.').split(word_split)
        word_list = [i.split(type_code_split)[0] for i in text_split if i.split('./')[0]]
        res = '.'.join(word_list)
        return res

    @staticmethod
    def get_well_id(text):
        """获取井号
        """
        if re.search(r'\d井', text):
            pass
        else:
            return ''
        my_list = []
        text_split = text.split(word_split)
        for i in text_split:
            my_list.append(i.split(type_code_split)[0].replace('\n', '').replace('\t', '').replace(combine_split, ''))
        res = ''.join(my_list).replace('钻井', '').replace('井史', '').replace('完井', '') \
            .replace('地质', '').replace('总结', '').replace('报告', '').replace('技术', '').replace('井', '')
        return res

    @staticmethod
    def get_data_elem_pd(sentence, data_elem, is_table):
        """获取距离最近的数据
        """
        if is_table:
            data_elem_re = data_elem+r'】\./.*?\.\|\|--\./pp\.\|\|，\./fh\.\|\|'
            sentence_split = re.split(data_elem_re, sentence)
            for index, data_elem_pd in enumerate(sentence_split):
                if (index+1) % 2 != 0:
                    continue
                if './pd，./fh' in data_elem_pd:
                    data_elem_pd = data_elem_pd.split('./pd')[0]
                    if data_elem_pd:
                        return data_elem_pd.replace(combine_split, '')
            return ''
        else:
            data_list = sentence.split(word_split)
            source_index = 0
            # 找数据源的位置
            for element in data_list:
                if data_elem in element:
                    source_index = data_list.index(element)
                    break
            # 找数据的位置
            for data_data in data_list:
                if './pd' in data_data:
                    pd_index = data_list.index(data_data)
                    if 0 < (pd_index - source_index) <= 4:
                        data = data_data.split('./pd')[0]
                        data = re.sub(r'[【](.*?)[】]', '', data)
                        return data.replace(combine_split, '')
        return ''

