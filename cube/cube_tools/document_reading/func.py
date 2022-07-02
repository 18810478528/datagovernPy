import re

from cube.utils.para import type_code_split, word_split, combine_split, special_split


class IndexingPara:
    default_elem = '盆地==一级.构造.单元==二级.构造.单元==三级.构造.单元==构造带==构造.单元==区块==井==井筒.工程==钻井.工程'
    wells_elem = '盆地==一级.构造.单元==二级.构造.单元==三级.构造.单元==构造带==构造.单元==区块==井==井号'
    key_name_list = [('坳陷', '盆地==一级.构造.单元'), ('凹陷', '盆地==一级.构造.单元==二级.构造.单元'),
                     ('带', '盆地==一级.构造.单元==二级.构造.单元==三级.构造.单元'),
                     ('盘', '盆地==一级.构造.单元==二级.构造.单元==三级.构造.单元==局部.构造.单元'),
                     ('块', '盆地==一级.构造.单元==二级.构造.单元==三级.构造.单元==构造带==构造.单元==区块')]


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
        punctuation = r'\./.*?\|\||[!,;:：?，；.%]'
        text = re.sub(punctuation, '', text)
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
        text = text.replace(special_split, '')
        text_split = text.split(word_split)
        pre_min_word, pre_min_type, well_id = '', '', ''
        for word in text_split:
            min_word, min_type = word.split(type_code_split)[0], word.split(type_code_split)[-1]
            if min_word == '井' and pre_min_type == 'pd':
                well_id = pre_min_word
                break
            pre_min_word, pre_min_type = min_word, min_type
        return well_id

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

    @staticmethod
    def split_structure_name(building_unit):
        """切分构造名称
        """
        elem_list = []
        for split_key, key_val in IndexingPara.key_name_list:
            building_unit_split = building_unit.split(split_key)
            if building_unit_split:
                val, building_unit = building_unit_split[0], building_unit_split[-1]
                if len(building_unit_split) > 1:
                    if key_val.endswith('区块'):
                        data_elem = '=='.join([key_val, '区块.名称'])
                    else:
                        data_elem = '=='.join([key_val, '名称'])
                    elem_list.append((data_elem, val+split_key))
        return elem_list

