# coding:utf-8

from io import BytesIO

from FastTextRank.FastTextRank4Sentence import FastTextRank4Sentence
from docx import Document

from config import FastDfsConfig
from cube.database.fast_dfs.dfs_base_func import FastDfsBase


class ExtractAbstract(object):
    """抽取文本摘要
    """
    @staticmethod
    def chinese_abstract(content, size, all_text):
        """中文摘要
        """
        normal_content, have_heading, is_table, all_text_list = [], 0, 0, []
        result_data = {'abstract': '', 'file_text': ''}
        # 如果是fast地址
        # if 'group' in content:
        if 1==1:
            # 获取文件
            # fast_obj = FastDfsBase(FastDfsConfig.host, FastDfsConfig.port)
            # content_buffer = fast_obj.download_buffer(content)
            # content_bytes = BytesIO(content_buffer)
            # document = Document(content_bytes)
            document = Document(content)
            # 获取正文
            content = []
            for paragraph in document.paragraphs:
                text = paragraph.text.replace(" ", "").replace("\n", "")
                if all_text:
                    all_text_list.append(text)
                # 是否是表格或标题
                if text == '$$$':
                    is_table = 1
                    continue
                elif text == '$$$$':
                    is_table = 0
                    continue
                if text and not have_heading and paragraph.style.name.startswith('Heading'):
                    have_heading = 1
                # 有标题而且不是表格的正文
                if text and have_heading and not is_table and paragraph.style.name == 'Normal' and len(text) > 100:
                    normal_content.append(text)
                # 为了解决没有标题的文章
                if text and not normal_content and ('/=' not in text and '\t' not in text):
                    content.append(text)
        # 正文
        if normal_content:
            content = '。'.join(normal_content)
        else:
            content = '，'.join(content)
        # 调用摘要算法
        mod = FastTextRank4Sentence(use_w2v=False, tol=0.0001)
        try:
            result = mod.summarize(content, size)
        except Exception:
            abstract = content
        else:
            result = [str(i) for i in result]
            abstract = ''.join(result)
        if len(abstract) > 2 and abstract.startswith('，'):
            abstract = abstract[1:]
        if abstract and len(abstract) > 241:
            abstract = abstract[:240] + '......'
        result_data['abstract'] = abstract
        # 如果需要正文
        if all_text:
            result_data['file_text'] = ','.join(all_text_list).replace('/=', '').replace('--', '')
        return result_data


if __name__ == '__main__':
    a = r'C:\Users\huzhe\Desktop\高42-更6_高42-更6_数据预处理.docx'
    abstract_obj = ExtractAbstract()
    res = abstract_obj.chinese_abstract(a, 3, 1)
    print(res)
    for k, v in res.items():
        print('=============================')
        print(v)
