import logging

import pymysql

from config import MysqlConfig


host = MysqlConfig.host
port = MysqlConfig.port
mysql_user = MysqlConfig.mysql_user
mysql_password = MysqlConfig.mysql_password


class BaseSqlOP(object):
    """mysql 初始化
    """
    def __init__(self, db_name, table_name):
        self.db_con = pymysql.connect(host=host, port=port, user=mysql_user,
                                      passwd=mysql_password,
                                      db=db_name,
                                      charset='UTF8')
        self.cur = self.db_con.cursor(cursor=pymysql.cursors.DictCursor)
        self.table_name = table_name

    def db_commit(self):
        try:
            self.db_con.commit()
        except Exception as e:
            self.db_con.rollback()
            raise e

    def db_close(self):
        self.cur.close()
        self.db_con.close()

    # def select(self, is_all, *args, **kwargs):
    #     try:
    #         sql = "(select %s from %s where %s='%s')" % \
    #               (','.join(args), self.table_name, list(kwargs.keys())[0], list(kwargs.values())[0])
    #         self.cur.execute(sql)
    #         if is_all == 1:
    #             results = self.cur.fetchall()
    #         else:
    #             results = self.cur.fetchone()
    #         return results
    #     except Exception as e:
    #         raise e
    #
    # def insert(self, form_dict):
    #     try:
    #         data = ['\'%s\''.strip() % v for k, v in form_dict.items()]
    #         sql = "insert into " + self.table_name + " values(0," + ','.join(data) + ')'
    #         self.cur.execute(sql)
    #         self.db_con.commit()
    #     except Exception as e:
    #         self.db_con.rollback()
    #         raise e
    #
    # def update(self, primary_key, form_dict):
    #     try:
    #         update_list = [k + "=" + '\'%s\''.strip() % v
    #                        for k, v in form_dict.items()]
    #         option = " where file_id='%s'" % primary_key
    #         sql = "update " + self.table_name + " set " + ','.join(update_list)
    #         sql += option
    #         self.cur.execute(sql)
    #         self.db_con.commit()
    #     except Exception as e:
    #         self.db_con.rollback()
    #         raise e
    #
    # def delete(self, file_id):
    #     try:
    #         sql = "delete from `%s` where file_id=%d" % (self.table_name, int(file_id))
    #         self.cur.execute(sql)
    #         self.db_con.commit()
    #     except Exception as e:
    #         self.db_con.rollback()
    #         raise e


class TableSqlOP(object):
    """数据库表创建
    attr：
        db_name：数据库名称
        table_name：表名称
    """
    def __init__(self, db_name, table_name):
        self.db_name = db_name
        self.table_name = table_name

    def create_table(self, create_sql):
        """
        创建表
        :param create_sql: sql语句
        :return:
        """
        mysql_obj = BaseSqlOP(self.db_name, self.table_name)
        mysql_obj.cur.execute(create_sql)
        mysql_obj.db_con.commit()
        mysql_obj.db_close()
        del mysql_obj

    def delete_table(self, delete_sql):
        mysql_obj = BaseSqlOP(self.db_name, self.table_name)
        mysql_obj.cur.execute(delete_sql)
        mysql_obj.db_con.commit()
        mysql_obj.db_close()
        del mysql_obj
