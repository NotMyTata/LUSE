from collections import defaultdict
from difflib import SequenceMatcher, get_close_matches
from functools import lru_cache
from server.lib.fetch import fetch_filter_controllers


def generate_entry_id():
    from datetime import datetime
    import secrets 

    ts = datetime.now().strftime("%y%m%d")
    entry_id = f"{ts}-{secrets.token_hex(3)}"

    return entry_id


@lru_cache(maxsize=64)
def get_index(entry_id: str) -> dict[str, list[str]]:
    known_controllers = fetch_filter_controllers(entry_id)
    return build_controller_index(known_controllers)


def build_controller_index(known_controllers: list[str]) -> dict[str, list[str]]:
    index: dict[str, list[str]] = defaultdict(list)
    for c in known_controllers:
        name = c.rsplit("/", 1)[-1].removesuffix(".php")
        index[name].append(c)
    return index


def resolve_controller(route: dict, index: dict[str, list[str]]) -> str | None:
    cls = route["controller"]["class"]
    candidates = index.get(cls, [])

    if not candidates:
        close = get_close_matches(cls, list(index.keys()), n=1, cutoff=0.7)
        if not close:
            return None
        candidates = index[close[0]]

    if len(candidates) == 1:
        return candidates[0]

    ns = route["controller"]["namespace"].lower()
    return max(
        candidates,
        key=lambda c: SequenceMatcher(None, ns, c.rsplit("\\", 1)[0].lower()).ratio(),
    )   


def resolve_middleware(route_middleware: list[str], groups: dict, aliases: dict) -> list[str]:
    resolved = []
    for mw in route_middleware:
        if mw in aliases:
            resolved.append(aliases[mw])       # "auth" → "App\...\Authenticate"
        elif mw in groups:
            resolved.extend(groups[mw])         # "web" → [EncryptCookies, StartSession, ...]
        else:
            resolved.append(mw)                 # already a class or param'd middleware
    return resolved   

# def extract_middleware_config(project_path: str, laravel_version: str) -> dict:
#     """Parse Kernel.php or bootstrap/app.php for aliases + groups."""
    
#     if laravel_version.startswith("11"):
#         file_path = f"{project_path}/bootstrap/app.php"
#         return parse_bootstrap_app(file_path)
#     else:
#         file_path = f"{project_path}/app/Http/Kernel.php"
#         return parse_kernel(file_path)
#     # Returns: {"aliases": {...}, "groups": {...}}   

# config = extract_middleware_config(project_path, laravel_version)

# def resolve(mw_name: str, config: dict) -> str:
#     if mw_name in config["aliases"]:
#         return config["aliases"][mw_name]
#     return mw_name   

def _find_alias(class_name: str, aliases: dict[str, str]) -> str | None:
    for alias, full in aliases.items():
        if full.endswith(f"\\{class_name}") or full == class_name:
            return alias
    return None


def _is_global(class_name: str, global_list: list[str]) -> bool:
    return any(c.endswith(f"\\{class_name}") or c == class_name for c in global_list)


def _find_group(class_name: str, groups: dict[str, list[str]]) -> str | None:
    for group_name, items in groups.items():
        if any(c.endswith(f"\\{class_name}") or c == class_name for c in items):
            return group_name
    return None