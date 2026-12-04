#!/usr/bin/env python3
"""Panel de avisos del hub SEA: escribe una vez, publica en todos los clubs.

    python3 hub/server.py        →  http://localhost:8090

Solo librería estándar. La misma lógica (hub/core.py) es la que va a la Lambda.
"""

from __future__ import annotations

import json
import pathlib
import sys
from urllib.parse import urlsplit
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from hub import core  # noqa: E402

PORT = int(__import__("os").environ.get("HUB_PORT", "8090"))


class Handler(BaseHTTPRequestHandler):
    server_version = "SEA-Hub/1.0"

    def _send(self, status: int, body: bytes, ctype: str = "application/json") -> None:
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _json(self, status: int, payload) -> None:
        self._send(status, json.dumps(payload, ensure_ascii=False).encode())

    def log_message(self, fmt, *args):  # ruido mínimo en consola
        sys.stderr.write("· %s\n" % (fmt % args))

    # ------------------------------------------------------------------ GET
    def do_GET(self):  # noqa: N802
        path = urlsplit(self.path).path
        if path in ("/", "/index.html", "/panel", "/panel/"):
            html = (ROOT / "web" / "admin.html").read_bytes()
            return self._send(200, html, "text/html; charset=utf-8")
        if path == "/api/clubs":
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
            return self._json(200, {"avisos": core.history()})
        return self._json(404, {"error": "no encontrado"})

    # ----------------------------------------------------------------- POST
    def do_POST(self):  # noqa: N802
        if urlsplit(self.path).path != "/api/avisos":
            return self._json(404, {"error": "no encontrado"})
        length = int(self.headers.get("Content-Length") or 0)
        try:
            payload = json.loads(self.rfile.read(length) or b"{}")
        except json.JSONDecodeError:
            return self._json(400, {"error": "JSON inválido"})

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


def main() -> None:
    if not (ROOT / "seed" / "accounts.json").exists():
        raise SystemExit("Falta seed/accounts.json: ejecuta scripts/seed.py antes.")
    print(f"Panel en http://localhost:{PORT}")
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()


if __name__ == "__main__":
    main()
