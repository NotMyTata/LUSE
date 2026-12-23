
import json
from server.lib.paths import get_resource_path


def load_prompt(filename: str) -> str:
    prompt_path = get_resource_path(f"prompts/{filename}")

    if not prompt_path.exists():
        raise FileNotFoundError(
            f"Prompt file not found: {prompt_path}"
        )

    return prompt_path.read_text(encoding="utf-8")


def build_analyze_middleware_prompt(
    source_code: str,
    laravel_version: str
):
    prompt = load_prompt("analyze_middleware.md")

    return (
        prompt
        .replace("{{ source_code }}", source_code)
        .replace("{{ laravel_version }}", laravel_version)
    )


def build_analyze_routes_prompt(
    source_code: str,
    laravel_version: str
):
    prompt = load_prompt("analyze_routes.md")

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
    prompt = load_prompt("analyze_functions.md")

    return (
        prompt
        .replace("{{ source_code }}", source_code)
        .replace("{{ laravel_version }}", laravel_version)
        .replace("{{ namespace }}", namespace)
    )


def build_generate_us_prompt(source_data: dict):
    prompt = load_prompt("generate_us.md")

    return prompt.replace(
        "{{ source_data }}",
        json.dumps(
            source_data,
            ensure_ascii=False,
            indent=2
        )
    )


def build_refine_us_prompt(source_data: dict):
    prompt = load_prompt("refine_us.md")

    return prompt.replace(
        "{{ source_data }}",
        json.dumps(
            source_data,
            ensure_ascii=False,
            indent=2
        )
    )
