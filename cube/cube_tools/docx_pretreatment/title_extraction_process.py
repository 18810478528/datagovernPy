import re
from collections import Counter

from docx import Document as Doc
from docx.enum.style import WD_STYLE_TYPE
from docx.shared import Emu

from cube.utils.base_func1 import TypeJudgment
from cube.utils.re_expression import pattern1, is_title_pattern, not_title_pattern


class TitleExtraction(object):
    __doc__ = "word/txt 标题抽取并加工处理"

    def __init__(self, in_file_path):
        # 输入文件路径
        self.in_file_path = in_file_path
        self.doc_obj = None
        self.have_catalogue = None
        self.catalogue = dict()
        self.font_size_dict = {}

    @staticmethod
    def get_font_size(paragraph):
        """获取段落字体大小
        """
        font_size = None
        for r in paragraph.runs:
            if not r.font.size:
                continue
            font_size = r.font.size
            break
        if font_size:
            pass
        else:
            font_size = paragraph.style.font.size
        res = Emu(font_size).pt if font_size else None
        return res

    def get_font_style_list(self):
        """记录样式
        """
        font_style_list, normal_font_size = [], []
        have_title, have_heading, normal_size = 0, 0, 0
        # 遍历段落
        for position, paragraph in enumerate(self.doc_obj.paragraphs):
            text, style_name = paragraph.text, paragraph.style.name
            # 记录有无标题格式
            if not have_heading and 'Heading' in style_name:
                have_heading = position
            if not have_title and 'Title' in style_name:
                have_title = position
            # 记录目录位置
            if text.replace(' ', '') in ['目录', '目次']:
                self.have_catalogue = position
                # 如果有目录，只留下字体最大的
                if font_style_list:
                    max_size = max([i['size'] for i in font_style_list if i])
                    font_style_list = [i for i in font_style_list if i['size'] == max_size]
                continue
            # 有目录，而且目录可读
            if self.have_catalogue and 'toc ' in style_name:
                catalogue_text = ''.join(re.findall(r'(?![一二三四五六七八九十])[\u4e00-\u9fa5]', text))
                if catalogue_text:
                    toc_text = text.split('\t')[0]
                    self.catalogue[toc_text] = int(style_name.split(' ')[1])
                continue
            # 记录正文样式
            font_size = self.get_font_size(paragraph)
            if font_size is None:
                continue
            if style_name == 'Normal' and ('，' in text or '。' in text):
                normal_font_size.append(font_size)
            # 记录可能成为标题的样式
            if not text or len(text.replace(' ', '')) >= 20 or TypeJudgment.is_chinese(text) == 0:
                continue
            font_style_list.append({"text": text, "position": position, "size": font_size})
        # 正文样式和标题样式
        if normal_font_size:
            normal_size = Counter(normal_font_size).most_common(1)[0][0]
        font_style_list = sorted(font_style_list, key=lambda x: x['size'], reverse=True)
        # 文档标题是不是在最开头
        if (self.have_catalogue and have_title > self.have_catalogue) or (have_title > have_heading):
            have_title, have_heading = 0, 0
        return font_style_list, have_title, have_heading, normal_size

    def add_title_style(self, text, paragraph, have_title, position):
        """添加title
        """
        # 如果已经有title，并且有目录，并且该段位置大于目录位置
        if have_title and self.have_catalogue and position > self.have_catalogue:
            return 1
        # 如果满足条件的赋为Title
        if re.search(is_title_pattern, text):
            # 如果该段可以分为几句话，或者有这种情况，不可以成为title
            if (len([i for i in re.split(pattern1, text.strip()) if i]) > 1) or (re.search(not_title_pattern, text)):
                return 0
            try:
                paragraph.style = "Title"
            except:
                paragraph.style = self.doc_obj.styles.add_style(name="Title",
                                                                style_type=WD_STYLE_TYPE.PARAGRAPH,
                                                                builtin=True)
            return 1
        return 0

    def add_heading_style_by_catalogue(self, paragraph, text):
        """通过目录添加heading
        """
        level = self.catalogue.get(text, None)
        if level:
            try:
                paragraph.style = "Heading %d" % level
            except:
                paragraph.style = self.doc_obj.styles.add_style(name="Heading %d" % level,
                                                                style_type=WD_STYLE_TYPE.PARAGRAPH,
                                                                builtin=True)
            return 1
        return 0

    def add_heading_style_by_font(self, paragraph, text, position, title_position, font_size):
        """通过判断字体大小添加heading
        """
        # 续表
        if re.search(r'.*续[一二三四五六七八九十0-9]*', text):
            return
        text1 = re.sub(r'\s', '', text)
        if not text1:
            return
        # 符合标题格式
        if re.search(r"^(?![a-z(（]).*(?<![\?,\./;；’，。、‘“《》？~！])$", text):
            if len([i for i in re.split(pattern1, text.strip()) if i]) > 1:
                return
            if title_position is not None and position > title_position:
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
            max_font_size, min_font_size = font_style_list[0]["size"], font_style_list[-1]["size"]
        else:
            max_font_size, min_font_size = 1, 1
        # 如果只有一种字体
        if min_font_size == max_font_size:
            for position, paragraph in enumerate(self.doc_obj.paragraphs):
                text = paragraph.text
                if not text and len(text) >= 30:
                    continue
                # 添加Title
                have_title = self.add_title_style(text, paragraph, have_title, position)
                if have_title:
                    title_position = position
                # 判断当前段落位置是不是在目录上
                if self.have_catalogue is not None and self.have_catalogue > position:
                    continue
                # 添加Heading
                if self.catalogue:
                    self.add_heading_style_by_catalogue(paragraph, text)
                else:
                    self.add_heading_style_by_font(paragraph, text, position, title_position, max_font_size)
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
                is_title = self.add_title_style(text, paragraph, have_title, position)
                if is_title:
                    title_position = position
            elif max_font_size > size:
                # 判断当前段落位置是不是在目录上
                if self.have_catalogue and self.have_catalogue > position:
                    continue
                if self.catalogue:
                    is_add = self.add_heading_style_by_catalogue(paragraph, text)
                    if is_add or 'Heading' in paragraph.style.name:
                        continue
                # 如果目录没有，再用字体判断
                self.add_heading_style_by_font(paragraph, text, position, title_position, size)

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
    in_file_path = r"C:\Users\huzhe\Desktop\高43-更平4 (1).docx"
    t_extra = TitleExtraction(in_file_path=in_file_path)
    t_extra.extract_process()
    a = Doc(r"test.docx")
    for i in a.paragraphs:
        if i.text:
            print(i.text)
            print(i.style.name)
