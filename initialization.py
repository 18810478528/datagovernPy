import os

import nacos

from config import BasePathConfig
from nacos_conf import NacosConfig


class Initialization(object):
    """初始化
    """
    def __init__(self):
        server_address = NacosConfig.server_address
        name_space = NacosConfig.name_space
        self.data_id = NacosConfig.data_id
        self.group = NacosConfig.group
        # no auth mode
        self.client = nacos.NacosClient(server_address, namespace=name_space)

    @staticmethod
    def dir_initialization():
        """文件夹
        :return:
        """
        for key, own_path in BasePathConfig.__dict__.items():
            if '__' not in key and os.path.exists(own_path) == 0:
                os.mkdir(own_path)

    def nacos_initialization(self):
        """配置文件初始化
        :return:
        """
        # get config
        config_text = self.client.get_config(self.data_id, self.group)
        config_text = config_text.replace('\r', '')
        with open('config.py', 'w') as f:
            f.write(config_text)

    def nacos_add_watcher(self):
        """nacos观察者
        :return:
        """
        self.client.add_config_watcher(self.data_id, self.group, self.nacos_initialization)
