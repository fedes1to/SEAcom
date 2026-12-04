#!/usr/bin/env bash
# Provisiona SEA Hub en una EC2 Ubuntu 24.04 recién creada.
#
# Como user-data (cloud-init) o a mano por SSH:
#
#   sudo SERVER_NAME=sea.tudominio.com \
#        BASE_URL=https://sea.tudominio.com \
#        ALLOWED_DOMAINS=uc3m.es,alumnos.uc3m.es \
#        ./deploy/bootstrap.sh
#
# Idempotente: si el repo ya está clonado, hace pull y vuelve a aplicar.
set -euo pipefail

SERVER_NAME="${SERVER_NAME:?falta SERVER_NAME (p. ej. sea.tudominio.com)}"
BASE_URL="${BASE_URL:?falta BASE_URL (p. ej. https://sea.tudominio.com)}"
SEA_SITE="${SEA_SITE:-$SERVER_NAME}"
ALLOWED_DOMAINS="${ALLOWED_DOMAINS:-uc3m.es,alumnos.uc3m.es,upm.es}"
GOOGLE_CLIENT_ID="${GOOGLE_CLIENT_ID:-}"
GOOGLE_CLIENT_SECRET="${GOOGLE_CLIENT_SECRET:-}"
REPO="${REPO:-https://git.fedesito.me/fedes1to/SEAcom}"
DIR="${DIR:-/opt/sea-hub}"
OWNER="${OWNER:-ubuntu}"

echo "== 1/6 paquetes"
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq docker.io git python3 openssl ca-certificates curl || {
  echo "fallo instalando paquetes"; exit 1; }

# Plugin `docker compose`: si el paquete de la distro no lo trae, se baja el binario.
if ! docker compose version >/dev/null 2>&1; then
  apt-get install -y -qq docker-compose-v2 2>/dev/null || true
fi
if ! docker compose version >/dev/null 2>&1; then
  mkdir -p /usr/local/lib/docker/cli-plugins
  curl -fsSL "https://github.com/docker/compose/releases/latest/download/docker-compose-linux-$(uname -m)" \
    -o /usr/local/lib/docker/cli-plugins/docker-compose
  chmod +x /usr/local/lib/docker/cli-plugins/docker-compose
fi

echo "== 1b/6 swap (si hay menos de 2 GB de RAM)"
RAM_MB=$(awk '/MemTotal/{print int($2/1024)}' /proc/meminfo)
if [ "$RAM_MB" -lt 2000 ] && [ ! -f /swapfile ]; then
  fallocate -l 2G /swapfile || dd if=/dev/zero of=/swapfile bs=1M count=2048
  chmod 600 /swapfile && mkswap /swapfile >/dev/null && swapon /swapfile
  grep -q '^/swapfile' /etc/fstab || echo '/swapfile none swap sw 0 0' >> /etc/fstab
  echo "  swap de 2G activa (RAM detectada: ${RAM_MB} MB)"
fi

echo "== 2/6 servicio docker"
systemctl enable --now docker
usermod -aG docker "$OWNER" || true

echo "== 3/6 repo en $DIR"
if [ -d "$DIR/.git" ]; then
  git -C "$DIR" pull --ff-only
elif [ -f "$DIR/docker-compose.yml" ]; then
  echo "  repo ya presente en $DIR (desplegado sin git), sigo"
else
  git clone "$REPO" "$DIR"
fi
chown -R "$OWNER":"$OWNER" "$DIR"

echo "== 4/6 .env"
cd "$DIR"
if [ ! -f .env ]; then
  cp .env.example .env
  sed -i "s|^REGISTRATION_TOKEN=.*|REGISTRATION_TOKEN=$(openssl rand -hex 24)|" .env
fi
set_kv() {  # set_kv CLAVE VALOR — sustituye o añade
  local k="$1" v="$2"
  if grep -q "^${k}=" .env; then
    python3 - "$k" "$v" <<'PY'
import sys, pathlib
k, v = sys.argv[1], sys.argv[2]
p = pathlib.Path(".env")
lines = [f"{k}={v}" if l.startswith(k + "=") else l for l in p.read_text().splitlines()]
p.write_text("\n".join(lines) + "\n")
PY
  else
    printf '%s=%s\n' "$k" "$v" >> .env
  fi
}
set_kv SERVER_NAME "$SERVER_NAME"
set_kv BASE_URL "$BASE_URL"
set_kv SEA_SITE "$SEA_SITE"
set_kv ALLOWED_DOMAINS "$ALLOWED_DOMAINS"
[ -n "$GOOGLE_CLIENT_ID" ] && set_kv GOOGLE_CLIENT_ID "$GOOGLE_CLIENT_ID"
[ -n "$GOOGLE_CLIENT_SECRET" ] && set_kv GOOGLE_CLIENT_SECRET "$GOOGLE_CLIENT_SECRET"
if [ "${BASE_URL#https://}" != "$BASE_URL" ]; then LK_SCHEME=wss; else LK_SCHEME=ws; fi
set_kv LIVEKIT_URL "${LK_SCHEME}://${SEA_SITE}/livekit"

# Cuenta del panel de avisos: si no existe, se crea con contraseña aleatoria
# (o la que venga en PANEL_PASSWORD) y se imprime una sola vez.
if [ ! -f auth/admins.json ]; then
  PANEL_PASSWORD="${PANEL_PASSWORD:-$(openssl rand -base64 18 | tr -d '/+=' | head -c 16)}"
  python3 scripts/add_admin.py admin --name "Admin SEA" --password "$PANEL_PASSWORD"
  echo "  panel → usuario: admin   contraseña: $PANEL_PASSWORD"
  echo "PANEL_PASSWORD=$PANEL_PASSWORD" >> .env
fi
chown "$OWNER":"$OWNER" .env

echo "== 5/6 stack"
COMPOSE_ARGS="-f docker-compose.yml -f deploy/aws.override.yml" ./scripts/up.sh

echo "== 6/6 seed + systemd"
set -a; . ./.env; set +a
python3 scripts/seed.py || echo "  (seed ya aplicado o falló: revisa a mano)"
for unit in sea-hub sea-hub-panel sea-hub-gatekeeper; do
  sed -e "s|User=ubuntu|User=${OWNER}|g" \
      -e "s|/opt/sea-hub|${DIR}|g" \
      "deploy/${unit}.service" > "/etc/systemd/system/${unit}.service"
done
chmod 0644 /etc/systemd/system/sea-hub*.service
systemctl daemon-reload
systemctl enable --now sea-hub-panel.service sea-hub-gatekeeper.service

cat <<EOF

SEA Hub desplegado.

  Element ....... $BASE_URL
  Panel ......... http://localhost:8090  (detrás de Caddy: $BASE_URL/panel)
  Homeserver .... $BASE_URL/_matrix

Recuerda en el security group: 80, 443, 7881/tcp y 50000-50100/udp.
EOF
