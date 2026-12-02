"""GUI-facing controller that starts, stops and reports on the server."""

from __future__ import annotations

from PySide6.QtCore import QObject, Signal, Slot

from ..config import ServerConfig
from ..constants import STOP_WAIT_TIMEOUT
from .server_thread import ServerThread


class ServerController(QObject):
    """Owns at most one ``ServerThread`` and exposes simple start/stop methods."""

    started = Signal(str)  # primary URL
    stopped = Signal()
    failed = Signal(str)
    log = Signal(str)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._thread: ServerThread | None = None
        self.is_running = False

    def start(self, config: ServerConfig) -> None:
        """Start serving ``config`` in a background thread."""
        if self.is_running:
            return

        thread = ServerThread(config)
        thread.started_ok.connect(self._on_started)
        thread.stopped_ok.connect(self.stopped)
        thread.failed.connect(self.failed)
        thread.log.connect(self.log)
        thread.finished.connect(self._on_finished)

        self._thread = thread
        thread.start()

    def stop(self, wait: bool = False) -> None:
        """Request a graceful shutdown, optionally waiting for the thread."""
        if self._thread is None:
            return
        self._thread.request_stop()
        if wait:
            self._thread.wait(int(STOP_WAIT_TIMEOUT * 1000))

    @Slot(str)
    def _on_started(self, url: str) -> None:
        self.is_running = True
        self.started.emit(url)

    @Slot()
    def _on_finished(self) -> None:
        thread = self.sender()
        self.is_running = False
        if thread is self._thread:
            self._thread = None
        if isinstance(thread, ServerThread):
            thread.deleteLater()
