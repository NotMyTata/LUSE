from server.lib.fs import read_file
from server.lib.json import load_json
from server.lib.paths import *
from fastapi import HTTPException



def fetch_version_from_composer_json(project_path: str) -> str:
  path = Path(project_path) / "composer.json"
  json = load_json(path)

  if not isinstance(json, dict):
    raise HTTPException(status_code=404, detail="composer.json invalid")

  version = json.get("require", {}).get("laravel/framework", "")

  return version.lstrip("^~>=<").split(".")[0]



def fetch_init_json(entry_id: str) -> dict:
  init_json = load_json(get_init_file_path(entry_id))

  if not isinstance(init_json, dict):
    raise HTTPException(
      status_code=404,
      detail="Initialization file not found or invalid"
    )

  return init_json

def fetch_project_path(entry_id: str) -> str:
  return fetch_init_json(entry_id).get("project_path", "")

def fetch_laravel_version(entry_id: str) -> str:
  return fetch_init_json(entry_id).get("version", "")

def fetch_model(entry_id: str) -> str:
  return fetch_init_json(entry_id).get("model", "")



def fetch_middleware_config(entry_id: str) -> dict:
    """
    Extract global, groups, and aliases from Kernel.php or bootstrap/app.php.
    Returns: {"global": [...], "groups": {...}, "aliases": {...}}
    """
    from server.lib.regex import _parse_bootstrap_app, _parse_kernel

    project_path = Path(fetch_project_path(entry_id))
    kernel = project_path / "app" / "Http" / "Kernel.php"
    bootstrap = project_path / "bootstrap" / "app.php"

    if kernel.is_file():
        return _parse_kernel(kernel)
    elif bootstrap.is_file():
        return _parse_bootstrap_app(bootstrap)
    else:
        raise FileNotFoundError("Neither Kernel.php nor bootstrap/app.php found")




def fetch_filter_json(entry_id: str) -> dict:
  filter_json = load_json(get_filter_file_path(entry_id))

  if not isinstance(filter_json, dict):
    raise HTTPException(
      status_code=404,
      detail="Filter file not found or invalid"
    )

  return filter_json

def fetch_filter_middleware(entry_id: str) -> list:
  return fetch_filter_json(entry_id).get("middleware", [])

def fetch_filter_routes(entry_id: str) -> list:
  return fetch_filter_json(entry_id).get("routes", [])

def fetch_filter_controllers(entry_id: str) -> list:
  return fetch_filter_json(entry_id).get("controllers", [])



def fetch_source_code(entry_id: str, file_path: str | Path) -> str | None:
  return read_file(Path(fetch_project_path(entry_id)) / file_path)



def fetch_analyzed_routes_json(entry_id: str) -> list:
  routes_json = load_json(get_analyzed_routes_file_path(entry_id))

  if not isinstance(routes_json, list):
    raise HTTPException(
      status_code=404,
      detail="Routes file not found or invalid"
    )
  
  return routes_json

def fetch_analyzed_routes(entry_id: str) -> list:
  return fetch_analyzed_routes_json(entry_id)



def fetch_function_snippet(entry_id: str, route: dict, resolved_path: str | None = None) -> tuple[str | None, str, str]:
  from server.lib.regex import snip_controller_method

  controller = route.get("controller", {})
  namespace = controller.get("namespace", "").replace("\\", "/")
  class_name = controller.get("class", "")
  function = controller.get("function", "")

  if resolved_path:
    path = fetch_project_path(entry_id) + "/" + resolved_path
  else:
    # Fallback: original logic
    if namespace.startswith("App/"):
      namespace = "app/" + namespace[4:]
    if namespace.endswith(f"{class_name}"):
      relative_path = f"{namespace}.php"
    else:
      relative_path = f"{namespace}/{class_name}.php"
    path = fetch_project_path(entry_id) + "/" + relative_path

  snippet = snip_controller_method(function, path)
  return (snippet, class_name, function, namespace)



def fetch_analyzed_functions_json(entry_id: str) -> list:
  functions_json = load_json(get_analyzed_functions_file_path(entry_id))
  
  if not isinstance(functions_json, list):
    raise HTTPException(
      status_code=404,
      detail="Functions file not found or invalid"
    )
    
  return functions_json

def fetch_analyzed_functions(entry_id: str) -> list:
  return fetch_analyzed_functions_json(entry_id)



def fetch_analyzed_middleware(entry_id: str) -> list:
  analyzed_middleware = load_json(get_analyzed_middleware_file_path(entry_id))
    
  if not isinstance(analyzed_middleware, list):
    raise HTTPException(
      status_code=404,
      detail="Middleware file not found or invalid"
    )
      
  return analyzed_middleware



def fetch_combined_analyzed_results(entry_id: str, route: dict) -> dict | None:
    functions: list = fetch_analyzed_functions(entry_id)
    middleware: list = fetch_analyzed_middleware(entry_id)

    controller = route.get("controller", {})
    fn_name = controller.get("function", "")
    class_name = controller.get("class", "")
    namespace = controller.get("namespace", "")

    function = next(
        (f for f in functions
         if f.get("function") == fn_name and f.get("class") == class_name),
        None
    )
    if not function:
        return None

    def _short(m: str) -> str:
        return m.rsplit("\\", 1)[-1] if "\\" in m else m

    route_mw = [_short(m) for m in route.get("middleware", [])]
    function_mw = [_short(m) for m in function.get("middleware", [])]
    combined_mw = set(route_mw + function_mw)

    matched_mw = []
    for m in middleware:
        # Global: always included
        if m.get("global"):
            matched_mw.append(m)
            continue

        # Group: included if the route uses that group
        if m.get("group") and m.get("group") in combined_mw:
            matched_mw.append(m)
            continue

        # Alias or class: included if directly referenced
        if _short(m.get("alias", "")) in combined_mw or _short(m.get("class", "")) in combined_mw:
            matched_mw.append(m)

    return {
        "route": {
            "method": route.get("method", ""),
            "uri": route.get("url", ""),
        },
        "function": {
            "namespace": namespace,
            "name": fn_name,
            "class": class_name,
            "desc": function.get("desc", ""),
        },
        "middleware": matched_mw,
    }   



def fetch_generated_us(entry_id: str) -> list:
  generated_us = load_json(get_generated_us_file_path(entry_id))

  if not isinstance(generated_us, list):
    raise HTTPException(
      status_code=404,
      detail="Generated user stories file not found or invalid"
    )

  return generated_us

def fetch_refined_us(entry_id: str) -> list:
  refined_us = load_json(get_refined_us_file_path(entry_id))

  if not isinstance(refined_us, list):
    raise HTTPException(
      status_code=404,
      detail="Refined user stories file not found or invalid"
    )

  return refined_us

def fetch_reference_us(entry_id: str) -> list:
  gen_us = load_json(get_reference_us_file_path(entry_id))

  if not isinstance(gen_us, list):
    raise HTTPException(
      status_code=404,
      detail="Reference user stories file not found or invalid"
    )

  return gen_us
