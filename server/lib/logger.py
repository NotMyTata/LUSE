import logging
from pathlib import Path

def get_logger(id: str) -> logging.Logger:
    from server.lib.paths import get_log_file_path

    logger = logging.getLogger(f"reqovery.{id}")
    logger.setLevel(logging.INFO)
    logger.propagate = False

    if not logger.handlers:
        log_file = get_log_file_path(id)
        log_file.parent.mkdir(parents=True, exist_ok=True)

        handler = logging.FileHandler(
            log_file,
            mode="a",
            encoding="utf-8"
        )

        handler.setLevel(logging.INFO)
        handler.setFormatter(logging.Formatter(
            "%(asctime)s | %(levelname)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        ))

        console = logging.StreamHandler()
        console.setFormatter(logging.Formatter(
            "%(levelname)s | %(message)s"
        ))

        logger.addHandler(handler)
        logger.addHandler(console)

    return logger