from flask import Blueprint


# 创建蓝图对象
ontology_blue = Blueprint('ontology_blue', __name__, url_prefix='/ontology/')


from .produce_views import *
from .supplement_views import *
from .tools_views import *

