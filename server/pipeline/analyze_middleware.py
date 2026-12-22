from server.lib.logger import get_logger
from server.lib.prompt import build_analyze_middleware_prompt
from server.lib.ollama import generate
from server.lib.fetch import (
  fetch_laravel_version,
  fetch_middleware_config,
  fetch_filter_middleware,
  fetch_source_code
)
from server.lib.save import save_middleware_result
from server.lib.other import _find_alias, _find_group, _is_global
from fastapi import HTTPException, Request
from pathlib import Path
import json

async def analyze_middleware(request: Request, entry_id: str, model: str):
  logger = get_logger(entry_id)
  logger.info(f"[analyze_middleware] START entry_id=\"{entry_id}\" model=\"{model}\"")
  
  results = []
  mw_list = fetch_filter_middleware(entry_id)
  mw_config = fetch_middleware_config(entry_id)

  for i, mw in enumerate(mw_list, 1):
    file_path = Path(mw)
    source_code = fetch_source_code(entry_id, file_path)

    if source_code is None:
      logger.warning(f"[analyze_middleware] SKIP \"{mw}\" (no source)")
      continue

    class_name = file_path.stem
    group = _find_group(class_name, mw_config['groups'])
    alias = _find_alias(class_name, mw_config['aliases'])
    is_global = _is_global(class_name, mw_config["global"])

    try:
      generated = await generate(
        request=request,
        model=model, 
        prompt=build_analyze_middleware_prompt(
          source_code, 
          fetch_laravel_version(entry_id)
        )
      )
      result = json.loads(generated["response"])
      results.append({
          "file": str(file_path),
          "class": class_name,
          "alias": alias or "",
          "group": group or "",
          "desc": result.get("desc", ""),
          "global": is_global
      })
      logger.info(f"[analyze_middleware] {i}/{len(mw_list)} → done")

    except Exception as e:
      logger.info(f"[analyze_middleware] {i}/{len(mw_list)} → failed")
      raise HTTPException(status_code=502, detail=f"Middleware generation failed for {file_path}: {str(e)}") from e

  save_middleware_result(entry_id, results)
  logger.info(f"[analyze_middleware] DONE entry_id=\"{entry_id}\" count={len(results)}")
  return results



