

class BaseConstant:
    # 默认表头
    # # 胜利油田数据治理临时设置
    default_table_head1 = ['设计', '实际', '井底地层', '界', '系', '统', '组', '段']
    # # 大庆油田测试临时设置
    default_table_head2 = ['X，m', 'Y，m', '井位设计', '地质分层']
    default_table_head = default_table_head1+default_table_head2
    # pp不能作为表头
    pp_not_pp_list = ['钻井液体系']
    # 括号里不能作为单位
    brackets_val_not_unit = ['X', 'Y']
    # 表格特殊情况
    special_table_record = {'实际靶点座标、靶心距、井底座标计算结果': ['☆', '数据', '靶', '东西南', '北位移', '靶点'],
                            '实际靶点坐标、靶心距、井底坐标计算结果': ['☆', '数据', '靶', '东西南', '北位移', '靶点']}
