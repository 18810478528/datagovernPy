from flask import Flask, jsonify
from flask_session import Session
from cube.utils.base_func import InvalidUsage
from setting import app_mode


# 工厂函数生产不同的app
def create_app(mode_name):
    # flask app
    app = Flask(__name__)
    # 其他配置
    app.config.from_object(app_mode[mode_name])
    # 实例化Session
    Session(app)
    # 注册蓝图
    # from cube.admin import admin_blue
    # app.register_blueprint(admin_blue)
    from cube.cube_api.ontology import ontology_blue
    app.register_blueprint(ontology_blue)
    from cube.cube_api.find_new_words import find_word_blue
    app.register_blueprint(find_word_blue)
    from cube.cube_api.seg_mark import seg_mark_blue
    app.register_blueprint(seg_mark_blue)
    from cube.cube_api.docx_pretreatment import docx_pretreatment_blue
    app.register_blueprint(docx_pretreatment_blue)
    from cube.cube_api.semantic_recognition import recognition_blue
    app.register_blueprint(recognition_blue)
    from cube.cube_api.document_reading import reading_blue
    app.register_blueprint(reading_blue)
    from cube.cube_api.algorithm import algorithm_blue
    app.register_blueprint(algorithm_blue)
    from cube.cube_api.data_search import data_search_blue
    app.register_blueprint(data_search_blue)

    # 自定义异常
    @app.errorhandler(InvalidUsage)
    def handle_invalid_usage(error):
        response = jsonify(error.to_dict())
        return response

    return app
