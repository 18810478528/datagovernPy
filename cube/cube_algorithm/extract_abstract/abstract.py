# coding:utf-8
from __future__ import absolute_import
from __future__ import division, print_function, unicode_literals

from io import BytesIO

from FastTextRank.FastTextRank4Sentence import FastTextRank4Sentence
from docx import Document

from config import FastDfsConfig
from cube.database.fast_dfs.dfs_base_func import FastDfsBase


def chinese_abstract(content, size):
    if 'group' in content:
        fast_obj = FastDfsBase(FastDfsConfig.host, FastDfsConfig.port)
        content_buffer = fast_obj.download_buffer(content)
        content_bytes = BytesIO(content_buffer)
        document = Document(content_bytes)
        content = ""
        for paragraph in document.paragraphs:
            text = paragraph.text.replace(" ", "").replace("\n", "")
            if text:
                content += text+'，'
    mod = FastTextRank4Sentence(use_w2v=False, tol=0.0001)
    result = mod.summarize(content, size)
    result = [str(i) for i in result]
    result = ''.join(result)
    return result
