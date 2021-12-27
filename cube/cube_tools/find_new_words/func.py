import re

import docx


class NewWordsBaseFunc(object):
    @staticmethod
    def get_docx_chinese_list(filename):
        """
        输入文件名，得到文件列表
        :param filename:
        :return:
        """
        res_str = ''
        document = docx.Document(filename)
        for paragraph in document.paragraphs:
            res_str += paragraph.text
        res_list = re.compile('[\u4e00-\u9fff]+').findall(res_str)
        return res_list

    @staticmethod
    def words_to_str(word_list):
        """输入列表  得到完整字  后期记录频次使用
        :param word_list:
        :return:
        """
        words_str = ''
        for i in word_list:
            words_str += i
            # 返回完整字符串
        return words_str

    @staticmethod
    def chinese_list_to_words(word_list):
        """汉字句子 拆为 所有有可能的 词
        """
        all_words_set = set()
        for j in word_list:
            for k in (range(1, len(j) + 1)):
                for h in range(len(j)):
                    if h > len(j) - k:
                        break
                    res = j[h:h + k]
                    # 返回集合
                    all_words_set.add((res))
        return all_words_set

    @staticmethod
    def get_single_word_set(words_str):
        """单个字集合
        :param words_str:
        :return:
        """
        single_word_set = set()
        for i in words_str:
            single_word_set.add(i)
        return single_word_set

    @staticmethod
    def get_occurrence_frequency(special_words_set, special_str):
        """集合放入字典{k:word ,v:times}
        :param special_words_set:
        :param special_str:
        :return:
        """
        my_dict = {}
        for i in special_words_set:
            if len(i) > 9:
                continue
            times = special_str.count(i)
            my_dict[i] = times
        return my_dict
