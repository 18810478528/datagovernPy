import re

from cube.utils.para import type_code_split, word_split, combine_split, special_split


class IndexingPara:
    default_oil_field_elem = '盆地==一级.构造.单元==二级.构造.单元==三级.构造.单元==构造带==构造.单元==油气田'
    default_elem = default_oil_field_elem+'==油田==区块==井==井筒.工程==钻井.工程'
    article_data_elem = ['井号', '钻机.%编号', '钻井.%队长', '技术.%负责人', '审查人', '施工.%单位', '负责人', '地质.%监督',
                         '编写人', '审核人', '编写.%单位', '录井队', '总页数', '设计人', '初审人', '复审人', '批准人']
    basin_data_elem = '盆地==名称'
    wells_elem = default_oil_field_elem+'==油田==区块==井==井号'
    oil_field_elem = default_oil_field_elem+'==油田.名称'
    stratum_elem = default_oil_field_elem+'==油田==区块==井==井筒.工程==地质.录井==录井.资料.解释==岩性.地层.解释==地质.层位.解释==地层.分层.数据==地层'
    key_name_list = [('坳陷', '盆地==一级.构造.单元'), ('凹陷', '盆地==一级.构造.单元==二级.构造.单元'),
                     ('带', '盆地==一级.构造.单元==二级.构造.单元==三级.构造.单元'),
                     ('盘', '盆地==一级.构造.单元==二级.构造.单元==三级.构造.单元==局部.构造.单元'),
                     ('块', default_oil_field_elem+'==油田==区块')]


