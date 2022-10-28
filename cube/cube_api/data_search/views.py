import json
import logging

from flask import request

from cube.cube_api.data_search import data_search_blue
from cube.cube_tools.data_search.data_search import DrillingFluid, SearchComponents
from cube.utils.base_func import InvalidUsage, ResponseJson


@data_search_blue.route('drilling_fluid', methods=['POST'])
def drilling_fluid_data():
    """钻井液数据获取
    """
    try:
        request_json = request.get_data()
        request_dict = json.loads(request_json)
        well_id = request_dict['well_id']
        fluid_obj = DrillingFluid(well_id)
        drilling_fluid_info_list = fluid_obj.drilling_fluid_data_search()
    except Exception as e:
        logging.error(e, exc_info=True)
        raise InvalidUsage()
    return ResponseJson.to_json({'drilling_fluid_info': drilling_fluid_info_list})


@data_search_blue.route('search_components', methods=['POST'])
def search_components_data():
    """搜索组件数据获取
    """
    try:
        request_json = request.get_data()
        request_dict = json.loads(request_json)
        well_id = request_dict['well_id']
        art_type = request_dict['art_type']
        file_fast = request_dict['file_fast']
        component_obj = SearchComponents(well_id)
        data = component_obj.get_search_components_data(art_type, file_fast)
    except Exception as e:
        logging.error(e, exc_info=True)
        raise InvalidUsage()
    return ResponseJson.to_json(data)

