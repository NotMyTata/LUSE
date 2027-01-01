import json
import os
import tempfile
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
    """Atomically write a JSON file (read-modify-replace pattern)."""

    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    fd, tmp = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False)
        os.replace(tmp, path)
    except Exception:
        os.unlink(tmp, missing_ok=True)
        raise


def append_json(
    data: Any,
    file_path: str | Path,
) -> None:
    """Append an item to a JSON list file (atomic read-modify-write)."""
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    if path.exists():
        with path.open("r", encoding="utf-8") as f:
            existing = json.load(f)
    else:
        existing = []

    existing.append(data)

    fd, tmp = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(existing, f, indent=4, ensure_ascii=False)
        os.replace(tmp, path)
    except Exception:
        os.unlink(tmp, missing_ok=True)
        raise   