"""Writes to the Prefect run (dashboard) and to a log file at the same time."""
from datetime import datetime
import logging
from pathlib import Path

from prefect import get_run_logger

file_logger = logging.getLogger("tc001")


def start_log_file(log_dir: Path) -> Path:
    path = log_dir / f"tc001_{datetime.now():%Y-%m-%d_%H-%M-%S}.log"
    handler = logging.FileHandler(path, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s | %(levelname)-7s | %(message)s"))
    for old in file_logger.handlers[:]:
        file_logger.removeHandler(old)
        old.close()
    file_logger.addHandler(handler)
    file_logger.setLevel(logging.INFO)
    file_logger.propagate = False
    return path


def log(message: str, level: int = logging.INFO) -> None:
    get_run_logger().log(level, message)
    file_logger.log(level, message)
