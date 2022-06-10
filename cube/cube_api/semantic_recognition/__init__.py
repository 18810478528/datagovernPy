from flask import Blueprint


# 创建蓝图对象
recognition_blue = Blueprint('recognition_blue', __name__, url_prefix='/identify')


from .views import *