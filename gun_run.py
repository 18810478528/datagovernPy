#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 初始化操作
from initialization import Initialization
from setting import setup_log

init_obj = Initialization()
init_obj.nacos_initialization()
init_obj.dir_initialization()

import gevent.monkey
gevent.monkey.patch_all()
from gunicorn.app.base import BaseApplication

from config import GunicornConfig
from manage import app


class StandaloneApplication(BaseApplication):
    """
    Custom application
    """

    def init(self, parser, opts, args):
        pass

    def __init__(self, app):
        # 项目日志
        setup_log('development')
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
        return self.application


if __name__ == "__main__":
    StandaloneApplication(app).run()


