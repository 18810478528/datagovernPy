from cube.utils.base_func import InvalidUsage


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
            raise Exception('must word docx')
    except Exception as e:
        raise InvalidUsage('file_type_error')
