import re

from cube.utils.para import type_code_split, word_split, combine_split


class FourSignBaseFunc(object):
    @staticmethod
    def get_para_pp(sentence):
        """获取句子pp
        """
        words, match_list, pp_list = sentence.split(word_split), [], []
        for word in words:
            if '--' in word:
                continue
            if "pp" in word or "t_" in word:
                if combine_split in word:
                    match_list.append([word.split(type_code_split)[0]])
                else:
                    pp_list.append(word.split(type_code_split)[0])
                    match_list.append(pp_list)
                pp_list = []
            else:
                pp_list.append(word)
                if len(pp_list) == 3:
                    pp_list = []
        return match_list

    @staticmethod
    def remove_punctuation(text):
        """
        去除字符串标点符号
        """
        punctuation = '!,;:?"\'、，；./+_|opdbmsfh%j【】c'
        text = re.sub(r'[{}]+'.format(punctuation), '', text)
        return text.strip()
