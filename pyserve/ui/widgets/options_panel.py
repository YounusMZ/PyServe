"""Widget holding protocol, binding, port and TLS options."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtWidgets import (
    QButtonGroup,
    QFileDialog,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QRadioButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from ...config import BindMode, Protocol, ServerConfig
from ...constants import MAX_PORT, MIN_PORT
from ...core.network import get_lan_ipv4_addresses
from ...core.ssl_utils import default_cert_paths, generate_self_signed_cert
from ...settings import Settings


class OptionsPanel(QGroupBox):
    """Collects server options and writes them back to settings on change."""

    def __init__(self, settings: Settings, parent=None) -> None:
        super().__init__("Server options", parent)
        self._settings = settings

        self._http_radio = QRadioButton("HTTP")
        self._https_radio = QRadioButton("HTTPS")
        protocol_group = QButtonGroup(self)
        protocol_group.addButton(self._http_radio)
        protocol_group.addButton(self._https_radio)
        (self._https_radio if settings.protocol is Protocol.HTTPS else self._http_radio).setChecked(True)
        self._http_radio.toggled.connect(self._on_options_changed)

        self._localhost_radio = QRadioButton("Localhost only")
        self._lan_radio = QRadioButton("LAN (all interfaces)")
        bind_group = QButtonGroup(self)
        bind_group.addButton(self._localhost_radio)
        bind_group.addButton(self._lan_radio)
        (self._lan_radio if settings.bind_mode is BindMode.LAN else self._localhost_radio).setChecked(True)
        self._localhost_radio.toggled.connect(self._on_options_changed)

        self._port_spin = QSpinBox()
        self._port_spin.setRange(MIN_PORT, MAX_PORT)
        self._port_spin.setValue(settings.port)
        self._port_spin.valueChanged.connect(self._on_options_changed)

        self.network_row = QHBoxLayout()
        self.network_row.addWidget(QLabel("Bind to:"))
        self.network_row.addWidget(self._localhost_radio)
        self.network_row.addWidget(self._lan_radio)
        self.network_row.addStretch()

        self.protocol_row = QHBoxLayout()
        self.protocol_row.addWidget(QLabel("Protocol:"))
        self.protocol_row.addWidget(self._http_radio)
        self.protocol_row.addWidget(self._https_radio)
        self.protocol_row.addWidget(QLabel("Port:"))
        self.protocol_row.addWidget(self._port_spin)
        self.protocol_row.addStretch()

        self._cert_edit = QLineEdit(str(settings.cert_file or ""))
        self._cert_edit.setPlaceholderText("Path to certificate (.pem/.crt)")
        self._cert_edit.textChanged.connect(self._on_options_changed)
        self._key_edit = QLineEdit(str(settings.key_file or ""))
        self._key_edit.setPlaceholderText("Path to private key (.pem/.key)")
        self._key_edit.textChanged.connect(self._on_options_changed)

        cert_button = QPushButton("Browse...")
        cert_button.clicked.connect(lambda: self._choose_file(self._cert_edit, "Certificate"))
        key_button = QPushButton("Browse...")
        key_button.clicked.connect(lambda: self._choose_file(self._key_edit, "Private key"))
        self._generate_button = QPushButton("Generate self-signed")
        self._generate_button.clicked.connect(self.generate_self_signed)

        self._ssl_widget = QWidget()
        ssl_layout = QVBoxLayout(self._ssl_widget)
        ssl_layout.setContentsMargins(0, 0, 0, 0)
        ssl_layout.addWidget(QLabel("TLS certificate (HTTPS only):"))
        ssl_layout.addLayout(self._labelled_row("Certificate:", self._cert_edit, cert_button))
        ssl_layout.addLayout(self._labelled_row("Private key:", self._key_edit, key_button))
        generate_row = QHBoxLayout()
        generate_row.addWidget(self._generate_button)
        generate_row.addStretch()
        ssl_layout.addLayout(generate_row)

        self._collapse_button = QPushButton("▲ Collapse Section")
        self._collapse_button.setCheckable(True)
        self._collapse_button.setChecked(True)  # Start expanded
        self._collapse_button.toggled.connect(self.on_toggle)

        self.layout = QVBoxLayout(self)
        self.layout.addLayout(self.protocol_row)
        self.layout.addLayout(self.network_row)
        self.layout.addWidget(self._ssl_widget)

        self._lan_hint = QLabel()
        self._lan_hint.setWordWrap(True)
        self.layout.addWidget(self._lan_hint)
        self.layout.addWidget(self._collapse_button)

        self._on_options_changed()
        self._refresh_lan_hint()

        if self._settings.is_server_options_collapsed.strip().lower() == "true":
            self._collapse_button.setChecked(False)

    def on_toggle(self, checked: bool):
        self._settings.set_is_server_options_collapsed(str(not checked))

        # Update button text/icon
        self._collapse_button.setText(
            "▲ Collapse Section" if checked else "▼ Expand Section"
        )

        # Loop through all items in the layout
        for i in range(self.layout.count()):
            widget = self.layout.itemAt(i).widget()

            # Hide or show every widget EXCEPT the toggle button itself
            if widget is not None and widget is not self._collapse_button and widget is not self._ssl_widget:
                widget.setVisible(checked)
            elif widget is self._ssl_widget and self._settings.protocol == Protocol.HTTPS:
                widget.setVisible(checked)

        for i in range(self.protocol_row.count()):
            widget = self.protocol_row.itemAt(i).widget()

            # Hide or show every widget EXCEPT the toggle button itself
            if widget is not None and widget is not self._collapse_button:
                widget.setVisible(checked)

        for i in range(self.network_row.count()):
            widget = self.network_row.itemAt(i).widget()

            # Hide or show every widget EXCEPT the toggle button itself
            if widget is not None and widget is not self._collapse_button:
                widget.setVisible(checked)


    # -- public API ------------------------------------------------------
    def build_config(self, directory: Path) -> ServerConfig:
        return ServerConfig(
            directory=directory,
            protocol=self.protocol,
            bind=self.bind_mode,
            port=self._port_spin.value(),
            cert_file=self._path_or_none(self._cert_edit.text()),
            key_file=self._path_or_none(self._key_edit.text()),
        )

    @property
    def protocol(self) -> Protocol:
        return Protocol.HTTPS if self._https_radio.isChecked() else Protocol.HTTP

    @property
    def bind_mode(self) -> BindMode:
        return BindMode.LAN if self._lan_radio.isChecked() else BindMode.LOCALHOST

    def set_running(self, running: bool) -> None:
        """Disable inputs while the server is running."""
        for widget in (
            self._http_radio,
            self._https_radio,
            self._localhost_radio,
            self._lan_radio,
            self._port_spin,
            self._cert_edit,
            self._key_edit,
            self._generate_button,
        ):
            widget.setDisabled(running)

    # -- slots -----------------------------------------------------------
    def generate_self_signed(self) -> None:
        cert_path, key_path = default_cert_paths()
        if cert_path.exists() and key_path.exists():
            answer = QMessageBox.question(
                self,
                "PyServe",
                "A certificate already exists. Overwrite it?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            )
            if answer is not QMessageBox.StandardButton.Yes:
                return

        try:
            ips = get_lan_ipv4_addresses()
            generate_self_signed_cert(cert_path, key_path, extra_ips=ips)
        except Exception as exc:
            QMessageBox.critical(self, "PyServe", str(exc))
            return

        self._cert_edit.setText(str(cert_path))
        self._key_edit.setText(str(key_path))
        QMessageBox.information(
            self,
            "PyServe",
            "Self-signed certificate created.\n\n"
            "Browsers will show a security warning the first time you visit "
            "the HTTPS address; you can safely accept it for local use.",
        )

    def _on_options_changed(self) -> None:
        is_https = self.protocol is Protocol.HTTPS
        self._ssl_widget.setVisible(is_https)

        self._settings.set_protocol(self.protocol)
        self._settings.set_bind_mode(self.bind_mode)
        self._settings.set_port(self._port_spin.value())
        self._settings.set_cert_file(self._path_or_none(self._cert_edit.text()))
        self._settings.set_key_file(self._path_or_none(self._key_edit.text()))

        self._refresh_lan_hint()

    def _refresh_lan_hint(self) -> None:
        if self.bind_mode is not BindMode.LAN:
            self._lan_hint.setText("The server will only be reachable from this computer.")
            return

        addresses = get_lan_ipv4_addresses()
        if addresses:
            self._lan_hint.setText("LAN addresses: " + ", ".join(addresses))
        else:
            self._lan_hint.setText("Listening on all interfaces (LAN addresses unavailable).")

    def _choose_file(self, line_edit: QLineEdit, title: str) -> None:
        current = line_edit.text().strip()
        start_dir = str(Path(current).parent) if current else str(Path.home())
        path, _ = QFileDialog.getOpenFileName(
            self, f"Select {title}", start_dir, "PEM / certificate files (*.pem *.crt *.cer *.key)"
        )
        if path:
            line_edit.setText(path)

    # -- helpers ---------------------------------------------------------
    @staticmethod
    def _labelled_row(label: str, field: QLineEdit, button: QPushButton) -> QHBoxLayout:
        row = QHBoxLayout()
        row.addWidget(QLabel(label))
        row.addWidget(field, stretch=1)
        row.addWidget(button)
        return row

    @staticmethod
    def _path_or_none(text: str) -> Path | None:
        stripped = text.strip()
        return Path(stripped).expanduser() if stripped else None
