"""Lógica del hub: publicar un aviso en los rooms de Matrix y dejarlo archivado.

Lo usan el panel web (hub/server.py), el CLI (scripts/publish.py) y la Lambda.
"""

from __future__ import annotations

import json
import os
import pathlib
import time
import urllib.error
import urllib.request
import uuid

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = os.environ.get("BASE_URL", "http://localhost:8080").rstrip("/")
ARCHIVE = ROOT / "data" / "avisos.jsonl"


# --------------------------------------------------------------------------- #
# Cliente Matrix mínimo (Client-Server API)
# --------------------------------------------------------------------------- #
class MatrixError(RuntimeError):
    pass


def _call(method, path, body=None, token=None, timeout=20):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method)
    req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as exc:
        raw = exc.read()
        try:
            payload = json.loads(raw) if raw else {}
        except json.JSONDecodeError:
            payload = {"error": raw.decode(errors="replace")}
        raise MatrixError(f"{method} {path}: {exc.code} {payload}") from exc


class Matrix:
    def __init__(self, user: str, password: str, base: str | None = None):
        self.base = (base or BASE).rstrip("/")
        self.token = None
        self.user = user
        self.password = password

    def login(self) -> "Matrix":
        global BASE  # noqa: PLW0603 - el CLI puede sobreescribir el destino
        if self.base != BASE:
            BASE = self.base
        resp = _call(
            "POST",
            "/_matrix/client/v3/login",
            {
                "type": "m.login.password",
                "identifier": {"type": "m.id.user", "user": self.user},
                "password": self.password,
                "initial_device_display_name": "sea-hub",
            },
        )
        self.token = resp["access_token"]
        return self

    def send(self, room_id: str, body: str, html: str | None = None) -> str:
        txn = f"hub-{uuid.uuid4().hex[:12]}"
        content = {"msgtype": "m.text", "body": body}
        if html:
            content["format"] = "org.matrix.custom.html"
            content["formatted_body"] = html
        resp = _call(
            "PUT",
            f"/_matrix/client/v3/rooms/{room_id}/send/m.room.message/{txn}",
            content,
            self.token,
        )
        return resp["event_id"]


# --------------------------------------------------------------------------- #
# Avisos
# --------------------------------------------------------------------------- #
def load_accounts(root: pathlib.Path | None = None) -> dict:
    path = (root or ROOT) / "seed" / "accounts.json"
    if not path.exists():
        raise SystemExit("No hay seed/accounts.json. Ejecuta antes scripts/seed.py")
    return json.loads(path.read_text())


def targets_for(accounts: dict, clubs: list[str] | None) -> list[dict]:
    """Traduce una lista de clubs ('all' o ['emp','fin']) a rooms concretos."""
    rooms = accounts["rooms"]
    if not clubs or clubs == ["all"] or "all" in clubs:
        return [
            {"club": key, "room_id": room["room_id"], "name": room["name"]}
            for key, room in rooms.items()
            if key != "anuncios"
        ]
    out = []
    for key in clubs:
        if key in rooms and key != "anuncios":
            out.append({"club": key, "room_id": rooms[key]["room_id"], "name": rooms[key]["name"]})
    return out


def render(titulo: str, cuerpo: str, urgente: bool = False, autor: str = "SEA Hub"):
    prefix = "🚨 " if urgente else "📣 "
    plain = f"{prefix}{titulo}\n\n{cuerpo}\n\n— {autor}"
    html = (
        f"<p><strong>{prefix}{_esc(titulo)}</strong></p>"
        + "".join(f"<p>{_esc(linea)}</p>" for linea in cuerpo.split("\n\n") if linea.strip())
        + f"<p>— {_esc(autor)}</p>"
    )
    return plain, html


def _esc(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace("\n", "<br>")
    )


def publish(
    titulo: str,
    cuerpo: str,
    clubs: list[str] | None = None,
    urgente: bool = False,
    base_url: str | None = None,
) -> dict:
    """Publica un aviso en los rooms indicados y devuelve el resultado por room."""
    accounts = load_accounts()
    bot = accounts["accounts"]["hub"]
    matrix = Matrix(bot["user_id"], bot["password"], base=base_url).login()

    plain, html = render(titulo, cuerpo, urgente)
    started = time.time()
    results = []
    for target in targets_for(accounts, clubs):
        try:
            event_id = matrix.send(target["room_id"], plain, html)
            results.append({**target, "ok": True, "event_id": event_id})
        except MatrixError as exc:
            results.append({**target, "ok": False, "error": str(exc)})

    aviso = {
        "id": uuid.uuid4().hex[:10],
        "titulo": titulo,
        "cuerpo": cuerpo,
        "urgente": urgente,
        "clubs": [r["club"] for r in results],
        "ts": started,
        "entregas": results,
        "ok": sum(1 for r in results if r["ok"]),
        "total": len(results),
    }
    archive(aviso)
    return aviso


def archive(aviso: dict) -> None:
    ARCHIVE.parent.mkdir(parents=True, exist_ok=True)
    with ARCHIVE.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(aviso, ensure_ascii=False) + "\n")


def history(limit: int = 20) -> list[dict]:
    if not ARCHIVE.exists():
        return []
    lines = ARCHIVE.read_text(encoding="utf-8").splitlines()[-limit:]
    return [json.loads(line) for line in reversed(lines) if line.strip()]
