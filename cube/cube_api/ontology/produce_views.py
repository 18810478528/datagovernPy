import json
import logging

from flask import request, render_template

from cube.cube_api.ontology import ontology_blue
from cube.cube_tools.ontology.produce.graph_to_neo4j import CreateCOGraPh, CreateCOGraPhAttribute
from cube.cube_tools.ontology.produce.subset_to_csv import GetSubset
from cube.cube_tools.ontology.produce.triple_to_mongo import COTripleJsonRaw
from cube.cube_tools.ontology.produce.wods_dict_to_redis import WordsToRedis
from cube.database.mongo.base_func import MongoDBOP
from cube.utils.base_func import InvalidUsage, ResponseJson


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
        return ResponseJson.to_json()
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
            dict_type = request_dict.get("dict_type")
            words_tool = WordsToRedis(co_uuid)
            words_tool.words_to_redis(dict_type)
        except Exception as e:
            logging.error(e, exc_info=True)
            raise InvalidUsage()
        return ResponseJson.to_json()


@ontology_blue.route('/co_graph_to_neo4j', methods=['POST'])
def co_graph_to_neo4j():
    """本体入图库
    :return:
    """
    try:
        request_json = request.get_data()
        request_dict = json.loads(request_json)
        co_uuid = request_dict.get("co_uuid")
        create_type = request_dict.get("create_type")
        co_obj = CreateCOGraPh(co_uuid)
        co_obj.create_co_graph(create_type)
        if 'attribute' in create_type:
            co_obj = CreateCOGraPhAttribute(co_uuid)
            co_obj.create_attribute_main()
    except Exception as e:
        logging.error(e, exc_info=True)
        raise InvalidUsage()
    return ResponseJson.to_json()


@ontology_blue.route('/extract_subset', methods=['POST'])
def extract_subset():
    """提取子集
    :return:
    """
    try:
        request_json = request.get_data()
        request_dict = json.loads(request_json)
        co_uuid = request_dict.get("co_uuid")
        subset_name = request_dict.get("subset_name")
        get_obj = GetSubset(co_uuid)
        remote_file_id = get_obj.get_node_all_related(subset_name)
    except Exception as e:
        logging.error(e, exc_info=True)
        raise InvalidUsage()
    return ResponseJson.to_json({"file": remote_file_id})


@ontology_blue.route('/extract_subset/<by_type>', methods=['POST'])
def extract_subset_by_type(by_type):
    """提取子集
    :param by_type: 通过哪列提取子集
    :return:
    """
    try:
        request_json = request.get_data()
        request_dict = json.loads(request_json)
        co_uuid = request_dict.get("co_uuid")
        contain = request_dict.get("contain")
        not_contain = request_dict.get("not_contain")
        get_obj = GetSubset(co_uuid)
        remote_file_id = get_obj.get_by_source(contain, not_contain)
    except Exception as e:
        logging.error(e, exc_info=True)
        raise InvalidUsage()
    return ResponseJson.to_json({"file": remote_file_id})
