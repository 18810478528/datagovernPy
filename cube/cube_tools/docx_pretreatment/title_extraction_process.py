import os
import re
from collections import Counter

from docx import Document as Doc
from docx.enum.style import WD_STYLE_TYPE
from docx.shared import Emu

from cube.utils.re_expression import pattern1


class TitleExtraction(object):
    __doc__ = "word/txt 标题抽取并加工处理"

    def __init__(self, in_file_path):
        # 输入文件路径
        self.in_file_path = in_file_path
        self.doc_obj = None
        self.content_position = None
        self.font_size_dict = {}

    def get_font_style_list(self):
        """记录样式
        """
        font_style_list, normal_font_size = [], []
        have_title, have_heading, normal_size = 0, 0, 0
        # 遍历段落
        for position, paragraph in enumerate(self.doc_obj.paragraphs):
            text, style_name = paragraph.text, paragraph.style.name
            # 记录有无标题格式
            if 'Heading' in style_name:
                have_heading = 1
            if 'Title' in style_name:
                have_title = 1
            if have_title and have_heading:
                return [], have_title, have_heading
            # 记录目录位置
            if text.replace(' ', '') == '目录':
                self.content_position = position
                # 如果有目录，只留下字体最大的
                if font_style_list:
                    font_style_list = [sorted(font_style_list, key=lambda x: x['size'], reverse=True)[0]]
                continue
            # 记录正文样式
            if style_name == 'Normal' and ('，' in text or '。' in text):
                font_size = paragraph.style.font.size
                normal_font_size.append(Emu(font_size).pt)
            # 记录可能成为标题的样式
            if not text or len(text) >= 30:
                continue
            for r in paragraph.runs:
                if not r.font.size:
                    continue
                font_style_list.append({
                    "text": text,
                    "position": position,
                    "size": Emu(r.font.size).pt,
                    "bold": r.font.bold,
                    "italic": r.font.italic,
                    "left_indent": paragraph.paragraph_format.left_indent
                })
                break
        # 正文样式和标题样式
        if normal_font_size:
            normal_size = Counter(normal_font_size).most_common(1)[0][0]
        font_style_list = sorted(font_style_list, key=lambda x: x['size'], reverse=True)
        return font_style_list, have_title, have_heading, normal_size

    def add_title_style(self, text, paragraph, have_title):
        """添加title
        """
        if have_title:
            return 1
        if re.search(r"^(?![\u4e00-\u9fa5|\d]、)[\u4e00-\u9fa5| |\t|\w|-].*(?<![\?\:,\./;’，。、‘：“《》？~！])$", text):
            if len([i for i in re.split(pattern1, text.strip()) if i]) > 1:
                return 0
            try:
                paragraph.style = "Title"
            except:
                paragraph.style = self.doc_obj.styles.add_style(name="Title",
                                                                style_type=WD_STYLE_TYPE.PARAGRAPH,
                                                                builtin=True)
            return 1
        return 0

    def add_heading_style(self, paragraph, text, title_position, font_size):
        """添加heading
        """
        if re.search(r"^([\u4e00-\u9fa5|\d]、)[\u4e00-\u9fa5| |\t|\w|-].*(?<![\?,\./;’，。、‘“《》？~！])$", text):
            if len([i for i in re.split(pattern1, text.strip()) if i]) > 1:
                return
            if title_position is not None:
                level = self.font_size_dict.get(font_size, None)
                if level is None:
                    level = 1
                try:
                    paragraph.style = "Heading %d" % level
                except:
                    paragraph.style = self.doc_obj.styles.add_style(name="Heading %d" % level,
                                                                    style_type=WD_STYLE_TYPE.PARAGRAPH,
                                                                    builtin=True)

    def doc_child_title_extract(self):
        """
        子级标题抽取
        :return:
        """

        title_position = None
        font_style_list, have_title, have_heading, normal_size = self.get_font_style_list()
        if have_title and have_heading:
            return
        if font_style_list:
            max_font_size = font_style_list[0]["size"]
        else:
            max_font_size = 1
        # 如果只有一种字体
        if normal_size == max_font_size:
            for position, paragraph in enumerate(self.doc_obj.paragraphs):
                text = paragraph.text
                if not text and len(text) >= 30:
                    continue
                # 添加Title
                have_title = self.add_title_style(text, paragraph, have_title)
                if have_title:
                    title_position = position
                # 判断当前段落位置是不是在目录上
                if self.content_position is not None and self.content_position < position:
                    continue
                # 添加Heading 1
                self.add_heading_style(paragraph, text, title_position, max_font_size)
            return
        # 根据字体判断等级
        level = 0
        for font_style in font_style_list:
            # 记录字体大小对应等级
            size = font_style["size"]
            if size and self.font_size_dict.get(size, None) is None:
                level += 1
                self.font_size_dict[size] = level
            position = font_style["position"]
            paragraph = self.doc_obj.paragraphs[position]
            text = paragraph.text
            # 最大标题判断
            if size >= max_font_size:
                # 添加Title
                is_title = self.add_title_style(text, paragraph, have_title)
                if is_title:
                    title_position = position
            elif max_font_size > size >= normal_size:
                # 判断当前段落位置是不是在目录上
                if self.content_position and self.content_position > position:
                    continue
                self.add_heading_style(paragraph, text, title_position, size)

    def working_with_doc_content(self):
        """
        处理doc文档内容
        :return:
        """
        # 根据字体样式抽取标题
        self.doc_child_title_extract()
        # self.doc_obj.save('test.docx')

    def extract_process(self):
        """
        入口 提取并处理
        :return:
        """
        self.doc_obj = Doc(docx=self.in_file_path)
        self.working_with_doc_content()


if __name__ == '__main__':
    # in_file_path = r"C:\Users\huzhe\Desktop\abc.docx"
    # t_extra = TitleExtraction(in_file_path=in_file_path)
    # t_extra.extract_process()
    a = Doc('test.docx')
    for i in a.paragraphs:
        if i.text:
            print(i.text)
            print(i.style.name)
