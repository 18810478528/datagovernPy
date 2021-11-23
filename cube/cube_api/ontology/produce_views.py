from flask import request, render_template, jsonify

from cube.cube_api.ontology import ontology_blue

from ...utils.base_func import InvalidUsage


@ontology_blue.route('co_triple_to_mongo', methods=['GET', 'POST'])
def co_triple_to_mongo():
    """本体三元组入mongo
    :return:
    """
    if request.method == 'POST':
        response_dict = {"status_code": 200}
        return jsonify(response_dict)
    return render_template('ontology/produce.html')


@ontology_blue.route('/words_dict_to_redis', methods=['GET', 'POST'])
def words_dict_to_redis():
    """本体生成字典入redis
    :return:
    """
    if request.method == 'POST':
        response_dict = {"status_code": 200}
        return jsonify(response_dict)
    return render_template('ontology/produce.html')


@ontology_blue.route('/co_graph_to_neo4j', methods=['GET', 'POST'])
def co_graph_to_neo4j():
    """本体入图库
    :return:
    """
    if request.method == 'POST':
        response_dict = {"status_code": 200}
        return jsonify(response_dict)
    return render_template('ontology/produce.html')
