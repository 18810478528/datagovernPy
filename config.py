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
    timeout = 1000


class BasePathConfig:
    root_path = os.getcwd()
    templates_path = root_path + '/templates/'
    static_path = root_path + '/static/'
    logs_path = root_path + '/logs/'
    upload_path = root_path + '/../ontology_data/'


class MysqlConfig:
    host = '10.0.47.165'
    # host = '127.0.0.1'
    port = 3306
    db_name = 'cube_admin'
    mysql_user = 'admin'
    mysql_password = 'Bmzt2016_mysql'


class GraphDBConfig:
    db = "neo4j"
    # url = "bolt://10.0.46.53:7687"
    # auth = ("neo4j", "root")
    url = "bolt://10.0.46.242:7687"
    auth = ("neo4j", "Bmzt2016_neo4j")
    graph_import_path = r"D:\OwnSoftware_data\Neo4jDesktop\\relate-data\dbmss\dbms-09883d1c-f58e-4a56-ae34-521b9d0d285c\import\\"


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


class FastDfsConfig:
    # host = "10.0.45.231"
    # port = 22122
    host = "10.0.46.130"
    port = 44144

