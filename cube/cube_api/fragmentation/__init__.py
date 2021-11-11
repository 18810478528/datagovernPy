from flask import Blueprint


# 创建蓝图对象

fra_blue = Blueprint('fra_blue', __name__, url_prefix='/fra/')

from .views import *


@fra_blue.app_errorhandler(InvalidUsage)
def handle_invalid_usage(error):
    response = jsonify(error.to_dict())
    response.status_code = error.status_code
    return response
