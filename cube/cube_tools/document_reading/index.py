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

    def indexing_main(self, file_id):
        """
        标引主函数
        """
        # 最终结果列表, title字符串, 记录position字典
        result_list, well_id, heading_dict, my_insert, pre_res_dict, art_type = [], '', {}, {}, {}, None
        is_table, article_title, have_wj, table_mark_num, table_row_num, article_words = 0, '', 0, 0, 0, []
        document = Document(self.file_path)
        for paragraph in document.paragraphs:
            text = paragraph.text.replace(" ", "").replace("\n", "")
            style_name = paragraph.style.name
            # 文章title处理
            if style_name == 'Title':
                # title中的井号
                if not well_id:
                    well_id = self.get_well_id(text)
                if '完井' in text:
                    art_type, have_wj = '完井.地质.总结', 1
                    article_title = self.get_title(text)
                elif have_wj == 0:
                    art_type = '钻井.井史'
                    article_title = self.get_title(text)
            # 各级title处理
            elif 'Heading' in style_name:
                if heading_dict:
                    heading_dict[style_name] = self.get_title(text)
                    heading_copy = heading_dict.copy()
                    for heading in heading_copy:
                        if heading > style_name:
                            del heading_dict[heading]
                else:
                    heading_dict[style_name] = self.get_title(text)
                # title标引
                default_elem = IndexingPara.default_elem
                data_elem = '=='.join([default_elem, art_type, text])
                res_dict = {'base_info': '', 'data_elem': data_elem, 'data': '##',
                            'title': '', 'position': heading_dict.copy(), 't': '', 'r': ''}
                result_list.append(res_dict)
            elif style_name == 'Normal':
                if text == '$$$':
                    is_table, table_mark_num, table_row_num = 1, table_mark_num+1, 0
                elif text == '$$$$':
                    is_table = 0
                if is_table:
                    table_mark_num1, table_row_num = table_mark_num, table_row_num+1
                else:
                    table_mark_num1, table_row_num = '', ''
                # 获取每段话的标注
                data_elem_list = re.findall(r'[【](.*?)[】]', paragraph.text)
                if data_elem_list:
                    for data_elem in data_elem_list:
                        # 一行
                        data_elem, data_elem_pd = data_elem, self.get_data_elem_pd(text, data_elem, is_table)
                        res_dict = {'base_info': '', 'data_elem': data_elem, 'data': data_elem_pd,
                                    'title': '', 'position': heading_dict.copy(), 't': table_mark_num1, 'r': table_row_num}
                        # 拆分局部构造名称
                        if data_elem.endswith('构造.名称') and data_elem_pd:
                            split_elem_list = self.split_structure_name(data_elem_pd)
                            article_words.extend([j for i, j in split_elem_list])
                            for min_elem, min_elem_pd in split_elem_list:
                                res_dict = {'base_info': '', 'data_elem': min_elem, 'data': min_elem_pd,
                                            'title': '', 'position': heading_dict.copy(), 't': table_mark_num1,
                                            'r': table_row_num}
                                result_list.append(res_dict)
                        if res_dict == pre_res_dict:
                            pass
                        else:
                            result_list.append(res_dict)
                        pre_res_dict = res_dict
                        # 获取井信息
                        if not my_insert.get('buildingUnit') and data_elem.endswith('构造.名称'):
                            my_insert['buildingUnit'] = data_elem_pd
                        if not my_insert.get('wells') and data_elem == IndexingPara.wells_elem:
                            well_id = data_elem_pd
                            my_insert['wells'] = well_id
        if not well_id:
            raise Exception("well_id_not_found")
        if not my_insert.get('wells'):
            my_insert['wells'] = well_id
        my_insert['fileid'] = str(file_id)
        for key in ["basin", "buildingZone", "buildingUnit", "block"]:
            if not my_insert.get(key, None):
                my_insert[key] = ''
        # 保存井信息
        mongo_obj = MongoDBOP()
        wells_collection = 'wells_info_test'
        if mongo_obj.get_one(wells_collection, {'wells': well_id}, {'_id': 1}):
            mongo_obj.update_one_dict(wells_collection, {'wells': well_id}, my_insert)
        else:
            mongo_obj.insert_one_dict(wells_collection, my_insert)
        # # 输出结果
        # 为防止识别结果为空添加的井号标引
        if len(result_list) < 1:
            fix_dict = {'base_info': well_id, 'data_elem': IndexingPara.wells_elem, 'data': well_id,
                        'title': article_title, 'position': heading_dict, 't': '', 'r': ''}
            result_list.append(fix_dict)
        # 确保有井号
        result_list.insert(0, {'base_info': '', 'data_elem': IndexingPara.wells_elem,
                               'data': well_id, 'title': '', 'position': {}, 't': '', 'r': ''})
        res = pd.DataFrame(result_list)
        res['base_info'] = well_id
        res['title'] = article_title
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
        mongo_obj.insert_dataframe(well_id, res, title=article_title)
        article_words.append(well_id)
        return res_path, art_type.replace('.', ''), list(set(article_words))


if __name__ == '__main__':
    handler = FourSignIndex('./result_tagging6.docx')
    a, art_type, article_words = handler.indexing_main(1)
    print(a, art_type, article_words)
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
