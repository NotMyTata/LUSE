
import logging
import sys

def get_logger(id: str) -> logging.Logger:
    from server.lib.paths import get_log_file_path

    logger = logging.getLogger(f"reqovery.{id}")
    logger.setLevel(logging.INFO)
    logger.propagate = False

    if not logger.handlers:
        log_file = get_log_file_path(id)
        log_file.parent.mkdir(parents=True, exist_ok=True)

        # Always write logs to file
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

        logger.addHandler(handler)

        # Console logging only when stderr exists
        if sys.stderr is not None:
            console = logging.StreamHandler(sys.stderr)
            console.setFormatter(logging.Formatter(
                "%(levelname)s | %(message)s"
            ))
            logger.addHandler(console)

    return logger
