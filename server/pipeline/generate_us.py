from server.lib.logger import get_logger
from server.lib.prompt import build_generate_us_prompt
from server.lib.ollama import generate
from server.lib.save import (
  save_generated_us_result,
  save_detailed_generated_us_result,
)
from server.lib.fetch import (
  fetch_analyzed_routes,
  fetch_combined_analyzed_results
)
from fastapi import HTTPException, Request
import json


async def generate_us(request: Request, entry_id: str, model: str):
  logger = get_logger(entry_id)
  logger.info(f"[generate_us] START entry_id=\"{entry_id}\" model=\"{model}\"")

  results = []
  route_list = fetch_analyzed_routes(entry_id)

  for i, route_file in enumerate(route_list, 1):
    source_data = fetch_combined_analyzed_results(
      entry_id, 
      route_file
    )

    if source_data is None:
      logger.warning(f"[generate_us] SKIP route {i} (no source_data)")
      continue

    try:
      generated = await generate(
        request=request,
        model=model, 
        prompt=build_generate_us_prompt(source_data)
      )
      result = json.loads(generated["response"])
      user_story = result.get("user_story","")
      results.append(user_story)
      save_detailed_generated_us_result(entry_id, {
        "source_data": source_data,
        "user_story": user_story
      })
      logger.info(f"[generate_us] route {i}/{len(route_list)} → done")

    except json.JSONDecodeError as e:
      logger.info(f"[generate_us] {i}/{len(route_list)} → failed")
      raise HTTPException(status_code=502, detail=f"Invalid JSON generated: {str(e)}") from e
    
    except Exception as e:
      logger.info(f"[generate_us] {i}/{len(route_list)} → failed")
      raise HTTPException(status_code=502, detail=f"User story generation failed: {str(e)}") from e

  save_generated_us_result(entry_id, results)
  logger.info(f"[generate_us] DONE entry_id=\"{entry_id}\" count={len(results)}")
  return results