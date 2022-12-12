from flask import Blueprint

# 创建蓝图对象
admin_blue = Blueprint('admin_blue', __name__, url_prefix='/admin')

from .views import *
