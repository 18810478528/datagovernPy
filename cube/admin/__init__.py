from flask import Blueprint

from config import BasePathConfig

# 创建蓝图对象
admin_blue = Blueprint('admin_blue', __name__, url_prefix='/admin',
                       template_folder=BasePathConfig.templates_path,
                       static_folder=BasePathConfig.static_path)

from .views import *
