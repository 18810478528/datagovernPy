# coding:utf-8

from io import BytesIO

from FastTextRank.FastTextRank4Sentence import FastTextRank4Sentence
from docx import Document

from config import FastDfsConfig
from cube.database.fast_dfs.dfs_base_func import FastDfsBase


def chinese_abstract(content, size):
    content1, have_heading, is_table = '', 0, 0
    if 'group' in content:
        fast_obj = FastDfsBase(FastDfsConfig.host, FastDfsConfig.port)
        content_buffer = fast_obj.download_buffer(content)
        content_bytes = BytesIO(content_buffer)
        document = Document(content_bytes)
        content = ''
        for paragraph in document.paragraphs:
            text = paragraph.text.replace(" ", "").replace("\n", "")
            if text == '$$$':
                is_table = 1
            elif text == '$$$$':
                is_table = 0
            if text and not have_heading and paragraph.style.name.startswith('Heading'):
                have_heading = 1
            if text and have_heading and not is_table and paragraph.style.name == 'Normal':
                content1 += text+'。'
            if text and not content1:
                content += text+'，'
    if content1:
        content = content1
    mod = FastTextRank4Sentence(use_w2v=False, tol=0.0001)
    result = mod.summarize(content, size)
    result = [str(i) for i in result]
    result = ''.join(result)
    return result
