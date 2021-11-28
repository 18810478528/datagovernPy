import logging
import os

from fdfs_client.client import Fdfs_client

from config import BasePathConfig
from cube.utils.base_func import get_short_uuid


class FastDfsBase(object):
    """
    FastDfs基础操作
    """
    def __init__(self, ip, port):
        # self.tracker_conf = get_tracker_conf(BasePathConfig.fast_dfs_conf_path)
        # self.tracker_conf = get_tracker_conf('client.conf')
        self.tracker_conf = {'host_tuple': (ip,), 'port': port, 'timeout': 601, 'name': 'Tracker Pool'}
        self.client = Fdfs_client(self.tracker_conf)

    def upload_filename(self, filename):
        res = self.client.upload_by_filename(filename)
        return res

    def upload_buffer(self, buffer, ext_name):
        res = self.client.upload_by_buffer(buffer, file_ext_name=ext_name)
        return res

    def download_file(self, file_id, filename):
        # res = self.client.download_to_file(filename, file_id)
        # return res
        file_buffer = self.download_buffer(file_id)
        content = file_buffer['Content']
        with open(filename, 'wb') as f:
            f.write(content)

    def download_buffer(self, file_id):
        res = self.client.download_to_buffer(file_id)
        return res

    def delete_file(self, file_id):
        res = self.client.delete_file(file_id)
        return res

    def dataframe_to_fast(self, data):
        """dataframe 保存csv到fast
        :param data:
        :return:
        """
        file_uuid = get_short_uuid()
        file_path = BasePathConfig.upload_path+file_uuid+'.csv'
        try:
            data.to_csv(file_path, index=False, encoding='utf_8_sig')
            res = self.upload_filename(file_path)
            remote_file_id = res['Remote file_id'].decode()
        except IOError as e:
            raise e
        finally:
            if os.path.exists(file_path):
                os.remove(file_path)
        return remote_file_id


if __name__ == '__main__':
    fast_dfs = FastDfsBase('10.0.45.231', 22122)
    # for i in [
    #     'group1/M00/00/2F/CgAugmDAdqqAZdoZAACTKDy9Tnw5073292',
    # ]:
    #     delete_res = fast_dfs.delete_file(i.encode())
    #     print(delete_res)
    # 'group1/M00/00/F1/CgAt52GcMIuAD3tOAAAADvR7W1A689.csv'
    # 'group1/M00/00/F1/CgAt52GjdNKACsrRADTpCCMH5D006.docx'
    # res1 = fast_dfs.upload_filename(r'C:\Users\huzhe\Downloads\123.docx')
    # print(res1)
    # file_id = 'group1/M00/00/F1/CgAt52GjdNKACsrRADTpCCMH5D006.docx'
    # fast_dfs.download_file(file_id.encode(), './test.docx')








