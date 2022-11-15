from config import MongoDBConfig
from cube.database.mongo.base_func import MongoDBOP


class DataSearchBase(object):
    """标引查询基础类
    """
    def __init__(self, well_id):
        self.well_id = well_id
        # mongo
        mongo_obj = MongoDBOP(MongoDBConfig.db_files)
        # 标引字典列表
        self.tag_dict_list = mongo_obj.get_to_dataframe(well_id, ['data_elem', 'data'])

    def get_object_name(self, concept_list):
        """获取对象名称
        """
        for concept in concept_list:
            elem_data = self.tag_dict_list[self.tag_dict_list.data_elem.str.endswith(concept, na=False)]
            data = elem_data.data.to_list()
            if data:
                object_name = data[0]
                if len(object_name) > 2 and object_name.endswith('m'):
                    object_name = object_name[:-1]
                return object_name
        return ''


class BasePara:
    """常量
    """
    history_attributes = ['钻井.队长', '完钻.层位', '完钻.井深', '负责人', '井身.质量', '井型', '设计.井深', '固井.质量',
                          '完钻.日期', '井别', '钻机.编号', '审查人', '完井.方法', '所属.采油厂', '钻井.目的', '地理.位置',
                          '开始.搬迁.日期', '开始.安装.日期', '第一次.开钻.日期']
    geology_attributes = ['审核人', '开钻.日期', '编写人', '完钻.日期', '录井队', '设计.井深', '井别', '编写.单位', '完井.方法',
                          '负责人', '井底.地层', '钻探.目的', '完钻.依据', '施工.单位', '钻井.队号', '目的层', '地质.监督']


