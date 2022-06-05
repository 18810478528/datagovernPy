#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os

import re
import pandas as pd
from docx import Document
from config import BasePathConfig, FastDfsConfig
from cube.cube_tools.document_reading.func import FourSignBaseFunc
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
        # 最终结果列表, 标题字符串, 记录位置字典
        result_list, well_id, heading_dict, my_insert, pre_res_dict, art_type = [], '', {}, {}, {}, None
        is_table = 0
        document = Document(self.file_path)
        for paragraph in document.paragraphs:
            text = paragraph.text.replace(" ", "").replace("\n", "")
            style_name = paragraph.style.name
            # 文章标题处理
            if style_name == 'Title':
                # 标题中的井号
                if not well_id:
                    well_id = self.get_well_id(text)
                # 位置字典累计
                if heading_dict:
                    heading_dict[style_name] = self.get_title(text)
                else:
                    heading_dict[style_name] = self.get_title(text)
                art_type = '完井.报告' if '完井' in paragraph.text else '钻井.井史'
            # 各级标题处理
            elif 'Heading' in style_name:
                if heading_dict:
                    heading_dict[style_name] = self.get_title(text)
                    heading_copy = heading_dict.copy()
                    for heading in heading_copy:
                        if heading == 'Title':
                            continue
                        if heading > style_name:
                            del heading_dict[heading]
                else:
                    heading_dict[style_name] = self.get_title(text)
                # 标题标引
                default_elem = '盆地==构造带==构造.单元==区块==井==井筒.工程==钻井.工程'
                data_elem = '=='.join([default_elem, art_type, text])
                res_dict = {'基本信息': '', '数据元': data_elem, '数据': '##', '位置': heading_dict.copy()}
                result_list.append(res_dict)
            elif style_name == 'Normal':
                if text == '$$$':
                    is_table = 1
                elif text == '$$$$':
                    is_table = 0
                # 获取每段话的标注
                data_elem_list = re.findall(r'[【](.*?)[】]', paragraph.text)
                if data_elem_list:
                    for data_elem in data_elem_list:
                        # 一行
                        data_elem, data_elem_pd = data_elem, self.get_data_elem_pd(text, data_elem, is_table)
                        res_dict = {'基本信息': '', '数据元': data_elem, '数据': data_elem_pd, '位置': heading_dict.copy()}
                        if res_dict == pre_res_dict:
                            pass
                        else:
                            result_list.append(res_dict)
                        pre_res_dict = res_dict
                        # 获取井信息
                        if not my_insert.get('buildingUnit') and data_elem.endswith('构造.名称'):
                            my_insert['buildingUnit'] = data_elem_pd
                        if not my_insert.get('wells') and data_elem == '盆地==构造带==构造.单元==区块==井==井号':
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
        if mongo_obj.get_one('wells_info', {'wells': well_id}, {'_id': 1}):
            mongo_obj.update_one_dict('wells_info', {'wells': well_id}, my_insert)
        else:
            mongo_obj.insert_one_dict('wells_info', my_insert)
        # # 输出结果
        fix_dict = {}
        # 为防止识别结果为空添加的井号标引
        if len(result_list) < 1:
            fix_dict['基本信息'] = well_id
            fix_dict['数据元'] = '盆地==构造带==构造.单元==区块==井==井号'
            fix_dict['数据'] = well_id
            fix_dict['位置'] = heading_dict
            result_list.append(fix_dict)
        # 确保有井号
        result_list.insert(0, {'基本信息': '', '数据元': '盆地==构造带==构造.单元==区块==井==井号', '数据': well_id, '位置': {}})
        res = pd.DataFrame(result_list)
        res['基本信息'] = well_id
        # 保存文件
        out_clo = ['基本信息', '数据元', '数据', '位置']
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
        return res_path


if __name__ == '__main__':
    handler = FourSignIndex('./result_tagging6.docx')
    handler.indexing_main(1)


