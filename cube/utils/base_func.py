import uuid

from flask import jsonify

from cube.utils.constant import uuid_element
from cube.utils.error_code import error_code_dict


def get_short_uuid():
    """
    获取唯一短标识
    :return: uuid 8位
    """
    raw_id = str(uuid.uuid4()).replace("-", '')
    buffer_list = []
    for i in range(0, 8):
        start = i * 4
        end = i * 4 + 4
        val = int(raw_id[start:end], 16)
        buffer_list.append(uuid_element[val % 62])
    return "".join(buffer_list)


class InvalidUsage(Exception):
    """
    异常定义
    """
    def __init__(self, error_key='Service error'):
        Exception.__init__(self)
        self.status_code = 500
        self.message = 'Service error'
        error_info = error_code_dict.get(str(error_key), None)
        if error_info:
            self.status_code = error_info[0]
            self.message = error_info[1]

    def to_dict(self):
        content = {'status_code': self.status_code, 'message': self.message}
        return content


class ResponseJson(object):
    """定义返回格式
    """
    @staticmethod
    def to_json(content_dict=None):
        response_dict = {'status_code': 200, 'data': content_dict}
        return jsonify(response_dict)
