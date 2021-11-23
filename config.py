import os


class ProjectConfig:
    host = '10.0.46.79'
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
    logs_path = root_path + '/logs/'


class GraphDBConfig:
    db = "neo4j"
    url = "bolt://10.0.46.53:7687"
    auth = ("neo4j", "root")
    # url = "bolt://10.0.43.194/:7687"
    # auth = ("neo4j", "123456")


class MongoDBConfig:
    host = '10.0.46.53'
    port = '27017'
    user = 'admin'
    pwd = 'Bmzt2016_admin'
    db = 'data_db_govern'


class RedisConfig:
    host = '10.0.46.130'
    port = 46379
    db = 15
    pwd = 'Bmzt2016_redis'