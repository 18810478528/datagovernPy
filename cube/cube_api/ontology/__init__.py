from flask import Blueprint

from config import BasePathConfig

# 创建蓝图对象
ontology_blue = Blueprint('ontology_ontology_blue', __name__, url_prefix='/ontology/',
                          template_folder=BasePathConfig.templates_path,
                          static_folder=BasePathConfig.static_path)


from .produce_views import *
from .supplement_views import *
from .tools_views import *

