import os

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
