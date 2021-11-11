import logging

from cube.utils.base_func import InvalidUsage
from cube.utils.error_code import error_dict


def file_suffix_vf(filename, suffix):
    """
    文档上传格式验证
    :param filename:
    :param suffix:
    :return:
    """
    try:
        if filename.endswith(suffix):
            pass
        else:
            raise Exception('must word')
    except Exception as e:
        status_code = '10003'
        logging.error('%s: %s' % (status_code, e))
        raise InvalidUsage(status_code, error_dict.get(status_code))
