#!/usr/bin/env python3
"""Panel de avisos del hub SEA: escribe una vez, publica en todos los clubs.

    python3 hub/server.py        →  http://localhost:8090

Solo biblioteca estándar. La lógica de publicación (hub/core.py) es la misma
que iría en la Lambda; aquí solo se añade la sesión del panel.
"""

from __future__ import annotations

import json
import os
import pathlib
import sys
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from hub import auth, core  # noqa: E402

PORT = int(os.environ.get("HUB_PORT", "8090"))
SECURE_COOKIES = os.environ.get("BASE_URL", "").startswith("https://")


class Handler(BaseHTTPRequestHandler):
    server_version = "SEA-Hub/1.0"

    # ------------------------------------------------------------------ util
    def _send(self, status: int, body: bytes, ctype: str = "application/json", headers=None) -> None:
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        for k, v in (headers or []):
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def _json(self, status: int, payload, headers=None) -> None:
        self._send(status, json.dumps(payload, ensure_ascii=False).encode(), headers=headers)

    def _html(self, path: str) -> None:
        body = (ROOT / "web" / path).read_bytes()
        self._send(200, body, "text/html; charset=utf-8")

    def _session(self) -> dict | None:
        raw = self.headers.get("Cookie")
        if not raw:
            return None
        jar = SimpleCookie()
        try:
            jar.load(raw)
        except Exception:  # cookie malformada: se ignora
            return None
        morsel = jar.get(auth.COOKIE)
        return auth.read(morsel.value if morsel else None)

    def _need_session(self) -> dict | None:
        session = self._session()
        if not session:
            self._json(401, {"error": "sesión requerida"})
        return session

    def log_message(self, fmt, *args):
        sys.stderr.write("· %s\n" % (fmt % args))

    # ------------------------------------------------------------------ GET
    def do_GET(self):  # noqa: N802
        path = urlsplit(self.path).path
        session = self._session()

        if path in ("/", "/index.html", "/panel", "/panel/"):
            return self._html("admin.html" if session else "login.html")

        if path == "/api/sesion":
            if not session:
                return self._json(200, {"logueado": False})
            return self._json(200, {
                "logueado": True,
                "usuario": session["user"],
                "nombre": session["name"],
            })

        if path == "/api/clubs":
            if not self._need_session():
                return
            try:
                accounts = core.load_accounts()
            except SystemExit as exc:
                return self._json(500, {"error": str(exc)})
            clubs = [
                {"key": key, "name": room["name"]}
                for key, room in accounts["rooms"].items()
                if key != "anuncios"
            ]
            return self._json(200, {"clubs": clubs})

        if path.startswith("/api/avisos"):
            if not self._need_session():
                return
            return self._json(200, {"avisos": core.history()})

        return self._json(404, {"error": "no encontrado"})

    # ----------------------------------------------------------------- POST
    def do_POST(self):  # noqa: N802
        path = urlsplit(self.path).path
        length = int(self.headers.get("Content-Length") or 0)
        try:
            payload = json.loads(self.rfile.read(length) or b"{}")
        except json.JSONDecodeError:
            return self._json(400, {"error": "JSON inválido"})

        if path == "/api/login":
            user = (payload.get("usuario") or "").strip()
            password = payload.get("password") or ""
            name = auth.verify(user, password)
            if not name:
                # Mismo mensaje para usuario inexistente y contraseña mala.
                return self._json(401, {"error": "Usuario o contraseña incorrectos"})
            token = auth.issue(user, name)
            return self._json(
                200,
                {"ok": True, "usuario": user, "nombre": name},
                headers=[("Set-Cookie", auth.cookie_header(token, SECURE_COOKIES))],
            )

        if path == "/api/logout":
            return self._json(200, {"ok": True}, headers=[("Set-Cookie", auth.clear_cookie_header())])

        if path == "/api/avisos":
            if not self._need_session():
                return
            titulo = (payload.get("titulo") or "").strip()
            cuerpo = (payload.get("cuerpo") or "").strip()
            clubs = payload.get("clubs") or ["all"]
            if not titulo or not cuerpo:
                return self._json(400, {"error": "título y cuerpo son obligatorios"})
            if not isinstance(clubs, list):
                clubs = [clubs]
            try:
                aviso = core.publish(titulo, cuerpo, clubs, bool(payload.get("urgente")))
            except core.MatrixError as exc:
                return self._json(502, {"error": f"Matrix: {exc}"})
            except SystemExit as exc:
                return self._json(500, {"error": str(exc)})
            return self._json(200, aviso)

        return self._json(404, {"error": "no encontrado"})


def main() -> None:
    if not (ROOT / "seed" / "accounts.json").exists():
        raise SystemExit("Falta seed/accounts.json: ejecuta scripts/seed.py antes.")
    if not auth.load_admins():
        print("⚠ No hay ninguna cuenta de panel. Crea una con:")
        print("    python3 scripts/add_admin.py admin")
    print(f"Panel en http://localhost:{PORT}")
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()


if __name__ == "__main__":
    main()
