from fdfs_client.client import Fdfs_client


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
        res = self.client.download_to_file(filename, file_id)
        return res

    def download_buffer(self, file_id):
        res = self.client.download_to_buffer(file_id)
        return res

    def delete_file(self, file_id):
        res = self.client.delete_file(file_id)
        return res


if __name__ == '__main__':
    fast_dfs = FastDfsBase('10.0.45.231', 22122)
    # for i in [
    #     'group1/M00/00/2F/CgAugmDAdqqAZdoZAACTKDy9Tnw5073292',
    # ]:
    #     delete_res = fast_dfs.delete_file(i.encode())
    #     print(delete_res)
    # 'group1/M00/00/F1/CgAt52GcMIuAD3tOAAAADvR7W1A689.csv'
    # res1 = fast_dfs.upload_filename(r'C:\Users\huzhe\Downloads\reports.csv')









