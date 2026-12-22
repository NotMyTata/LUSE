from pathlib import Path

def read_file(path: str | Path):
    path = Path(path)

    if not path.exists():
        return None

    return path.read_text(encoding="utf-8")
