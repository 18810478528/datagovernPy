import pandas as pd


class DetailHandle(object):
    """概念本体一些简单的处理
    """
    @staticmethod
    def filter_special_fh(raw_path, res_path):
        data = pd.read_csv(raw_path, usecols=['rowID', 'concept', 'inherit', 'condition', 'range', 'constraint', 'feature'])
        data1 = data[data['concept'].str.contains(r'(，|、|（|《)')]
        data1.to_csv(res_path, index=False, encoding='utf_8_sig')

    @staticmethod
    def filter_co(raw_path, res_path):
        """过滤部分本体
        :param raw_path:
        :param res_path:
        :return:
        """
        data = pd.read_csv(raw_path)
        data = data.dropna(axis=0, subset=['来源'])
        data1 = data[data['来源'].str.contains('中国石化')]
        data1 = data1.drop(data[data['来源'].str.contains('数据元字典')].index)
        data1.to_csv(res_path, index=False, encoding='utf_8_sig')
