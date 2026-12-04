#!/usr/bin/env bash
# Arranca el stack completo y deja Element listo en http://localhost:8080
set -euo pipefail

cd "$(dirname "$0")/.."

# 1. .env con valores por defecto si no existe.
if [ ! -f .env ]; then
  token=$(python3 -c "import secrets;print(secrets.token_urlsafe(24))")
  sed "s|cambia-esto-por-algo-aleatorio|${token}|" .env.example > .env
  echo "→ .env creado con un token de registro aleatorio."
fi

# 2. Claves de LiveKit: si faltan, se generan una vez y se guardan en .env.
if ! grep -q '^LIVEKIT_API_KEY=.' .env 2>/dev/null; then
  key="lk$(python3 -c 'import secrets;print(secrets.token_hex(6))')"
  secret=$(python3 -c 'import secrets;print(secrets.token_urlsafe(32))')
  {
    printf '\nLIVEKIT_API_KEY=%s\n' "$key"
    printf 'LIVEKIT_API_SECRET=%s\n' "$secret"
    printf 'LIVEKIT_URL=ws://localhost:8080/livekit\n'
  } >> .env
  echo "→ claves de LiveKit generadas y añadidas a .env"
fi

set -a
# shellcheck disable=SC1091
. ./.env
set +a

# Nombres que sirve Caddy: el dominio con TLS y, opcionalmente, el hostname
# de EC2 en claro. Se exporta para que docker compose lo vea.
if [ -n "${SEA_SITE:-}" ]; then _sites="$SEA_SITE"; else _sites=":80"; fi
if [ -n "${SEA_HTTP_HOST:-}" ]; then _sites="$_sites, http://$SEA_HTTP_HOST"; fi
export SEA_SITES="$_sites"

# 3. Render de las plantillas.
python3 <<'PY'
import os, pathlib

keys = ("SERVER_NAME", "REGISTRATION_TOKEN", "BASE_URL", "SEA_SITE", "SEA_HTTP_HOST",
        "GOOGLE_CLIENT_ID", "GOOGLE_CLIENT_SECRET", "LIVEKIT_URL", "LIVEKIT_API_KEY",
        "LIVEKIT_API_SECRET")
env = {k: os.environ.get(k, "") for k in keys}
for k in ("SERVER_NAME", "REGISTRATION_TOKEN", "BASE_URL"):
    if not env[k]:
        raise SystemExit(f"Falta {k} en .env")

env["LIVEKIT_URL"] = env["LIVEKIT_URL"] or "ws://localhost:8080/livekit"

# SEA_SITES lo compone el shell de arriba.

# --- SSO de Google (opcional)
google_id, google_secret = env["GOOGLE_CLIENT_ID"], env["GOOGLE_CLIENT_SECRET"]
if bool(google_id) != bool(google_secret):
    raise SystemExit("Google SSO: rellena GOOGLE_CLIENT_ID y GOOGLE_CLIENT_SECRET, o ninguna de las dos.")
if google_id:
    providers = f"""[[global.identity_provider]]
brand = "google"
name = "Google"
client_id = "{google_id}"
client_secret = "{google_secret}"
callback_url = "{env['BASE_URL']}/_tuwunel/sso/callback/{google_id}"
# El ID de Matrix sale del email, así la whitelist se ve a simple vista.
userid_claims = ["email"]
registration = true
"""
else:
    providers = "# (sin proveedor externo: solo cuentas locales de la base de datos)"

# --- LiveKit (Element Call)
if env["LIVEKIT_API_KEY"] and env["LIVEKIT_API_SECRET"]:
    livekit = f"""[global.livekit]
# Los clientes reciben esta URL como transporte m.livekit, y el servidor
# llama a la API del SFU en la misma dirección (wss -> https).
url = "{env['LIVEKIT_URL']}"
api_key = "{env['LIVEKIT_API_KEY']}"
api_secret = "{env['LIVEKIT_API_SECRET']}"
"""
    mode = "LiveKit activo"
else:
    livekit = "# (LiveKit desactivado: sin Element Call)"
    mode = "sin LiveKit"

# --- well-known: publica base_url y (si hay SFU) los foci de MatrixRTC.
# Tuwunel exige https y sin puerto, así que en local (http://localhost:8080)
# el fichero no se publica y Element usa web/config.json.
base = env["BASE_URL"]
if base.startswith("https://") and ":" not in base[len("https://"):]:
    well_known = f"""[global.well_known]
client = "{base}"
"""
else:
    well_known = "# (well-known no publicado: BASE_URL no es https sin puerto)"

# Tuwunel
text = pathlib.Path("config/tuwunel.toml.tmpl").read_text()
for k, v in env.items():
    text = text.replace("${" + k + "}", v)
text = text.replace("# {{IDENTITY_PROVIDERS}}", providers).replace("# {{LIVEKIT}}", livekit).replace("# {{WELL_KNOWN}}", well_known)
pathlib.Path("config/tuwunel.toml").write_text(text)
print(f"→ config/tuwunel.toml  (Google SSO {'activo' if google_id else 'no'}, {mode})")

# Element
text = pathlib.Path("web/config.json.tmpl").read_text()
for k, v in env.items():
    text = text.replace("${" + k + "}", v)
pathlib.Path("web/config.json").write_text(text)
print("→ web/config.json")
PY

# 4. Arriba.
docker compose ${COMPOSE_ARGS:-} up -d

# 5. Espera a que el homeserver responda.
printf "→ esperando al homeserver"
for _ in $(seq 1 60); do
  if curl -fsS "http://localhost:8080/_matrix/client/versions" >/dev/null 2>&1; then
    echo " OK"
    break
  fi
  printf "."
  sleep 1
done

if ! curl -fsS "http://localhost:8080/_matrix/client/versions" >/dev/null 2>&1; then
  echo
  echo "El homeserver no responde. Mira los logs: docker compose logs -f tuwunel"
  exit 1
fi

# 6. Comprobación rápida del SFU.
if curl -sS -o /dev/null "http://localhost:8080/livekit/" 2>/dev/null; then
  echo "→ LiveKit responde detrás de Caddy (/livekit)"
fi

cat <<'EOF'

Listo:
  Element ...... http://localhost:8080
  Panel avisos . http://localhost:8090  (python3 hub/server.py)
  Homeserver ... http://localhost:8080/_matrix
  SFU LiveKit .. http://localhost:8080/livekit

Primera vez:
  python3 scripts/seed.py        # usuarios y rooms del demo
EOF
