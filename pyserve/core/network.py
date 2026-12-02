"""Helpers for working with local/network addresses and ports."""

from __future__ import annotations

import socket

from ..config import BindMode, Protocol, ServerConfig


def get_lan_ipv4_addresses() -> list[str]:
    """Best-effort discovery of the machine's LAN IPv4 addresses."""
    addresses: list[str] = []

    # Ask the OS which interface it would use to reach the outside world.
    try:
        probe = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        probe.connect(("8.8.8.8", 80))
        candidate = probe.getsockname()[0]
        probe.close()
        if candidate and not candidate.startswith("127."):
            addresses.append(candidate)
    except OSError:
        pass

    # Also enumerate addresses bound to the local hostname.
    try:
        hostname = socket.gethostname()
        for info in socket.getaddrinfo(hostname, None, socket.AF_INET):
            candidate = info[4][0]
            if candidate and not candidate.startswith("127.") and candidate not in addresses:
                addresses.append(candidate)
    except OSError:
        pass

    return addresses


def build_urls(config: ServerConfig) -> list[str]:
    """Return the URLs a client can use to reach the running server."""
    scheme = config.protocol.value
    if config.bind is BindMode.LOCALHOST:
        hosts = ["localhost", "127.0.0.1"]
    else:
        hosts = get_lan_ipv4_addresses() or ["<this-machine-ip>"]

    return [f"{scheme}://{host}:{config.port}/" for host in hosts]


def primary_url(config: ServerConfig) -> str:
    """Return the first (preferred) URL for the given configuration."""
    return build_urls(config)[0]


def is_port_available(host: str, port: int) -> bool:
    """Return ``True`` when a TCP socket can be bound to ``host:port``."""
    probe = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    probe.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        probe.bind((host, port))
        return True
    except OSError:
        return False
    finally:
        probe.close()


def url_label(config: ServerConfig) -> str:
    """Short human readable label such as ``https on 0.0.0.0:8443``."""
    protocol: Protocol = config.protocol
    return f"{protocol.label} on {config.bind.host}:{config.port}"
