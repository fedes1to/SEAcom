#!/usr/bin/env python3
"""Crea el mundo del demo: un admin, un bot de avisos y un usuario por club,
sus rooms y un canal de anuncios transversal.

Idempotente: si los rooms ya existen (por alias) los reutiliza.
Solo usa la librería estándar, así que no hay que instalar nada.
"""

from __future__ import annotations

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
SERVER = os.environ.get("SERVER_NAME", "seabuilds.local")
TOKEN = os.environ.get("REGISTRATION_TOKEN", "")

# Un club = un usuario + un room. El bot está en todos los rooms.
CLUBS = [
    ("emp", "Emprendimiento", "Ideas, validación y convocatorias."),
    ("fin", "Finanzas", "Cuotas, presupuestos y patrocinios."),
    ("mkt", "Marketing", "Redes, carteles y comunicación externa."),
    ("tec", "Tecnología", "Web, herramientas y automatizaciones."),
    ("sos", "Sostenibilidad", "Proyectos con impacto y ODS."),
    ("der", "Derecho", "Legal, privacidad y estatutos."),
]

ADMIN = ("admin", "sea-admin-2026")
BOT = ("hub", "hub-bot-2026")


# --------------------------------------------------------------------------- #
# Cliente HTTP mínimo
# --------------------------------------------------------------------------- #
def call(method: str, path: str, body: dict | None = None, token: str | None = None):
    url = BASE + path
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            raw = resp.read()
            return resp.status, (json.loads(raw) if raw else {})
    except urllib.error.HTTPError as exc:
        raw = exc.read()
        try:
            payload = json.loads(raw) if raw else {}
        except json.JSONDecodeError:
            payload = {"error": raw.decode(errors="replace")}
        return exc.code, payload


def register(username: str, password: str) -> str:
    """Registra una cuenta resolviendo el flujo UIAA (token + stages)."""
    path = "/_matrix/client/v3/register"
    body: dict = {
        "username": username,
        "password": password,
        "device_id": "SEEDDEV",
        "initial_device_display_name": "seed",
        "inhibit_login": False,
    }
    status, resp = call("POST", path, body)
    if status == 200:
        return resp["access_token"]

    session = None
    for _ in range(6):
        if status != 401:
            raise SystemExit(f"registro de {username}: HTTP {status} {resp}")
        session = resp.get("session", session)
        completed = set(resp.get("completed") or [])
        flows = resp.get("flows") or []
        # Preferimos un flujo que use el token de registro.
        flows.sort(key=lambda f: "m.login.registration_token" not in f.get("stages", []))
        stages = [s for f in flows for s in f.get("stages", [])]
        stage = next((s for s in stages if s not in completed), None)
        if stage is None:
            raise SystemExit(f"registro de {username}: no sé completar {flows}")

        auth: dict = {"type": stage, "session": session}
        if stage == "m.login.registration_token":
            auth["token"] = TOKEN
        elif stage == "m.login.terms":
            auth["terms"] = {}
        # m.login.dummy no necesita nada más.

        status, resp = call("POST", path, {**body, "auth": auth})
        if status == 200:
            return resp["access_token"]

    raise SystemExit(f"registro de {username}: demasiados pasos UIAA")


def login(username: str, password: str) -> str:
    status, resp = call(
        "POST",
        "/_matrix/client/v3/login",
        {
            "type": "m.login.password",
            "identifier": {"type": "m.id.user", "user": username},
            "password": password,
            "initial_device_display_name": "seed",
        },
    )
    if status != 200:
        raise SystemExit(f"login de {username}: HTTP {status} {resp}")
    return resp["access_token"]


def set_displayname(tok: str, user_id: str, name: str) -> None:
    """Pone un nombre legible, que es lo que se ve en el chat."""
    call(
        "PUT",
        f"/_matrix/client/v3/profile/{urllib.parse.quote(user_id)}/displayname",
        {"displayname": name},
        tok,
    )


def create_room(tok: str, alias: str, name: str, topic: str, invites: list[str]):
    body = {
        "name": name,
        "topic": topic,
        "room_alias_name": alias,
        "preset": "public_chat",
        "visibility": "private",
        "invite": invites,
        # El bot puede escribir, pero no administrar el room.
        "power_level_content_override": {"users": {f"@{BOT[0]}:{SERVER}": 50}},
    }
    status, resp = call("POST", "/_matrix/client/v3/createRoom", body, tok)
    if status == 200:
        return resp["room_id"], False
    if resp.get("errcode") == "M_ROOM_IN_USE":
        alias_full = f"#{alias}:{SERVER}"
        status, resp = call(
            "GET", "/_matrix/client/v3/directory/room/" + urllib.parse.quote(alias_full)
        )
        if status == 200:
            return resp["room_id"], True
    raise SystemExit(f"createRoom {alias}: HTTP {status} {resp}")


