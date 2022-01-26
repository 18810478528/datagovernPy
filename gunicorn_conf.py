#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import gevent.monkey

from config import GunicornConfig, BasePathConfig

gevent.monkey.patch_all()

debug = GunicornConfig.debug
loglevel = 'error'

bind = GunicornConfig.bind

daemon = GunicornConfig.daemon

# 启动的进程数
workers = GunicornConfig.workers
worker_class = 'gevent'

# 最大请求时间
timeout = GunicornConfig.timeout

logconfig_dict = {
    'version':1,
    'disable_existing_loggers': False,
    "root": {
          "level": "INFO",
          "handlers": ["console"]
    },
    'loggers':{
        "gunicorn.error": {
            "level": "ERROR",# 打日志的等级可以换的，下面的同理
            "handlers": ["error_file"], # 对应下面的键
            "propagate": 1,
            "qualname": "gunicorn.error"
        },

        "gunicorn.access": {
            "level": "INFO",
            "handlers": ["access_file"],
            "propagate": 0,
            "qualname": "gunicorn.access"
        }
    },
    'handlers':{
        "error_file": {
            "class": "logging.handlers.RotatingFileHandler",
            'maxBytes': 1024*1024*30,  # 30 MB
            'backupCount': 10,
            'encoding': 'utf8',
            "formatter": "generic",
            "filename": BasePathConfig.logs_path + "error.log"
        },
        "access_file": {
            "class": "logging.handlers.RotatingFileHandler",
            'maxBytes': 1024*1024*30,
            'backupCount': 10,
            'encoding': 'utf8',
            'formatter': 'generic',
            "filename": BasePathConfig.logs_path + "access.log",
        },
        'console': {
            'class': 'logging.StreamHandler',
            'level': 'INFO',
            'formatter': 'generic',
        },
    },
    'formatters':{
        "generic": {
            "format": "[%(process)d] [%(asctime)s] %(levelname)s [%(filename)s:%(lineno)s] %(message)s",
            "datefmt": "[%Y-%m-%d %H:%M:%S %z]",
            "class": "logging.Formatter"
        }
    }
}
