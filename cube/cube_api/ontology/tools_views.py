from flask import request, send_file, render_template

from cube.cube_api.ontology import ontology_blue
from cube.cube_tools.ontology.supplement.self_inherit import CODeconstruct
from cube.cube_tools.ontology.tools.co_detail_handle import DetailHandle
from cube.cube_tools.ontology.tools.temporary import TemporaryTools
from config import BasePathConfig


# =============本体过滤=========
@ontology_blue.route('/words_dict_filter', methods=['POST'])
def words_dict_filter():
    """字典过滤
    :return:
    """
    raw_file = BasePathConfig.res_path + 'CO_ontology.csv'
    file = request.files.get('file')
    file.save(raw_file)
    DetailHandle.filter_co(raw_file, raw_file)
    return send_file(raw_file, as_attachment=True)


@ontology_blue.route('/co_filter_special_fh', methods=['POST'])
def co_filter_special_fh():
    """提取特殊符号本体
    :return:
    """
    file = request.files.get('file')
    res_path = BasePathConfig.res_temporary_path + 'CO_ontology.csv'
    file.save(res_path)
    tools_obj = DetailHandle()
    tools_obj.filter_special_fh(res_path, res_path)
    return send_file(res_path, as_attachment=True)


# ======本体excel加词性======
@ontology_blue.route('/co_deconstruct_cx', methods=['POST'])
def co_deconstruct_cx():
    file = request.files.get('file')
    res_path = BasePathConfig.res_temporary_path + 'co_deconstruct.csv'
    co_obj = CODeconstruct()
    co_obj.co_add_cx(file, res_path)
    return send_file(res_path, as_attachment=True)


# =====本体以外工具======
@ontology_blue.route('/extract_docx_table_content', methods=['POST'])
def extract_docx_table_content():
    file = request.files.get('file')
    res_path = BasePathConfig.res_temporary_path + 'table_content.txt'
    tools_obj = TemporaryTools()
    tools_obj.extract_docx_table_content(file, res_path)
    return send_file(res_path, as_attachment=True)


# 方便测试
@ontology_blue.route('/test', methods=['GET', 'POST'])
def test():
    return render_template('test.html')
