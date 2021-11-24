import re

word_split_re = r"\.\|\|"
combine_split_re = r'\.%'
type_code_split_re = r'\.\/'

pattern1 = "，|。|？|！|；|："
pattern2 = re.compile(r'[(,（,《].*?[）,》,)]')
# 去掉段落序号
pattern3 = re.compile(r'^[(（]?([一二三四五六七八九十0-9a-zA-Z]+[、.]?[一二三四五六七八九十0-9a-zA-Z]*\.?)*[)）]?[、.\s．]|'
                      r'^[(（]([一二三四五六七八九十0-9a-zA-Z]+[、.]?[一二三四五六七八九十0-9a-zA-Z]*\.?)*[)）][、.\s]?')
pattern4 = re.compile(r'[（].*?，.*?[）]')
pattern5 = r'^\d/.*?\.'             # 3/2的情况
pattern8 = r'[(,（,《].*?[）,》,)]'     # 去掉有汉字的括号
pattern9 = r'{0}\d*'.format(type_code_split_re)                 # 去掉./11 的情况
pattern10 = r'、|\.，'
pattern11 = r'{0}|{1}'.format(word_split_re, combine_split_re)
pattern12 = re.compile(r'({0}){{2,5}}'.format(word_split_re))   # 去多个w_split