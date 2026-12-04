#!/usr/bin/env python3
"""Re-marca una instancia Matrix: sube avatares y los pone en rooms y perfiles.

Solo usa la biblioteca estándar. Pensado para el seed de `seed/accounts.json`
(usuarios y rooms conocidos por clave: tec, emp, anuncios, hub, admin...).

Uso típico:
    python3 scripts/branding.py
    python3 scripts/branding.py --only rooms
    python3 scripts/branding.py --base-url https://matrix.example.org \\
        --accounts seed/accounts.json --brand-dir brand
    python3 scripts/branding.py --dry-run

El mapeo vive en `brand/branding.json`; los PNG, en `brand/`. Para re-marcar
otra instancia basta con cambiar el fichero de cuentas y los assets.

Qué hace:
  1. Login de cada cuenta implicada con POST /_matrix/client/v3/login.
  2. Sube cada PNG con POST /_matrix/media/v3/upload (con fallback a
     /_matrix/client/v1/media/upload) y se queda con el mxc:// devuelto.
  3. PUT /_matrix/client/v3/rooms/{roomId}/state/m.room.avatar  (bot o admin).
  4. PUT /_matrix/client/v3/profile/{userId}/avatar_url            (cada cuenta).

No cambia nombres, alias, temas ni power levels. No guarda tokens en disco.
"""
from __future__ import annotations

import argparse
import json
import mimetypes
import ssl
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ACCOUNTS = ROOT / "seed" / "accounts.json"
DEFAULT_BRAND = ROOT / "brand"
DEFAULT_MANIFEST = ROOT / "brand" / "branding.json"


class MatrixError(RuntimeError):
    def __init__(self, status: int, body: str, what: str):
        self.status = status
        self.body = body
        self.what = what
        super().__init__(f"{what}: HTTP {status} {body[:300]}")


class Client:
    def __init__(self, base_url: str, insecure: bool = False, timeout: float = 30.0):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.ctx = None
        if insecure:
            self.ctx = ssl.create_default_context()
            self.ctx.check_hostname = False
            self.ctx.verify_mode = ssl.CERT_NONE
        self.tokens: dict[str, str] = {}

    # -- HTTP ---------------------------------------------------------------
    def request(self, method: str, path: str, *, token: str | None = None,
                body: bytes | None = None, content_type: str | None = None) -> tuple[int, bytes]:
        headers = {"Accept": "application/json"}
        if token:
            headers["Authorization"] = f"Bearer {token}"
        if content_type:
            headers["Content-Type"] = content_type
        req = urllib.request.Request(
            self.base_url + path, data=body, headers=headers, method=method
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout, context=self.ctx) as resp:
                return resp.status, resp.read()
        except urllib.error.HTTPError as exc:
            return exc.code, exc.read()
        except urllib.error.URLError as exc:
            raise SystemExit(f"No se puede hablar con {self.base_url}: {exc.reason}") from exc

    def json(self, method: str, path: str, *, token: str | None = None,
             payload: dict | None = None) -> dict:
        data = json.dumps(payload).encode() if payload is not None else None
        status, raw = self.request(
            method, path, token=token, body=data,
            content_type="application/json" if data is not None else None,
        )
        if status >= 400:
            raise MatrixError(status, raw.decode("utf-8", "replace"), f"{method} {path}")
        return json.loads(raw or b"{}")

    # -- API Matrix ---------------------------------------------------------
    def login(self, user_id: str, password: str, device_name: str = "SEA Hub branding") -> str:
        if user_id in self.tokens:
            return self.tokens[user_id]
        localpart = user_id.split(":", 1)[0].lstrip("@")
        result = self.json(
            "POST",
            "/_matrix/client/v3/login",
            payload={
                "type": "m.login.password",
                "identifier": {"type": "m.id.user", "user": localpart},
                "password": password,
                "initial_device_display_name": device_name,
            },
        )
        token = result.get("access_token")
        if not token:
            raise SystemExit(f"Login sin access_token para {user_id}: {result}")
        self.tokens[user_id] = token
        return token

    def upload(self, path: Path, token: str) -> str:
        content_type = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        data = path.read_bytes()
        name = urllib.parse.quote(path.name)
        endpoints = (
            f"/_matrix/media/v3/upload?filename={name}",
            f"/_matrix/client/v1/media/upload?filename={name}",
        )
        last: tuple[int, bytes] | None = None
        for endpoint in endpoints:
            status, raw = self.request(
                "POST", endpoint, token=token, body=data, content_type=content_type
            )
            if status in (200, 201):
                uri = json.loads(raw).get("content_uri")
                if not uri:
                    raise SystemExit(f"Subida sin content_uri ({endpoint}): {raw[:200]}")
                return uri
            last = (status, raw)
            # Solo probamos la ruta moderna si la clásica no existe.
            if status not in (404, 405, 501):
                break
        assert last
        raise MatrixError(last[0], last[1].decode("utf-8", "replace"), f"upload {path.name}")

    def set_room_avatar(self, room_id: str, mxc: str, token: str) -> None:
        path = f"/_matrix/client/v3/rooms/{urllib.parse.quote(room_id, safe='')}/state/m.room.avatar"
        self.json("PUT", path, token=token, payload={"url": mxc})

    def set_user_avatar(self, user_id: str, mxc: str, token: str) -> None:
        path = f"/_matrix/client/v3/profile/{urllib.parse.quote(user_id, safe='')}/avatar_url"
        self.json("PUT", path, token=token, payload={"avatar_url": mxc})

    def get_room_avatar(self, room_id: str, token: str) -> str | None:
        path = f"/_matrix/client/v3/rooms/{urllib.parse.quote(room_id, safe='')}/state/m.room.avatar"
        status, raw = self.request("GET", path, token=token)
        if status == 404:
            return None
        if status >= 400:
            raise MatrixError(status, raw.decode("utf-8", "replace"), f"GET {path}")
        return json.loads(raw).get("url")


