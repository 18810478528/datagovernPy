from cube.database.msyql.sql_base_func import TableSqlOP
from config import MysqlConfig

if __name__ == '__main__':
    db_name = MysqlConfig.db_name
    sql_obj = TableSqlOP(db_name, 'business')
    business_create_sql = "CREATE TABLE IF NOT EXISTS `business`(" \
                 "`id` INT(4) AUTO_INCREMENT," \
                 "`name` VARCHAR(20) NOT NULL COMMENT '业务名称'," \
                 "`version` VARCHAR(10) NOT NULL COMMENT '业务版本'," \
                 "`function_type` VARCHAR(10) NOT NULL COMMENT '功能名称'," \
                 "`algorithm_type`  VARCHAR(20) NOT NULL COMMENT '算法类型'," \
                 "`uuid` VARCHAR(10) NOT NULL COMMENT '唯一标识'," \
                 "`create_date` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间'," \
                 "`update_date` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'," \
                 "PRIMARY KEY (`id`)," \
                 "UNIQUE Index uuid_index (uuid)" \
                 ")ENGINE=InnoDB DEFAULT CHARSET='utf8mb4' COMMENT='语义魔方业务表'"
    sql_obj.create_table(business_create_sql)

    model_files_create_sql = "CREATE TABLE IF NOT EXISTS `model_files`(" \
                            "`id` INT(4) AUTO_INCREMENT," \
                            "`name` VARCHAR(20) NOT NULL COMMENT '模型名称'," \
                            "`uuid` VARCHAR(10) NOT NULL COMMENT '唯一标识'," \
                            "`business_uuid` VARCHAR(10) NOT NULL COMMENT '业务唯一标识'," \
                            "`create_date` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间'," \
                            "`update_date` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'," \
                            "PRIMARY KEY (`id`)," \
                            "UNIQUE Index uuid_index (uuid)" \
                            ")ENGINE=InnoDB DEFAULT CHARSET='utf8mb4' COMMENT='模型文件表'"
    sql_obj.create_table(model_files_create_sql)

    words_dict_create_sql = "CREATE TABLE IF NOT EXISTS `words_dict1`(" \
                            "`id` INT(4) AUTO_INCREMENT," \
                            "`name` VARCHAR(20) NOT NULL COMMENT '字典名称'," \
                            "`uuid` VARCHAR(10) NOT NULL COMMENT '唯一标识'," \
                            "`business_uuid` VARCHAR(10) NOT NULL COMMENT '业务唯一标识'," \
                            "`create_date` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间'," \
                            "`update_date` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'," \
                            "PRIMARY KEY (`id`)," \
                            "UNIQUE Index uuid_index (uuid)" \
                            ")ENGINE=InnoDB DEFAULT CHARSET='utf8mb4' COMMENT='字典表'"
    sql_obj.create_table(words_dict_create_sql)

