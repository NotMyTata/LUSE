import re
import os
from pathlib import Path

def snip_controller_method(method: str, path: str) -> str | None:
    if not os.path.exists(path):
      return None

    source = open(path).read()
    lines = source.splitlines(keepends=True)

    # Find the method signature line
    pattern = re.compile(
        rf'^\s*(?:(?:public|private|protected|static|final|abstract)\s+)*function\s+{re.escape(method)}\s*\(', 
        re.MULTILINE | re.IGNORECASE
    )
    start = None
    for i, line in enumerate(lines):
        if pattern.match(line):
            start = i
            break

    if start is None:
        print("Here")
        return None

    # Walk backwards collecting attribute lines
    attr_start = start
    while attr_start > 0 and lines[attr_start - 1].strip().startswith('#'):
        attr_start -= 1

    # Count braces to find the closing line
    depth = 0
    end = start
    for i in range(start, len(lines)):
        depth += lines[i].count("{") - lines[i].count("}")
        if depth == 0 and i > start:
            end = i
            break
    else:
        end = len(lines) - 1

    return "".join(lines[attr_start:end + 1])


def extract_middleware_desc(source: str, class_name: str) -> str:
    # Try docblock above class
    docblock = re.search(
        r'/(?:\*\s*(.*?)\s*\*/|/\*\*(.*?)\*/)\s*class\s+' + class_name,
        source, re.DOTALL
    )
    if docblock:
        # Clean up docblock lines
        lines = (docblock.group(1) or docblock.group(2) or "")
        lines = re.sub(r'^\s*\*?\s?', '', lines, flags=re.MULTILINE).strip()
        if lines:
            return lines

    # Fallback: humanize class name
    # "AdministratorMiddleware" → "Administrator"
    name = class_name.replace("Middleware", "").replace("Authenticate", "Authentication")
    return f"Middleware: {name}"


def _parse_kernel(path: Path) -> dict:
    """Laravel ≤10: array-based properties in Kernel.php"""
    if not path.is_file():
        return {"global": [], "groups": {}, "aliases": {}}

    source = path.read_text(encoding="utf-8")
    result = {"global": [], "groups": {}, "aliases": {}}

    # $middleware = [ ... ];
    global_match = re.search(
        r'protected\s+\$middleware\s*=\s*\[(.*?)\];',
        source, re.DOTALL
    )
    if global_match:
        result["global"] = _parse_php_array_items(global_match.group(1))

    # $middlewareGroups = [ 'web' => [...], 'api' => [...], ... ];
    groups_match = re.search(
        r'protected\s+\$middlewareGroups\s*=\s*\[(.*?)\n\s*\];',
        source, re.DOTALL
    )
    if groups_match:
        result["groups"] = _parse_php_assoc_array(groups_match.group(1))

    # $middlewareAliases/routeMiddleware = [ 'auth' => Class::class, ... ];
    alias_match = re.search(
        r'protected\s+\$(?:middlewareAliases|routeMiddleware)\s*=\s*\[(.*?)\n\s*\];',
        source, re.DOTALL
    )
    if alias_match:
        result["aliases"] = _parse_php_alias_array(alias_match.group(1))

    return result


def _parse_bootstrap_app(path: Path) -> dict:
    """Laravel 11+: fluent API in bootstrap/app.php"""
    if not path.is_file():
        return {"global": [], "groups": {}, "aliases": {}}

    source = path.read_text(encoding="utf-8")
    result = {"global": [], "groups": {}, "aliases": {}}

    # $middleware->use([...]) or ->append([...]) or ->prepend([...])
    for pattern in [
        r'\$middleware->use\(\[(.*?)\]\)',
        r'\$middleware->append\(\[(.*?)\]\)',
        r'\$middleware->prepend\(\[(.*?)\]\)',
    ]:
        for m in re.finditer(pattern, source, re.DOTALL):
            result["global"].extend(_parse_php_array_items(m.group(1)))

    # $middleware->web(append: [...]) / $middleware->api(prepend: [...])
    for group_name in ["web", "api"]:
        pattern = rf'\$middleware->{group_name}\((?:append|prepend|use):\s*\[(.*?)\]\)'
        m = re.search(pattern, source, re.DOTALL)
        if m:
            result["groups"][group_name] = _parse_php_array_items(m.group(1))

    # $middleware->group('name', [...])
    for m in re.finditer(
        r"\$middleware->group\(['\"](\w+)['\"],\s*\[(.*?)\]\)",
        source, re.DOTALL
    ):
        result["groups"][m.group(1)] = _parse_php_array_items(m.group(2))

    # $middleware->alias([...])
    alias_match = re.search(
        r'\$middleware->alias\(\[(.*?)\]\)',
        source, re.DOTALL
    )
    if alias_match:
        result["aliases"] = _parse_php_alias_array(alias_match.group(1))

    return result


# ─── Helpers ────────────────────────────────────────────────────────────────

def _parse_php_array_items(content: str) -> list[str]:
    """Extract string/class items from a PHP array body."""
    items = []
    for m in re.finditer(r"['\"]([^'\"]+)['\"]|\\+([\w\\]+)::class", content):
        if m.group(1):
            items.append(m.group(1))
        else:
            items.append(m.group(2).replace("\\", "\\"))
    return items


def _parse_php_alias_array(content: str) -> dict[str, str]:
    """Parse 'alias' => Class::class pairs."""
    aliases = {}
    for m in re.finditer(
        r"['\"](\w+)['\"]\s*=>\s*\\+([\w\\]+)::class",
        content
    ):
        aliases[m.group(1)] = m.group(2).replace("\\", "\\")
    return aliases


def _parse_php_assoc_array(content: str) -> dict[str, list[str]]:
    """Parse 'group_name' => [ ... ] pairs."""
    groups = {}
    # Match 'name' => [ ... ]
    for m in re.finditer(
        r"['\"](\w+)['\"]\s*=>\s*\[(.*?)\]",
        content, re.DOTALL
    ):
        groups[m.group(1)] = _parse_php_array_items(m.group(2))
    return groups
