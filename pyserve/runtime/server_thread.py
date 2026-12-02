"""A QThread that owns and drives one running server instance."""

from __future__ import annotations

import threading

from PySide6.QtCore import QThread, Signal

from ..config import ServerConfig
from ..constants import POLL_INTERVAL
from ..core.network import primary_url
from ..core.static_server import build_server


class ServerThread(QThread):
    """Runs ``serve_forever`` off the GUI thread.

    Signals are emitted from ``run()`` (the worker thread) and delivered to
    GUI slots through Qt's queued connections, so no GUI code runs here.
    """

    started_ok = Signal(str)
    stopped_ok = Signal()
    failed = Signal(str)
    log = Signal(str)

    def __init__(self, config: ServerConfig, parent=None) -> None:
        super().__init__(parent)
        self._config = config
        self._httpd = None
        self._ready = threading.Event()
        self._stopping = threading.Event()

    def run(self) -> None:  # noqa: D102 - QThread entry point
        def log_callback(message: str) -> None:
            self.log.emit(message)

        try:
            httpd = build_server(self._config, log_callback)
        except Exception as exc:  # includes ServerError
            self.failed.emit(str(exc))
            return

        self._httpd = httpd

        # Stop was requested before the socket was ready (e.g. rapid start/stop).
        if self._stopping.is_set():
            httpd.server_close()
            return

        self._ready.set()
        self.started_ok.emit(primary_url(self._config))

        try:
            httpd.serve_forever(poll_interval=POLL_INTERVAL)
        except Exception as exc:
            self.failed.emit(f"Server error: {exc}")
        else:
            self.stopped_ok.emit()
        finally:
            httpd.server_close()

    def request_stop(self) -> None:
        """Ask the server loop to shut down without blocking the caller."""
        self._stopping.set()

        if self._httpd is None:
            # Give run() a brief chance to finish binding the socket.
            self._ready.wait(1.0)

        if self._httpd is not None:
            # shutdown() must be called from a thread other than the one in
            # serve_forever(); a short-lived daemon thread is ideal here.
            threading.Thread(target=self._httpd.shutdown, daemon=True).start()
