import json
import logging

from flask import request

from cube.cube_api.seg_mark import seg_mark_blue
from cube.cube_tools.seg_mark.seg_mark import SegMark
from cube.utils.base_func import InvalidUsage, ResponseJson


@seg_mark_blue.route('/docx_file', methods=['POST'])
def word_file_seg_mark():
    """docx 文档分词标注
    :return:
    """
    try:
        request_json = request.get_data()
        request_dict = json.loads(request_json)
        raw_file = request_dict.get("file")
        seg_mark_obj = SegMark()
        mark_file = seg_mark_obj.word_file_seg_mark(raw_file)
    except Exception as e:
        logging.error(e, exc_info=True)
        raise InvalidUsage()
    return ResponseJson.to_json({"file": mark_file})
