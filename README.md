# PyServe

A small, modular static file server with a PySide6 (Qt for Python) GUI. Add folders
to a selectable list, choose **HTTP** or **HTTPS** and **localhost** or **LAN**,
then start serving. The folder's `index.html` is served by default.

## Features

- Selectable list of served folders, persisted between runs.
- HTTP or HTTPS (with optional one-click self-signed certificate generation).
- Bind to `127.0.0.1` only or all interfaces for LAN access; reachable URLs are shown.
- Requests/errors streamed into an in-app log panel.
- Server runs on a background `QThread`, so the GUI stays responsive.
- Clean separation between configuration, core server logic, runtime threading and UI.

## Installation

```bash
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt      # Windows
# or: source .venv/bin/activate && pip install -r requirements.txt
```

## Running

```bash
python server.py
# or
python -m pyserve
```

## Usage

1. Click **Add folder...** and pick the directory to serve. Selecting a list item
   chooses which folder is served.
2. Choose **HTTP** or **HTTPS** and **Localhost only** or **LAN**. Set the port.
   - For HTTPS, browse for a certificate and private key, or click
     **Generate self-signed** (requires `cryptography`).
3. Press **Start server**. The status label shows the URL(s) to visit; **Copy URL**
   copies the primary one. Press **Stop server** when finished.

> Browsers warn about self-signed certificates. For local development you can
> safely accept the warning.

## Project structure

```
pyserve/
  app.py                 Qt bootstrap / event loop
  config.py              Typed config + validation
  settings.py            QSettings persistence
  constants.py           Shared constants
  models/
    folder_entry.py      Folder list item model
  core/
    static_server.py     Threaded HTTP/HTTPS server + request handler
    ssl_utils.py         Self-signed certificate generation
    network.py           LAN IP discovery / URL helpers
    errors.py            Core exceptions
  runtime/
    server_thread.py     QThread owning serve_forever()
    server_controller.py GUI-facing start/stop API + signals
  ui/
    main_window.py       Window composition & wiring
    styles.py            Stylesheet
    widgets/
      folder_panel.py    Folder list management
      options_panel.py   Protocol / bind / port / TLS inputs
      log_panel.py       Activity log
server.py                Top-level launcher
```
