import json
import logging

from flask import request

from cube.cube_algorithm.extract_abstract.abstract import ExtractAbstract
from cube.cube_api.algorithm import algorithm_blue
from cube.utils.base_func import InvalidUsage, ResponseJson


@algorithm_blue.route('fastTextRank_chinese/single', methods=['POST'])
def abstract_chinese():
    """中文摘要
    param：{'content'：文本或fast地址，'size'：摘要是几句话，'all_text'：1或0. 1代表既要摘要又要正文}
    return： {'abstract': 摘要, 'file_text': 正文}
    """
    try:
        request_json = request.get_data()
        request_dict = json.loads(request_json)
        # 文本或地址、摘要是几句话、是否要返回所有文本
        request_content = request_dict['content']
        request_size = int(request_dict['size'])
        all_text = request_dict['all_text']
        # 获取摘要
        if type(request_content) == str:
            abstract_obj = ExtractAbstract()
            result = abstract_obj.chinese_abstract(request_content, request_size, all_text)
        else:
            raise Exception('content not str')
    except Exception as e:
        logging.error(e, exc_info=True)
        raise InvalidUsage()
    return ResponseJson.to_json(result)



