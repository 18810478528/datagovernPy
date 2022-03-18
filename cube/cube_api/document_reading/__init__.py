from flask import Blueprint


# 创建蓝图对象
reading_blue = Blueprint('reading_blue', __name__, url_prefix='/identify')


from .views import *