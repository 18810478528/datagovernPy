import pandas as pd

from cube.database.mongo.base_func import MongoDBOP
from cube.utils.para import co_head, co_branch_split


class LinearFeedbackSupplement(object):
    """线性结果反馈补充本体
    """
    @staticmethod
    def supplement_main(co_label_name, linear_path):
        split_fh = co_branch_split
        # 筛选有改变的元素
        linear_data = pd.read_excel(linear_path, engine="openpyxl")
        linear_data = linear_data.dropna(axis=0, subset=['要素名称'])
        linear_data = linear_data[(linear_data['同义词'].notna()) |
                                  (linear_data['继承关系'].notna()) |
                                  (linear_data['必须删除的继承'].notna())]
        linear_data.replace(r'；', split_fh, regex=True, inplace=True)
        mongo_obj = MongoDBOP()
        co_data = mongo_obj.get_to_dataframe(co_label_name, co_head)
        update_data = []
        for index, row in linear_data.iterrows():
            name, synonym, inherit, inherit_del = row['要素名称'], row['同义词'], row['继承关系'], row['必须删除的继承']
            if pd.isna(name):
                continue
            name = name.split('/')[0]
            co_data1 = co_data[co_data['concept'] == name]
            # 补充同义词
            if pd.isna(synonym) == 0 and synonym.strip():
                co_data1['synonym'].fillna('', inplace=True)
                co_data1['synonym'] = co_data1['synonym']+split_fh+synonym
            # 补充继承
            if pd.isna(inherit) == 0 and inherit.strip():
                co_data1['synonym'].fillna('', inplace=True)
                co_data1['inherit'] = co_data1['inherit']+split_fh+inherit
            # 删除继承
            if pd.isna(inherit_del) == 0 and inherit_del.strip():
                co_data1['synonym'].fillna('', inplace=True)
                re_str = r'^{0}$|^{0}{1}|{1}{0}{1}|{1}{0}$'.format(inherit_del, split_fh)
                re_str = re_str.replace('.', r'\.')
                co_data1['inherit'].replace(re_str, split_fh, regex=True, inplace=True)
            update_data.append(co_data1)
        # 拼接
        update_data = pd.concat(update_data)
        # 替换
        co_data = pd.concat([co_data, update_data])
        co_data.drop_duplicates(subset=['rowID', 'concept'], keep='last', inplace=True)
        mongo_obj.insert_dataframe(co_label_name, co_data)
