"""
# 第一位
1: 公共错误
2: 接口错误
3. 管理后台错误
"""
error_code_dict = {
    "Service error": [500, '服务异常'],
    "para_error": [10001, '请求参数错误'],
    "fast_save_error": [10002, 'FastDfs 存储错误'],
    "file_type_error": [10003, '文件类型错误'],
    "fast_get_error":  [10004, 'FastDfs 获取错误'],
    "graph_not_found": [10005, '未找到图谱'],
    "collection_not_found": [10006, 'mongo集合没找到'],
    "well_id_not_found": [10007, '标引井号未找到']
}
