from pathlib import Path
import json

def build_analyze_middleware_prompt(
  source_code: str, 
  laravel_version: str
):
  prompt_path = Path("prompts/analyze_middleware.md")

  prompt = prompt_path.read_text(encoding="utf-8")

  return (
      prompt
        .replace("{{ source_code }}", source_code)
        .replace("{{ laravel_version }}", laravel_version)
  )

def build_analyze_routes_prompt(
    source_code: str,
    laravel_version: str
):
  prompt_path = Path("prompts/analyze_routes.md")

  prompt = prompt_path.read_text(encoding="utf-8")

  return (
    prompt
      .replace("{{ source_code }}", source_code)
      .replace("{{ laravel_version }}", laravel_version)
  )

def build_analyze_functions_prompt(
    source_code: str,
    laravel_version: str,
    namespace: str,
):
    prompt_path = Path("prompts/analyze_functions.md")

    prompt = prompt_path.read_text(encoding="utf-8")

    return (
      prompt
      .replace("{{ source_code }}", source_code)
      .replace("{{ laravel_version }}", laravel_version)
      .replace("{{ namespace }}", namespace)
    )

def build_generate_us_prompt(
    source_data: dict,
):
    prompt_path = Path("prompts/generate_us.md")

    prompt = prompt_path.read_text(encoding="utf-8")

    return (
        prompt
        .replace("{{ source_data }}", json.dumps(
            source_data,
            ensure_ascii=False,
            indent=2
        ))
    )

def build_refine_us_prompt(
    source_data: dict,
):
    prompt_path = Path("prompts/refine_us.md")

    prompt = prompt_path.read_text(encoding="utf-8")

    return (
        prompt
        .replace(
            "{{ source_data }}",
            json.dumps(
                source_data,
                ensure_ascii=False,
                indent=2
            )
        )
    )