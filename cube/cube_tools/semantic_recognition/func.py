

class SemanticPara:
    type_code_list = ['b_', 'o_', 'po', 'v_', 'pm']
    not_center_words = ['井', '井筒', '深度', '钻井', '测试']
    not_ontology_list = ['井', '井筒', '构造.单元', '开发.单元', '钻井', '定向.钻进', '钻井.地质.设计']
    special_title_words = ['日志', '日数据', '月志', '月数据']
    array_combination_len = 5  # 组合元素个数
    real_words_max_len = 10  # 去语义网的词的最大个数
    center_in_origin_score = 0  # 中心词在原文出现的重要度
    max_related_score = 0.009  # 最小关联度
    origin_special_score = 1.2  # 查找本体专业词分数
    origin_general_score = 0.8  # 查找本体通用词分数
    min_contain_num = 3  # 本体需要满足最少包含几个词
    origin_is_head_score = 1.2  # 原文是标题加分
