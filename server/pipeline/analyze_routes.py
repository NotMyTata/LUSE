from server.lib.logger import get_logger
from server.lib.prompt import build_analyze_routes_prompt
from server.lib.fetch import (
  fetch_laravel_version,
  fetch_filter_routes,
  fetch_source_code
)
from server.lib.save import save_routes_result
from server.lib.ollama import generate
from fastapi import HTTPException, Request
from pathlib import Path
import json


async def analyze_routes(request: Request, entry_id: str, model: str):
  logger = get_logger(entry_id)
  logger.info(f"[analyze_routes] START entry_id=\"{entry_id}\" model=\"{model}\"")

  results = []
  routes_list = fetch_filter_routes(entry_id)
  
  for i, route_file in enumerate(routes_list, 1):
    file_path = Path(route_file)
    source_code = fetch_source_code(entry_id, file_path)

    if source_code is None:
      logger.warning(f"[analyze_routes] SKIP \"{route_file}\" (no source)")
      continue

    try:
      generated = await generate(
        request=request,
        model=model, 
        prompt=build_analyze_routes_prompt(source_code, fetch_laravel_version(entry_id))
      )
      result = json.loads(generated["response"])
      results.extend(result.get("routes", []))
      logger.info(f"[analyze_routes] {i}/{len(routes_list)} → done")

    except Exception as e:
      logger.info(f"[analyze_routes] {i}/{len(routes_list)} → failed")
      raise HTTPException(status_code=502, detail=f"Route generation failed for {route_file}: {str(e)}") from e

  save_routes_result(entry_id, results)
  logger.info(f"[analyze_routes] DONE entry_id=\"{entry_id}\" count={len(results)}")
  return results
