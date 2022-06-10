import pandas as pd
from docx import Document

from cube.cube_tools.seg_mark.seg_mark import COSegMarkDG


class TemporaryTools(object):
    """临时工具
    """
    @staticmethod
    def handle_dict_file(dict_path, res_path):
        """ 从组合词中找基础词
        :param dict_path:
        :return:
        """
        seg_obj = COSegMarkDG('find_word')
        data = pd.read_excel(dict_path, sheet_name='Sheet3')
        for index, row in data.iterrows():
            concept_val = row['concept']
            seg_mark_dict = seg_obj.seg_mark(concept_val, concept_val)
            word_keys = seg_mark_dict.keys()
            seg_len = len(word_keys)
            new_val = ''.join(word_keys)
            if seg_len == 1:
                data.loc[index, 'shai'] = 'a'
            if len(concept_val) > len(new_val):
                data.loc[index, 'shai'] = 'a'
                data.loc[index, 'abc'] = '.'.join(word_keys)

        data.to_excel(res_path, index=False, encoding='utf_8_sig')
        # words_none = list(set(seg_obj.words_none))
        # with open(r'C:\Users\huzhe\Downloads\words_none.txt', 'w') as f:
        #     f.write(''.join(words_none))

    @staticmethod
    def extract_docx_table_content(file_path, res_path):
        """提取文档表格
        :param file_path:
        :param res_path:
        :return:
        """
        document = Document(file_path)
        tables = document.tables
        content_list = []
        for table in tables[:]:
            for i, row in enumerate(table.rows):  # 读每行
                row_content_list = []
                try:
                    cell_list = row.cells
                except Exception as e:
                    continue
                for cell in row.cells:  # 读一行中的所有单元格
                    c = cell.text
                    if c:
                        row_content_list.append(c)
                if row_content_list:
                    content_list.append('; '.join(row_content_list))
        content = '\n'.join(content_list)
        with open(res_path, 'w', encoding='utf-8') as f:
            f.write(content)