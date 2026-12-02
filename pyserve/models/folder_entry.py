"""A single user-selectable folder in the folder list."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class FolderEntry:
    """Wraps a directory path with a display name."""

    path: Path

    @property
    def name(self) -> str:
        return self.path.name or str(self.path)

    @classmethod
    def from_raw(cls, raw: str | Path) -> FolderEntry:
        return cls(Path(raw).expanduser())

    def is_available(self) -> bool:
        return self.path.is_dir()
