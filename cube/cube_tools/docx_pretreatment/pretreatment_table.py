#!usr/bin/env python
# -*- coding:utf-8 -*-
"""
@author: msj
@email: mashaojun777@163.com
@site: https://github.com/
@software: PyCharm & Python 3.7
@file: read_word_table.py
@time: 2021/12/31 16:36
"""
import os
import re
import docx
from docx.document import Document
from docx.oxml.table import CT_Tbl
from docx.oxml.text.paragraph import CT_P
from docx.table import _Cell, Table
from cube.database.redis.base_func import RedisBaseOP
from cube.cube_tools.seg_mark.seg_mark import SegMark
from docx.text.paragraph import Paragraph
from ...database.fast_dfs.dfs_base_func import FastDfsBase
from config import BasePathConfig, FastDfsConfig


class ReadFile(object):
    def __init__(self, pretreatment_file_path):
        self.fast_obj = FastDfsBase(FastDfsConfig.host, FastDfsConfig.port)
        # self.file = "./js_test.docx"
        self.file = pretreatment_file_path
        # redis
        redis_obj = RedisBaseOP()
        # 基础词
        self.base_obj = redis_obj.get_hash('words_dict', 'base_words')
        # 组合词
        self.combine_obj = redis_obj.get_hash('words_dict', 'combine_words')
        # 计量单位
        self.unit_words = redis_obj.get_hash('words_dict', 'unit_words')
        self.paragraph_seg_mark = SegMark()

    def iter_block_items(self, parent):
        """
        区别文字和表格
        """
        if isinstance(parent, Document):
            parent_elm = parent.element.body
        elif isinstance(parent, _Cell):
            parent_elm = parent._tc
        else:
            raise ValueError("something's not right")
        for child in parent_elm.iterchildren():
            if isinstance(child, CT_P):
                yield Paragraph(child, parent)
            elif isinstance(child, CT_Tbl):
                yield Table(child, parent)

    def major(self, table_item):

        result_list = []
        unit_dict = self.unit_words
        unit_list = []
        for item in unit_dict.keys():
            unit_list.append(item)
        # print(unit_list)
        # 词库
        pp_list = self.get_pp_list()
        # 结果列表  key--  value /=

        # 获取表格第一行列表
        row0_list = [cell.text.replace('\n', '').replace
                     ('\t', '').replace(' ', '').replace('(', '').replace(')', '')
                     for cell in table_item.rows[0].cells]
        # print(row0_list)
        # 判断是横向的还是纵向的+++++++++++++++++++++++++++++++++++++++++++++++
        title_list = []
        i = 0
        for item in list(set(row0_list)):
            res_list = re.compile('[\u4e00-\u9fff]+').findall(item)
            title_list.append(res_list[0])
        for item in title_list:
            item_cell = self.paragraph_seg_mark.paragraph_seg_mark(item)
            if type(item_cell) == str:
                item_cell.endswith('pp.||') or item_cell.endswith('pp.+.||')
                i += 1
            else:
                continue
        # pp占比达到0.6 判断为表头
        if i / len(title_list) > 0.6 and len(table_item.rows) >= 2:
            # print('表头在第一行或者第一行和第二行')
            # 获取表格第二行
            row1_list = [
                cell.text.replace('\n', '').replace('\t', '').replace
                (' ', '').replace('(', '').replace(')', '')
                for cell in table_item.rows[1].cells]
            # 第一行和第二行数据相等 说明表头是嵌套
            if row0_list[0] == row1_list[0] or row0_list[1] == row1_list[1]:
                # print('表头是第一行和第二行')
                # 表头列表  第一行和第二行合并
                across_list = []
                for i in range(len(row0_list)):
                    # 如果元素相等直接添加
                    if row0_list[i] == row1_list[i]:
                        across_list.append(
                            row0_list[i].replace('\n', '').replace('\t', '').replace(' ', '').replace('，', '') \
                                .replace(',', ''))
                    # 如果元素不等 拼接后加入列表
                    else:
                        c = row0_list[i] + row1_list[i]
                        across_list.append(c.replace('\n', '').replace('\t', '').replace(' ', '').replace('，', '') \
                                           .replace(',', ''))
                # print(across_list)
                # 表头列表  分成两个列表   1，标题   2，单位
                chinese_title = []
                unit_title = []
                for chinese in across_list:
                    # 调用标注函数   得到列表
                    seg_chinese = self.paragraph_seg_mark.paragraph_seg_mark(chinese)
                    china_title_list = re.compile('[\u4e00-\u9fff]+').findall(seg_chinese)
                    china_title = ''
                    unit_str = ''
                    for i in china_title_list:
                        china_title += i
                    unit_title_list = seg_chinese.split('||')
                    for j in unit_title_list:
                        unit = j.split('./')
                        for k in unit:
                            if k in unit_list:
                                unit_str = k
                                # print(k)
                    # print(a)
                    # 如果有单位
                    if unit_str in unit_list:
                        chinese_title.append(china_title)
                        unit_title.append(unit_str)
                    # 如果没有单位
                    else:
                        chinese_title.append(china_title)
                        unit_title.append('')
                # 表格字典
                my_dict = {}
                for col in range(0, len(table_item.rows)):
                    row_list = []
                    # 提取列全部行数据
                    for row in range(0, len(table_item.columns)):
                        # 去除字符串中的特殊字符，并添加到临时列表中
                        row_list.append(
                            table_item.cell(col, row).text.replace('\n', '').replace('\t', '').replace(' ', '') \
                                .replace('，', '').replace(',', ''))
                        # 不变顺序  加入字典
                    my_dict[col] = (sorted(row_list, key=row_list.index))
                # print(my_dict)

                for j in range(2, len(my_dict)):
                    result = list(zip(chinese_title, my_dict[j], unit_title))
                    # print(result)
                    a = ''
                    result_dict = {}
                    for item in result:
                        a = a + (item[0] + '--' + '，' + item[1] + item[2] + '/=' + '，')
                    #print(a)
                    result_dict['Normal'] = a
                    result_list.append(result_dict)

            else:
                # print('表头是第一行')
                # 表头列表  第一行和第二行合并
                across_list = []
                chinese_title = []
                # 表头列表  分成两个列表   1，标题   2，单位
                # chinese_title = [cell.text.replace('\n', '').replace('\t', '').replace(' ', '')\
                #                 .replace('，', '').replace(',', '') for cell in table_item.rows[0].cells]
                unit_title = []
                for chinese in row0_list:
                    # 调用标注函数   得到列表
                    seg_chinese = self.paragraph_seg_mark.paragraph_seg_mark(chinese)
                    china_title_list = re.compile('[\u4e00-\u9fff]+').findall(seg_chinese)
                    china_title = ''
                    unit_str = ''
                    for i in china_title_list:
                        china_title += i
                    unit_title_list = seg_chinese.split('||')
                    for j in unit_title_list:
                        unit = j.split('./')
                        for k in unit:
                            if k in unit_list:
                                unit_str = k
                                # print(k)
                    # print(a)
                    # 如果有单位
                    if unit_str in unit_list:
                        chinese_title.append(china_title)
                        unit_title.append(unit_str)
                    # 如果没有单位
                    else:
                        chinese_title.append(china_title)
                        unit_title.append('')
                # 表格字典
                my_dict = {}
                for col in range(0, len(table_item.rows)):
                    row_list = []
                    # 提取列全部行数据
                    for row in range(0, len(table_item.columns)):
                        # 去除字符串中的特殊字符，并添加到临时列表中
                        row_list.append(
                            table_item.cell(col, row).text.replace('\n', '').replace('\t', '').replace(' ',
                                                                                                       '').replace(
                                '，', ''))
                        # 不变顺序  加入字典
                    my_dict[col] = (sorted(row_list, key=row_list.index))

                for j in range(1, len(my_dict)):
                    result = list(zip(chinese_title, my_dict[j], unit_title))
                    # print(result)
                    a = ''
                    result_dict = {}
                    for item in result:
                        a = a + (item[0] + '--' + '，' + item[1] + item[2] + '/=' + '，')
                    result_dict['Normal'] = a
                    result_list.append(result_dict)
        else:
            # print('表头在第一列或者第二列')
            # 表格字典
            my_dict = {}
            for col in range(0, len(table_item.rows)):
                row_list = []
                # 提取列全部行数据
                for row in range(0, len(table_item.columns)):
                    # 去除字符串中的特殊字符，并添加到临时列表中
                    row_list.append(
                        table_item.cell(col, row).text.replace('\n', '').replace('\t', '').replace(' ',
                                                                                                   '').replace(
                            '，', ''))
                    # 不变顺序  加入字典
                my_dict[col] = (sorted(set(row_list), key=row_list.index))
            # print(my_dict)
            for item in my_dict.values():
                result_dict = {}
                if len(item) == 2:
                    # print(item[0] + '--' + '，' + item[1] + '/=' + '，')
                    result_dict['Normal'] = "item[0] + '--' + '，' + item[1] + '/=' + '，'"
                    result_list.append(result_dict)
                if len(item) == 3:
                    # print(item[0] + item[1] + '--' + '，' + item[2] + '/=' + '，')
                    result_dict['Normal'] = "item[0] + item[1] + '--' + '，' + item[2] + '/=' + '，'"
                    result_list.append(result_dict)
                if len(item) == 6:
                    # print(item[0] + item[1] + item[2] + '--' + '，' + item[3] + '/=' + '，' + item[0] + item[1] +
                      #    item[4] + '--' + '，' + item[5] + '/=' + '，')
                    x = "item[0] + item[1] + item[2] + '--' + '，' + item[3] + '/=' + '，' + item[0] + item[1] + item[4] + '--' + '，' + item[5] + '/=' + '，'"
                    result_dict['Normal'] = x
                    result_list.append(result_dict)
        return result_list

    def get_pp_list(self):
        """
        词库中词性为pp的加入到一个列表中
        """
        pp_list = []
        # 基础词库
        for key, value in self.base_obj.items():
            if value == 'pp':
                pp_list.append(key)
        # 组合词库
        for key, value in self.combine_obj.items():
            if value == 'pp':
                pp_list.append(key)
        return pp_list

    def read_word(self):
        store_path = BasePathConfig.upload_path
        # 文章列表
        result_list = []
        doc = docx.Document(self.file)
        from docx import Document
        new_doc = Document()
        for block in self.iter_block_items(doc):
            # 如果是正文
            if isinstance(block, Paragraph):
                if [block.text] != ['']:
                    # 临时字典
                    result_dict = {}
                    # key = 类型  value = 文字
                    result_dict[block.style.name] = block.text
                    result_list.append(result_dict)
                    #print(result_dict)
                    if block.style.name == 'Normal':
                        new_doc.add_paragraph(block.text)
                    if block.style.name == 'Heading 1':
                        new_doc.add_heading(block.text, level=1)
                    if block.style.name == 'Heading 2':
                        new_doc.add_heading(block.text, level=2)
                    if block.style.name == 'Heading 3':
                        new_doc.add_heading(block.text, level=3)
                    if block.style.name == 'Heading 4':
                        new_doc.add_heading(block.text, level=4)
            elif isinstance(block, Table):
                for item in self.major(block):
                    for value in item.values():
                        new_doc.add_paragraph(value)
                # 写入新文件
            #print(self.major(block))
            # 保存.docx文档
            new_doc.save(store_path + './result.docx')
        # 文档上传到 fast_dfs   返回上传的地址
        res = self.fast_obj.upload_filename(store_path + './result.docx')
        # print(res)
        # 上传完成后删除本地文件
        os.remove(store_path + './result.docx')
        return res


if __name__ == '__main__':
    handler = ReadFile()
    handler.read_word()


