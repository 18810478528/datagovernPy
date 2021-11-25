import json
import logging

from flask import request, render_template, jsonify

from cube.cube_api.ontology import ontology_blue
from cube.cube_tools.ontology.produce.graph_to_neo4j import CreateCOGraPh, CreateCOGraPhAttribute
from cube.cube_tools.ontology.produce.triple_to_mongo import COTripleJsonRaw
from cube.cube_tools.ontology.produce.wods_dict_to_redis import WordsToRedis
from cube.database.mongo.base_func import MongoDBOP
from cube.utils.base_func import InvalidUsage


@ontology_blue.route('/co_triple_to_mongo', methods=['GET', 'POST'])
def co_triple_to_mongo():
    """本体三元组入mongo
    :return:
    """
    if request.method == 'POST':
        try:
            request_json = request.get_data()
            request_dict = json.loads(request_json)
            co_uuid = request_dict.get("co_uuid")
            triple_obj = COTripleJsonRaw()
            json_list = triple_obj.co_to_triple(co_uuid)
            mongo_obj = MongoDBOP()
            mongo_obj.insert_json_list(co_uuid+'_raw', json_list)
        except Exception as e:
            logging.error(e, exc_info=True)
            raise InvalidUsage()
        response_dict = {"status_code": 200}
        return jsonify(response_dict)
    return render_template('ontology/produce.html')


@ontology_blue.route('/words_dict_to_redis', methods=['POST'])
def words_dict_to_redis():
    """本体生成字典入redis
    :return:
    """
    if request.method == 'POST':
        try:
            request_json = request.get_data()
            request_dict = json.loads(request_json)
            co_uuid = request_dict.get("co_uuid")
            words_tool = WordsToRedis()
            words_tool.words_to_redis(co_uuid)
        except Exception as e:
            logging.error(e, exc_info=True)
            raise InvalidUsage()
        response_dict = {"status_code": 200}
        return jsonify(response_dict)


@ontology_blue.route('/co_graph_to_neo4j', methods=['POST'])
def co_graph_to_neo4j():
    """本体入图库
    :return:
    """
    if request.method == 'POST':
        try:
            request_json = request.get_data()
            request_dict = json.loads(request_json)
            co_uuid = request_dict.get("co_uuid")
            co_obj = CreateCOGraPh(co_uuid)
            co_obj.create_co_graph()
            co_obj = CreateCOGraPhAttribute(co_uuid)
            co_obj.create_attribute_main()
        except Exception as e:
            logging.error(e, exc_info=True)
            raise InvalidUsage()
        response_dict = {"status_code": 200}
        return jsonify(response_dict)

