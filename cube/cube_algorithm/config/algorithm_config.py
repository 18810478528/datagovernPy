#!/usr/bin/env python
# encoding: utf-8
# @Time    : 2021/6/16 18:05
# @Author  : lxx
# @File    : algorithm_config.py.py
# @Software: PyCharm

# 关键词加工配置
from config import BasePathConfig

KEYWORD_CONFIG = {
    'stop_words_path':  BasePathConfig.algorithm_data_dir + 'stop_words/stopword.txt',
    'bert_pretrained_model_dir': BasePathConfig.algorithm_data_dir + 'tf_bert_pretrained_model'

}
# 实体识别配置
NER_CONFIG = {
    # lstm_crf_wlf所需配置
    "lstm_crf_wlf": {
        "vocab_char_path": BasePathConfig.algorithm_data_dir + "ner_lstm_crf_wlf/vocab_char.txt",
        "vocab_word_path": BasePathConfig.algorithm_data_dir + "ner_lstm_crf_wlf/vocab_word.txt",
        "vocab_bio_path": BasePathConfig.algorithm_data_dir + "ner_lstm_crf_wlf/vocab_bio.txt",

        "CUDA_VISIBLE_DEVICES": "1"
    }
}

CLASSIFY_CONFIG = {
    "bert":{
        "max_seq_length": 128,
        "per_gpu_eval_batch_size": 8,
        "model_type": "bert",

        "CUDA_VISIBLE_DEVICES": "3"
    }
}

