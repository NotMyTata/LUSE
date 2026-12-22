import json
from pathlib import Path
from typing import Any

def load_json(
    file_path: str | Path,
    default: Any = None
) -> Any:
    """Load JSON safely."""

    path = Path(file_path)

    if not path.exists():
        return default

    try:
        with path.open("r", encoding="utf-8") as file:
            return json.load(file)

    except (json.JSONDecodeError, OSError):
        return default


def save_json(
    data: Any,
    file_path: str | Path
) -> Any:
    """Save JSON safely using atomic replacement."""

    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    temp_path = path.with_suffix(path.suffix + ".tmp")

    try:
        with temp_path.open("w", encoding="utf-8") as file:
            json.dump(
                data,
                file,
                indent=4,
                ensure_ascii=False
            )

        temp_path.replace(path)

    except Exception:
        temp_path.unlink(missing_ok=True)
        raise

    return data
