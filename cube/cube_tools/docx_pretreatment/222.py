import re
#
a = "sadasda似的分v9。"
v = re.compile(r"[。！!?？]")
res = v.findall(a)
# # v1 = re.compile(r"[0-9]")

# res2 = v1.findall(a)
if res :
    print("数据")
else:
    print("表头")
# # a = []
# # for i in range(4):
# #     a.append('')
# # print(a)
#
zhmodel = re.compile(u'[\u4e00-\u9fa5]')  #检查中文
num = re.compile(u"[0-9]")
# # zhmodel = re.compile(r'[^\u4e00-\u9fa5]')  #检查非中文
contents = '撒'
# # aa = '段。'
match = num.search(contents)
# match1 = zhmodel.search(aa)
if match:
  print(contents)
else:
  print('不包含数字')
#
# # a = [1, 2, 3, 4, 5, 6]
# # b = [1, 2, 3, 4, 5]
# # print(set(b) < set(a))
#
# # a ="qewq,qweq ,da，大"
# # b="123"
# #
# # print(a+b)
# # clear = re.sub('[ ，,]', '',a)
# # print(clear)
#
#
# s="sdf（sd）（123456）"
# findall = re.findall(r'[(（](.*?)[）)]', s)[-1]
#
# # key_data ='，'.join(findall)
# print(findall)
#
# # print(key_data)
# str="你(你)在[在]干嘛{干嘛}"
# # result = re.sub(u"\\(.*?\\)|\\{.*?}|\\[.*?]", "", str)
# result = re.sub(u"\\(.*?\\)", "", str)
# print(result)
#
#
# zhmodel = re.compile(u'[\u4e00-\u9fa5]')  #检查中文
# # zhmodel = re.compile(u'[^\u4e00-\u9fa5]')  #检查非中文
# contents = u'1233.2'
# match = zhmodel.search(contents)
# if not match:
#   print(contents)
# # else:
# #   print(u'没有包含中文')
# #
# # import math
# # print(math.ceil(3.1))
# import re
#
#
#
pattern3 = re.compile(r'^[0-9]+[、. ].*')
zhmodel = re.compile(u'[\u4e00-\u9fa5]')
str2 = '怎么样'
# print(pattern3.match(str2).group())
# print(re.match(r'^[0-9]+[、. ]',str2).group())
num = re.compile(u'[0-9]')
match = num.search(str2)
if match:
    print('--',str2)
else:
    print('no')
# b = 'ad后(123）（3445）'
#
# p = re.compile(r'[(（](.*?)[）)]', re.S)
# new_str1 = re.sub(p,'',b)
# print(new_str1)
#
import numpy as np
a = [[1,2,3,4,5],[2,3,'1we',1],[0,2,4,1]]

# listb = [[r[col] for r in a]for col in range(len(a[0]))]
# print(listb)

b = []
for col in range(len(a[0])):
    c = []
    try:
        for r in a:
            c.append(r[col])
    except IndexError:
        pass
    b.append(c)
print(b)


# print(a)
# print(a_np.tolist())
# print('-----------------')
# for i in range(len(a)):
#     for j in range(len(a[i])):
#         print(a[i][j])
#     print('--------')

a = np.arange(24).reshape((4, 6))






