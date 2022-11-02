from cube.cube_algorithm.extract_abstract.abstract import ExtractAbstract
from cube.cube_tools.data_search.func import DataSearchBase


class DrillingFluid(DataSearchBase):
    """钻井液数据查询
    """
    def drilling_fluid_info_list(self, concept_list, well_id, basin_name, oil_name, stratum):
        """钻井液信息
        """
        info_list = []
        for concept in concept_list:
            elem_data = self.tag_dict_list[self.tag_dict_list.data_elem.str.endswith(concept, na=False)]
            data = elem_data.data.to_list()
            for val in set(data):
                val = val.replace('m', '')
                if not val:
                    continue
                drilling_fluid_info = {'drilling_fluid': val, 'well_id': well_id, 'basin_name': basin_name,
                                       'oil_name': oil_name, 'stratum': stratum.replace('m', '')}
                info_list.append(drilling_fluid_info)
        return info_list

    def drilling_fluid_data_search(self):
        """标引查询钻井液相关
        """
        # # 获取地层
        stratum = self.get_object_name(['目的层', '完钻.层位', '井底.地层'])
        # # 获取油田
        oil_name = self.get_object_name(['油田.名称'])
        # # 获取区块
        basin_name = self.get_object_name(['区块==名称'])
        drilling_fluid_info_list = self.drilling_fluid_info_list(['钻井液.体系', '钻井液.类型'], self.well_id, basin_name, oil_name, stratum)
        return drilling_fluid_info_list


class SearchComponents(DataSearchBase):
    """搜索组件数据
    """
    @staticmethod
    def attribute_names(art_type):
        if art_type == '钻井井史':
            attributes = ['钻井.队长', '完钻.层位', '完钻.井深', '负责人', '井身.质量', '井型', '设计.井深', '固井.质量', '完钻.日期', '井别', '钻机.编号']
        else:
            attributes = ['审核人', '开钻.日期', '编写人', '完钻.日期', '录井队', '设计.井深', '井别', '编写.单位', '完井.方法', '负责人', '井底.地层']
        return attributes

    def get_search_components_data(self, art_type, file_fast):
        stratum, data = '', {}
        attributes = self.attribute_names(art_type)
        # 获取属性数据
        for attribute in attributes:
            val = self.get_object_name([attribute]).replace('m', '')
            data[attribute.replace('.', '')] = val
            if attribute in ['完钻.层位', '井底.地层']:
                stratum = val
        # 获取文档标签
        labels = ['油田.名称', '区块==名称']
        labels_val = []
        for label in labels:
            label_val = self.get_object_name([label])
            labels_val.append(label_val)
        labels_val.extend([self.well_id, stratum, art_type])
        data['文档标签'] = ';'.join(labels_val)
        # 获取摘要
        abstract_obj = ExtractAbstract()
        result = abstract_obj.chinese_abstract(file_fast, 3, 1)
        data['摘要'] = result['abstract']
        data['正文文本'] = result['file_text']
        data['知识类型筛选标签'] = art_type
        data['标题'] = self.well_id+art_type
        return data


if __name__ == '__main__':
    obj = SearchComponents('高891-16')
    res = obj.get_search_components_data('完井地质总结', 'group1/M00/00/3F/CgAuN2NbdDCAYnOUAADh0htQS0Q97.docx')
    print(res)
