import os

import nacos

from config import BasePathConfig


class Initialization(object):
    """初始化
    """
    @staticmethod
    def dir_initialization():
        """文件夹
        :return:
        """
        for key, own_path in BasePathConfig.__dict__.items():
            if '__' not in key and os.path.exists(own_path) == 0:
                os.mkdir(own_path)

    @staticmethod
    def nacos_initialization():
        """配置文件初始化
        :return:
        """
        SERVER_ADDRESSES = "http://10.0.46.55:8848"
        NAMESPACE = "public"
        data_id = "data-govern-flask.text"
        group = "DEFAULT1_GROUP"
        # no auth mode
        client = nacos.NacosClient(SERVER_ADDRESSES, namespace=NAMESPACE)
        # get config
        config_text = client.get_config(data_id, group)
        config_text = config_text.replace('\r', '')
        os.remove('config.py')
        with open('config.py', 'w') as f:
            f.write(config_text)


if __name__ == '__main__':
    Initialization.nacos_initialization()