from server.lib.logger import get_logger
from server.lib.prompt import build_analyze_functions_prompt
from server.lib.ollama import generate
from server.lib.fetch import (
  fetch_analyzed_routes,
  fetch_laravel_version,
  fetch_function_snippet
)
from server.lib.save import save_functions_result
from server.lib.other import get_index, resolve_controller
from fastapi import HTTPException, Request
import json

async def analyze_functions(request: Request, entry_id: str, model: str):
  logger = get_logger(entry_id)
  logger.info(f"[analyze_functions] START entry_id=\"{entry_id}\" model=\"{model}\"")
  
  results = []
  route_list = fetch_analyzed_routes(entry_id)
  controller_index = get_index(entry_id)

  for i, route in enumerate(route_list, 1):
    resolved = resolve_controller(route, controller_index)
    [source_code, class_name, function, namespace] = fetch_function_snippet(entry_id, route, resolved)
    
    if source_code is None:
      logger.warning(f"[analyze_functions] SKIP \"{class_name}.{function}\" (no source)")
      continue

    try:
      generated = await generate(
        request=request,
        model=model, 
        prompt=build_analyze_functions_prompt(
          source_code=source_code,
          laravel_version=fetch_laravel_version(entry_id),
          namespace=namespace
        )
      )
      result = json.loads(generated["response"])
      results.append({
          "namespace": namespace,
          "class": class_name,
          "function": function,
          "desc": result.get("desc", ""),
          "middleware": result.get("middleware", []),
      })
      logger.info(f"[analyze_functions] {i}/{len(route_list)} → done")

    except json.JSONDecodeError as e:
      logger.info(f"[analyze_functions] {i}/{len(route_list)} → failed")
      raise HTTPException(502, f"Invalid JSON for {class_name}.{function}: {e}") from e
    
    except Exception as e:
      logger.info(f"[analyze_functions] {i}/{len(route_list)} → failed")
      raise HTTPException(502, f"Analysis failed for {class_name}.{function}: {e}") from e

  save_functions_result(entry_id, results)
  logger.info(f"[analyze_functions] DONE entry_id=\"{entry_id}\" count={len(results)}")
  return results   