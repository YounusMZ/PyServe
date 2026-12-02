"""Application-wide constants."""

APP_NAME = "PyServe"
ORGANIZATION = "PyServe"

DEFAULT_PORT = 8000
MIN_PORT = 1
MAX_PORT = 65535

DEFAULT_CERT_DIR_NAME = ".pyserve/certs"
DEFAULT_CERT_FILE_NAME = "cert.pem"
DEFAULT_KEY_FILE_NAME = "key.pem"

DEFAULT_CERT_VALID_DAYS = 3665

SERVER_VERSION = "PyServe/1.0"

POLL_INTERVAL = 0.2  # seconds between serve_forever shutdown checks
STOP_WAIT_TIMEOUT = 3.0  # seconds to wait for the server thread on shutdown
