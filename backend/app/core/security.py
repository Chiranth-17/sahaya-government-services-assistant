import re
from pathlib import Path

from cryptography.fernet import Fernet

from .config import ROOT, settings


def load_key() -> bytes:
    if settings.encryption_key:
        return settings.encryption_key.encode()
    path: Path = ROOT / "backend/runtime/.encryption-key"
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        # Exclusive creation prevents simultaneous workers from replacing a key.
        try:
            with path.open("xb") as stream:
                stream.write(Fernet.generate_key())
            path.chmod(0o600)
        except FileExistsError:
            pass
    return path.read_bytes()


cipher = Fernet(load_key())


def encrypt(value: str) -> str:
    return cipher.encrypt(value.encode()).decode()


def decrypt(value: str) -> str:
    return cipher.decrypt(value.encode()).decode()


def mask_pii(value: str, field: str = "") -> str:
    """Mask known identifiers and conservative long numeric sequences before output."""
    if field in {"aadhaar", "account_number", "phone", "pan"}:
        cleaned = re.sub(r"\s|-", "", value)
        return "•" * max(4, len(cleaned) - 4) + cleaned[-4:]
    value = re.sub(r"\b[A-Z]{5}\d{4}[A-Z]\b", "[PAN masked]", value, flags=re.I)
    value = re.sub(r"(?<!\d)(?:\d[ -]?){11}\d(?!\d)", "[ID masked]", value)
    return re.sub(r"(?<!\d)\d{10,18}(?!\d)", "[number masked]", value)
