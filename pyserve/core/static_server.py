"""Construction of the threaded static-file HTTP/HTTPS server."""

from __future__ import annotations

import functools
import ssl
from collections.abc import Callable
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from ..config import Protocol, ServerConfig
from ..constants import SERVER_VERSION
from .errors import ServerError

LogCallback = Callable[[str], None]


class StaticRequestHandler(SimpleHTTPRequestHandler):
    """Serves files from a fixed directory and forwards logs to the GUI."""

    server_version = SERVER_VERSION
    log_callback: LogCallback | None = None

    def __init__(
        self,
        *args,
        directory: str | Path,
        log_callback: LogCallback | None = None,
        **kwargs,
    ) -> None:
        self.log_callback = log_callback
        super().__init__(*args, directory=str(directory), **kwargs)

    def log_message(self, format: str, *args) -> None:  # noqa: A002 - stdlib name
        """Send request/access messages to the registered callback."""
        message = format % args
        if self.log_callback is not None:
            self.log_callback(f"{self.address_string()} - {message}")

    def log_error(self, format: str, *args) -> None:  # noqa: A002 - stdlib name
        """Route error messages through the same callback, prefixed."""
        self.log_message("ERROR: " + format, *args)


def build_server(config: ServerConfig, log_callback: LogCallback) -> ThreadingHTTPServer:
    """Create (but do not run) a threaded HTTP server for ``config``."""
    handler = functools.partial(
        StaticRequestHandler,
        directory=config.directory,
        log_callback=log_callback,
    )

    try:
        httpd = ThreadingHTTPServer((config.bind.host, config.port), handler)
    except OSError as exc:
        raise ServerError(
            f"Cannot listen on {config.bind.host}:{config.port}.\n{exc}"
        ) from exc

    if config.protocol is Protocol.HTTPS:
        try:
            context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            context.load_cert_chain(
                certfile=str(config.cert_file), keyfile=str(config.key_file)
            )
            httpd.socket = context.wrap_socket(httpd.socket, server_side=True)
        except Exception as exc:
            httpd.server_close()
            raise ServerError(f"Could not enable HTTPS:\n{exc}") from exc

    return httpd
