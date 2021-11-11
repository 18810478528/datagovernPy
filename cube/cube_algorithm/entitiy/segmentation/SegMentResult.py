#!/usr/bin/env python
# encoding: utf-8
# @Time    : 2021/6/9 13:34
# @Author  : lxx
# @File    : SegMentResult.py
# @Software: PyCharm

class SegMentResult():

    def __init__(self, text_segment_list, all_ner_list, new_words_map):
        self.text_segment_list = text_segment_list
        self.all_ner_list = all_ner_list
        self.new_words_map = new_words_map

