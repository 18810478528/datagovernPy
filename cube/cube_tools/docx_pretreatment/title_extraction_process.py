import os
import re

from docx import Document as Doc
from docx.document import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.shared import Emu


class TitleExtraction(object):
    __doc__ = "word/txt 标题抽取并加工处理"

    def __init__(self, in_file_path):
        # 输入文件路径
        self.in_file_path = in_file_path
        self.doc_obj = None
        self.content_position = None

    def preprocessing(self):
        """
        前处理
        :return:
        """
        if not os.path.isfile(self.in_file_path):
            raise Exception(f"{self.in_file_path}:文件不存在或不是文件")

    def file_type_discern(self):
        """
        输入文件类型辨别
        :return:
        """
        if self.in_file_path.endswith(".doc") or self.in_file_path.endswith(".docx"):
            return 0
        elif self.in_file_path.endswith(".txt"):
            return 1
        else:
            raise Exception("文件类型不正确")

    def doc_content_title_extract(self):
        """
        word 根据文档目录抽取标题
        :return:
        """
        self.doc_obj: Document

        content_title_list = []
        content_position_list = []

        is_content = 0
        # 正则
        pattern = re.compile(r"^[\u4e00-\u9fa5|\d]、[\u4e00-\u9fa5|\-\w|（|）|(|)|\t]*[…|\t]*.*\d$")

        # 遍历判断是否存住目录
        for position, paragraph in enumerate(self.doc_obj.paragraphs):
            text = paragraph.text
            # 判断存不存在目录
            if not is_content and ("".join(text.split()) == "目录" or "".join(text.split()) == "目次"):
                is_content = 1
                self.content_position = position
                continue
            # 有标题并且当前段落有数据
            if is_content and text:
                if not pattern.search(text):
                    continue
                title = re.findall(r"^[\u4e00-\u9fa5|\d]、([\u4e00-\u9fa5|\-\w|（|）|(|)|\t]*)[…|\t]*.*\d$", text)
                if title:
                    content_title_list.append(title[0])
                    content_position_list.append(position)

        # 根据目录修改样式
        for position, paragraph in enumerate(self.doc_obj.paragraphs):
            if position in content_position_list:
                continue
            text = paragraph.text
            for content_title in content_title_list:
                if text.find(content_title) != -1:
                    try:
                        paragraph.style = "Heading 1"
                    except:
                        paragraph.style = self.doc_obj.styles.add_style(name="Heading 1",
                                                                        style_type=WD_STYLE_TYPE.PARAGRAPH,
                                                                        builtin=True)
                    break

    def doc_title_format_extract(self):
        """
        word根据文档标题格式抽取
        :return:
        """
        self.doc_obj: Document

        latest_heading = 0  # 层级
        record = ['1']  # 记录结构
        # 遍历段落
        for position, paragraph in enumerate(self.doc_obj.paragraphs):

            if paragraph.style.name[:7] == 'Heading':
                this_heading = int(paragraph.style.name[-1])

                if this_heading == 1 and latest_heading == 0:
                    heading = record[0]
                else:
                    if this_heading > latest_heading:
                        record.append('1')
                    elif this_heading == latest_heading:
                        record[-1] = str(int(record[-1]) + 1)
                    else:
                        record[this_heading - 1] = str(int(record[this_heading - 1]) + 1)
                        record[this_heading:] = []
                    heading = '.'.join(record)
                latest_heading = this_heading

                print(heading, paragraph.text, position, sep='   ')

    def doc_child_title_extract(self):
        """
        子级标题抽取
        :return:
        """

        title_position = None
        self.doc_obj: Document
        font_style_list = []

        # pattern = re.compile(r'^[\u4e00-\u9fa5|\d]、[\u4e00-\u9fa5|\-\w|（|）|(|)|\t]*')
        # 遍历段落
        for position, paragraph in enumerate(self.doc_obj.paragraphs):
            if not paragraph.text and len(paragraph.text) > 35:
                continue
            if paragraph.style.name[:7] == 'Heading' or paragraph.style.name[:5] == 'Title':
                continue
            for r in paragraph.runs:
                if not r.font.size:
                    continue
                font_style_list.append({
                    "position": position,
                    "size": Emu(r.font.size).pt,
                    "bold": r.font.bold,
                    "italic": r.font.italic,
                    "left_indent": paragraph.paragraph_format.left_indent
                })
                break
        font_style_list = sorted(font_style_list, key=lambda x: x['size'], reverse=True)
        if font_style_list:
            min_font_size = font_style_list[-1]["size"]
            max_font_size = font_style_list[0]["size"]
        else:
            min_font_size = 1
            max_font_size = 2

        # 字体大小一样
        if min_font_size == max_font_size:
            for position, paragraph in enumerate(self.doc_obj.paragraphs):
                if not paragraph.text and len(paragraph.text) > 35:

                    # 添加Title
                    if re.search(r"^(?![\u4e00-\u9fa5|\d]、)[\u4e00-\u9fa5| |\t|\w|-]*(?<![\?\:,\./;’，。、‘：“《》？~！])$",
                                 paragraph.text):
                        try:
                            paragraph.style = "Title"
                        except:
                            paragraph.style = self.doc_obj.styles.add_style(name="Title",
                                                                            style_type=WD_STYLE_TYPE.PARAGRAPH,
                                                                            builtin=True)
                        title_position = position
                    # 判断当前段落位置是不是在目录上
                    if self.content_position is not None and self.content_position < position:
                        continue
                    # 添加Heading 1
                    if re.search(r"^([\u4e00-\u9fa5|\d]、)[\u4e00-\u9fa5| |\t|\w|-]*(?<![\?\:,\./;’，。、‘“《》？~！])$",
                                 paragraph.text):

                        if title_position is not None:
                            try:
                                paragraph.style = "Heading 1"
                            except:
                                paragraph.style = self.doc_obj.styles.add_style(name="Heading 1",
                                                                                style_type=WD_STYLE_TYPE.PARAGRAPH,
                                                                                builtin=True)

            return

        for font_style in font_style_list:
            size = font_style["size"]
            position = font_style["position"]
            paragraph = self.doc_obj.paragraphs[position]
            if not paragraph.text:
                continue
            if size <= min_font_size:
                continue
            # 最大标题判断
            if size >= max_font_size:
                # 添加Title
                if re.search(r"^(?![\u4e00-\u9fa5|\d]、)[\u4e00-\u9fa5|\w|-]*", paragraph.text):
                    if title_position is None or title_position > position:
                        try:
                            paragraph.style = "Title"
                        except:
                            paragraph.style = self.doc_obj.styles.add_style(name="Title",
                                                                            style_type=WD_STYLE_TYPE.PARAGRAPH,
                                                                            builtin=True)
                        title_position = position
                continue

            if max_font_size > size > min_font_size:

                # 判断当前段落位置是不是在目录上
                if self.content_position is not None and self.content_position > position:
                    continue

                # 添加Heading 1
                if re.search(r"[\u4e00-\u9fa5|\w|-]*(?<![\?\:,\./;’，。、‘“《》？~！])$", paragraph.text):
                    if title_position is not None and title_position < position:
                        try:
                            paragraph.style = "Heading 1"
                        except:
                            paragraph.style = self.doc_obj.styles.add_style(name="Heading 1",
                                                                            style_type=WD_STYLE_TYPE.PARAGRAPH,
                                                                            builtin=True)

    def working_with_doc_content(self):
        """
        处理doc文档内容
        :param doc_obj:
        :return:
        """
        self.doc_obj: Document

        # 根据文档目录抽取标题
        self.doc_content_title_extract()

        # 根据文档标题格式抽取
        # self.doc_title_format_extract()

        # 根据字体样式抽取标题
        self.doc_child_title_extract()

        # self.doc_obj.save(f"{os.path.splitext(self.in_file_path)[0]}_out.docx")

    def extract_process(self):
        """
        入口 提取并处理
        :return:
        """
        try:
            # 前处理
            self.preprocessing()

            if self.file_type_discern():
                # txt
                pass
            else:
                self.doc_obj: Document = Doc(docx=self.in_file_path)
                self.working_with_doc_content()

        except Exception as e:
            print({"returnFlg": 1, "returnStr": str(e)})


if __name__ == '__main__':
    in_file_path = "/Users/liwenru/Downloads/完井地质总结报告--docx/垦92-斜45井完井地质总结报告_out.docx"
    t_extra = TitleExtraction(in_file_path=in_file_path)
    t_extra.extract_process()
