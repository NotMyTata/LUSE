from server.lib.json import save_json
from server.lib.paths import *

def save_init_result(entry_id: str, data):
  save_json(data, get_init_file_path(entry_id))

def save_filter_result(entry_id: str, data):
  save_json(data, get_filter_file_path(entry_id))

def save_middleware_result(entry_id: str, data):
  save_json(data, get_analyzed_middleware_file_path(entry_id))

def save_routes_result(entry_id: str, data):
  save_json(data, get_analyzed_routes_file_path(entry_id))

def save_functions_result(entry_id: str, data):
  save_json(data, get_analyzed_functions_file_path(entry_id))

def save_generated_us_result(entry_id: str, data):
  save_json(data, get_generated_us_file_path(entry_id))

def save_refined_us_result(entry_id: str, data):
  save_json(data, get_refined_us_file_path(entry_id))

def save_evaluation_result(entry_id: str, data):
  save_json(data, get_evaluation_file_path(entry_id))