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
from docx.table import Table, _Cell
from cube.database.fast_dfs.dfs_base_func import FastDfsBase
from cube.database.redis.base_func import RedisBaseOP
from cube.cube_tools.seg_mark.seg_mark import SegMark
from docx.text.paragraph import Paragraph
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
        # 标记函数
        self.paragraph_seg_mark = SegMark()
        # 缺失的单位
        self.missing_unit = ['m/台月', '台月', '只', '元/只', '元', 'm/筒']

    def major(self, table_item):
        # 数据结果列表
        result_list = []
        # 数据结果列表
        data_result_list = []
        # 知识点结果列表
        knowledge_result_list = []
        # 单位列表
        unit_list = []
        for item in self.unit_words.keys():
            unit_list.append(item)
        # 结果列表  key--  value /=
        # 获取表格第一行列表
        row0_list = [cell.text.replace('\n', '').replace('\t', '').replace(' ', '').replace('(', '').replace(')', '')
                     for cell in table_item.rows[0].cells]
        #print(set(row0_list))
        # 获取表格第一列列表
        # column0_list = [cell.text.replace('\n', '').replace('\t', '').replace(' ', '').replace('(', '').replace(')', '')
        #              for cell in table_item.columns[0].cells]
        # print(set(column0_list))
        # 判断是横向的还是纵向的+++++++++++++++++++++++++++++++++++++++++++++++
        title_list = []
        i = 0
        for item in list(set(row0_list)):
            try:
                res_list = re.compile('[\u4e00-\u9fff]+').findall(item)
                title_list.append(res_list[0])
            except:
                continue
        for item in title_list:
            item_cell = self.paragraph_seg_mark.paragraph_seg_mark(item)
            if type(item_cell) == str:
                item_cell.endswith('pp.||') or item_cell.endswith('pp.+.||')
                i += 1
            else:
                continue
        # pp占比达到0.6 判断为表头
        if i / len(title_list) >= 0.6 and len(set(table_item.rows[0].cells)) > 2:
            # print(i / len(title_list))
            # print(len(set(table_item.rows)))
            # # print('表头在第一行或者第一行和第二行')
            # 获取表格第二行
            row1_list = [
                cell.text.replace('\n', '').replace('\t', '').replace
                (' ', '').replace('(', '').replace(')', '')
                for cell in table_item.rows[1].cells]
            # 第一行和第二行数据相等 说明表头是嵌套
            if row0_list[0] == row1_list[0] or row0_list[1] == row1_list[1]:
                # # print('表头是第一行和第二行')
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
                # # print(across_list)
                # 表头列表  分成两个列表
                # 标题列表
                chinese_title = []
                # 单位列表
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
                                # # print(k)
                    # # print(a)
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
                # # print(my_dict)

                for j in range(2, len(my_dict)):
                    # 判断该行值是否为空
                    if len(set(my_dict[j])) == 1:
                        continue
                    else:
                        result = list(zip(chinese_title, my_dict[j], unit_title))
                    # # print(result)
                    a = ''
                    result_dict = {}
                    for item in result:
                        a = a + (item[0] + '--' + '，' + item[1] + item[2] + '/=' + '，')
                    ## print(a)
                    result_dict['Normal'] = a
                    result_list.append(result_dict)
                knowledge_result_list = chinese_title

            else:
                # # print('表头是第一行')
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
                                # # print(k)
                    # # print(a)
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
                    # 判断该行是否为空
                    if len(set(my_dict[j])) == 1:
                        continue
                    else:
                        result = list(zip(chinese_title, my_dict[j], unit_title))
                    # # print(result)
                    a = ''
                    result_dict = {}
                    for item in result:
                        a = a + (item[0] + '--' + '，' + item[1] + item[2] + '/=' + '，')
                    result_dict['Normal'] = a
                    result_list.append(result_dict)
        else:
            # # print('表头在第一列或者第二列')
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
            # # print(my_dict)
            for item in my_dict.values():
                result_dict = {}
                pattern = re.compile(u'[^\u4e00-\u9fa5]')
                if len(item) == 2:
                    # # print(item[0] + '--' + '，' + item[1] + '/=' + '，')
                    title = re.sub(pattern, '', item[0])
                    unit = item[0].replace(title, '')
                    result_dict['Normal'] = title + '--' + '，' + item[1] + unit + '/=' + '，'
                    result_list.append(result_dict)
                elif len(item) == 3:
                    title = re.sub(pattern, '', item[0])
                    unit = item[0].replace(title, '')
                    title1 = re.sub(pattern, '', item[1])
                    unit1 = item[1].replace(title1, '')
                    # print(item)
                    # # print(item[0] + item[1] + '--' + '，' + item[2] + '/=' + '，')
                    result_dict['Normal'] = title + title1 + '--' + '，' + item[2] + unit + unit1 + '/=' + '，'
                    result_list.append(result_dict)
                elif len(item) == 6:
                    title = re.sub(pattern, '', item[0])
                    unit = item[0].replace(title, '')
                    title1 = re.sub(pattern, '', item[1])
                    unit1 = item[1].replace(title1, '')
                    title2 = re.sub(pattern, '', item[2])
                    unit2 = item[2].replace(title2, '')
                    title4 = re.sub(pattern, '', item[4])
                    unit4 = item[4].replace(title4, '')
                    title5 = re.sub(pattern, '', item[5])
                    unit5 = item[5].replace(title5, '')
                    x = title + title1 + title2 + '--' + '，' + item[
                        3] + unit + unit1 + unit2 + '/=' + '，' + title + title1 + title4 + '--' + '，' + item[
                            5] + unit + unit1 + unit2 + '/=' + '，'
                    result_dict['Normal'] = x
                    result_list.append(result_dict)
                else:
                    continue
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
        for item in self.missing_unit:
            pp_list.append(item)
        return pp_list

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

    def write_word(self):
        """
        写入新文件，返回文件列表
        """
        store_path = BasePathConfig.upload_path
        # 文章列表
        result_list = []
        title_list= []
        doc = docx.Document(self.file)
        from docx import Document
        new_doc_data = Document()
        new_doc_knowledge = Document()
        for block in self.iter_block_items(doc):
            # 如果是正文
            if isinstance(block, Paragraph):
                if [block.text] != ['']:
                    # 数据临时字典
                    data_result_dict = {}
                    # key = 类型  value = 文字
                    data_result_dict[block.style.name] = block.text
                    result_list.append(data_result_dict)
                    # 知识点临时字典
                    knowledge_result_dict = {}
                    # key = 类型  value = 文字
                    knowledge_result_dict[block.style.name] = block.text
                    title_list.append(knowledge_result_dict)
                    ## print(result_dict)
                    if block.style.name == 'Normal':
                        new_doc_data.add_paragraph(block.text)
                        new_doc_knowledge.add_paragraph(block.text)
                    elif block.style.name == 'Title':
                        new_doc_data.add_heading(block.text, level=0)
                        new_doc_knowledge.add_heading(block.text, level=0)
                    elif block.style.name == 'Heading 1':
                        new_doc_data.add_heading(block.text, level=1)
                        new_doc_knowledge.add_heading(block.text, level=1)
                    elif block.style.name == 'Heading 2':
                        new_doc_data.add_heading(block.text, level=2)
                        new_doc_knowledge.add_heading(block.text, level=2)
                    elif block.style.name == 'Heading 3':
                        new_doc_data.add_heading(block.text, level=3)
                        new_doc_knowledge.add_heading(block.text, level=3)
                    elif block.style.name == 'Heading 4':
                        new_doc_data.add_heading(block.text, level=4)
                        new_doc_knowledge.add_heading(block.text, level=4)
            elif isinstance(block, Table):
                # 数据识别  写入新文件
                new_para = []
                new_doc_data.add_paragraph('$$$')
                new_doc_knowledge.add_paragraph('$$$')
                for item in self.major(block):
                    #print(self.major(block))
                    for value in item.values():
                        new_doc_data.add_paragraph(value)
                # 知识点识别   写入新文件
                        res = value.split('，')
                        # print(res)
                        for i in res:
                            if '--' in i:
                                j = i.split('--')[0] + '，'
                                new_para.append(j)
                new_doc_data.add_paragraph('$$$$')
                new_doc_knowledge.add_paragraph(set(new_para))
                new_doc_knowledge.add_paragraph('$$$$')

                # 获取第一行
                # row0_list = [
                #     cell.text.replace('\n', '').replace('\t', '').replace(' ', '').replace('(', '').replace(')', '')
                #     for cell in block.rows[0].cells]
                # # 获取第一列
                # column0_list = [
                #     cell.text.replace('\n', '').replace('\t', '').replace(' ', '').replace('(', '').replace(')', '')
                #     for cell in block.columns[0].cells]
                # #print(row0_list)
                # # print(column0_list)
                # # 区别横向纵向   表格直接写入表头
                # i = 0
                # temporary = []
                # for item in list(set(row0_list)):
                #     try:
                #         res_list = re.compile('[\u4e00-\u9fff]+').findall(item)
                #         temporary.append(res_list[0])
                #     except:
                #         continue
                # for item in temporary:
                #     item_cell = self.paragraph_seg_mark.paragraph_seg_mark(item)
                #     if type(item_cell) == str:
                #         item_cell.endswith('pp.||') or item_cell.endswith('pp.+.||')
                #         i += 1
                #     else:
                #         continue
                # # pp占比达到0.6 判断为表头
                # if i / len(set(temporary)) >= 0.6 and len(set(block.rows[0].cells)) > 2:
                #     row_str = ''
                #     for row in set(row0_list):
                #         row_str += row + '，'
                #     new_doc_knowledge.add_paragraph(row_str)
                # else:
                #     col_str = ''
                #     for row in set(column0_list):
                #         col_str += row + '，'
                #     new_doc_knowledge.add_paragraph(col_str)

            # 保存.docx文档
            new_doc_data.save(store_path + './result_data.docx')
            new_doc_knowledge.save(store_path + './result_knowledge.docx')
        # 文档上传到 fast_dfs   返回上传的地址
        res_list = []
        res_data = self.fast_obj.upload_filename(store_path + './result_data.docx')
        res_knowledge = self.fast_obj.upload_filename(store_path + './result_knowledge.docx')
        # 上传完成后删除本地文件
        os.remove(store_path +'./result_data.docx')
        os.remove(store_path +'./result_knowledge.docx')
        res_list.append(res_data)
        res_list.append(res_knowledge)
        return res_list


if __name__ == '__main__':
    handler = ReadFile()
    handler.write_word()


