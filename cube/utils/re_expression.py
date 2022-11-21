import re

# 分割符匹配
word_split_re = r"\.\|\|"
combine_split_re = r'\.%'
word_combine_split_re = r'\.%|\.\|\|'
type_code_split_re = r'\.\/'
# 正则表达式
pattern1 = "，|。|？|！|；|：|,"
pattern2 = re.compile(r'[(,（,《].*?[）,》,)]')   # 括号
# 去掉段落序号
pattern3 = re.compile(r'^[(（]?([一二三四五六七八九十0-9a-zA-Z]+[、.]?[一二三四五六七八九十0-9a-zA-Z]*\.?)*[)）]?[、.\s．]|'
                      r'^[(（]([一二三四五六七八九十0-9a-zA-Z]+[、.]?[一二三四五六七八九十0-9a-zA-Z]*\.?)*[)）][、.\s]?')
pattern4 = re.compile(r'[（].*?，.*?[）]')
pattern5 = r'^\d/.*?\.'             # 3/2的情况
pattern8 = r'[(,（,《].*?[）,》,)]'     # 去掉有汉字的括号
pattern9 = r'{0}\d*'.format(type_code_split_re)  # 去掉./11 的情况
pattern10 = r'、|\.，'
pattern11 = r'{0}|{1}'.format(word_split_re, combine_split_re)  # 单词分隔符
pattern12 = re.compile(r'({0}){{2,5}}'.format(word_split_re))   # 去多个word_split
pattern13 = re.compile(r'日期|时间|年|月|日|深|\.时\.')   # 匹配带时间性质的概念

is_title_pattern = re.compile(r"^(?![\u4e00-\u9fa5|\d][、.])[\u4e00-\u9fa5| |\t|\w|-].*(?<![\?\:,\./;；’，。、‘：“《》？~！])$")
# not_title_pattern = re.compile(r'pp(\.\+){0,2}\.\|\|[:：]\./fh\.\|\|.{3,5}')
not_title_pattern = re.compile(r'[:：].{2,}')

