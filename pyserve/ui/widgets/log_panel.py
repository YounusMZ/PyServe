"""Read-only view of server activity."""

from __future__ import annotations

from datetime import datetime

from PySide6.QtWidgets import QGroupBox, QHBoxLayout, QPlainTextEdit, QPushButton, QVBoxLayout


class LogPanel(QGroupBox):
    """Displays timestamped request and error messages."""

    MAX_BLOCKS = 1000

    def __init__(self, parent=None) -> None:
        super().__init__("Activity log", parent)
        super().setFixedHeight(200)

        self._view = QPlainTextEdit()
        self._view.setObjectName("logView")
        self._view.setReadOnly(True)
        self._view.setMaximumBlockCount(self.MAX_BLOCKS)

        clear_button = QPushButton("Clear")
        clear_button.clicked.connect(self._view.clear)

        header_layout = QHBoxLayout()
        header_layout.addStretch()
        header_layout.addWidget(clear_button)

        layout = QVBoxLayout(self)
        layout.addLayout(header_layout)
        layout.addWidget(self._view)

    def append(self, message: str, level: str = "INFO") -> None:
        timestamp = datetime.now().strftime("%H:%M:%S")
        self._view.appendPlainText(f"[{timestamp}] {level}: {message}")
