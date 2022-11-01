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
                return data[0]
        return ''
