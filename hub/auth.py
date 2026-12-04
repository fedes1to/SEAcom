"""Autenticación del panel: cuentas locales con scrypt y cookies firmadas.

Deliberadamente sin dependencias: `hashlib.scrypt` y `hmac` de la biblioteca
estándar. Las cuentas viven en `auth/admins.json` (no se versiona) y las crea
`scripts/add_admin.py`.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import pathlib
import secrets
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
ADMINS = ROOT / "auth" / "admins.json"
SECRET_FILE = ROOT / "data" / "session.key"

COOKIE = "sea_session"
TTL = 12 * 3600  # 12 h: cubre el hackathon entero y no deja la sesión abierta para siempre

# Parámetros de scrypt (los de la RFC 7914, sección 2 como referencia práctica).
SCRYPT_N, SCRYPT_R, SCRYPT_P = 2**14, 8, 1


# --------------------------------------------------------------------------- #
# Contraseñas
# --------------------------------------------------------------------------- #
def hash_password(password: str, salt: bytes | None = None) -> dict:
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.scrypt(
        password.encode(), salt=salt, n=SCRYPT_N, r=SCRYPT_R, p=SCRYPT_P, dklen=32
    )
    return {
        "salt": base64.b64encode(salt).decode(),
        "hash": base64.b64encode(digest).decode(),
        "n": SCRYPT_N,
        "r": SCRYPT_R,
        "p": SCRYPT_P,
    }


def check_password(password: str, record: dict) -> bool:
    try:
        salt = base64.b64decode(record["salt"])
        expected = base64.b64decode(record["hash"])
        digest = hashlib.scrypt(
            password.encode(),
            salt=salt,
            n=record.get("n", SCRYPT_N),
            r=record.get("r", SCRYPT_R),
            p=record.get("p", SCRYPT_P),
            dklen=len(expected),
        )
    except (KeyError, ValueError):
        return False
    return hmac.compare_digest(digest, expected)


# --------------------------------------------------------------------------- #
# Cuentas
# --------------------------------------------------------------------------- #
def load_admins() -> dict:
    if not ADMINS.exists():
        return {}
    try:
        return json.loads(ADMINS.read_text()).get("admins", {})
    except json.JSONDecodeError:
        return {}


def save_admins(admins: dict) -> None:
    ADMINS.parent.mkdir(parents=True, exist_ok=True)
    ADMINS.write_text(
        json.dumps({"admins": admins}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    ADMINS.chmod(0o600)


def set_admin(user: str, password: str, name: str | None = None) -> None:
    admins = load_admins()
    admins[user] = {
        "name": name or user.capitalize(),
        "record": hash_password(password),
        "created": time.time(),
    }
    save_admins(admins)


def verify(user: str, password: str) -> str | None:
    """Devuelve el nombre visible si las credenciales son correctas."""
    admin = load_admins().get(user)
    if not admin or not check_password(password, admin.get("record", {})):
        return None
    return admin.get("name", user)


# --------------------------------------------------------------------------- #
# Sesiones: token firmado con HMAC, sin estado en servidor
# --------------------------------------------------------------------------- #
def _secret() -> bytes:
    env = os.environ.get("PANEL_SECRET")
    if env:
        return env.encode()
    SECRET_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not SECRET_FILE.exists():
        SECRET_FILE.write_bytes(secrets.token_bytes(32))
        SECRET_FILE.chmod(0o600)
    return SECRET_FILE.read_bytes()


def issue(user: str, name: str) -> str:
    exp = int(time.time()) + TTL
    payload = f"{user}|{name}|{exp}"
    raw = base64.urlsafe_b64encode(payload.encode()).decode().rstrip("=")
    mac = hmac.new(_secret(), raw.encode(), hashlib.sha256).hexdigest()[:32]
    return f"{raw}.{mac}"


def read(token: str | None) -> dict | None:
    if not token or "." not in token:
        return None
    raw, mac = token.rsplit(".", 1)
    expected = hmac.new(_secret(), raw.encode(), hashlib.sha256).hexdigest()[:32]
    if not hmac.compare_digest(mac, expected):
        return None
    try:
        payload = base64.urlsafe_b64decode(raw + "=" * (-len(raw) % 4)).decode()
        user, name, exp = payload.split("|")
    except (ValueError, UnicodeDecodeError):
        return None
    if int(exp) < time.time():
        return None
    return {"user": user, "name": name, "exp": int(exp)}


def cookie_header(token: str, secure: bool) -> str:
    bits = [
        f"{COOKIE}={token}",
        "Path=/",
        "HttpOnly",
        "SameSite=Lax",
        f"Max-Age={TTL}",
    ]
    if secure:
        bits.append("Secure")
    return "; ".join(bits)


def clear_cookie_header() -> str:
    return f"{COOKIE}=; Path=/; HttpOnly; SameSite=Lax; Max-Age=0"