def load_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise SystemExit(f"No existe {path}")
    except json.JSONDecodeError as exc:
        raise SystemExit(f"JSON inválido en {path}: {exc}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Pone avatares de marca en rooms y perfiles de Matrix.")
    parser.add_argument("--base-url", default="http://localhost:8080", help="URL del homeserver (por defecto http://localhost:8080)")
    parser.add_argument("--accounts", type=Path, default=DEFAULT_ACCOUNTS, help="seed/accounts.json")
    parser.add_argument("--brand-dir", type=Path, default=DEFAULT_BRAND, help="directorio con los PNG")
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST, help="mapeo clave -> PNG")
    parser.add_argument("--only", choices=("all", "rooms", "users"), default="all")
    parser.add_argument("--dry-run", action="store_true", help="no sube ni cambia nada")
    parser.add_argument("--insecure", action="store_true", help="no verificar el certificado TLS")
    args = parser.parse_args()

    accounts = load_json(args.accounts)
    manifest = load_json(args.manifest)
    base_url = args.base_url.rstrip("/")

    rooms = accounts.get("rooms", {})
    users = accounts.get("accounts", {})
    if not rooms and not users:
        raise SystemExit("El fichero de cuentas no tiene 'rooms' ni 'accounts'")

    client = Client(base_url, insecure=args.insecure)

    # Tokens: el bot manda en los rooms; el admin es el plan B.
    bot_token = admin_token = None
    if args.only in ("all", "rooms"):
        bot = users.get("hub") or {}
        admin = users.get("admin") or {}
        if not args.dry_run:
            if bot.get("password"):
                bot_token = client.login(bot["user_id"], bot["password"])
            if admin.get("password"):
                admin_token = client.login(admin["user_id"], admin["password"])
        if not args.dry_run and not bot_token and not admin_token:
            raise SystemExit("No hay cuenta hub ni admin en el seed para poner avatares de room")

    uploaded: dict[str, str] = {}
    results: list[dict] = []

    def upload(rel: str, token: str) -> str:
        path = (args.brand_dir / rel).resolve()
        if not path.is_file():
            raise SystemExit(f"Falta el asset {path}")
        if rel not in uploaded:
            if args.dry_run:
                uploaded[rel] = f"mxc://dry-run/{path.name}"
            else:
                uploaded[rel] = client.upload(path, token)
                print(f"  ↑ {path.name:<16} {uploaded[rel]}")
        return uploaded[rel]

    # 1. Avatares de rooms.
    if args.only in ("all", "rooms"):
        print("Rooms:")
        for key, room in rooms.items():
            room_id = room.get("room_id")
            rel = manifest.get("rooms", {}).get(key)
            if not room_id or not rel:
                print(f"  - {key}: sin room_id o sin asset, se salta")
                continue
            label = room.get("name", key)
            token = bot_token or admin_token or "dry-run"
            try:
                mxc = upload(rel, token)
                if not args.dry_run:
                    try:
                        client.set_room_avatar(room_id, mxc, token)
                    except MatrixError as exc:
                        if exc.status == 403 and admin_token and token != admin_token:
                            print(f"    ! {label}: el bot no puede ({exc.body[:80]}), pruebo con admin")
                            client.set_room_avatar(room_id, mxc, admin_token)
                        else:
                            raise
                    current = client.get_room_avatar(room_id, admin_token or token)
                    ok = current == mxc
                    print(f"  {'✓' if ok else '!'} {label:<18} {mxc}  (estado: {'ok' if ok else current})")
                    results.append({"type": "room", "key": key, "id": room_id, "mxc": mxc, "ok": ok})
                else:
                    print(f"  · {label:<18} {mxc}  (dry-run)")
            except MatrixError as exc:
                print(f"  ✗ {label}: {exc}")
                results.append({"type": "room", "key": key, "id": room_id, "ok": False, "error": str(exc)})

    # 2. Avatares de perfiles.
    if args.only in ("all", "users"):
        print("Perfiles:")
        for key, account in users.items():
            user_id = account.get("user_id")
            rel = manifest.get("users", {}).get(key)
            if not user_id or not rel or not account.get("password"):
                continue
            try:
                token = "dry-run" if args.dry_run else client.login(user_id, account["password"])
                mxc = upload(rel, token)
                if not args.dry_run:
                    client.set_user_avatar(user_id, mxc, token)
                    print(f"  ✓ {user_id:<28} {mxc}")
                    results.append({"type": "user", "key": key, "id": user_id, "mxc": mxc, "ok": True})
                else:
                    print(f"  · {user_id:<28} {mxc}  (dry-run)")
            except MatrixError as exc:
                print(f"  ✗ {user_id}: {exc}")
                results.append({"type": "user", "key": key, "id": user_id, "ok": False, "error": str(exc)})

    if args.dry_run:
        print("\nDry-run: no se ha enviado nada.")
        return 0

    bad = [r for r in results if not r.get("ok")]
    print(f"\nHecho: {len(results) - len(bad)}/{len(results)} avatares comprobados.")
    if bad:
        print("Con errores:")
        for item in bad:
            print(f"  - {item}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
