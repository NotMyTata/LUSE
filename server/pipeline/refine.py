from server.lib.logger import get_logger
from server.lib.prompt import build_refine_us_prompt
from server.lib.ollama import generate
from server.lib.save import save_refined_us_result
from server.lib.fetch import fetch_generated_us
from fastapi import HTTPException, Request
import json


async def refine_us(request: Request, entry_id: str, model: str):
  source_data = fetch_generated_us(entry_id)
  logger = get_logger(entry_id)
  logger.info(f"[refine_us] START entry_id=\"{entry_id}\" input_count={len(source_data)}")

  try:
    generated = await generate(
      request=request,
      model=model, 
      prompt=build_refine_us_prompt(source_data)
    )
    result = json.loads(generated["response"])["refined_us"]
    save_refined_us_result(entry_id, result)
    logger.info(f"[refine_us] DONE entry_id=\"{entry_id}\" output_count={len(result)}")
    return result
  except json.JSONDecodeError as e:
    raise HTTPException(status_code=502, detail=f"Invalid JSON generated during refinement: {str(e)}") from e
  except Exception as e:
    raise HTTPException(status_code=502, detail=f"User story refinement failed: {str(e)}") from e