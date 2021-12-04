from cube.database.mongo.base_func import MongoDBOP
from cube.utils.para import co_head


class ReportsSupplementCO(object):
    """报告补充本体
    """
    def __init__(self, co_label_name, identify_collection):
        self.co_label_name = co_label_name
        self.identify_collection = identify_collection

    def report_supplement_co(self):
        mongo_obj = MongoDBOP()
        co_data = mongo_obj.get_to_dataframe(self.co_label_name, co_head)
        identify = mongo_obj.get_to_dataframe(self.identify_collection, ['rowID'])




