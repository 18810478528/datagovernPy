#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from cube.database.mongo.base_func import MongoDBOP


# 输入两篇文章,将无用词拿掉
class Screening(object):
    def __init__(self, first_file_path, second_file_path, general_file_path):
        # 专业文章  石油
        self.first_file_path = first_file_path
        # 另外一个专业文章   医疗
        self.second_file_path = second_file_path
        # 通用文章
        self.general_file_path = general_file_path
        # mongo
        self.mongo_obj = MongoDBOP()

    @staticmethod
    def find_new_words():
        return 'new_words'


# if __name__ == '__main__':
#     handler = Screening()
#     #handler.upload_file()
#     #handler.download()
#     handler.find_new_words()

