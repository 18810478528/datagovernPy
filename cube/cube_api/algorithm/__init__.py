from flask import Blueprint


# 创建蓝图对象
algorithm_blue = Blueprint('algorithm_blue', __name__, url_prefix='/algorithm/')


from .views import *