def main() -> None:
    print(f"→ servidor {SERVER} en {BASE}")

    status, _ = call("GET", "/_matrix/client/versions")
    if status != 200:
        raise SystemExit("El homeserver no responde. ¿Has lanzado scripts/up.sh?")
    if not TOKEN:
        raise SystemExit("Falta REGISTRATION_TOKEN (cárgalo desde .env).")

    accounts: dict[str, dict] = {}

    # 1. Admin y bot. El admin es el primero en registrarse → entra en la admin room.
    print("→ admin + bot")
    admin_tok = register(*ADMIN)
    accounts[ADMIN[0]] = {
        "user_id": f"@{ADMIN[0]}:{SERVER}",
        "password": ADMIN[1],
        "role": "admin",
    }
    set_displayname(admin_tok, f"@{ADMIN[0]}:{SERVER}", "Admin SEA")
    bot_tok = register(*BOT)
    set_displayname(bot_tok, f"@{BOT[0]}:{SERVER}", "SEA Hub")
    accounts[BOT[0]] = {
        "user_id": f"@{BOT[0]}:{SERVER}",
        "password": BOT[1],
        "role": "bot",
    }

    # 2. Un usuario por club.
    club_tokens: dict[str, str] = {}
    for handle, club_name, _ in CLUBS:
        print(f"→ usuario del club {club_name}")
        club_tokens[handle] = register(handle, f"club-{handle}-2026")
        set_displayname(club_tokens[handle], f"@{handle}:{SERVER}", club_name)
        accounts[handle] = {
            "user_id": f"@{handle}:{SERVER}",
            "password": f"club-{handle}-2026",
            "role": f"club:{club_name}",
        }

    # 3. Un room por club.
    rooms: dict[str, dict] = {}
    for handle, club_name, topic in CLUBS:
        room_id, existed = create_room(
            admin_tok,
            f"club-{handle}",
            f"{club_name} · SEA",
            topic,
            invites=[f"@{handle}:{SERVER}", f"@{BOT[0]}:{SERVER}"],
        )
        rooms[handle] = {"room_id": room_id, "name": club_name}
        print(f"   {'=' if existed else '+'} {club_name}: {room_id}")

    # 4. Canal transversal: aquí se publican los avisos que ven todos los clubs.
    everybody = [f"@{h}:{SERVER}" for h, _, _ in CLUBS]
    broadcast_id, existed = create_room(
        admin_tok,
        "sea-anuncios",
        "Anuncios SEA",
        "Un solo aviso para todos los clubs.",
        invites=everybody + [f"@{BOT[0]}:{SERVER}"],
    )
    rooms["anuncios"] = {"room_id": broadcast_id, "name": "Anuncios SEA"}
    print(f"   {'=' if existed else '+'} Anuncios SEA: {broadcast_id}")

    # 5. Cada club entra en su room y en el canal de anuncios.
    for handle, club_name, _ in CLUBS:
        tok = club_tokens[handle]
        for rid in (rooms[handle]["room_id"], broadcast_id):
            status, resp = call("POST", f"/_matrix/client/v3/rooms/{rid}/join", {}, tok)
            if status not in (200, 429):  # 429 = ya dentro en algunas versiones
                print(f"   ! {club_name} no pudo entrar en {rid}: {resp}")
    for rid in [rooms[h]["room_id"] for h, _, _ in CLUBS] + [broadcast_id]:
        status, _ = call("POST", f"/_matrix/client/v3/rooms/{rid}/join", {}, bot_tok)

    out = {
        "server_name": SERVER,
        "base_url": BASE,
        "accounts": accounts,
        "rooms": rooms,
    }
    out_path = ROOT / "seed" / "accounts.json"
    out_path.parent.mkdir(exist_ok=True)
    out_path.write_text(json.dumps(out, indent=2, ensure_ascii=False))
    print(f"\n→ {out_path}")

    # 6. Un mensaje de bienvenida en cada room, para que no estén vacíos.
    for key, room in rooms.items():
        txn = f"seed-{int(time.time())}-{key}"
        call(
            "PUT",
            f"/_matrix/client/v3/rooms/{room['room_id']}/send/m.room.message/{txn}",
            {"msgtype": "m.text", "body": f"Room listo: {room['name']}."},
            bot_tok,
        )

    print("\nListo. Entra en http://localhost:8080 con cualquiera de estas cuentas:")
    for handle, data in accounts.items():
        print(f"  {data['user_id']:<28} {data['password']}")


if __name__ == "__main__":
    main()
