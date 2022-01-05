from flask import Blueprint


# 创建蓝图对象
docx_pretreatment_blue = Blueprint('docx_pretreatment_blue', __name__, url_prefix='/docx_pretreatment')


from .views import *