"""Typed configuration objects used across the application."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from pathlib import Path

from .constants import MAX_PORT, MIN_PORT


class Protocol(str, Enum):
    """Transport protocol used by the server."""

    HTTP = "http"
    HTTPS = "https"

    @property
    def label(self) -> str:
        return self.value.upper()


class BindMode(str, Enum):
    """Which network interfaces the server listens on."""

    LOCALHOST = "localhost"
    LAN = "lan"

    @property
    def host(self) -> str:
        """The address passed to the socket bind() call."""
        return "127.0.0.1" if self is BindMode.LOCALHOST else "0.0.0.0"

    @property
    def label(self) -> str:
        return "Localhost only" if self is BindMode.LOCALHOST else "LAN (all interfaces)"


@dataclass(frozen=True)
class ServerConfig:
    """An immutable snapshot of everything needed to start the server."""

    directory: Path
    protocol: Protocol
    bind: BindMode
    port: int
    cert_file: Path | None = None
    key_file: Path | None = None

    def validate(self) -> str | None:
        """Return a human readable error message, or ``None`` when valid."""
        if not self.directory or not self.directory.is_dir():
            return f"Folder does not exist:\n{self.directory}"

        if not MIN_PORT <= self.port <= MAX_PORT:
            return f"Port must be between {MIN_PORT} and {MAX_PORT}."

        if self.protocol is Protocol.HTTPS:
            if not self.cert_file or not self.key_file:
                return "HTTPS requires both a certificate and a private key file."
            if not self.cert_file.is_file():
                return f"Certificate file not found:\n{self.cert_file}"
            if not self.key_file.is_file():
                return f"Private key file not found:\n{self.key_file}"

        return None
