from server.lib.logger import get_logger
from server.lib.fetch import fetch_version_from_composer_json
from server.lib.save import save_init_result
from server.lib.other import generate_entry_id
from datetime import datetime

async def init_project(project_path: str, model: str):
  entry_id = generate_entry_id()

  logger = get_logger(entry_id)
  logger.info(f"[init_project] START entry_id=\"{entry_id}\" project_path=\"{project_path}\" model=\"{model}\"")
  version = fetch_version_from_composer_json(project_path)
  
  result = {
    "entry_id": entry_id,
    "project_path": project_path,
    "version": version,
    "model": model,
    "created_at": str(datetime.now())
  }

  save_init_result(entry_id, result)
  logger.info(f"[init_project] DONE entry_id=\"{entry_id}\" count={len(result)}")
  return result