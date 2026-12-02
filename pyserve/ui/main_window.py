"""The main application window, wiring the widgets to the controller."""

from __future__ import annotations

from PySide6.QtGui import QCloseEvent, QGuiApplication
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from .. import __version__
from ..config import ServerConfig
from ..core.network import build_urls
from ..runtime.server_controller import ServerController
from ..settings import Settings
from .widgets.folder_panel import FolderPanel
from .widgets.log_panel import LogPanel
from .widgets.options_panel import OptionsPanel


class MainWindow(QMainWindow):
    """Composes the folder, options and log panels into one window."""

    def __init__(self, settings: Settings, controller: ServerController) -> None:
        super().__init__()
        self._settings = settings
        self._controller = controller
        self._current_config: ServerConfig | None = None
        self._primary_url = ""

        self.setWindowTitle(f"PyServe {__version__}")
        self.setMinimumWidth(620)

        self.folder_panel = FolderPanel(settings, self)
        self.options_panel = OptionsPanel(settings, self)
        self.log_panel = LogPanel(self)

        self.folder_panel.selectionChanged.connect(self._update_start_button)

        self._status_label = QLabel("Stopped")
        self._status_label.setObjectName("statusLabel")
        self._status_label.setWordWrap(True)

        self._start_button = QPushButton("Start server")
        self._start_button.setObjectName("startButton")
        self._start_button.clicked.connect(self.start_server)

        self._stop_button = QPushButton("Stop server")
        self._stop_button.setObjectName("stopButton")
        self._stop_button.clicked.connect(self.stop_server)
        self._stop_button.hide()

        copy_button = QPushButton("Copy URL")
        copy_button.clicked.connect(self.copy_url)
        copy_button.setToolTip("Copy the primary URL to the clipboard")

        status_layout = QHBoxLayout()
        status_layout.addWidget(self._status_label, stretch=1)
        status_layout.addWidget(copy_button)
        status_layout.addWidget(self._start_button)
        status_layout.addWidget(self._stop_button)

        layout = QVBoxLayout()
        layout.addWidget(self.folder_panel)
        layout.addWidget(self.options_panel)
        layout.addWidget(self.log_panel, stretch=1)
        layout.addLayout(status_layout)

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

        self._build_menu_bar()
        self._wire_controller()

        geometry = settings.window_geometry
        if geometry is not None:
            self.restoreGeometry(geometry)

        self._set_status("Stopped", "stopped")
        self._update_start_button()
        self.log_panel.append("Ready. Add a folder and press Start server.")

    # -- controller wiring -----------------------------------------------
    def _wire_controller(self) -> None:
        self._controller.started.connect(self._on_server_started)
        self._controller.stopped.connect(self._on_server_stopped)
        self._controller.failed.connect(self._on_server_failed)
        self._controller.log.connect(self.log_panel.append)

    def start_server(self) -> None:
        path = self.folder_panel.selected_path()
        if path is None:
            QMessageBox.warning(self, "PyServe", "Add a folder to serve first.")
            return

        config = self.options_panel.build_config(path)
        error = config.validate()
        if error:
            QMessageBox.critical(self, "PyServe", error)
            return

        self._current_config = config
        self.log_panel.append(f"Starting server for {path} ...")
        self._controller.start(config)

    def stop_server(self) -> None:
        self.log_panel.append("Stopping server ...")
        self._controller.stop()

    def copy_url(self) -> None:
        if self._primary_url:
            QGuiApplication.clipboard().setText(self._primary_url)
            self.log_panel.append(f"Copied {self._primary_url}")

    def _on_server_started(self, url: str) -> None:
        self._primary_url = url
        urls = build_urls(self._current_config) if self._current_config else [url]
        self._status_label.setText("Running at " + "   •   ".join(urls))
        self._status_label.setToolTip("\n".join(urls))
        self._set_status(self._status_label.text(), "running")
        self._start_button.hide()
        self._stop_button.show()
        self.options_panel.set_running(True)
        self.log_panel.append(f"Serving on {url}")

    def _on_server_stopped(self) -> None:
        self._set_status("Stopped", "stopped")
        self._start_button.show()
        self._stop_button.hide()
        self.options_panel.set_running(False)
        self.log_panel.append("Server stopped.")

    def _on_server_failed(self, message: str) -> None:
        self._set_status("Failed to start — see log", "error")
        self._start_button.show()
        self._stop_button.hide()
        self.options_panel.set_running(False)
        self.log_panel.append(message, "ERROR")
        QMessageBox.critical(self, "PyServe", message)

    def _update_start_button(self) -> None:
        self._start_button.setEnabled(self.folder_panel.selected_path() is not None)

    def _set_status(self, text: str, state: str) -> None:
        self._status_label.setText(text)
        self._status_label.setProperty("state", state)
        self._status_label.style().unpolish(self._status_label)
        self._status_label.style().polish(self._status_label)

    # -- menu / lifecycle -------------------------------------------------
    def _build_menu_bar(self) -> None:
        file_menu = self.menuBar().addMenu("File")
        file_menu.addAction("Add folder...", self.folder_panel.add_folder)
        #file_menu.addAction("Remove folder", self.folder_panel.remove_folder)
        file_menu.addSeparator()
        file_menu.addAction("Exit", self.close)

        help_menu = self.menuBar().addMenu("Help")
        help_menu.addAction("About", self._show_about)

    def _show_about(self) -> None:
        QMessageBox.about(
            self,
            "About PyServe",
            f"PyServe {__version__}\n\n"
            "A simple static file server with a PySide6 interface.\n"
            "Choose a folder, pick HTTP or HTTPS and localhost or LAN, then "
            "press Start. The folder's index.html is served by default.",
        )

    def closeEvent(self, event: QCloseEvent) -> None:  # noqa: N802 - Qt naming
        self._controller.stop(wait=True)
        self.folder_panel.save()
        self._settings.set_window_geometry(self.saveGeometry())
        self._settings.sync()
        event.accept()
