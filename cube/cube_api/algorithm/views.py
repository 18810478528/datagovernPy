import json
import logging

from flask import request

from cube.cube_algorithm.extract_abstract.abstract import chinese_abstract
from cube.cube_api.algorithm import algorithm_blue
from cube.utils.base_func import InvalidUsage, ResponseJson


@algorithm_blue.route('fastTextRank_chinese/single', methods=['POST'])
def abstract_chinese():
    try:
        request_json = request.get_data()
        request_dict = json.loads(request_json)
        request_content = request_dict['content']
        request_size = int(request_dict['size'])
        if type(request_content) == str:
            result = chinese_abstract(request_content, request_size)
        else:
            result = ''
    except Exception as e:
        logging.error(e, exc_info=True)
        raise InvalidUsage()
    return ResponseJson.to_json(result)



