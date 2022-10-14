import yaml

from config import *


class GetNacosYaml(object):
    """nocos获取配置转为py文件
    """
    @staticmethod
    def get_nacos_yaml(content):
        yaml_config_dict = yaml.load(content, yaml.FullLoader)
        # base_path
        base_path_dict = yaml_config_dict['base_path']
        base_root_path = base_path_dict['root_path']
        base_root_path = BasePathConfig.root_path if base_root_path == 1 else ''
        BasePathConfig.logs_path = base_root_path+base_path_dict['logs_path']
        BasePathConfig.upload_path = base_root_path+base_path_dict['upload_path']
        BasePathConfig.data_path = base_root_path+base_path_dict['data_path']
        # mysql
        # mysql_dict = yaml_config_dict['mysql']
        # MysqlConfig.host = mysql_dict['host']
        # MysqlConfig.port = mysql_dict['port']
        # MysqlConfig.db_name = mysql_dict['db_name']
        # MysqlConfig.mysql_user = mysql_dict['mysql_user']
        # MysqlConfig.mysql_password = mysql_dict['mysql_password']
        # neo4j
        graph_dict = yaml_config_dict['neo4j']
        GraphDBConfig.db = graph_dict['db']
        GraphDBConfig.url = graph_dict['url']
        GraphDBConfig.auth = (graph_dict['user'], graph_dict['pwd'])
        # mongo
        mongo_dict = yaml_config_dict['mongo']
        MongoDBConfig.host = mongo_dict['host']
        MongoDBConfig.port = mongo_dict['port']
        MongoDBConfig.user = mongo_dict['user']
        MongoDBConfig.pwd = mongo_dict['pwd']
        MongoDBConfig.user1 = mongo_dict['user1']
        MongoDBConfig.pwd1 = mongo_dict['pwd1']
        MongoDBConfig.db = mongo_dict['db']
        MongoDBConfig.db_files = mongo_dict['db_files']
        # redis
        redis_dict = yaml_config_dict['redis']
        RedisConfig.host = redis_dict['host']
        RedisConfig.port = redis_dict['port']
        RedisConfig.db = redis_dict['db']
        RedisConfig.pwd = redis_dict['pwd']
        # fastDF
        fast_dict = yaml_config_dict['FastDF']
        FastDfsConfig.host = fast_dict['host']
        FastDfsConfig.port = fast_dict['port']
        # project
        project_dict = yaml_config_dict['project']
        ProjectConfig.host = project_dict['host']
        ProjectConfig.port = project_dict['port']
        ProjectConfig.mode_name = project_dict['mode_name']
        # LOG
        logging_dict = yaml_config_dict['logging']
        LoggingConfig.maxBytes = logging_dict['maxBytes']
        LoggingConfig.backup_count = logging_dict['backup_count']
        # gunicorn
        gunicorn_dict = yaml_config_dict['gunicorn']
        GunicornConfig.bind = '0.0.0.0:'+ProjectConfig.port
        GunicornConfig.debug = gunicorn_dict['debug']
        GunicornConfig.daemon = gunicorn_dict['daemon']
        GunicornConfig.workers = gunicorn_dict['workers']
        GunicornConfig.timeout = gunicorn_dict['timeout']
        GunicornConfig.loglevel = gunicorn_dict['loglevel']
        GunicornConfig.worker_class = gunicorn_dict['worker_class']
        GunicornConfig.logconfig_dict['handlers']['error_file']['maxBytes'] = LoggingConfig.maxBytes
        GunicornConfig.logconfig_dict['handlers']['error_file']['backupCount'] = LoggingConfig.backup_count
        GunicornConfig.logconfig_dict['handlers']['error_file']['filename'] = BasePathConfig.logs_path + 'error.log'
        GunicornConfig.logconfig_dict['handlers']['access_file']['maxBytes'] = LoggingConfig.maxBytes
        GunicornConfig.logconfig_dict['handlers']['access_file']['backupCount'] = LoggingConfig.backup_count
        GunicornConfig.logconfig_dict['handlers']['access_file']['filename'] = BasePathConfig.logs_path + 'access.log'


if __name__ == '__main__':
    get_obj = GetNacosYaml()
    get_obj.get_nacos_yaml(1)
