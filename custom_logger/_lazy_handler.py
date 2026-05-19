"""File Handler"""

import logging

from custom_logger._file_manager import _FileManager


class LazyFileHandler(logging.Handler):
    def __init__(
        self,
        file_manager: _FileManager,
        level: int = logging.NOTSET,
    ):
        super().__init__(level)
        self.file_manager = file_manager

    def emit(self, record: logging.LogRecord) -> None:
        try:
            msg = self.format(record)
            self.file_manager.write(record.name, msg)
        except Exception:
            self.handleError(record)

    def close(self) -> None:
        self.file_manager.close_all()
        super().close()