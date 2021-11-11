import re


model_type_api = {
    'docx_split': '/fra/docx_split/single',
    'docx_hierarchy_split': '/fra/docx_hierarchy_split/single',
    'text_seg': '/seg/text_segmentation/single',
    'text_card': '/card/text_cardization/single',
    'key_word': '/keyword/keyword_analysis/single',
    'classify': '/classify/bert_classify/single',
    'attribute': '/attribute/attribute_regex/single',
    "relation": "/relation/relation_dict/single",
    "ner_bulk": "/ner/dict-and-dl-ner/bulk"
}


def txt_to_dict(txt_path):
    """
    txt转换为字典
    :param txt_path:
    :return:
    """
    words_dict = {}
    with open(txt_path, 'r', encoding='utf-8') as f:
        for line in f.readlines():
            line = line.strip('\n')  # 去掉换行符\n
            split_line = re.split(r"\s*", line)  # 将每一行以空格为分隔符转换成列表
            if len(split_line) == 1:
                split_line.append(' ')
            if words_dict.get(split_line[0]):
                words_dict[split_line[0]].append(split_line[1])
            else:
                words_dict[split_line[0]] = [split_line[1]]
    return words_dict


if __name__ == '__main__':
    res = txt_to_dict('/home/huzhe/Desktop/test.txt')
    print(res)