class FourSignBaseFunc(object):
    @staticmethod
    def get_para_pp(sentence, is_table):
        """获取句子pp
        """
        words, match_list, pp_list = sentence.split(word_split), [], []
        # 是否为表格表头
        is_table_head = 1 if (is_table == 1 and ('--./pp.||' in sentence)) else 0
        for word in words:
            if './fh' in word or './jh' in word:
                pp_list = []
                continue
            min_word = word.split(type_code_split)[0]
            # 不是表格表头 遇到pp或t，
            if is_table_head == 0 and ("pp" in word or "t_" in word):
                if combine_split in word:
                    match_list.append([min_word])
                else:
                    pp_list.append(min_word)
                    pp_list = pp_list[-3:]
                    match_list.append(pp_list)
                pp_list = []
            # 是表格表头 遇到--
            elif is_table_head == 1 and '--' in word:
                pp_list = pp_list[-3:]
                match_list.append(pp_list)
            elif min_word:
                pp_list.append(min_word)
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
    def title_get_well_id(text):
        """标题获取井号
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
    def file_name_get_well_id(text):
        """文件名获取井号
        """
        text = re.sub(r'【.*?】|\.docx', '', text)
        well_id = text.split('_')[0].strip()
        return well_id

    @staticmethod
    def get_data_elem_pd(sentence, data_elem, is_table):
        """获取距离最近的数据
        """
        data_elem_pd = ''
        if is_table:
            data_elem_re = data_elem+r'】\./.{2,5}\.\|\|--\./pp\.\|\|，\./fh\.\|\|'
            sentence_split = re.split(data_elem_re, sentence)
            for index, text in enumerate(sentence_split):
                if (index+1) % 2 != 0:
                    continue
                if './pd，./fh' in text:
                    data_elem_pd = text.split('./pd')[0]
                    if data_elem_pd:
                        break
        else:
            min_sentence = sentence.split(data_elem)[1]
            index = 0
            for word in min_sentence.split(word_split):
                if index > 2:
                    break
                if './pd' in word:
                    data_elem_pd = word.split('./pd')[0]
                    data_elem_pd = re.sub(r'[【](.*?)[】]', '', data_elem_pd)
                    break
                index += 1
        if data_elem_pd:
            data_elem_pd = data_elem_pd.replace(combine_split, '').replace('--./pp.||', '--')
        return data_elem_pd

    @staticmethod
    def split_structure_name(building_unit):
        """切分构造名称
        """
        elem_list = []
        for split_key, key_val in IndexingPara.key_name_list:
            building_unit_split = building_unit.split(split_key)
            if building_unit_split:
                val, building_unit = building_unit_split[0], building_unit_split[-1]
                # 的开头，去掉的
                if val.startswith('的'):
                    val = val[1:]
                if len(building_unit_split) > 1:
                    data_elem = '=='.join([key_val, '名称'])
                    elem_list.append((data_elem, val+split_key))
        return elem_list

    @staticmethod
    def index_row_dict(data_elem, data_elem_pd, file_id, head_index, table_mark_num, table_row_num):
        """标引一行
        """
        res_dict = {'base_info': '', 'data_elem': data_elem, 'data': data_elem_pd,
                    'title': file_id, 'position': head_index, 't': table_mark_num, 'r': table_row_num}
        return res_dict

    @staticmethod
    def get_object_value(text, key_word):
        """获取对象的值
        """
        text = text.replace(special_split, '')
        text_split = text.split(word_split)
        pre_min_word, pre_min_type, object_value = '', '', ''
        for word in text_split:
            min_word, min_type = word.split(type_code_split)[0], word.split(type_code_split)[-1]
            if min_word == key_word and pre_min_type in ['pd', 'l_', 'po']:
                object_value = pre_min_word
                break
            pre_min_word, pre_min_type = min_word, min_type
        if object_value:
            object_value = object_value + key_word
        return object_value

    def get_object_index_row(self, text, key_word, data_elem):
        """特殊对象一行标引
        """
        result_list, data_elem_pd = [], ''
        if key_word in text:
            data_elem_pd = self.get_object_value(text, key_word)
            index_row = self.index_row_dict(data_elem, data_elem_pd, '', '-1', '', '')
            result_list.append(index_row)
        return result_list, data_elem_pd

    def structure_name_handle(self, data_elem_pd, head_index, table_mark_num1, table_row_num, article_words):
        """构造名称处理
        """
        result_list = []
        split_elem_list = self.split_structure_name(data_elem_pd)
        article_words.extend([j for i, j in split_elem_list])
        for min_elem, min_elem_pd in split_elem_list:
            res_dict = self.index_row_dict(min_elem, min_elem_pd, '', head_index, table_mark_num1, table_row_num)
            result_list.append(res_dict)
        return result_list

    def stratum_name_handle(self, data_elem, data_elem_pd, head_index, table_mark_num1, table_row_num):
        """地层 界系统组段 处理
        """
        result_list = []
        last_elem = {'界': '宇==界==名称', '系': '宇==界==系==名称', '统': '宇==界==系==统==名称',
                     '组': '宇==界==系==统==组==名称', '段': '宇==界==系==统==组==段==名称'}
        # min_elem = IndexingPara.stratum_elem + '==' + last_elem[data_elem.split('==')[-1]]
        last_elem_key_filter = list(filter(lambda x: x in data_elem_pd, last_elem))
        if last_elem_key_filter:
            last_elem_key = last_elem_key_filter[0]
            min_elem = IndexingPara.stratum_elem + '==' + last_elem[last_elem_key]
            res_dict = self.index_row_dict(min_elem, data_elem_pd, '', head_index, table_mark_num1, table_row_num)
            result_list.append(res_dict)
        return result_list

    @staticmethod
    def well_info_dict(info_type, wells_info, data_elem, data_elem_pd, well_id, file_id):
        if info_type == 0:
            if not wells_info.get('buildingUnit', None) and data_elem.endswith('构造.名称'):
                wells_info['buildingUnit'] = data_elem_pd
            if not wells_info.get('wells') and data_elem == IndexingPara.wells_elem:
                if not well_id:
                    well_id = data_elem_pd
                wells_info['wells'] = well_id
        else:
            if not wells_info.get('wells'):
                wells_info['wells'] = well_id
            wells_info['fileid'] = str(file_id)
            for key in ["basin", "buildingZone", "buildingUnit", "block"]:
                if not wells_info.get(key, None):
                    wells_info[key] = ''
        return well_id, wells_info

    @staticmethod
    def drilling_fluid_info_dict(data_elem, data_elem_pd, well_id, basin_name, oil_name, stratum):
        """钻井液信息
        """
        drilling_fluid_info = {}
        if data_elem_pd and well_id and (data_elem.endswith('钻井液.体系') or data_elem.endswith('钻井液.类型')):
            drilling_fluid_info['drilling_fluid'] = data_elem_pd.replace('m', '')
            drilling_fluid_info['well_id'] = well_id
            drilling_fluid_info['basin_name'] = basin_name
            drilling_fluid_info['oil_name'] = oil_name
            drilling_fluid_info['stratum'] = stratum
        return drilling_fluid_info

    @staticmethod
    def get_stratum_name(data_elem, data_elem_pd):
        """钻井液信息
        """
        stratum = ''
        if data_elem_pd and (data_elem.endswith('目的层') or data_elem.endswith('完钻.层位') or data_elem.endswith('井底.地层')):
            stratum = data_elem_pd
        return stratum

    @staticmethod
    def get_oil_name(data_elem, data_elem_pd):
        """钻井液信息
        """
        oil_name = ''
        if data_elem_pd and data_elem.endswith('所属.油田'):
            oil_name = data_elem_pd
        return oil_name

    @staticmethod
    def get_block_name(data_elem, data_elem_pd, special_indexing_list):
        """钻井液信息
        """
        block_name = ''
        if data_elem_pd and data_elem.endswith('区块==名称'):
            block_name = data_elem_pd
        elif special_indexing_list:
            for special_indexing in special_indexing_list:
                if special_indexing['data'] and special_indexing['data_elem'].endswith('区块==名称'):
                    block_name = special_indexing['data']
                    break
        return block_name

