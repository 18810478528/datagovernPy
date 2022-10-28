from flask import Blueprint


# 创建蓝图对象
data_search_blue = Blueprint('data_search_blue', __name__, url_prefix='/data_search/')


from .views import *