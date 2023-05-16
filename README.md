一、结构

.
├── cube                             主要代码
│  ├── admin                             管理模块 (暂时不用)
│  ├── cube_algorithm                    算法模块 (暂时基本不用)
│  ├── cube_api                          接口模块
│     ├─document_reading                     文档阅读——打四标
│     ├─docx_pretreatment                    文档预处理
│     ├─find_new_words                       新词发现
│     ├─ontology                             本体管理
│     ├─seg_mark                             分词标注
│     └─semantic_recognition                 语意识别
│  ├── cube_tools                        工具模块
│     ├─document_reading                     文档阅读——打四标
│     ├─docx_pretreatment                    文档预处理
│     ├─find_new_words                       新词发现
│     ├─ontology                             本体管理
│     ├─seg_mark                             分词标注
│     └─semantic_recognition                 语意识别
│  ├── database                          数据库模块（文件服务器，数据库，图数据库）
│  ├── utils                             公共模块（封装的基本操作，公共函数，公共常量）
│  └── __init__.py                       初始化app
├── data                                 初始文件存储
├── logs                                 日志
├── config.py                            数据库配置，路径配置
├── get_config.py                        nocos获取配置转为py文件
├── gun_run.py                           gunicorn启动，win不可用
├── initialization.py                    初始化操作
├── manage.py                            flask 启动文件
├── nacos_conf.json                      nacos_conf配置文件
├── requirements_algorithm.txt           algorithm 依赖
├── requirements_api.txt                 api 依赖
└── setting.py                           设置文件



二、启动

win调试：python manage.py

部署：源码部署
        进入python虚拟环境
        安装依赖：pip -r install requirements_api.txt
        启动： python3 gun_run.py &
        查看进程：pstree -ap|grep gun_run

打包后部署：
        打包：
                创建nacos_conf.json
                        测试环境
                        {
                          "server_address": "http://10.0.46.55:8848",
                          "name_space": "ca84a116-4080-41f5-a188-54757b7c78fe",
                          "data_id": "data-govern-python.yaml",
                          "group": "DEFAULT_GROUP"
                        }
                        开发环境
                        {
                          "server_address": "http://10.0.46.55:8848",
                          "name_space": "public",
                          "data_id": "data-govern-python.yaml",
                          "group": "DEFAULT1_GROUP"
                        }

                进入python环境，执行
                        pyinstaller -D gun_run.py --name manage --hidden-import gunicorn.glogging --hidden-import gunicorn.workers.sync --hidden-import=gunicorn.workers.ggevent
                会生成一个dist文件夹，为编译后的代码
                py2neo打包时没有生成文件夹，手动解决：
                        cd dist/manage/
                        mkdir py2neo   cd py2neo
                        vi VERSION
                        写入2021.2.3
                将初始化数据data文件夹放入dist中:
                        cp -r ./data ./dist/
        启动
                cd dist
                启动：./manage/manage &
                查看进程：pstree -ap|grep manage


三、添加接口
1. cube/__init__.py
例：
from cube.cube_api.relation_extract import relation_blue
app.register_blueprint(relation_blue)

2. cube/cube_api/功能模块/__init__.py

