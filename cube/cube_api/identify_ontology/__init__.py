from flask import Blueprint


# 创建蓝图对象
identify_ontology_blue = Blueprint('identify_ontology_blue', __name__, url_prefix='/identify')


from .views import *