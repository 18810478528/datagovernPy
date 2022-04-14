import logging
from concurrent_log_handler import ConcurrentRotatingFileHandler
from redis import StrictRedis

from config import BasePathConfig, RedisConfig, LoggingConfig


class Config:
    """flask 设置
    """
    # 设置密钥
    SECRET_KEY = 'wC7Nph5TK4/EtG1uW8R5ToUTOgT5dNY0ioRICmEWEiWyKpBVO2BhvdCd4nueNf7EVlpBzOp32dc+dXqNYXd/1WT2'
    # 定义redis的主机和端口
    # REDIS_HOST = RedisConfig.host
    # REDIS_PORT = RedisConfig.port
    # REDIS_PWD = RedisConfig.pwd
    # REDIS_DB = RedisConfig.db
    # 配置redis连接信息，实现状态保持，存储用户的session、邮箱验证码等信息
    # SESSION_TYPE = 'redis'
    # SESSION_REDIS = StrictRedis(host=REDIS_HOST, port=REDIS_PORT, db=REDIS_DB, password=REDIS_PWD)
    # 签名
    SESSION_USE_SIGNER = True
    # 配置session的过期时间/ session expiration time(seconds)
    PERMANENT_SESSION_LIFETIME = 21600
    # 数据大小限制
    # MAX_CONTENT_LENGTH = 300 * 1024 * 1024


# 定义开发模式的配置
class DevelopmentConfig(Config):
    DEBUG = True  # run the web as debug mode
    LOG_LEVEL = logging.DEBUG


# 定义生产模式的配置
class ProductionConfig(Config):
    DEBUG = False
    LOG_LEVEL = logging.INFO


app_mode = {
    'development': DevelopmentConfig,
    'production': ProductionConfig
}


def setup_log(config_name):
    """日志设置
    """
    # 设置日志的记录等级
    logging.basicConfig(level=app_mode[config_name].LOG_LEVEL)  # 调试debug级
    # 创建日志记录器，指明日志保存的路径、每个日志文件的最大大小、保存的日志文件个数上限
    file_log_handler = ConcurrentRotatingFileHandler(BasePathConfig.logs_path + "log.log",
                                                     maxBytes=LoggingConfig.maxBytes,
                                                     backupCount=LoggingConfig.backup_count)
    # 创建日志记录的格式 日志等级 输入日志信息的文件名 行数 日志信息
    formatter = logging.Formatter('%(asctime)s %(levelname)s %(filename)s:%(lineno)d %(message)s')
    # 为刚创建的日志记录器设置日志记录格式
    file_log_handler.setFormatter(formatter)
    # 为全局的日志工具对象（flask app使用的）添加日志记录器
    logging.getLogger().addHandler(file_log_handler)
