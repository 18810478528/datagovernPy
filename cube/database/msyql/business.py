from cube.database.msyql.sql_base_func import BaseSqlOP


class BusinessSql(BaseSqlOP):
    """ 业务表mysql操作
    """
    def select_all(self):
        sql = "SELECT id,name,version,function_type,algorithm_type,uuid FROM business WHERE 1=1"
        self.cur.execute(sql)
        results = self.cur.fetchall()
        return results

    def select_one(self, uuid):
        sql = "SELECT name,version,function_type,algorithm_type FROM business WHERE uuid=%s"
        self.cur.execute(sql, (uuid,))
        result = self.cur.fetchone()
        return result

    def insert_one(self, *args):
        sql = "INSERT INTO business(name,version,function_type,algorithm_type,uuid) VALUES(%s,%s,%s,%s,%s)"
        self.cur.execute(sql, (*args,))

    def delete_one(self, uuid):
        sql = "DELETE FROM business where uuid=%s"
        self.cur.execute(sql, (uuid,))


class WordsDictSql(BaseSqlOP):
    """词库mysql操作
    """
    def select_some(self, business_uuid):
        sql = "SELECT id,name,uuid FROM words_dict1 WHERE business_uuid=%s"
        self.cur.execute(sql, (business_uuid,))
        results = self.cur.fetchall()
        return results

    def insert_one(self, *args):
        sql = "INSERT INTO words_dict1(name, uuid, business_uuid) VALUES(%s,%s,%s)"
        self.cur.execute(sql, (*args,))

    def delete_one(self, uuid):
        sql = "DELETE FROM words_dict1 where uuid=%s"
        self.cur.execute(sql, (uuid,))


class ModelFileSql(BaseSqlOP):
    """模型文件mysql操作
    """
    def select_some(self, business_uuid):
        sql = "SELECT id,name,uuid FROM model_files WHERE business_uuid=%s"
        self.cur.execute(sql, (business_uuid,))
        results = self.cur.fetchall()
        return results

    def insert_one(self, *args):
        sql = "INSERT INTO model_files(name, uuid, business_uuid) VALUES(%s,%s,%s)"
        self.cur.execute(sql, (*args,))

    def delete_one(self, uuid):
        sql = "DELETE FROM model_files where uuid=%s"
        self.cur.execute(sql, (uuid,))
