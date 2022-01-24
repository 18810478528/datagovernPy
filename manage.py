#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 导入扩展flask_script,可以使用管理器启动项目
from flask_script import Manager
# 导入create_app函数
from cube import create_app
from initialization import Initialization

# 调用工厂函数，传入开发模式的配置信息
# production or development
app = create_app(mode_name='development')

# 初始化操作
init_obj = Initialization()
init_obj.nacos_initialization()
init_obj.dir_initialization()

# 实例化Manager
manage = Manager(app)


if __name__ == '__main__':
    # 输出路由映射
    manage.run()
