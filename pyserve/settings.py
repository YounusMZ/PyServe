"""Persistent application settings backed by QSettings."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QByteArray, QSettings

from .config import BindMode, Protocol, ServerConfig
from .constants import APP_NAME, DEFAULT_PORT, ORGANIZATION
from .models.folder_entry import FolderEntry


class Settings:
    """Small typed wrapper around ``QSettings`` (stored as an INI file)."""

    def __init__(self) -> None:
        self._q = QSettings(
            QSettings.Format.IniFormat,
            QSettings.Scope.UserScope,
            ORGANIZATION,
            APP_NAME,
        )

    # -- folders ---------------------------------------------------------
    @property
    def folders(self) -> list[FolderEntry]:
        raw = self._q.value("folders", [])
        if isinstance(raw, str):
            raw = [raw]
        if raw:
            return [FolderEntry.from_raw(item) for item in raw if item]
        else:
            return []

    def set_folders(self, folders: list[FolderEntry]) -> None:
        self._q.setValue("folders", [str(entry.path) for entry in folders])

    @property
    def selected_folder(self) -> str:
        return str(self._q.value("selectedFolder", ""))

    def set_selected_folder(self, path: str) -> None:
        self._q.setValue("selectedFolder", path)

    # -- server options --------------------------------------------------
    @property
    def protocol(self) -> Protocol:
        return _parse_enum(Protocol, self._q.value("protocol", Protocol.HTTP.value))

    def set_protocol(self, protocol: Protocol) -> None:
        self._q.setValue("protocol", protocol.value)

    @property
    def bind_mode(self) -> BindMode:
        return _parse_enum(BindMode, self._q.value("bindMode", BindMode.LOCALHOST.value))

    def set_bind_mode(self, mode: BindMode) -> None:
        self._q.setValue("bindMode", mode.value)

    @property
    def port(self) -> int:
        try:
            return int(self._q.value("port", DEFAULT_PORT))
        except (TypeError, ValueError):
            return DEFAULT_PORT

    def set_port(self, port: int) -> None:
        self._q.setValue("port", port)

    @property
    def cert_file(self) -> Path | None:
        return _optional_path(self._q.value("certFile", ""))

    def set_cert_file(self, path: str | Path | None) -> None:
        self._q.setValue("certFile", str(path) if path else "")

    @property
    def key_file(self) -> Path | None:
        return _optional_path(self._q.value("keyFile", ""))

    def set_key_file(self, path: str | Path | None) -> None:
        self._q.setValue("keyFile", str(path) if path else "")

    @property
    def is_server_options_collapsed(self) -> str:
        return self._q.value("isServerOptionsCollapsed", "False")

    def set_is_server_options_collapsed(self, isCollapsed: str) -> None:
        self._q.setValue("isServerOptionsCollapsed", isCollapsed)

    # -- window state ----------------------------------------------------
    @property
    def window_geometry(self) -> QByteArray | None:
        geometry = self._q.value("windowGeometry")
        return geometry if isinstance(geometry, QByteArray) else None

    def set_window_geometry(self, geometry: QByteArray) -> None:
        self._q.setValue("windowGeometry", geometry)

    def build_config(self, directory: Path) -> ServerConfig:
        """Create a ``ServerConfig`` snapshot from the saved options."""
        return ServerConfig(
            directory=directory,
            protocol=self.protocol,
            bind=self.bind_mode,
            port=self.port,
            cert_file=self.cert_file,
            key_file=self.key_file,
        )

    def sync(self) -> None:
        self._q.sync()


def _optional_path(raw) -> Path | None:
    return Path(str(raw)).expanduser() if raw else None


def _parse_enum(enum_type, raw) -> Protocol | BindMode:
    try:
        return enum_type(str(raw))
    except ValueError:
        return list(enum_type)[0]
