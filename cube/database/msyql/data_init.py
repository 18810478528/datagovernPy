from cube.database.msyql.business import BusinessSql
from cube.utils.base_func import get_short_uuid
from config import MysqlConfig

table_cols_show = {
    'business': ['id', 'name', 'version', 'function_type', 'algorithm_type', 'uuid'],
    'words_dict1': ['id', 'name', 'uuid'],
    'model_files': ['id', 'name', 'uuid'],
}


if __name__ == '__main__':
    # 业务表
    # db_name = MysqlConfig.db_name
    # mysql_obj = BusinessSql(db_name, 'business')
    # uuid = get_short_uuid()
    # mysql_obj.insert_one('胜利油田', '1.0', 'ac', uuid)
    # mysql_obj.db_close()
    pass
