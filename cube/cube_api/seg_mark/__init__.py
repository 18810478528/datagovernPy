from flask import Blueprint


# 创建蓝图对象
seg_mark_blue = Blueprint('seg_mark_blue', __name__, url_prefix='/seg_mark/')


from .views import *
