import json
import logging

from flask import request, render_template

from cube.cube_api.ontology import ontology_blue
from cube.cube_tools.ontology.supplement.extracting_concepts_without import ExtractingConceptsWithout
from cube.cube_tools.ontology.supplement.father_concept import COSupplementConcept
from cube.cube_tools.ontology.supplement.linear_feedback_co import LinearFeedbackSupplement
from cube.cube_tools.ontology.supplement.new_words import NewWordsSupplementCO
from cube.cube_tools.ontology.supplement.reports_co import ReportsSupplementCO
from cube.cube_tools.ontology.supplement.self_attribute import COSupplementPartSpeech, COSupplementOther
from cube.cube_tools.ontology.supplement.self_inherit import CODeconstruct, ParameterPlusObject
from cube.cube_tools.ontology.tools.extracting_reports_knowledge import ReportsKnowledge
from cube.utils.base_func import InvalidUsage, ResponseJson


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
        return ResponseJson.to_json()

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
    return ResponseJson.to_json({'file': remote_file_id})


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
        raise InvalidUsage('graph_not_found')
    return ResponseJson.to_json()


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
        raise InvalidUsage('graph_not_found')
    return ResponseJson.to_json()


@ontology_blue.route('/co_supplement/parameter_plus_object', methods=['POST'])
def parameter_plus_object():
    """参数类补充对象
    :return:
    """
    try:
        request_json = request.get_data()
        request_dict = json.loads(request_json)
        co_uuid = request_dict.get("co_uuid")
        plus_obj = ParameterPlusObject()
        plus_obj.parameter_plus_object(co_uuid)
    except Exception as e:
        logging.error(e, exc_info=True)
        raise InvalidUsage()
    return ResponseJson.to_json()


# =============用更全的本体补充==========
@ontology_blue.route('/co_supplement/other_co', methods=['POST'])
def other_co_supplement_co():
    """其他本体补充
    :return:
    """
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
    return ResponseJson.to_json()


# =============成果报告补充本体===========
@ontology_blue.route('/co_supplement/reports_knowledge', methods=['POST'])
def extracting_reports_knowledge():
    """提取报告知识到csv
    :return:
    """
    try:
        request_json = request.get_data()
        request_dict = json.loads(request_json)
        mark_docx = request_dict.get('file')
        tools_obj = ReportsKnowledge()
        remote_file_id = tools_obj.reports_handle(mark_docx)
    except Exception as e:
        logging.error(e, exc_info=True)
        raise InvalidUsage()
    return ResponseJson.to_json({"file": remote_file_id})


@ontology_blue.route('/co_supplement/reports', methods=['POST'])
def reports_supplement_co():
    try:
        request_json = request.get_data()
        request_dict = json.loads(request_json)
        co_uuid = request_dict.get('co_uuid')
        identify = request_dict.get('identify')
        file_id = request_dict.get('file_id')
        report_obj = ReportsSupplementCO(co_uuid, identify)
        collection_name = report_obj.report_supplement_co(file_id)
    except Exception as e:
        logging.error(e, exc_info=True)
        raise InvalidUsage()
    return ResponseJson.to_json({"collection_name": collection_name})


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
    return ResponseJson.to_json()


# ===========补充新生成的词==============
@ontology_blue.route('/co_supplement/from_new_words', methods=['POST'])
def new_words_supplement_co():
    try:
        request_json = request.get_data()
        request_dict = json.loads(request_json)
        co_uuid = request_dict.get("co_uuid")
        new_word_obj = NewWordsSupplementCO()
        new_word_obj.new_words_supplement(co_uuid)
    except Exception as e:
        logging.error(e, exc_info=True)
        raise InvalidUsage()
    return ResponseJson.to_json()
