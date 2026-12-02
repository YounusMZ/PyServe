"""Creation and validation helpers for TLS certificates."""

from __future__ import annotations

import ipaddress
from datetime import datetime, timedelta, timezone
from pathlib import Path

from ..constants import DEFAULT_CERT_VALID_DAYS


class CertificateError(Exception):
    """Raised when a self-signed certificate cannot be generated."""


def default_cert_paths() -> tuple[Path, Path]:
    """Return the default (certificate, key) file paths in the user's home."""
    directory = Path.home() / ".pyserve" / "certs"
    return directory / "cert.pem", directory / "key.pem"


def generate_self_signed_cert(
    cert_path: Path,
    key_path: Path,
    common_name: str = "localhost",
    valid_days: int = DEFAULT_CERT_VALID_DAYS,
    extra_ips: list[str] | None = None,
) -> None:
    """Generate a self-signed certificate and unencrypted private key.

    Requires the ``cryptography`` package.  A ``CertificateError`` with a
    helpful message is raised if it is not installed or generation fails.
    """
    try:
        from cryptography import x509
        from cryptography.hazmat.primitives import hashes, serialization
        from cryptography.hazmat.primitives.asymmetric import rsa
        from cryptography.x509.oid import NameOID
    except ImportError as exc:  # pragma: no cover - depends on environment
        raise CertificateError(
            "The 'cryptography' package is required to generate a certificate.\n"
            "Install it with: pip install cryptography"
        ) from exc

    try:
        private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)

        subject = issuer = x509.Name(
            [
                x509.NameAttribute(NameOID.COUNTRY_NAME, "US"),
                x509.NameAttribute(NameOID.ORGANIZATION_NAME, "PyServe"),
                x509.NameAttribute(NameOID.COMMON_NAME, common_name),
            ]
        )

        now = datetime.now(timezone.utc)
        builder = (
            x509.CertificateBuilder()
            .subject_name(subject)
            .issuer_name(issuer)
            .public_key(private_key.public_key())
            .serial_number(x509.random_serial_number())
            .not_valid_before(now - timedelta(days=1))
            .not_valid_after(now + timedelta(days=valid_days))
        )

        san_entries = [
            x509.DNSName(common_name),
            x509.DNSName("localhost"),
            x509.IPAddress(ipaddress.IPv4Address("127.0.0.1")),
        ]
        for raw_ip in extra_ips or []:
            try:
                san_entries.append(x509.IPAddress(ipaddress.ip_address(raw_ip)))
            except ValueError:
                continue

        builder = builder.add_extension(
            x509.SubjectAlternativeName(san_entries), critical=False
        )
        builder = builder.add_extension(
            x509.BasicConstraints(ca=True, path_length=None), critical=True
        )

        certificate = builder.sign(private_key=private_key, algorithm=hashes.SHA256())

        cert_path.parent.mkdir(parents=True, exist_ok=True)
        key_path.parent.mkdir(parents=True, exist_ok=True)

        cert_path.write_bytes(certificate.public_bytes(serialization.Encoding.PEM))
        key_path.write_bytes(
            private_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.TraditionalOpenSSL,
                encryption_algorithm=serialization.NoEncryption(),
            )
        )
    except CertificateError:
        raise
    except Exception as exc:
        raise CertificateError(f"Could not generate certificate: {exc}") from exc
