import yaml


class GetNacosYaml(object):
    """nocos获取配置转为py文件
    """
    @staticmethod
    def get_nacos_yaml(config_path, content):
        # with open("./data-govern-flask.yaml", "r", encoding='utf-8') as yaml_file:
        #     content = yaml_file.read()
        yaml_config_dict = yaml.load(content, yaml.FullLoader)
        line_feed = '\n    '
        base_path_dict = yaml_config_dict['base_path']
        base_path_config = "class BasePathConfig:{0}" \
                           "root_path = os.getcwd(){0}" \
                           "templates_path = root_path+'/templates/'{0}" \
                           "static_path = root_path + '/static/'{0}" \
                           "logs_path = root_path+'{1}'{0}" \
                           "upload_path = root_path+'{2}'\n\n\n".format(
                               line_feed, base_path_dict['logs_path'], base_path_dict['upload_path'])
        mysql_dict = yaml_config_dict['mysql']
        mysql_config = "class MysqlConfig:{0}" \
                       "host = '{1}'{0}" \
                       "port = {2}{0}" \
                       "db_name = '{3}'{0}" \
                       "mysql_user = '{4}'{0}" \
                       "mysql_password = '{5}'\n\n\n".format(line_feed, mysql_dict['host'],
                                                             mysql_dict['port'], mysql_dict['db_name'],
                                                             mysql_dict['mysql_user'], mysql_dict['mysql_password'])
        graph_dict = yaml_config_dict['neo4j']
        graph_db_config = "class GraphDBConfig:{0}" \
                          "db = '{1}'{0}" \
                          "url = '{2}'{0}" \
                          "auth = ('{3}', '{4}')\n\n\n".format(line_feed, graph_dict['db'],
                                                               graph_dict['url'], graph_dict['user'], graph_dict['pwd'])
        mongo_dict = yaml_config_dict['mongo']
        mongo_db_config = "class MongoDBConfig:{0}" \
                          "host = '{1}'{0}" \
                          "port = '{2}'{0}" \
                          "user = '{3}'{0}" \
                          "pwd = '{4}'{0}" \
                          "db = '{5}'{0}" \
                          "db_files = '{6}'\n\n\n".format(line_feed, mongo_dict['host'], mongo_dict['port'],
                                                          mongo_dict['user'], mongo_dict['pwd'], mongo_dict['db'],
                                                          mongo_dict['db_files'])
        redis_dict = yaml_config_dict['redis']
        redis_config = "class RedisConfig:{0}" \
                       "host = '{1}'{0}" \
                       "port = {2}{0}" \
                       "db = {3}{0}" \
                       "pwd = '{4}'\n\n\n".format(line_feed, redis_dict['host'], redis_dict['port'],
                                                  redis_dict['db'], redis_dict['pwd'])
        fast_dict = yaml_config_dict['FastDF']
        fast_config = "class FastDfsConfig:{0}" \
                      "host = '{1}'{0}" \
                      "port = {2}\n\n\n".format(line_feed, fast_dict['host'], fast_dict['port'])
        project_dict = yaml_config_dict['project']
        project_config = "class ProjectConfig:{0}" \
                         "host = '{1}'{0}" \
                         "port = '{2}'{0}" \
                         "mode_name = '{3}'\n\n\n".format(line_feed, project_dict['host'],
                                                          project_dict['port'], project_dict['mode_name'])
        logging_dict = yaml_config_dict['logging']
        logging_config = "class LoggingConfig:{0}" \
                         "maxBytes = {1}{0}" \
                         "backup_count = {2}\n\n\n".format(line_feed,
                                                           logging_dict['maxBytes'], logging_dict['backup_count'])
        gunicorn_log_config = "{'version': 1,'disable_existing_loggers': False,'root': " \
                              "{'level': 'INFO','handlers': ['console']}," \
                              "'loggers': {'gunicorn.error': {'level': 'ERROR','handlers': " \
                              "['error_file'],'propagate': 1,'qualname': 'gunicorn.error'}," \
                              "'gunicorn.access': {'level': 'INFO','handlers': ['access_file']," \
                              "'propagate': 0,'qualname': 'gunicorn.access'}},'handlers': " \
                              "{'error_file': {'class': 'logging.handlers.RotatingFileHandler'," \
                              "'maxBytes': LoggingConfig.maxBytes, 'backupCount': LoggingConfig.backup_count," \
                              "'encoding': 'utf8','formatter': 'generic'," \
                              "'filename': BasePathConfig.logs_path + 'error.log'}," \
                              "'access_file': {'class': 'logging.handlers.RotatingFileHandler'," \
                              "'maxBytes': LoggingConfig.maxBytes,'backupCount': LoggingConfig.backup_count," \
                              "'encoding': 'utf8','formatter': 'generic','filename': " \
                              "BasePathConfig.logs_path + 'access.log',}," \
                              "'console': {'class': 'logging.StreamHandler','level': 'INFO','formatter': 'generic',},}," \
                              "'formatters': {'generic': {'format': " \
                              "'[%(process)d] [%(asctime)s] %(levelname)s [%(filename)s:%(lineno)s] %(message)s'," \
                              "'datefmt': '[%Y-%m-%d %H:%M:%S %z]','class': 'logging.Formatter'}}}"
        gunicorn_dict = yaml_config_dict['gunicorn']
        gunicorn_config = "class GunicornConfig:{0}" \
                          "bind = '0.0.0.0:'+ProjectConfig.port{0}" \
                          "debug = {1}{0}" \
                          "daemon = {2}{0}" \
                          "workers = {3}{0}" \
                          "timeout = {4}{0}" \
                          "loglevel = '{5}'{0}" \
                          "worker_class = '{6}'{0}" \
                          "logconfig_dict={7}\n\n\n".format(line_feed, gunicorn_dict['debug'], gunicorn_dict['daemon'],
                                                            gunicorn_dict['workers'], gunicorn_dict['timeout'],
                                                            gunicorn_dict['loglevel'], gunicorn_dict['worker_class'],
                                                            gunicorn_log_config)

        with open(config_path, 'w') as f:
            f.write("#!/usr/bin/env python3\n# -*- coding: utf-8 -*-\nimport os\n\n\n")
            f.write(base_path_config)
            f.write(mysql_config)
            f.write(graph_db_config)
            f.write(mongo_db_config)
            f.write(redis_config)
            f.write(fast_config)
            f.write(project_config)
            f.write(logging_config)
            f.write(gunicorn_config)


if __name__ == '__main__':
    get_obj = GetNacosYaml()
    get_obj.get_nacos_yaml(1)
