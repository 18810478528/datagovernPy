#!/usr/bin/env python
# encoding: utf-8
# @Time    : 2021/6/22 13:33
# @Author  : lxx
# @File    : text_form_file.py
# @Software: PyCharm
import logging
from io import BytesIO
from docx import Document
from cube.database.fast_dfs.dfs_base_func import FastDfsBase
from cube.utils.base_func import InvalidUsage
from cube.utils.error_code import error_dict


class TextFromFile():

    def __init__(self, dfs_path):
        """
            :param file_id: 文件在fastdfs中的地址
            :param file_type: 文件的类型：docx\pdf\txt
            :return:
        """
        self.dfs_path = dfs_path

    def get_file_form_dfs(self):
        try:
            content_split =  self.dfs_path.split('/')
            file_id = '/'.join(content_split[1:])
            ip_port = content_split[0].split(':')
            fast_ip, fast_port = ip_port[0], int(ip_port[1])
        except Exception as e:
            status_code = '10005'
            logging.error('%s:%s dfs地址解析错误' % (status_code, e),exc_info=True)
            raise InvalidUsage(status_code, error_dict.get(status_code))

        try:
            fast_obj = FastDfsBase(fast_ip, fast_port)
            docx_file_buffer = fast_obj.download_buffer(file_id.encode())
        except Exception as e:
            status_code = '10004'
            logging.error('%s%s' % (status_code, e))
            raise InvalidUsage(status_code, error_dict.get(status_code))
        docx_file = BytesIO(docx_file_buffer['Content'])

        return docx_file

    def extract_text_from_docx(self, document):
        '''
        提取docx中的文本
        :return: 返回
        '''
        # 遍历docx的段落
        texts = []
        for index, paragraph in enumerate(document.paragraphs):
            if paragraph.text:
                texts.append(paragraph.text)

        return texts

    def get_text_from_file(self):
        file = self.get_file_form_dfs()
        file_type = self.dfs_path.split(".")[-1]
        texts =[]
        if file_type == "docx":
            document = Document(file)
            texts = self.extract_text_from_docx(document)
        elif file_type == "txt":
            for line in file.readlines():
                if not line:
                    continue
                texts.append(line.decode("utf-8"))
        return texts


