from flask import Blueprint


# 创建蓝图对象
find_word_blue = Blueprint('find_word_blue', __name__, url_prefix='/find_new_words')


from .views import *


