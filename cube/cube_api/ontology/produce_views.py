from flask import request, flash, render_template

from cube.cube_api.ontology import ontology_blue
from cube.cube_tools.ontology.produce.graph_to_neo4j import CreateCOGraPh, CreateCOGraPhAttribute
from cube.cube_tools.ontology.produce.triple_to_mongo import COTripleJsonRaw
from cube.cube_tools.ontology.produce.wods_dict_to_redis import WordsToRedis
from config import BasePathConfig
from cube.database.mongo.base_func import MongoDBOP


@ontology_blue.route('/co_triple_to_mongo', methods=['GET', 'POST'])
def co_triple_to_mongo():
    """本体三元组入mongo
    :return:
    """
    if request.method == 'POST':
        co_uuid = request.form.get('co_uuid')
        triple_obj = COTripleJsonRaw()
        json_list = triple_obj.co_to_triple(co_uuid)
        mongo_obj = MongoDBOP()
        mongo_obj.insert_json_list('COJT_raw', json_list)
        flash('入库成功')
    return render_template('ontology/produce.html')


@ontology_blue.route('/words_dict_to_redis', methods=['GET', 'POST'])
def words_dict_to_redis():
    """本体生成字典入redis
    :return:
    """
    if request.method == 'POST':
        raw_file = BasePathConfig.res_path+'CO_ontology'
        file = request.files.get('file')
        file.save(raw_file)
        words_tool = WordsToRedis()
        words_tool.words_to_redis(raw_file)
        flash('字典成功加载')
    return render_template('ontology/produce.html')


@ontology_blue.route('/co_graph_to_neo4j', methods=['GET', 'POST'])
def co_graph_to_neo4j():
    """本体入图库
    :return:
    """
    if request.method == 'POST':
        raw_file = BasePathConfig.res_path+'CO_ontology'
        file = request.files.get('file')
        ontology_type = request.form.get('graph_type')
        file.save(raw_file)
        co_obj = CreateCOGraPh(ontology_type, raw_file)
        co_obj.create_co_graph()
        co_obj = CreateCOGraPhAttribute(ontology_type, raw_file)
        co_obj.create_attribute_main()
        flash('入库成功')
    return render_template('ontology/produce.html')
