#!/usr/bin/env python
# encoding: utf-8
# @Time    : 2021/6/4 14:54
# @Author  : lxx
# @File    : DocxResult.py
# @Software: PyCharm

#篇章返回结构
class DocxResult():

    def __init__(self,docx_title, chapter_content_list):
        self.docx_title = docx_title
        self.chapter_content_list = chapter_content_list

#章节返回结果
class ChapterResult():

    def __init__(self, chapter_title, paragraph_content_list):
        self.chapter_title = chapter_title
        self.paragraph_content_list = paragraph_content_list

#章节返回结果
class ChapterResultHierarchy():

    def __init__(self, text_id, chapter_id, parent_chapter_id, chapter_title,  paragraph_content_list):
        self.text_id = text_id
        self.chapter_id = chapter_id
        self.parent_chapter_id = parent_chapter_id
        self.chapter_title = chapter_title
        self.paragraph_content_list = paragraph_content_list


#段落返回结果
class ParaGraphResult():

    def __init__(self, paragraph_title, paragraph, sentences_list):
        self.paragraph_title = paragraph_title
        self.paragraph = paragraph
        self.sentences = sentences_list


#段落返回结果
class ParaGraphResultHierarchy():

    def __init__(self, chapter_id,paragraph_id, paragraph_name, paragraph_content):
        self.chapter_id = chapter_id
        self.paragraph_id = paragraph_id
        self.paragraph_name = paragraph_name
        self.paragraph_content = paragraph_content

