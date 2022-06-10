#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 初始化操作
from initialization import Initialization

init_obj = Initialization()
init_obj.nacos_initialization()
init_obj.dir_initialization()
init_obj.words_dict_initialization()

import gevent.monkey
gevent.monkey.patch_all()
from gunicorn.app.base import BaseApplication

from config import GunicornConfig, ProjectConfig
from manage import app
from setting import setup_log


class StandaloneApplication(BaseApplication):
    """
    Custom application
    """

    def init(self, parser, opts, args):
        pass

    def __init__(self, app):
        # 项目日志
        self.application = app
        super(StandaloneApplication, self).__init__()

    def load_config(self):
        options = {}
        for key, value in GunicornConfig.__dict__.items():
            if '__' not in key:
                options[key] = value
        config_dict = dict([(key, value) for key, value in options.items()
                           if key in self.cfg.settings and value is not None])
        for key, value in config_dict.items():
            self.cfg.set(key, value)

    def load(self):
        setup_log(ProjectConfig.mode_name)
        return self.application


if __name__ == "__main__":
    # init_obj.nacos_add_watcher()
    StandaloneApplication(app).run()


