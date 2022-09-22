#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os

import re
import pandas as pd
from docx import Document
from config import BasePathConfig, FastDfsConfig, MongoDBConfig
from cube.cube_tools.document_reading.func import FourSignBaseFunc, IndexingPara
from cube.database.fast_dfs.dfs_base_func import FastDfsBase
from cube.database.mongo.base_func import MongoDBOP
from cube.utils.base_func import get_short_uuid


class FourSignIndex(FourSignBaseFunc):

    def __init__(self, file_path):
        # 文件输入
        self.file_path = file_path

    def title_handle(self, well_id, art_type, have_wj, text):
        """文章标题处理
        """
        # title中的井号
        if not well_id:
            well_id = self.title_get_well_id(text)
        # 文章类型
        if '完井' in text:
            art_type, have_wj = '完井.地质.总结', 1
        if have_wj == 0 and '井史' in text:
            art_type = '钻井.井史'
        result_list, oil_name = self.get_object_index_row(text, '油田', IndexingPara.oil_field_elem)
        return well_id, oil_name, art_type, have_wj, result_list

    def heading_handle(self, text, style_name, art_type, head_index):
        """标题处理
        """
        result_list = []
        # Heading标引
        default_elem = IndexingPara.default_elem
        text = self.get_title(text)
        data_elem = '=='.join([default_elem, art_type, text])
        if style_name == 'Heading 7':
            pass
        else:
            head_index += 1
        res_dict = self.index_row_dict(data_elem, '##', '', head_index, '', '')
        result_list.append(res_dict)
        return head_index, result_list

    @staticmethod
    def table_mark_handle(text, is_table, table_mark_num, table_row_num):
        """表格标记处理
        """
        if text.startswith('$$$$'):
            is_table = 0
        elif text.startswith('$$$'):
            is_table, table_mark_num, table_row_num = 1, table_mark_num + 1, 0
        if is_table:
            table_mark_num1, table_row_num = table_mark_num, table_row_num + 1
        else:
            table_mark_num1, table_row_num = '', ''
        return is_table, table_mark_num, table_row_num, table_mark_num1

    def special_indexing_handle(self, data_elem, data_elem_pd, head_index, table_mark_num1, table_row_num, article_words):
        """指定数据元处理
        """
        result_list = []
        # 拆分局部构造名称
        if data_elem.endswith('构造.名称') and data_elem_pd:
            structure_result_list = self.structure_name_handle(data_elem_pd, head_index, table_mark_num1, table_row_num, article_words)
            result_list.extend(structure_result_list)
        # 界系统组
        if re.search(r'.*==[界系统组段]$|地层\.分层$', data_elem) and data_elem_pd:
            stratum_result_list = self.stratum_name_handle(data_elem, data_elem_pd, head_index, table_mark_num1, table_row_num)
            result_list.extend(stratum_result_list)
        return result_list

    def indexing_main(self, file_id, file_name):
        """
        标引主函数
        """
        # 最终结果列表, title字符串, 记录position字典
        result_list, well_id, heading_dict, wells_info, pre_res_dict, art_type = [], '', {}, {}, {}, ''
        is_table, have_wj, table_mark_num, table_row_num, head_index, article_words = 0, 0, 0, 0, -1, []
        basin_name, oil_name, stratum, drilling_fluid_info_list = '', '', '', []
        document = Document(self.file_path)
        for paragraph in document.paragraphs:
            text = paragraph.text.replace(" ", "").replace("\n", "")
            style_name = paragraph.style.name
            # 文章title处理
            if style_name == 'Title':
                well_id, title_oil_name, art_type, have_wj, title_result_list = self.title_handle(well_id, art_type, have_wj, text)
                result_list.extend(title_result_list)
                if title_oil_name:
                    oil_name = title_oil_name
            # 各级title处理
            elif 'Heading' in style_name:
                head_index, head_result_list = self.heading_handle(text, style_name, art_type, head_index)
                result_list.extend(head_result_list)
            elif style_name == 'Normal':
                is_table, table_mark_num, table_row_num, table_mark_num1 = self.table_mark_handle(text, is_table, table_mark_num, table_row_num)
                # 获取每段话的标注
                data_elem_list = re.findall(r'[【](.*?)[】]', paragraph.text)
                if not data_elem_list:
                    object_result_list, object_basin_name = self.get_object_index_row(text, '盆地', IndexingPara.basin_data_elem)
                    result_list.extend(object_result_list)
                    if object_basin_name:
                        basin_name = object_basin_name
                    continue
                for data_elem in data_elem_list:
                    # 一行
                    data_elem_pd = self.get_data_elem_pd(text, data_elem, is_table)
                    if data_elem.endswith('井号'):
                        data_elem_pd = data_elem_pd.replace('井', '')
                    res_dict = self.index_row_dict(data_elem, data_elem_pd, '', head_index, table_mark_num1, table_row_num)
                    special_indexing_list = self.special_indexing_handle(data_elem, data_elem_pd, head_index, table_mark_num1, table_row_num, article_words)
                    result_list.extend(special_indexing_list)
                    # 标引重复， 或者构造单元和区块重复
                    if res_dict == pre_res_dict:
                        pass
                    elif len(special_indexing_list) == 1 and special_indexing_list[0]['data'] == data_elem_pd and '地层' not in special_indexing_list[0]['data_elem']:
                        pass
                    elif data_elem == IndexingPara.wells_elem:
                        pass
                    else:
                        result_list.append(res_dict)
                    pre_res_dict = res_dict
                    # 获取井信息
                    well_id, wells_info = self.well_info_dict(0, wells_info, data_elem, data_elem_pd, well_id, file_id)
                    # 获取钻井液信息
                    # # 获取地层
                    if not stratum:
                        stratum = self.get_stratum_name(data_elem, data_elem_pd)
                    # # 获取油田
                    if not oil_name:
                        oil_name = self.get_oil_name(data_elem, data_elem_pd)
                    # # 获取区块
                    if not basin_name:
                        basin_name = self.get_block_name(data_elem, data_elem_pd, special_indexing_list)
                    drilling_fluid_info = self.drilling_fluid_info_dict(data_elem, data_elem_pd, well_id, basin_name, oil_name, stratum)
                    if drilling_fluid_info and drilling_fluid_info not in drilling_fluid_info_list:
                        drilling_fluid_info_list.append(drilling_fluid_info)
        # 如果没有井号，从文件名获取井号
        if not well_id:
            well_id = self.file_name_get_well_id(file_name)
        if not well_id:
            raise Exception("well_id_not_found")
        # 井信息
        well_id, wells_info = self.well_info_dict(1, wells_info, '', '', well_id, file_id)
        # # 输出结果
        # 确保有井号
        fix_dict = self.index_row_dict(IndexingPara.wells_elem, well_id, str(file_id), -1, '', '')
        result_list.insert(0, fix_dict)
        res = pd.DataFrame(result_list)
        res['base_info'] = well_id
        res['title'] = str(file_id)
        # 保存文件
        out_clo = ['base_info', 'data_elem', 'data', 'title', 'position', 't', 'r']
        store_path = BasePathConfig.upload_path
        file_uuid = get_short_uuid()
        file_path = store_path + file_uuid + 'index.csv'
        # file_path = 'index.csv'
        res.to_csv(file_path, encoding='utf-8-sig', columns=out_clo, index=False, na_rep='')
        fast_obj = FastDfsBase(FastDfsConfig.host, FastDfsConfig.port)
        res_path = fast_obj.upload_filename(file_path)
        # 上传完成后删除本地文件
        if os.path.exists(file_path):
            os.remove(file_path)
        # # 标引插入mongo
        mongo_obj = MongoDBOP(MongoDBConfig.db_files)
        del res['base_info']
        mongo_obj.insert_dataframe(well_id, res, title=str(file_id))
        article_words.append(well_id)
        return res_path, art_type.replace('.', ''), list(set(article_words)), wells_info, drilling_fluid_info_list


if __name__ == '__main__':
    handler = FourSignIndex(r'C:\Users\huzhe\Desktop\标识标注-坨斜XX井完井地质总结报告.docx')
    a, art_type, article_words, wells_info, drilling_fluid_info_list = handler.indexing_main(1, 'a.docx')
    print(a, art_type, article_words, wells_info, drilling_fluid_info_list)
    # data = pd.read_csv(r'C:\Users\huzhe\Desktop\坨126-5620220609121810\坨126-5620220609121810\标签标引-坨126-56.csv')
    # del data['基本信息']
    # del data['位置']
    # data['title'] = '钻井井史'
    # data = data.rename({'数据元':'data_elem', '数据':'data', '标题':'title'}, axis=1)
    # well_id = '坨126-56'
    # mongo_obj = MongoDBOP(MongoDBConfig.db_files)
    # co = mongo_obj.db[well_id]
    # co.drop()
    # mongo_obj.insert_dataframe(well_id, data)
