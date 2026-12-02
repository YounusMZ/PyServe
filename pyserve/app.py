"""Application bootstrap and Qt event loop entry point."""

from __future__ import annotations

import sys
import os

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from .constants import APP_NAME, ORGANIZATION
from .runtime.server_controller import ServerController
from .settings import Settings
from .ui.main_window import MainWindow
from .ui.styles import APP_STYLESHEET

def resource_path(relative_path):
    """Get absolute path to resource, works for dev and for PyInstaller."""
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

def main(argv: list[str] | None = None) -> int:
    """Create the Qt application, show the main window and run the loop."""
    app = QApplication.instance() or QApplication(argv if argv is not None else sys.argv)
    app.setApplicationName(APP_NAME)
    app.setOrganizationName(ORGANIZATION)
    app.setStyleSheet(APP_STYLESHEET)

    icon_path = resource_path("favicon.ico")
    app.setWindowIcon(QIcon(icon_path))

    settings = Settings()
    controller = ServerController()
    window = MainWindow(settings, controller)
    window.show()

    return app.exec()


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
