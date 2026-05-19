"""Custom Logger."""

import logging
from pathlib import Path
from typing import Optional

from custom_logger._file_manager import _FileManager
from custom_logger._lazy_handler import LazyFileHandler
from custom_logger._config import *


def install(
    project_root: str = PROJECT_ROOT,
    log_dir: str = LOG_DIR,
    level: int = LEVEL,
    fmt: str = FORMAT,
    rotation_size: int = ROTATION_SIZE,
    max_backups: int = MAX_BACKUPS,
    max_open: int = MAX_OPEN,
    noisy_loggers: Optional[list[str]] = None,
    datefmt: Optional[str] = None,
) -> None:
    root = logging.getLogger()
    root.setLevel(level)

    for handler in root.handlers[:]:
        root.removeHandler(handler)
        handler.close()

    abs_log_dir = Path(project_root).resolve() / log_dir

    file_manager = _FileManager(
        log_dir=str(abs_log_dir),
        rotation_size=rotation_size,
        max_backups=max_backups,
        max_open=max_open,
    )

    formatter = logging.Formatter(fmt, datefmt)

    lazy_handler = LazyFileHandler(file_manager=file_manager)
    lazy_handler.setFormatter(formatter)
    root.addHandler(lazy_handler)

    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)
    root.addHandler(stream_handler)

    if noisy_loggers:
        for name in noisy_loggers:
            logging.getLogger(name).setLevel(logging.WARNING)