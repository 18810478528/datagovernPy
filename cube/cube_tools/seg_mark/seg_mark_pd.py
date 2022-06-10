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
        if 'pp' in sentence and (re.search(r'[(].*[)]\.\/pd', sentence) or 'pd' not in sentence):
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
        pattern = re.compile(r'[，。？！；：]\./(fh|jh)')
        pd_str = type_code_split+'pd'+word_split
        pre_sentence_is_para = 0   # 前一小句是参数
        for sentence in re.split(pattern, paragraph):
            if sentence in [word_split, 'jh', 'fh']:
                continue
            # 如果参数单独占一小句
            if self.judge_is_para_sentence(sentence):
                pre_sentence_is_para = 1
                continue
            # 如果上一小句是参数，而且当前句不是参数
            if pre_sentence_is_para == 1 and 'pp' not in sentence:
                new_sentence = re.sub(r'\./..', '', sentence.replace(special_split, ''))
                new_sentence = word_split+new_sentence.replace(word_split, '') + pd_str
                paragraph = paragraph.replace(sentence, new_sentence)
                pre_sentence_is_para = 0
                continue
            # 如果一句话里有一个pp
            if 'pp' in sentence and sentence.count('pp') == 1:
                pd_sentence = sentence.split('pp')[-1]
                new_pd_sentence = re.sub(r'\./..', '', pd_sentence.replace(special_split, ''))
                if new_pd_sentence == word_split:
                    continue
                new_pd_sentence = word_split+new_pd_sentence.replace(word_split, '') + pd_str
                new_sentence = sentence.replace(pd_sentence, new_pd_sentence)
                paragraph = paragraph.replace(sentence, new_sentence)
            pre_sentence_is_para = 0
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
            if 'Heading' in style_name or 'Title' in style_name:
                continue
            text = paragraph.text.replace(" ", "").replace("\n", "")
            if '--' in text and '/=' in text:
                text = text.replace('--./fh.||', '--').replace('/=./pd.||', '/=')
                text = re.sub(r'[(（《].*?[）》)]\./pd|[(（《].*?[）》)]', '', text)
                cx_text = self.table_seg_mark_pd(text)
            else:
                text = re.sub(r'[(（《].*?[）》)]\./pd', '', text)
                cx_text = self.paragraph_seg_mark_pd(text)
                # paragraph.text = cx_text
                # 解决参数独占一小句问题
                if ':' or '：' in cx_text and './pp' not in cx_text and './t_' not in cx_text:
                    my_list = []
                    my_str = ''
                    cx_sp = cx_text.split('||')
                    for sp in cx_sp:
                        sp_2 = sp.split('./')[0]
                        my_list.append(sp_2)
                    cx_text = ''.join(my_list)
                    cx_text = cx_text.replace(':', './pp.||').replace('，', './pd.||，./fh.||')
            paragraph.text = cx_text
            # paragraph.text = self.fix_date(paragraph.text)
            if self.fix_date(paragraph.text):
                paragraph.text = self.fix_date(paragraph.text)
            else:
                paragraph.text = cx_text
            # print(paragraph.text)
        output = BytesIO()
        # document.save('4565.docx')
        document.save(output)
        output.seek(0)
        save_bytes = output.getvalue()
        remote_file_id = fast_obj.upload_buffer(save_bytes, suffix)
        return remote_file_id

    def fix_date(self, text):
        """
        :param text:
        :return:
        """
        # 非贪婪模式匹配
        pattern = re.compile(r'../pd.\|\|../t_.\|\|')
        matches = pattern.findall(text)
        pattern_ = re.compile(r"./t_.*?./pd")
        res = ''
        # 针对匹配结果进行替换
        if matches:
            for item in matches:
                new_res = item.replace('./t_', '').replace('.||', '').replace('./pd', '')
                if item in matches[-1]:
                    new_res = new_res + item[-7:]
                res = text.replace(item, new_res, 1)
                text = res.replace(item, new_res, 1)
            # print(res)
            matches_ = pattern_.findall(res)
            # 特殊情况替换处理
            if matches_:
                # res = te
                for item in matches_:
                    if './' not in item.replace('./pd', '').replace('./t_', ''):
                        item_res = item.replace('./t_', '').replace('.||', '')
                        res = res.replace(item, item_res)
                # print(res)
                return res
            else:
                # print(res)
                return res
        # 两个挨着的pd情况处理
        pattern__ = re.compile(r"./pd.*?./pd")
        matches__ = pattern__.findall(text)
        # 特殊情况替换处理
        if matches__:
            # print(matches__)
            res = text
            for item in matches__:
                if './' not in item.replace('./pd', ''):
                    item_res = item.replace('./pd', '').replace('.||', '') + item[-4:]
                    res = res.replace(item, item_res)
            # print(res)
            return res


if __name__ == '__main__':
    mark_file = '123.docx'
    seg_obj = SegMarkPD()
    seg_obj.docx_seg_mark_pd(mark_file)
