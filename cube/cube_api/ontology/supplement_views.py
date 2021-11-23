from flask import request, render_template, jsonify

from cube.cube_api.ontology import ontology_blue


# ========自身补充===============
@ontology_blue.route('/co_deconstruct', methods=['GET', 'POST'])
def co_deconstruct():
    """本体拆解，补充继承
    :return:
    """
    if request.method == 'POST':
        response_dict = {"status_code": 200}
        return jsonify(response_dict)
    return render_template('ontology/supplement.html')


@ontology_blue.route('/find_concept_none', methods=['POST'])
def find_concept_none():
    """提取没有的概念，以及没有继承的概念
    :return:
    """
    response_dict = {"status_code": 200}
    response_dict['data'] = {'file': 'group1/M00/00/F1/CgAt52GcMIuAD3tOAAAADvR7W1A689.csv'}
    return jsonify(response_dict)


@ontology_blue.route('/co_supplement/part_of_speech', methods=['POST'])
def supplement_co_part_of_speech():
    """补充本体类型
    :return:
    """
    response_dict = {"status_code": 200}
    return jsonify(response_dict)


@ontology_blue.route('/co_supplement/<which>', methods=['POST'])
def supplement_co_other(which):
    """补充本体重度频度
    :param which:
    :return:
    """
    response_dict = {"status_code": 200}
    return jsonify(response_dict)


# =============用更全的本体补充==========
@ontology_blue.route('/co_supplement/other_co', methods=['POST'])
def supplement_co_concept():
    response_dict = {"status_code": 200}
    return jsonify(response_dict)


# =============成果报告补充本体===========
@ontology_blue.route('/reports_supplement_co', methods=['POST'])
def reports_supplement_co():
    response_dict = {"status_code": 200}
    return jsonify(response_dict)


# ============投影反馈补充===============
@ontology_blue.route('/co_supplement/linear_feedback', methods=['POST'])
def linear_feedback_supplement_co():
    response_dict = {"status_code": 200}
    return jsonify(response_dict)
