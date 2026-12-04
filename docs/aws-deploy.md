# Desplegar SEA Hub en una EC2

Todo el producto —homeserver, Element, SFU y panel— cabe en **una sola instancia**.
No hace falta ALB, ni S3, ni Lambda para que funcione: el repo trae lo necesario
para que `docker compose` arranque el sistema completo con TLS automático.

```
                        ┌──────────── EC2 t3.small (Elastic IP) ────────────┐
   Internet ──80/443──▶ │  Caddy (TLS automático con Let's Encrypt)          │
                        │    ├── /                → Element Web             │
                        │    ├── /_matrix/*       → Tuwunel :8008           │
                        │    ├── /_tuwunel/*      → Tuwunel  (SSO Google)   │
                        │    ├── /.well-known/*   → Tuwunel  (focos RTC)    │
                        │    ├── /livekit/*       → LiveKit :7880           │
                        │    ├── /panel           → panel (host :8090)      │
                        │    └── /api/*           → panel (host :8090)      │
                        │                                                   │
                        │  LiveKit :7881/tcp  y  :50000-50100/udp           │
                        └───────────────────────────────────────────────────┘
```

## 1. Crear la instancia

| Ajuste | Valor |
|---|---|
| AMI | Ubuntu 24.04 LTS |
| Tipo | `t3.small` (2 vCPU / 2 GB). Con 70 personas sobra |
| Disco | 20 GB gp3 (se llena poco: son textos) |
| Región | `eu-south-2` o `eu-west-1` (UE, RGPD) |
| IP pública | **Elastic IP** asociada |
| Rol IAM | Ninguno: no necesita permisos sobre otros servicios |

## 2. Security group

Aquí es donde se rompen el 90 % de las instalaciones, casi siempre por UDP.

| Puerto | Proto | Origen | Para qué |
|---|---|---|---|
| 22 | TCP | tu IP | SSH |
| 80 | TCP | 0.0.0.0/0 | reto de Let's Encrypt y redirección a HTTPS |
| 443 | TCP | 0.0.0.0/0 | web, Matrix y SFU por TCP |
| 7881 | TCP | 0.0.0.0/0 | RTC sobre TCP (plan B si el campus bloquea UDP) |
| **50000–50100** | **UDP** | 0.0.0.0/0 | **media de las llamadas** |
| 5349 | TCP+UDP | 0.0.0.0/0 | TURN/TLS, si lo activas (§6) |

No abras `8008` ni `7880`: solo Caddy les habla por la red interna de Docker.

## 3. DNS

```
A   sea.tudominio.com   →   <Elastic IP>
```

Espera a que resuelva (`dig +short sea.tudominio.com`) antes de seguir: Caddy
pide el certificado en el primer arranque.

## 4. Desplegar

### Opción A — como *user data* al crear la instancia

Añade esto en *Advanced details → User data* (con tus valores):

```bash
#!/bin/bash
export SERVER_NAME=sea.tudominio.com
export BASE_URL=https://sea.tudominio.com
export SEA_SITE=sea.tudominio.com
export ALLOWED_DOMAINS=uc3m.es,alumnos.uc3m.es,upm.es
curl -fsSL https://git.fedesito.me/fedes1to/SEAcom/raw/branch/main/deploy/bootstrap.sh -o /tmp/b.sh
bash /tmp/b.sh
```

### Opción B — por SSH

```bash
ssh ubuntu@<ip>
git clone https://git.fedesito.me/fedes1to/SEAcom /opt/sea-hub
cd /opt/sea-hub
sudo SERVER_NAME=sea.tudominio.com \
     BASE_URL=https://sea.tudominio.com \
     SEA_SITE=sea.tudominio.com \
     ALLOWED_DOMAINS=uc3m.es,alumnos.uc3m.es \
     ./deploy/bootstrap.sh
```

`bootstrap.sh` es idempotente: instala Docker, clona o actualiza, escribe `.env`
(con token de registro aleatorio y claves de LiveKit), levanta el stack, siembra
los clubs e instala los tres servicios de `systemd`.

## 5. Qué hace `docker compose` en la instancia

```bash
cd /opt/sea-hub
docker compose -f docker-compose.yml -f deploy/aws.override.yml up -d
```

