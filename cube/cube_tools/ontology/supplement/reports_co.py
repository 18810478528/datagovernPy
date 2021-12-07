from cube.database.mongo.base_func import MongoDBOP
from cube.utils.para import co_head


class ReportsSupplementCO(object):
    """报告补充本体
    """
    def __init__(self, co_label_name, identify_collection):
        self.co_label_name = co_label_name
        self.identify_collection = identify_collection

    def identify_analysis(self):
        """识别结果补充
        :return:
        """
        pass

    def report_supplement_co(self):
        """报告补充主函数
        :return:
        """
        mongo_obj = MongoDBOP()
        co_data = mongo_obj.get_to_dataframe(self.co_label_name, co_head)
        identify_data = mongo_obj.get_to_dataframe(self.identify_collection, ['rowID'])
        row_id_list = []
        for index, row in identify_data.iterrows():
            row_id = row['rowID']
            row_id_list.append(str(row_id))
        row_id_list = list(set(row_id_list))
        report_supplement = co_data.loc[co_data.rowID.isin(row_id_list), co_head]
        collection_name = self.co_label_name+'_report'
        mongo_obj.insert_dataframe(collection_name, report_supplement)
        return collection_name
