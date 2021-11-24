from flask import request, send_file, render_template

from cube.cube_api.ontology import ontology_blue
from cube.cube_tools.ontology.supplement.extracting_concepts_without import ExtractingConceptsWithout
from cube.cube_tools.ontology.supplement.father_concept import COSupplementConcept
from cube.cube_tools.ontology.supplement.linear_feedback_co import LinearFeedbackSupplement
from cube.cube_tools.ontology.supplement.self_attribute import COSupplementPartSpeech, COSupplementOther
from cube.cube_tools.ontology.supplement.self_inherit import CODeconstruct
from config import BasePathConfig


# ========自身补充===============
@ontology_blue.route('/co_deconstruct', methods=['GET', 'POST'])
def co_deconstruct():
    """本体拆解，补充继承
    :return:
    """
    if request.method == 'POST':
        file = request.files.get('file')
        res_path = BasePathConfig.res_temporary_path+'co_deconstruct.csv'
        co_obj = CODeconstruct()
        co_obj.co_deconstruct(file, res_path)
        return send_file(res_path, as_attachment=True)
    return render_template('ontology/supplement.html')


@ontology_blue.route('/find_concept_none', methods=['POST'])
def find_concept_none():
    """提取没有的概念，以及没有继承的概念
    :return:
    """
    file = request.files.get('file')
    raw_path = BasePathConfig.res_path+'CO_ontology.csv'
    res_path = BasePathConfig.res_temporary_path + 'concept_none.csv'
    file.save(raw_path)
    tools_obj = ExtractingConceptsWithout(raw_path)
    tools_obj.extract_main(res_path)
    return send_file(res_path, as_attachment=True)


@ontology_blue.route('/co_supplement/part_of_speech', methods=['POST'])
def supplement_co_part_of_speech():
    """补充本体类型
    :return:
    """
    file = request.files.get('file')
    raw_path = BasePathConfig.res_temporary_path + 'CO_ontology.csv'
    file.save(raw_path)
    tools_obj = COSupplementPartSpeech()
    tools_obj.supplement_part_of_speech(raw_path)
    return send_file(raw_path, as_attachment=True)


@ontology_blue.route('/co_supplement/<which>', methods=['POST'])
def supplement_co_other(which):
    """补充本体重度频度
    :param which:
    :return:
    """
    file = request.files.get('file')
    raw_path = BasePathConfig.res_temporary_path + 'CO_ontology.csv'
    file.save(raw_path)
    tools_obj = COSupplementOther()
    if which == 'importance':
        tools_obj.supplement_importance(raw_path)
    elif which == 'frequency':
        tools_obj.supplement_frequency(raw_path)
    return send_file(raw_path, as_attachment=True)


# =============用更全的本体补充==========
@ontology_blue.route('/co_supplement/other_co', methods=['POST'])
def supplement_co_concept():
    file = request.files.get('file')
    raw_path = BasePathConfig.res_temporary_path + 'CO_ontology.csv'
    co_path = BasePathConfig.res_path + 'CO_ontology.csv'
    file.save(raw_path)
    tools_obj = COSupplementConcept()
    tools_obj.supplement_concept(co_path, raw_path)
    return send_file(raw_path, as_attachment=True)


# =============成果报告补充本体===========
@ontology_blue.route('/co_supplement/reports', methods=['POST'])
def reports_supplement_co():
    return 'ok'


# ============投影反馈补充===============
@ontology_blue.route('/co_supplement/linear_feedback', methods=['POST'])
def linear_feedback_supplement_co():
    co_file = request.files.get('co_file')
    line_file = request.files.get('line_file')
    raw_path = BasePathConfig.res_path + 'CO_ontology.csv'
    res_path = BasePathConfig.res_temporary_path + 'linear_feedback.csv'
    co_file.save(raw_path)
    line_file.save(res_path)
    LinearFeedbackSupplement.supplement_main(raw_path, res_path)
    return send_file(raw_path, as_attachment=True)
