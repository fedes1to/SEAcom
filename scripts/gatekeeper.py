#!/usr/bin/env python3
"""Gatekeeper de la whitelist.

Un servidor Matrix acepta cuentas nuevas de Google a todo el mundo, así que la
restricción "solo emails de estas universidades" se aplica aquí: se revisan los
miembros de cada room y se expulsa a quien entró con una cuenta de Google cuyo
email no está en la whitelist.

Las cuentas locales (las de la base de datos del seed) no se tocan nunca.

    python3 scripts/gatekeeper.py            # vigila en bucle
    python3 scripts/gatekeeper.py --once     # una pasada y sale
"""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = os.environ.get("BASE_URL", "http://localhost:8080").rstrip("/")
ACCOUNTS = ROOT / "seed" / "accounts.json"
WHITELIST = ROOT / "auth" / "whitelist.json"
LOG = ROOT / "data" / "gatekeeper.jsonl"
BOT = ("hub", "hub-bot-2026")


def call(method, path, body=None, token=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method)
    req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            raw = resp.read()
            return resp.status, (json.loads(raw) if raw else {})
    except urllib.error.HTTPError as exc:
        raw = exc.read()
        try:
            return exc.code, json.loads(raw)
        except json.JSONDecodeError:
            return exc.code, {"error": raw.decode(errors="replace")}


def load_whitelist() -> tuple[set[str], set[str]]:
    """Devuelve (dominios, emails concretos)."""
    domains = {d.strip().lower() for d in os.environ.get("ALLOWED_DOMAINS", "").split(",") if d.strip()}
    emails: set[str] = set()
    if WHITELIST.exists():
        data = json.loads(WHITELIST.read_text())
        domains |= {d.lower() for d in data.get("domains", [])}
        emails |= {e.lower() for e in data.get("emails", [])}
    return domains, emails


def looks_like_email(localpart: str) -> bool:
    """Los IDs derivados de Google tienen forma nombre.dominio.tld."""
    head, _, tail = localpart.partition(".")
    return bool(head) and "." in localpart and len(tail.rsplit(".", 1)[-1]) >= 2


def localpart_of(user_id: str) -> str:
    return user_id.split(":", 1)[0].lstrip("@")


def allowed(localpart: str, domains: set[str], emails: set[str]) -> bool:
    if localpart.lower() in emails:
        return True
    # ana.uc3m.es -> dominio uc3m.es
    for i, char in enumerate(localpart):
        if char == "." and localpart[i + 1:].lower() in domains:
            return True
    return False


def login() -> str:
    status, resp = call(
        "POST",
        "/_matrix/client/v3/login",
        {
            "type": "m.login.password",
            "identifier": {"type": "m.id.user", "user": BOT[0]},
            "password": BOT[1],
            "initial_device_display_name": "gatekeeper",
        },
    )
    if status != 200:
        raise SystemExit(f"no puedo entrar como bot: {status} {resp}")
    return resp["access_token"]


def audit_once(token: str) -> list[dict]:
    accounts = json.loads(ACCOUNTS.read_text())
    domains, emails = load_whitelist()
    # Los usuarios del seed son cuentas locales de confianza.
    trusted = {a["user_id"] for a in accounts["accounts"].values()}

    kicked: list[dict] = []
    for key, room in accounts["rooms"].items():
        rid = urllib.parse.quote(room["room_id"], safe="")
        status, resp = call("GET", f"/_matrix/client/v3/rooms/{rid}/members?membership=join", token=token)
        if status != 200:
            print(f"  ! no puedo leer miembros de {room['name']}: {resp}", file=sys.stderr)
            continue
        for user_id in resp.get("joined", {}):
            if user_id in trusted:
                continue
            lp = localpart_of(user_id)
            if not looks_like_email(lp):
                continue  # cuenta local creada a mano: no se toca
            if allowed(lp, domains, emails):
                continue
            status, resp2 = call(
                "POST",
                f"/_matrix/client/v3/rooms/{room['room_id']}/kick",
                {"user_id": user_id, "reason": "Acceso restringido a la whitelist de emails."},
                token,
            )
            entry = {
                "ts": time.time(),
                "room": room["name"],
                "user": user_id,
                "ok": status == 200,
                "error": None if status == 200 else resp2,
            }
            kicked.append(entry)
            LOG.parent.mkdir(exist_ok=True)
            with LOG.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
            print(f"  {'✗' if status == 200 else '!'} {user_id} fuera de {room['name']}")
    return kicked


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--once", action="store_true")
    parser.add_argument("--interval", type=int, default=15)
    args = parser.parse_args()

    token = login()
    domains, emails = load_whitelist()
    print(f"Gatekeeper activo · dominios {sorted(domains) or '—'} · {len(emails)} emails sueltos")
    while True:
        kicked = audit_once(token)
        if args.once:
            print(f"{len(kicked)} expulsiones")
            return
        if not kicked:
            print(".", end="", flush=True)
        time.sleep(args.interval)


if __name__ == "__main__":
    main()
