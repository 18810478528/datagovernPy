#!/usr/bin/env python
# encoding: utf-8
# @Time    : 2021/6/3 10:26
# @Author  : lxx
# @File    : constant.py
# @Software: PyCharm


import sys
"""
该类定义了一个方法__setattr()__,和一个异常ConstError, ConstError类继承
自类TypeError. 通过调用类自带的字典__dict__, 判断定义的常量是否包含在字典
中。如果字典中包含此变量，将抛出异常，否则，给新创建的常量赋值。
最后两行代码的作用是把const类注册到sys.modules这个全局字典中。
"""
class _const:
    # 自定义异常处理
    class ConstError(PermissionError):
        pass
    class ConstCaseError(ConstError):
        pass
    # 重写 __setattr__() 方法
    def __setattr__(self, name, value):
        if name in self.__dict__:  # 已包含该常量，不能二次赋值
            raise self.ConstError("Can't change const {0}".format(name))
        if not name.isupper():  # 所有的字母需要大写
            raise self.ConstCaseError("const name {0} is not all uppercase".format(name))
        self.__dict__[name] = value

# 将系统加载的模块列表中的 constant 替换为 _const() 实例
sys.modules[__name__] = _const()
