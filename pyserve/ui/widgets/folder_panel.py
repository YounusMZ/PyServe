"""Widget for adding, removing and selecting served folders."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFileDialog,
    QGroupBox,
    QHBoxLayout,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
)

from ...models.folder_entry import FolderEntry
from ...settings import Settings


class FolderPanel(QGroupBox):
    """A persisted, selectable list of directories."""

    selectionChanged = Signal()

    def __init__(self, settings: Settings, parent=None) -> None:
        super().__init__("Folders to serve", parent)
        self._settings = settings

        self._list = QListWidget()
        self._list.setMinimumHeight(130)
        self._list.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self._list.itemSelectionChanged.connect(self._on_selection_changed)

        add_button = QPushButton("Add folder...")
        add_button.clicked.connect(self.add_folder)
        remove_button = QPushButton("Remove")
        remove_button.clicked.connect(self.remove_folder)

        button_layout = QHBoxLayout()
        button_layout.addWidget(add_button)
        button_layout.addWidget(remove_button)
        button_layout.addStretch()

        layout = QVBoxLayout(self)
        layout.addWidget(self._list)
        layout.addLayout(button_layout)

        self._load()

    # -- public API ------------------------------------------------------
    def entries(self) -> list[FolderEntry]:
        return [
            self._list.item(i).data(Qt.ItemDataRole.UserRole)
            for i in range(self._list.count())
        ]

    def selected_entry(self) -> FolderEntry | None:
        item = self._list.currentItem()
        return item.data(Qt.ItemDataRole.UserRole) if item else None

    def selected_path(self) -> Path | None:
        entry = self.selected_entry()
        return entry.path if entry else None

    def save(self) -> None:
        selected = self.selected_entry()
        self._settings.set_folders(self.entries())
        self._settings.set_selected_folder(str(selected.path) if selected else "")

    # -- slots -----------------------------------------------------------
    def add_folder(self) -> None:
        chosen = QFileDialog.getExistingDirectory(
            self, "Select a folder to serve", str(Path.home())
        )
        if not chosen:
            return

        path = Path(chosen).resolve()
        if any(entry.path == path for entry in self.entries()):
            QMessageBox.information(self, "PyServe", "That folder is already in the list.")
            return

        self._append_entry(FolderEntry(path))
        self.save()

    def remove_folder(self) -> None:
        row = self._list.currentRow()
        if row < 0:
            return
        self._list.takeItem(row)
        if self._list.count():
            self._list.setCurrentRow(min(row, self._list.count() - 1))
        self.save()
        self.selectionChanged.emit()

    def _on_selection_changed(self) -> None:
        self.save()
        self.selectionChanged.emit()

    # -- internals -------------------------------------------------------
    def _append_entry(self, entry: FolderEntry) -> None:
        item = QListWidgetItem(f"{entry.name}  —  {entry.path}")
        item.setData(Qt.ItemDataRole.UserRole, entry)
        item.setToolTip(str(entry.path))
        if not entry.is_available():
            item.setText(f"{entry.name}  —  {entry.path}  (missing)")
        self._list.addItem(item)
        self._list.setCurrentItem(item)
        self.selectionChanged.emit()

    def _load(self) -> None:
        self._list.clear()
        saved_selection = self._settings.selected_folder

        for entry in self._settings.folders:
            item = QListWidgetItem(f"{entry.name}  —  {entry.path}")
            item.setData(Qt.ItemDataRole.UserRole, entry)
            item.setToolTip(str(entry.path))
            if not entry.is_available():
                item.setText(f"{entry.name}  —  {entry.path}  (missing)")
            self._list.addItem(item)
            if str(entry.path) == saved_selection:
                self._list.setCurrentItem(item)

        if self._list.currentItem() is None and self._list.count():
            self._list.setCurrentRow(0)
