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

set -a
# shellcheck disable=SC1091
. ./.env
set +a

# 2. Render de las plantillas.
python3 <<'PY'
import os, pathlib

env = {k: os.environ.get(k, "") for k in
       ("SERVER_NAME", "REGISTRATION_TOKEN", "BASE_URL", "GOOGLE_CLIENT_ID", "GOOGLE_CLIENT_SECRET")}
for k in ("SERVER_NAME", "REGISTRATION_TOKEN", "BASE_URL"):
    if not env[k]:
        raise SystemExit(f"Falta {k} en .env")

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

# Tuwunel
text = pathlib.Path("config/tuwunel.toml.tmpl").read_text()
for k, v in env.items():
    text = text.replace("${" + k + "}", v)
text = text.replace("# {{IDENTITY_PROVIDERS}}", providers)
pathlib.Path("config/tuwunel.toml").write_text(text)
print("→ config/tuwunel.toml" + ("  (Google SSO activo)" if google_id else "  (solo cuentas locales)"))

# Element
text = pathlib.Path("web/config.json.tmpl").read_text()
for k, v in env.items():
    text = text.replace("${" + k + "}", v)
pathlib.Path("web/config.json").write_text(text)
print("→ web/config.json")
PY

# 3. Arriba.
docker compose up -d

# 4. Espera a que el homeserver responda.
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

cat <<'EOF'

Listo:
  Element ...... http://localhost:8080
  Panel avisos . http://localhost:8090  (python3 hub/server.py)
  Homeserver ... http://localhost:8080/_matrix  (mismo origin, sin CORS)

Primera vez:
  python3 scripts/seed.py        # usuarios y rooms del demo
EOF
