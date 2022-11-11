from cube.cube_algorithm.extract_abstract.abstract import ExtractAbstract
from cube.cube_tools.data_search.func import DataSearchBase, BasePara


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
        oil_name = self.get_object_name(['油田.名称', '油田==名称', '所属.油田'])
        # # 获取区块
        block_name = self.get_object_name(['区块==名称'])
        drilling_fluid_info_list = self.drilling_fluid_info_list(['钻井液.体系', '钻井液.类型'], self.well_id, block_name, oil_name, stratum)
        return drilling_fluid_info_list


class SearchComponents(DataSearchBase):
    """搜索组件数据
    """
    @staticmethod
    def attribute_names(art_type):
        """需要获取的属性值
        """
        if art_type == '钻井井史':
            attributes = BasePara.history_attributes
        else:
            attributes = BasePara.geology_attributes
        return attributes

    def get_search_components_data(self, art_type, file_fast):
        """获取组件需要的数据返回
        """
        oil_name, block_name, stratum, data = '', '', '', {'井号': self.well_id}
        attributes = self.attribute_names(art_type)
        # 获取属性数据
        for attribute in attributes:
            val = self.get_object_name([attribute]).replace('m', '')
            data[attribute.replace('.', '')] = val
            if not stratum and attribute in ['完钻.层位', '井底.地层', '目的层']:
                stratum = val
        # 获取研究对象标签
        # # 获取盆地, 获取油田, 获取区块
        basin_name = self.get_object_name(['盆地==名称'])
        oil_name, block_name = self.get_object_name(['油田.名称', '油田==名称', '所属.油田']), self.get_object_name(['区块==名称'])
        labels_val = [basin_name, oil_name, block_name, self.well_id, stratum]
        data['研究对象'] = ';'.join(labels_val)
        # 获取非地质类对象
        labels_val = []
        not_obj_labels = ['钻井液.体系', '钻井液.类型']
        for label in not_obj_labels:
            label_val = self.get_object_name([label])
            if label_val and label_val in BasePara.not_obj_fluid_list:
                labels_val.append(label_val)
        data['非地质类对象'] = ';'.join(labels_val)
        # 获取摘要
        abstract_obj = ExtractAbstract()
        result = abstract_obj.chinese_abstract(file_fast, 3, 1)
        data['摘要'] = result['abstract']
        data['正文文本'] = result['file_text']
        data['业务分类'] = '井筒工程;钻井工程;'+art_type
        data['标题'] = self.well_id+art_type
        # 获取对象属性
        obj_data = {}
        if block_name:
            obj_data['区块'] = {'名称': block_name, '所属油田': oil_name}
        if stratum:
            obj_data['地层'] = {'层位': stratum, '所属盆地': basin_name}
        obj_data['井'] = {'井号': self.well_id, '所属区块': block_name, '所属油田': oil_name, '目的层': stratum}
        data['obj_label'] = obj_data
        return data


if __name__ == '__main__':
    obj = SearchComponents('1-1-斜更91')
    res = obj.get_search_components_data('钻井井史', r'C:\Users\huzhe\Desktop\高43-平7_高43-平7_1_数据标注.docx')
    print(res)
