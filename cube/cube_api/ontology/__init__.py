from flask import Blueprint

# 创建蓝图对象
ontology_blue = Blueprint('ontology_blue', __name__, url_prefix='/ontology/')


from .produce_views import *
from .supplement_views import *


@ontology_blue.app_errorhandler(InvalidUsage)
def handle_invalid_usage(error):
    response = jsonify(error.to_dict())
    response.status_code = error.status_code
    return response
