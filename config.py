import os


class ProjectConfig:
    host = '10.0.47.165'
    port = '5001'
    mode_name = 'development'  # production or development


class GunicornConfig:
    bind = "0.0.0.0:5001"
    debug = True
    daemon = True
    workers = 2


class BasePathConfig:
    root_path = os.getcwd()
    templates_path = root_path + '/templates/'
    static_path = root_path + '/static/'
    upload_path = root_path + '/../SemanticCube_data/upload_files/'
    fast_dfs_conf_path = root_path + '/cube/database/fast_dfs/client.conf'
    logs_path = root_path + '/logs/'
    algorithm_data_dir = root_path + "/cube/cube_algorithm/utils/"


class MysqlConfig:
    host = '10.0.47.165'
    # host = '127.0.0.1'
    port = 3306
    db_name = 'cube_admin'
    mysql_user = 'admin'
    mysql_password = 'Bmzt2016_mysql'


class RedisConfig:
    host = '10.0.47.165'
    port = 6379
    db = 2
    pwd = 'Bmzt2016_redis'


class KeyWordBertServiceConfig:
    host = "10.0.47.165"
    port = 5555


response_dict = {'status_code': 200}
