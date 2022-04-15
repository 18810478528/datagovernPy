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
        BasePathConfig.logs_path = base_path_dict['logs_path']
        BasePathConfig.upload_path = base_path_dict['upload_path']
        # mysql
        mysql_dict = yaml_config_dict['mysql']
        MysqlConfig.host = mysql_dict['host']
        MysqlConfig.port = mysql_dict['port']
        MysqlConfig.db_name = mysql_dict['db_name']
        MysqlConfig.mysql_user = mysql_dict['mysql_user']
        MysqlConfig.mysql_password = mysql_dict['mysql_password']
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
        GunicornConfig.logconfig_dict = {'version': 1, 'disable_existing_loggers': False, 'root': {'level': 'INFO', 'handlers': ['console']}, 'loggers': {'gunicorn.error': {'level': 'ERROR','handlers': ['error_file'],'propagate': 1,'qualname': 'gunicorn.error'},'gunicorn.access': {'level': 'INFO','handlers': ['access_file'],'propagate': 0,'qualname': 'gunicorn.access'}},'handlers': {'error_file': {'class': 'logging.handlers.RotatingFileHandler','maxBytes': LoggingConfig.maxBytes, 'backupCount': LoggingConfig.backup_count,'encoding': 'utf8','formatter': 'generic','filename': BasePathConfig.logs_path + 'error.log'},'access_file': {'class': 'logging.handlers.RotatingFileHandler','maxBytes': LoggingConfig.maxBytes,'backupCount': LoggingConfig.backup_count,'encoding': 'utf8','formatter': 'generic','filename': BasePathConfig.logs_path + 'access.log',},'console': {'class': 'logging.StreamHandler','level': 'INFO','formatter': 'generic',},},'formatters': {'generic': {'format': '[%(process)d] [%(asctime)s] %(levelname)s [%(filename)s:%(lineno)s] %(message)s','datefmt': '[%Y-%m-%d %H:%M:%S %z]','class': 'logging.Formatter'}}}


if __name__ == '__main__':
    get_obj = GetNacosYaml()
    get_obj.get_nacos_yaml(1)
