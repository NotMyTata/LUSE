from server.lib.logger import get_logger
from server.lib.fetch import fetch_project_path
from server.lib.save import save_filter_result

ROUTES_WHITELIST = ["routes","Routes"]
MIDDLEWARE_WHITELIST = ["middleware","Middleware"]
CONTROLLERS_WHITELIST = ["controllers","Controllers"]
BLACKLIST = [
  "vendor","node_modules",".git",
  ".idea",".vscode","storage",
  "bootstrap/cache","public",
  "dist","build","coverage","tests",
  "docs","lang","css","js","provider"
]

async def filter_project(entry_id: str):
  logger = get_logger(entry_id)
  logger.info(f"[filter_project] START entry_id=\"{entry_id}\"")

  project_path = fetch_project_path(entry_id)
  filtered_files = filter_files(
    project_path, 
    MIDDLEWARE_WHITELIST 
    + ROUTES_WHITELIST
    + CONTROLLERS_WHITELIST,
    BLACKLIST
  )

  result = {
    "middleware": filter_by_whitelist(filtered_files, MIDDLEWARE_WHITELIST),
    "routes": filter_by_whitelist(filtered_files, ROUTES_WHITELIST),
    "controllers": filter_by_whitelist(filtered_files, CONTROLLERS_WHITELIST),
  }

  save_filter_result(entry_id, result)
  logger.info(f"[filter_project] DONE entry_id=\"{entry_id}\" count={len(result)}")
  return result


def filter_files(path, whitelist=None, blacklist=None) -> list[str]:
    import os

    whitelist = whitelist or []
    blacklist = blacklist or []

    candidates = []

    whitelist = [keyword.lower() for keyword in whitelist]
    blacklist = [keyword.lower() for keyword in blacklist]

    for root, dirs, files in os.walk(path):

        # Exclude blacklisted directories
        dirs[:] = [
            d for d in dirs
            if not any(
                keyword in d.lower()
                for keyword in blacklist
            )
        ]

        for file in files:
            relative_path = os.path.relpath(
                os.path.join(root, file),
                path
            ).replace("\\", "/")

            # Exclude blacklisted paths
            if any(
                keyword in relative_path.lower()
                for keyword in blacklist
            ):
                continue

            # Include whitelisted paths
            if any(
                keyword in relative_path.lower()
                for keyword in whitelist
            ):
                candidates.append(relative_path)

    return candidates


def filter_by_whitelist(files, whitelist):
  return [
    file for file in files
    if any(pattern in file for pattern in whitelist)
  ]