- `docker-compose.yml` es el mismo de local.
- `deploy/aws.override.yml` añade los puertos 80 y 443 a Caddy.
- `SEA_SITE` en `.env` hace que Caddy pida el certificado solo. Los certificados
  quedan en el volumen `caddy-data`, así que **no los vuelve a pedir** en cada
  reinicio (Let's Encrypt tiene límites semanales).

Servicios de `systemd` que instala el bootstrap:

| Unidad | Qué mantiene |
|---|---|
| `sea-hub.service` | el stack de Docker al arrancar la máquina |
| `sea-hub-panel.service` | `hub/server.py` (panel y API en :8090) |
| `sea-hub-gatekeeper.service` | la whitelist de emails en bucle |

```bash
systemctl status sea-hub sea-hub-panel sea-hub-gatekeeper
journalctl -u sea-hub-panel -f
```

## 6. Element Call / LiveKit

`config/livekit.yaml` — cambios para AWS:

```yaml
rtc:
  tcp_port: 7881
  port_range_start: 50000
  port_range_end: 50100
  use_external_ip: true       # la instancia está detrás de NAT de AWS
  # node_ip: <elastic-ip>     # fíjala si la autodetección falla
turn:
  enabled: true
  domain: sea.tudominio.com
  tls_port: 5349
  udp_port: 3478
```

Reglas:

- El rango UDP tiene que llegar **1:1**, sin nada que reescriba puertos. Con
  Elastic IP + security group abierto, va directo.
- `LIVEKIT_URL` es **exacta**: `wss://sea.tudominio.com/livekit`. Tuwunel compara
  la cadena y rechaza cualquier otra al firmar el token.
- Con LiveKit configurado, el homeserver publica solo el foco en
  `/.well-known/matrix/client`. Ese path tiene que ir al homeserver (ya está en
  el `Caddyfile`), no a Element.
- **TURN activado** o las llamadas fallarán en eduroam/VPN, que bloquean UDP.
  Es el fallo más común y el más difícil de explicar en directo.

Comprueba:

```bash
curl -s https://sea.tudominio.com/.well-known/matrix/client | jq .org\\.matrix\\.msc4143.rtc_foci
curl -s -o /dev/null -w '%{http_code}\n' https://sea.tudominio.com/livekit/   # 404 es correcto
```

## 7. Login con Google

1. Google Cloud Console → *Credentials* → *OAuth client ID* → **Web application**.
2. *Authorized redirect URIs*:
   `https://sea.tudominio.com/_tuwunel/sso/callback/<CLIENT_ID>`
3. Pega `GOOGLE_CLIENT_ID` y `GOOGLE_CLIENT_SECRET` en `/opt/sea-hub/.env` y
   vuelve a lanzar `./scripts/up.sh` (regenera la config y reinicia Tuwunel).
4. Si la universidad usa Google Workspace, pon la pantalla de consentimiento en
   **Internal**: Google rechaza a los de fuera y no dependes solo del gatekeeper.

## 8. `.env` de referencia

| Clave | Ejemplo | Nota |
|---|---|---|
| `SERVER_NAME` | `sea.tudominio.com` | sufijo de los IDs. **No se puede cambiar** sin borrar el volumen |
| `BASE_URL` | `https://sea.tudominio.com` | HTTPS sin puerto: publica el `well-known` |
| `SEA_SITE` | `sea.tudominio.com` | dominio que usa Caddy para TLS |
| `REGISTRATION_TOKEN` | aleatorio | lo genera el bootstrap |
| `LIVEKIT_URL` | `wss://sea.tudominio.com/livekit` | exacta |
| `LIVEKIT_API_KEY` / `_SECRET` | aleatorios | los genera `up.sh` |
| `ALLOWED_DOMAINS` | `uc3m.es,...` | whitelist del gatekeeper |
| `GOOGLE_CLIENT_ID` / `_SECRET` | | opcional |

`.env` **no se versiona** (está en `.gitignore`). Si lo pierdes, se regeneran las
claves, pero el token de registro cambia.

## 9. Copias de seguridad

La base de datos es RocksDB dentro del volumen `tuwunel-data`.

```bash
cd /opt/sea-hub
docker compose stop tuwunel
sudo tar czf /root/tuwunel-$(date +%F).tgz \
  -C /var/lib/docker/volumes/sea-hub_tuwunel-data/_data .
docker compose start tuwunel
```

Lo cómodo: *Data Lifecycle Manager* con un snapshot diario de EBS. Para el
hackathon, un snapshot manual antes de la demo es suficiente.

## 10. Coste mensual

| Recurso | Aprox. |
|---|---|
| t3.small 24/7 | ~15 € |
| EBS 20 GB gp3 | ~1,7 € |
| Elastic IP asociada | 0 € |
| Transferencia | < 1 € |
| **Total** | **~17 €/mes** para toda la asociación |

Slack Pro son ~7 €/usuario/mes: a partir de tres personas ya sale a cuenta, y los
datos siguen siendo de SEA.

## Checklist antes de dar la URL

- [ ] `dig +short sea.tudominio.com` devuelve la Elastic IP
- [ ] `docker compose ps` con los cuatro servicios `Up`/`healthy`
- [ ] `https://…/` → Element, con candado válido
- [ ] `https://…/_matrix/client/versions` → JSON
- [ ] `https://…/.well-known/matrix/client` → con `rtc_foci`
- [ ] `https://…/livekit/` responde (404 de LiveKit es correcto)
- [ ] `https://…/panel` abre el panel y un aviso sale por los 6 rooms
- [ ] Login con contraseña de una cuenta del seed
- [ ] Login con Google y **expulsión** de una cuenta fuera de la whitelist
- [ ] Llamada de dos personas, una en 4G (así se prueba el TURN de verdad)
- [ ] Snapshot de EBS hecho
