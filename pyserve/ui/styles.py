"""Central stylesheet so widget files stay free of styling noise."""

APP_STYLESHEET = """
QWidget {
    background: #12161c;
    color: #e6edf3;
    font-family: "Segoe UI", "Helvetica Neue", Arial, sans-serif;
    font-size: 13px;
}

QGroupBox {
    title: ;
    border: 1px solid #2b333d;
    border-radius: 8px;
    margin-top: 12px;
    padding: 10px 10px 10px 10px;
    font-weight: 600;
}
QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    left: 10px;
    padding: 0 4px;
    color: #7ee787;
}

QPushButton {
    background: #21262d;
    border: 1px solid #30363d;
    border-radius: 6px;
    padding: 6px 12px;
}
QPushButton:hover { background: #2c333c; }
QPushButton:pressed { background: #1b2027; }
QPushButton:disabled { color: #6e7681; border-color: #21262d; }

QPushButton#startButton {
    background: #238636;
    border-color: #2ea043;
    font-weight: 600;
    padding: 9px 14px;
}
QPushButton#startButton:hover { background: #2ea043; }
QPushButton#startButton:disabled { background: #1f6f32; color: #afb8c1; }

QPushButton#stopButton {
    background: #b62324;
    border-color: #da3633;
    font-weight: 600;
    padding: 9px 14px;
}
QPushButton#stopButton:hover { background: #da3633; }

QListWidget, QPlainTextEdit, QLineEdit, QSpinBox {
    background: #0d1117;
    border: 1px solid #30363d;
    border-radius: 6px;
    padding: 4px 6px;
    selection-background-color: #1f6feb;
}
QListWidget::item { padding: 5px 4px; }
QListWidget::item:selected { background: #1f6feb;  }

QRadioButton { spacing: 6px; padding: 3px 0; }
QRadioButton::indicator { width: 14px; height: 14px; }

QRadioButton::indicator:checked {
    background-color: qradialgradient(
        cx: 0.5, cy: 0.5, radius: 0.4,
        fx: 0.5, fy: 0.5,
        stop: 0 #0078d7, stop: 0.8 #0078d7, stop: 1 transparent
    );
    outline: 1px solid #0078d7;
    width: 14px; height: 14px;
}

QLabel#statusLabel {
    font-weight: 600;
    color: #7ee787;
}
QLabel#statusLabel[state="stopped"] { color: #8b949e; }
QLabel#statusLabel[state="error"] { color: #ff7b72; }

QPlainTextEdit#logView { font-family: Consolas, "Courier New", monospace; }
"""
