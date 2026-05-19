"""File Manager."""

from pathlib import Path
import re
from collections import OrderedDict


class _FileManager:
    def __init__(
        self,
        log_dir: str,
        rotation_size: int = 10 * 1024 * 1024,
        max_backups: int = 3,
        max_open: int = 10,
    ):
        self.log_dir = Path(log_dir).resolve()
        self.rotation_size = rotation_size
        self.max_backups = max_backups
        self.max_open = max(max_open, 1)

        self._handles: OrderedDict[str, Path] = OrderedDict()
        self._ensure_dir()

    def _ensure_dir(self) -> None:
        self.log_dir.mkdir(parents=True, exist_ok=True)

    def _sanitize(self, name: str) -> str:
        if not name or name == "root":
            return "root"
        sanitized = re.sub(r'[\\/:"*?<>|]', ".", name)
        sanitized = re.sub(r"\.{2,}", ".", sanitized)
        sanitized = sanitized.strip(".")
        return sanitized or "unnamed"

    def _file_path(self, name: str) -> Path:
        return self.log_dir / f"{self._sanitize(name)}.log"

    def _close_oldest(self) -> None:
        if not self._handles:
            return
        oldest_name, oldest_path = self._handles.popitem(last=False)
        try:
            with open(oldest_path, "a") as f:
                pass
        except OSError:
            pass

    def _rotate(self, name: str) -> None:
        base_path = self._file_path(name)

        if name in self._handles:
            del self._handles[name]

        for i in range(self.max_backups, 0, -1):
            src = base_path.with_suffix(f".log.{i}")
            dst = base_path.with_suffix(f".log.{i + 1}")
            if src.exists():
                if i == self.max_backups:
                    src.unlink()
                else:
                    src.rename(dst)

        if base_path.exists():
            base_path.rename(base_path.with_suffix(".log.1"))

    def _get_handle(self, name: str):
        if name in self._handles:
            self._handles.move_to_end(name)
            return self._handles[name]

        if len(self._handles) >= self.max_open:
            self._close_oldest()

        path = self._file_path(name)
        self._handles[name] = path
        return path

    def write(self, name: str, message: str) -> None:
        path = self._get_handle(name)

        if path.exists() and path.stat().st_size > self.rotation_size:
            self._rotate(name)
            path = self._get_handle(name)

        with open(path, "a", encoding="utf-8") as f:
            f.write(message + "\n")
            f.flush()

    def close_all(self) -> None:
        self._handles.clear()