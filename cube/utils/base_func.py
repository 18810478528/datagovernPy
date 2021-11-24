import uuid

from cube.utils.constant import uuid_element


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
    status_code = 400

    def __init__(self,  status_code=500, message='Service error', payload=None):
        Exception.__init__(self)
        self.message = message
        if status_code is not None:
            self.status_code = status_code
        self.payload = payload

    def to_dict(self):
        rv = dict(self.payload or ())
        rv['status_code'] = self.status_code
        rv['message'] = self.message
        return rv
