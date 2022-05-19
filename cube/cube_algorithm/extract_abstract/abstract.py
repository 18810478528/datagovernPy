# coding:utf-8
from __future__ import absolute_import
from __future__ import division, print_function, unicode_literals
from FastTextRank.FastTextRank4Sentence import FastTextRank4Sentence


def chinese_abstract(content, size):
    mod = FastTextRank4Sentence(use_w2v=False, tol=0.0001)
    result = mod.summarize(content, size)
    result = [str(i) for i in result]
    result = ''.join(result)
    return result
