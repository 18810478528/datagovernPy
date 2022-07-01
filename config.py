#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os


class BasePathConfig:
    root_path = os.getcwd()
    templates_path = root_path+'/templates/'
    static_path = root_path + '/static/'
    logs_path = root_path+'/logs/'
    upload_path = root_path+'/../ontology_data/'
    data_path = root_path+'/data/'


class MysqlConfig:
    host = '10.0.47.165'
    port = 3306
    db_name = 'cube_admin'
    mysql_user = 'admin'
    mysql_password = 'Bmzt2016_mysql'


class GraphDBConfig:
    db = 'neo4j'
    url = 'bolt://10.0.46.127:7687'
    auth = ('neo4j', '123456')


class MongoDBConfig:
    host = '10.0.46.53'
    port = 27017
    user = 'admin'
    user1 = 'bmsmart'
    pwd = 'Bmzt2016_admin'
    pwd1 = 'Bmzt2016_mongodb'
    db = 'data_db_govern'
    db_files = 'data_db_govern_files'


class RedisConfig:
    host = '10.0.46.130'
    port = 46379
    db = 15
    pwd = 'Bmzt2016_redis'


class FastDfsConfig:
    host = '10.0.46.130'
    port = 44144


class ProjectConfig:
    host = '0.0.0.0'
    port = '5001'
    mode_name = 'development'


class LoggingConfig:
    maxBytes = 1024 * 1024 * 30
    backup_count = 20


class GunicornConfig:
    bind = '0.0.0.0:'+ProjectConfig.port
    debug = True
    daemon = True
    workers = 2
    timeout = 1000
    loglevel = 'error'
    worker_class = 'gevent'
    logconfig_dict = {'version': 1,
                      'disable_existing_loggers': False,
                      'root':
                          {'level': 'INFO',
                           'handlers': ['console']},
                      'loggers':
                          {'gunicorn.error':
                               {'level': 'ERROR',
                                'handlers': ['error_file'],
                                'propagate': 1,'qualname': 'gunicorn.error'},
                           'gunicorn.access':
                               {'level': 'INFO',
                                'handlers': ['access_file'],
                                'propagate': 0,'qualname':
                                    'gunicorn.access'}},
                      'handlers':
                          {'error_file':
                               {'class': 'logging.handlers.RotatingFileHandler',
                                'maxBytes': LoggingConfig.maxBytes,
                                'backupCount': LoggingConfig.backup_count,
                                'encoding': 'utf8',
                                'formatter': 'generic',
                                'filename': BasePathConfig.logs_path + 'error.log'},
                           'access_file':
                               {'class': 'logging.handlers.RotatingFileHandler',
                                'maxBytes': LoggingConfig.maxBytes,
                                'backupCount': LoggingConfig.backup_count,
                                'encoding': 'utf8',
                                'formatter': 'generic',
                                'filename': BasePathConfig.logs_path + 'access.log'},
                           'console':
                               {'class': 'logging.StreamHandler','level': 'INFO','formatter': 'generic'}
                           },
                      'formatters': {
                          'generic': {'format': '[%(process)d] [%(asctime)s] %(levelname)s [%(filename)s:%(lineno)s] %(message)s',
                                      'datefmt': '[%Y-%m-%d %H:%M:%S %z]',
                                      'class': 'logging.Formatter'}
                          }
                      }

