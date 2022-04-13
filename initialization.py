import json
import os

import nacos

from config import BasePathConfig
from cube.cube_tools.ontology.produce.wods_dict_to_redis import WordsToRedis


class Initialization(object):
    """初始化
    """
    def __init__(self):
        if os.path.exists('nacos_conf.json'):
            with open('nacos_conf.json', 'r') as f:
                nacos_conf = json.load(f)
            server_address = nacos_conf['server_address']
            name_space = nacos_conf['name_space']
            self.data_id = nacos_conf['data_id']
            self.group = nacos_conf['group']
            # no auth mode
            self.client = nacos.NacosClient(server_address, namespace=name_space)

    @staticmethod
    def dir_initialization():
        """文件夹
        :return:
        """
        from config import BasePathConfig
        for key, own_path in BasePathConfig.__dict__.items():
            if '__' not in key and os.path.exists(own_path) == 0:
                os.mkdir(own_path)

    def nacos_initialization(self):
        """配置文件初始化
        :return:
        """
        # get config
        if os.path.exists('nacos_conf.json'):
            config_text = self.client.get_config(self.data_id, self.group)
            config_text = config_text.replace('\r', '')
            if os.path.exists('manage'):
                with open('manage/config.py', 'w') as f:
                    f.write(config_text)
            else:
                with open('config.py', 'w') as f:
                    f.write(config_text)

    def nacos_add_watcher(self):
        """nacos观察者
        :return:
        """
        self.client.add_config_watcher(self.data_id, self.group, self.nacos_initialization)

    @staticmethod
    def words_dict_initialization():
        """初始化词典
        """
        words_obj = WordsToRedis('none', data_path=BasePathConfig.root_path+r'/data/data1.csv')
        words_obj.words_to_redis(['type_code', 'measure_unit'])

