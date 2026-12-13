"""Security utilities: password hashing and PII encryption at rest."""
from __future__ import annotations

import base64
import os
import secrets
from typing import Optional

from cryptography.fernet import Fernet, InvalidToken
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["argon2", "bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    try:
        return pwd_context.verify(plain, hashed)
    except Exception:
        return False


class PIIEncryptor:
    """Encrypts PII fields at rest using Fernet (AES-128-CBC + HMAC).

    The key is derived from the configured ``encryption_key`` env var. If
    not provided, a key is generated and written to ``data/.enc_key`` so the
    deployment stays self-hosted and persistent.
    """

    def __init__(self, key: Optional[str] = None, key_file: str = "data/.enc_key"):
        self.key = self._resolve_key(key, key_file)
        self._fernet = Fernet(self.key)

    @staticmethod
    def _resolve_key(key: Optional[str], key_file: str) -> bytes:
        if key:
            # Allow hex-encoded 32-byte seeds for user convenience.
            if len(key) == 64 and all(c in "0123456789abcdefABCDEF" for c in key):
                seed = bytes.fromhex(key)
                return base64.urlsafe_b64encode(seed)
            return key.encode() if not key.startswith(base64_url_prefix := b"") else key
        os.makedirs(os.path.dirname(key_file), exist_ok=True)
        if os.path.exists(key_file):
            with open(key_file, "rb") as f:
                return f.read().strip()
        generated = Fernet.generate_key()
        with open(key_file, "wb") as f:
            f.write(generated)
        os.chmod(key_file, 0o600)
        return generated

    def encrypt(self, plaintext: str) -> str:
        return self._fernet.encrypt(plaintext.encode("utf-8")).decode("utf-8")

    def decrypt(self, ciphertext: str) -> str:
        try:
            return self._fernet.decrypt(ciphertext.encode("utf-8")).decode("utf-8")
        except InvalidToken as exc:
            raise ValueError("Failed to decrypt PII: invalid ciphertext or key") from exc

    def encrypt_dict(self, data: dict) -> dict:
        return {k: self.encrypt(v) if isinstance(v, str) else v for k, v in data.items()}

    def decrypt_dict(self, data: dict) -> dict:
        return {k: self.decrypt(v) if isinstance(v, str) else v for k, v in data.items()}