# 词重度计算
from docx import Document

from cube.utils.base_func1 import get_score
from cube.utils.para import word_split, type_code_split, special_split


class ScoreConversion(object):
    """重度转换，将词性文档转换为重度文档
    """
    def __init__(self):
        self.file_special_words_dict = {}

    def mark_to_score(self, text):
        """标注转为重度，顺便记录本文有哪些专用词
        :param text: 标注文本
        :return: 重度标注文本
        """
        new_words = []
        words = text.split(word_split)
        for word in words:
            # 如果没有词性，过
            if type_code_split not in word:
                new_words.append(word)
                continue
            # 获取词性、重度、专用
            is_special = 0
            if special_split in word[-3:]:
                word = word.replace(special_split, '')
                is_special = 1
            score = get_score.get_word_score1(word)
            new_word = word[0:-2] + str(score)
            new_words.append(new_word)
            # 记录文章专用词
            if is_special:
                self.file_special_words_dict[new_word] = 1
        new_text = word_split.join(new_words)
        return new_text

    def word_score_file(self, raw_file, save_file):
        """
        huzhe: word文档重度计算
        :param raw_file: 多重标注文档
        :param save_file: 重度文档
        :return: 保存结果文件
        """
        document = Document(raw_file)
        for paragraph in document.paragraphs:
            text = paragraph.text.replace(" ", "").replace("\n", "")
            score_text = self.mark_to_score(text)
            paragraph.text = score_text
        document.save(save_file)
        # 构建本体中用，暂时注掉
        # words_dict_obj = WordsDictOP()
        # words_dict_obj.write_word_dict(self.file_special_words_dict, 'file_special_words_dict.json')


if __name__ == "__main__":

    raw_path = '../../res/mark/'
    raw_filename = '新冠标注.docx'
    res_path = '../../res/mark/'
    res_filename = '新冠标注_score.docx'
    score_obj = ScoreConversion()
    score_obj.word_score_file(raw_path+raw_filename, res_path+res_filename)
