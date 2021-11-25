import json
import logging

from flask import request, render_template, jsonify

from cube.cube_api.ontology import ontology_blue
from cube.cube_tools.ontology.supplement.extracting_concepts_without import ExtractingConceptsWithout
from cube.cube_tools.ontology.supplement.father_concept import COSupplementConcept
from cube.cube_tools.ontology.supplement.linear_feedback_co import LinearFeedbackSupplement
from cube.cube_tools.ontology.supplement.self_attribute import COSupplementPartSpeech, COSupplementOther
from cube.cube_tools.ontology.supplement.self_inherit import CODeconstruct
from cube.utils.base_func import InvalidUsage


# ========自身补充===============
@ontology_blue.route('/co_deconstruct', methods=['GET', 'POST'])
def co_deconstruct():
    """本体拆解，补充继承
    :return:
    """
    if request.method == 'POST':
        try:
            request_json = request.get_data()
            request_dict = json.loads(request_json)
            co_uuid = request_dict.get("co_uuid")
            co_obj = CODeconstruct()
            co_obj.co_deconstruct(co_uuid)
        except Exception as e:
            logging.error(e, exc_info=True)
            raise InvalidUsage()
        response_dict = {"status_code": 200}
        return jsonify(response_dict)

    return render_template('ontology/supplement.html')


@ontology_blue.route('/find_concept_none', methods=['POST'])
def find_concept_none():
    """提取没有的概念，以及没有继承的概念
    :return:
    """
    try:
        request_json = request.get_data()
        request_dict = json.loads(request_json)
        co_uuid = request_dict.get("co_uuid")
        tools_obj = ExtractingConceptsWithout(co_uuid)
        remote_file_id = tools_obj.extract_main()
    except Exception as e:
        logging.error(e, exc_info=True)
        raise InvalidUsage()
    response_dict = {"status_code": 200, 'data': {'file': remote_file_id}}
    return jsonify(response_dict)


@ontology_blue.route('/co_supplement/part_of_speech', methods=['POST'])
def supplement_co_part_of_speech():
    """补充本体类型
    :return:
    """
    try:
        request_json = request.get_data()
        request_dict = json.loads(request_json)
        co_uuid = request_dict.get("co_uuid")
        tools_obj = COSupplementPartSpeech()
        tools_obj.supplement_part_of_speech(co_uuid)
    except Exception as e:
        logging.error(e, exc_info=True)
        raise InvalidUsage()
    response_dict = {"status_code": 200}
    return jsonify(response_dict)


@ontology_blue.route('/co_supplement/<which>', methods=['POST'])
def supplement_co_other(which):
    """补充本体重度频度
    :param which:
    :return:
    """
    try:
        request_json = request.get_data()
        request_dict = json.loads(request_json)
        co_uuid = request_dict.get("co_uuid")
        tools_obj = COSupplementOther()
        if which == 'importance':
            tools_obj.supplement_importance(co_uuid)
        elif which == 'frequency':
            tools_obj.supplement_frequency(co_uuid)
    except Exception as e:
        logging.error(e, exc_info=True)
        raise InvalidUsage()
    response_dict = {"status_code": 200}
    return jsonify(response_dict)


# =============用更全的本体补充==========
@ontology_blue.route('/co_supplement/other_co', methods=['POST'])
def supplement_co_concept():
    try:
        request_json = request.get_data()
        request_dict = json.loads(request_json)
        co_uuid = request_dict.get("co_uuid")
        other_co = request_dict.get('other_co')
        tools_obj = COSupplementConcept()
        tools_obj.supplement_concept(other_co, co_uuid)
    except Exception as e:
        logging.error(e, exc_info=True)
        raise InvalidUsage()
    response_dict = {"status_code": 200}
    return jsonify(response_dict)


# =============成果报告补充本体===========
@ontology_blue.route('/co_supplement/reports', methods=['POST'])
def reports_supplement_co():
    return 'ok'


# ============投影反馈补充===============
@ontology_blue.route('/co_supplement/linear_feedback', methods=['POST'])
def linear_feedback_supplement_co():
    try:
        request_json = request.get_data()
        request_dict = json.loads(request_json)
        co_uuid = request_dict.get("co_uuid")
        line_file = request_dict.get("file")
        LinearFeedbackSupplement.supplement_main(co_uuid, line_file)
    except Exception as e:
        logging.error(e, exc_info=True)
        raise InvalidUsage()
    response_dict = {"status_code": 200}
    return jsonify(response_dict)

