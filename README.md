# LUSE — Laravel User Story Extractor

Desktop application that extracts routes from a Laravel project and generates user stories using a local LLM (Ollama). All processing stays on-device.

## Architecture

- **Backend:** FastAPI (runs in a daemon thread)
- **Frontend:** PySide6 (QMainWindow + QDialog)
- **LLM:** Ollama (local, streaming)
- **Packaging:** PyInstaller

## Pipeline

| Step | LLM? | Description |
|------|------|-------------|
| 1. Init | No | Create entry (project_path, model, version) |
| 2. Filter | No | Glob `routes/*.php`, `Middleware/*.php`, `Controllers/**/*.php` |
| 3. Analyze Routes | Yes | Extract route definitions via LLM → JSON |
| 4. Analyze Middleware | Yes | Parse Kernel/bootstrap, LLM for descriptions |
| 5. Analyze Functions | Yes | Snip controller method (regex + brace count) → LLM description |
| 6. Generate US | Yes | Per route: combined context → 1 user story |

## Setup

```bash
# 1. Create venv
python -m venv .venv
.venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Start Ollama
ollama serve
ollama pull qwen3.5:4b   # or 0.8b / 9b

# 4. Run
python app.py   