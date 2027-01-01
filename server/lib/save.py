from server.lib.json import save_json, append_json
from server.lib.paths import (
  get_init_file_path,
  get_filter_file_path,
  get_analyzed_middleware_file_path,
  get_analyzed_routes_file_path,
  get_analyzed_functions_file_path,
  get_generated_us_file_path,
  get_detailed_generated_us_file_path,
)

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

def save_detailed_generated_us_result(entry_id: str, data):
  append_json(data, get_detailed_generated_us_file_path(entry_id))