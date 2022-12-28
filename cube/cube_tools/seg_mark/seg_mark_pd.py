import re
from io import BytesIO
from docx import Document
from config import FastDfsConfig
from cube.database.fast_dfs.dfs_base_func import FastDfsBase
from cube.utils.para import special_split, word_split, type_code_split


class SegMarkPD(object):
    """标注数据
    """
    @staticmethod
    def judge_is_para_sentence(sentence):
        """判断是否是参数单独占一小句
        :return:
        """
        sentence_words = [i.replace(special_split, '') for i in sentence.split(word_split) if i]
        if 'pp' in sentence and (re.search(r'[(].*[)]\./pd', sentence) or 'pd' not in sentence):
            if 2 <= len(sentence_words) <= 3:
                if sentence_words[-1].split(type_code_split)[-1] == 'pp' or\
                        sentence_words[-2].split(type_code_split)[-1] == 'pp':
                    return True
            elif len(sentence_words) == 1:
                if sentence_words[-1].split(type_code_split)[-1] == 'pp':
                    return True
        return False

    def paragraph_seg_mark_pd(self, paragraph):
        """段落标注数据
           参数单独占一小句，而且下一句中没有参数，下一句为数据
           参数在中间的到结尾为数据
        :param paragraph:
        :return:
        """
        pattern = re.compile(r'[。？！；]\./(fh|jh)')
        pattern1 = re.compile(r'\./fh')
        pattern2 = re.compile(r'pp.{0,2}\.\|\|.{1,2}\./a_')
        for jh_sentence in re.split(pattern, paragraph):
            pd_str, pre_sentence_is_para = type_code_split + 'pd' + word_split, 0  # 前一小句是参数
            for sentence in re.split(pattern1, jh_sentence):
                # 结尾是否是冒号
                is_mao = 0
                if re.match(r'.*[,，:：]$', sentence):
                    if sentence and sentence[-1] in [':', '：']:
                        is_mao = 1
                    sentence = sentence[:-1]
                if sentence in [word_split, 'jh', 'fh', '']:
                    continue
                # 如果参数单独占一小句
                if self.judge_is_para_sentence(sentence) or is_mao:
                    pre_sentence_is_para = 2 if is_mao else 1
                    continue
                # 如果上一小句是参数，而且当前句不是参数;或上一句以冒号结尾
                if (pre_sentence_is_para == 1 and 'pp' not in sentence) or pre_sentence_is_para == 2:
                    new_sentence = re.sub(r'\./..', '', sentence.replace(special_split, ''))
                    new_sentence = word_split+new_sentence.replace(word_split, '') + pd_str
                    paragraph = paragraph.replace(sentence, new_sentence)
                    pre_sentence_is_para = 0
                    continue
                # 如果有pp+a_的情况
                pd_sentence = None
                if re.search(pattern2, sentence):
                    pd_sentence = re.split(pattern2, sentence)[-1]
                # 如果一句话里有一个pp
                # elif 'pp' in sentence and sentence.count('pp') == 1:
                #     pd_sentence = sentence.split('pp')[-1]
                if pd_sentence:
                    new_pd_sentence = re.sub(r'\./..|\.%', '', pd_sentence.replace(special_split, ''))
                    if new_pd_sentence == word_split:
                        continue
                    new_pd_sentence = word_split+new_pd_sentence.replace(word_split, '') + pd_str
                    new_sentence = sentence.replace(pd_sentence, new_pd_sentence)
                    paragraph = paragraph.replace(sentence, new_sentence)
                pre_sentence_is_para = 0
        paragraph = self.handle_pd_combine(paragraph)
        return paragraph

    @staticmethod
    def table_seg_mark_pd(paragraph):
        """表格标识
        :param paragraph:
        :return:
        """
        pattern = re.compile(r"--.*?/=")
        pd_str_list = re.findall(pattern, paragraph)
        for pd_str in pd_str_list:
            new_pd_str = pd_str.replace(special_split, '').replace(word_split, '')
            new_pd_str = re.sub(r'\./..', '', new_pd_str)
            new_pd_str = new_pd_str.replace('/=', './pd')
            new_pd_str = new_pd_str.replace('--，', '--，./fh.||')
            paragraph = paragraph.replace(pd_str, new_pd_str)
        paragraph = paragraph.replace('--', '--./pp.||')
        # print(paragraph)
        return paragraph

    @staticmethod
    def handle_pd_combine(text):
        """合并数据
        """
        pre_min_word, pre_type_code = '', ''
        new_words, text_split = [], [i for i in text.split(word_split)]
        text_len = len(text_split)
        for index, word in enumerate(text_split):
            min_word_split = word.split(type_code_split)
            min_word, type_code = min_word_split[0], min_word_split[-1]
            # 紧挨的pd、t_合并
            if pre_type_code in ['pd', 't_'] and type_code in ['pd', 't_']:
                new_words.pop()
                word, min_word = pre_min_word + word, pre_min_word + min_word
                new_words.append(word)
            elif pre_type_code in ['l_'] and type_code in ['pd']:
                new_words.pop()
                word, min_word = pre_min_word + word, pre_min_word + min_word
                new_words.append(word)
            # 一个字的没有词性的字和pd、t_合并
            elif len(pre_min_word) == 1 and pre_min_word == pre_type_code and type_code in ['pd', 't_']:
                new_words.pop()
                word, min_word = pre_min_word + word, pre_min_word + min_word
                new_words.append(word)
            # a_的前后都是pd或t_
            elif index < text_len-1 and type_code == 'a_' and pre_type_code in ['pd', 't_'] \
                    and text_split[index+1].split(type_code_split)[-1] in ['pd', 't_']:
                new_words.pop()
                min_word = pre_min_word + min_word
                word, type_code = min_word+'./pd', 'pd'
                new_words.append(word)
            else:
                new_words.append(word)
            pre_min_word, pre_type_code = min_word, type_code
        return word_split.join(new_words)

    def docx_seg_mark_pd(self, mark_file):
        """mark文档标注数据
        :return: 保存标注文件
        """
        suffix = 'docx'
        fast_obj = FastDfsBase(FastDfsConfig.host, FastDfsConfig.port)
        content_buffer = fast_obj.download_buffer(mark_file)
        content = BytesIO(content_buffer)
        document = Document(content)
        # document = Document(mark_file)
        for paragraph in document.paragraphs:
            style_name = paragraph.style.name
            text = paragraph.text.replace(" ", "").replace("\n", "")
            if 'Heading' in style_name or 'Title' in style_name:
                cx_text = self.handle_pd_combine(text)
                paragraph.text = cx_text
                continue
            if '--' in text and '/=' in text:
                text = text.replace('--./fh.||', '--').replace('/=./pd.||', '/=')
                text = re.sub(r'[(（《].*?[）》)]\./pd|[(（《].*?[）》)]', '', text)
                cx_text = self.table_seg_mark_pd(text)
            else:
                text = re.sub(r'[(（《].*?[）》)]\./pd', '', text)
                cx_text = self.paragraph_seg_mark_pd(text)
            paragraph.text = cx_text
        # document.save('4565.docx')
        output = BytesIO()
        document.save(output)
        output.seek(0)
        save_bytes = output.getvalue()
        remote_file_id = fast_obj.upload_buffer(save_bytes, suffix)
        return remote_file_id


if __name__ == '__main__':
    mark_file = r'C:\Users\huzhe\Desktop\草4-平19井完井地质总结报告_test15_知识点标注.docx'
    seg_obj = SegMarkPD()
    a = '东区./l_.||15-23./pd.||'
    b = seg_obj.paragraph_seg_mark_pd(a)
    print(b)
