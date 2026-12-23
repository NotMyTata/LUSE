
import sys
from pathlib import Path

# Persistent application data
if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).parent
else:
    BASE_DIR = Path(__file__).resolve().parents[2]

# Bundled application resources
if getattr(sys, "frozen", False):
    RESOURCE_DIR = Path(sys._MEIPASS)
else:
    RESOURCE_DIR = BASE_DIR


def get_resource_path(relative_path: str) -> Path:
    return RESOURCE_DIR / relative_path


# Application directories
DATA_DIR = BASE_DIR / "data"
LOG_DIR = BASE_DIR / "logs"
TEMP_DIR = BASE_DIR / "temp"

for directory in (DATA_DIR, LOG_DIR, TEMP_DIR):
    directory.mkdir(parents=True, exist_ok=True)


def get_output_dir_path(entry_id: str):
    return DATA_DIR / entry_id


def get_log_file_path(entry_id: str):
    return LOG_DIR / f"{entry_id}.log"


def get_filter_file_path(entry_id: str) -> Path:
    return get_output_dir_path(entry_id) / "filter.json"


def get_init_file_path(entry_id: str) -> Path:
    return get_output_dir_path(entry_id) / "init.json"


def get_analyzed_routes_file_path(entry_id: str) -> Path:
    return get_output_dir_path(entry_id) / "routes.json"


def get_analyzed_middleware_file_path(entry_id: str) -> Path:
    return get_output_dir_path(entry_id) / "middleware.json"


def get_analyzed_functions_file_path(entry_id: str) -> Path:
    return get_output_dir_path(entry_id) / "functions.json"


def get_generated_us_file_path(entry_id: str) -> Path:
    return get_output_dir_path(entry_id) / "generated_us.json"


def get_refined_us_file_path(entry_id: str) -> Path:
    return get_output_dir_path(entry_id) / "refined_us.json"


def get_reference_us_file_path(entry_id: str) -> Path:
    return get_output_dir_path(entry_id) / "reference_us.json"


def get_semantic_file_path(entry_id: str) -> Path:
    return get_output_dir_path(entry_id) / "semantic.json"


def get_evaluation_file_path(entry_id: str) -> Path:
    return get_output_dir_path(entry_id) / "evaluation.json"


def get_translated_references_file_path(entry_id: str) -> Path:
    return get_output_dir_path(entry_id) / "translated_references.json"


def normalize_class_file(path: str):
    return path.replace("\\", "/").lower()


def normalize_middleware(mw: str) -> str:
    if "\\" in mw:
        return mw.rsplit("\\", 1)[-1]
    return mw
