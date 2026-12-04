# Desplegar SEA Hub en AWS

El repo arranca entero en local con Docker. Esto es lo que hay que cambiar para
tenerlo en AWS con dominio, TLS y llamadas de vídeo funcionando.

Resumen de la arquitectura objetivo:

```
                    ┌─────────────────────── EC2 t3.small (Elastic IP) ───────────────────────┐
Internet  ──443──▶  │  Caddy (TLS automático)                                                 │
                    │    ├── /                 → Element Web                                   │
                    │    ├── /_matrix/*        → Tuwunel :8008                                 │
                    │    ├── /_tuwunel/*       → Tuwunel :8008   (SSO Google, callback)        │
                    │    ├── /.well-known/*    → Tuwunel :8008   (foci de MatrixRTC)           │
                    │    ├── /livekit/*        → LiveKit :7880                                 │
                    │    └── /panel            → hub (panel de avisos)                         │
                    │                                                                          │
                    │  LiveKit :7881/tcp  y  :50000-50100/udp  ← media de Element Call         │
                    └──────────────────────────────────────────────────────────────────────────┘
```

Servicios AWS: **EC2**, **EBS**, **Elastic IP**, **Route 53** (o tu DNS),
**S3 + CloudFront** (opcional, para servir Element como estáticos),
**Lambda + DynamoDB + SES** (opcional, para el fan-out gestionado y los digests).

---

## 1. Instancia

| Cosa | Valor razonable |
|---|---|
| AMI | Ubuntu 24.04 LTS |
| Tipo | `t3.small` (2 vCPU, 2 GB) sobra para ≤70 personas |
| Disco | 20 GB gp3 |
| Región | `eu-south-2` (España) o `eu-west-1`, por latencia y RGPD |
| IP | **Elastic IP** asociada (necesaria para el SFU) |

```bash
sudo apt update && sudo apt install -y docker.io docker-compose-v2 git
sudo usermod -aG docker ubuntu   # reloguea
git clone <este repo> && cd SEAcom
cp .env.example .env
```

Edita `.env`:

```ini
SERVER_NAME=sea.tudominio.com          # sufijo de los IDs, no se puede cambiar después
BASE_URL=https://sea.tudominio.com     # HTTPS sin puerto: publica el well-known
REGISTRATION_TOKEN=<aleatorio largo>
LIVEKIT_URL=wss://sea.tudominio.com/livekit
LIVEKIT_API_KEY=<lo genera up.sh>
LIVEKIT_API_SECRET=<lo genera up.sh>
ALLOWED_DOMAINS=uc3m.es,alumnos.uc3m.es,upm.es
GOOGLE_CLIENT_ID=...apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=...
```

> `SERVER_NAME` queda grabado en la base de datos en el primer arranque.
> Cambiarlo después obliga a borrar el volumen y empezar de cero.

## 2. Security group (aquí se rompe el 90% de las instalaciones)

| Puerto | Protocolo | Origen | Para qué |
|---|---|---|---|
| 22 | TCP | tu IP | SSH |
| 80 | TCP | 0.0.0.0/0 | reto de Let's Encrypt y redirección a 443 |
| 443 | TCP | 0.0.0.0/0 | web, Matrix, SFU por TCP |
| 7881 | TCP | 0.0.0.0/0 | LiveKit RTC sobre TCP (plan B si UDP está bloqueado) |
| **50000–50100** | **UDP** | 0.0.0.0/0 | **media de las llamadas** |
| 5349 | TCP/UDP | 0.0.0.0/0 | TURN/TLS (si lo activas, ver §5) |

No abras `8008` ni `7880` al mundo: solo Caddy habla con ellos por la red de Docker.

## 3. DNS y TLS

- `A  sea.tudominio.com → <Elastic IP>`.
- Caddy pide el certificado solo. En el `Caddyfile` cambia `:80` por el dominio:

```caddyfile
sea.tudominio.com {
    encode zstd gzip
    handle /.well-known/matrix/* { reverse_proxy tuwunel:8008 }
    handle /_matrix/*            { reverse_proxy tuwunel:8008 }
    handle /_synapse/*           { reverse_proxy tuwunel:8008 }
    handle /_tuwunel/*           { reverse_proxy tuwunel:8008 }
    handle /livekit/* {
        uri strip_prefix /livekit
        reverse_proxy livekit:7880
    }
    handle { reverse_proxy element:80 }
}
```

Si prefieres ALB + ACM: **solo para la web y Matrix**, nunca para LiveKit
(ALB no soporta UDP).

## 4. LiveKit en AWS (Element Call)

`config/livekit.yaml` cambia así:

```yaml
port: 7880
rtc:
  tcp_port: 7881
  port_range_start: 50000
  port_range_end: 50100
  use_external_ip: true      # detrás de NAT hace falta saber la IP pública
  # node_ip: <elastic-ip>    # fíjala si la detección falla
turn:
  enabled: true
  domain: sea.tudominio.com
  tls_port: 5349
  udp_port: 3478
```

Reglas de oro:

- **El rango UDP debe ser 1:1**, sin NAT que traduzca puertos. En una EC2 con
  Elastic IP y security group abierto, va directo.
- Si pones un **NLB** delante, necesita *listeners* UDP 50000–50100 y TCP 7881.
  Un ALB no sirve.
- `LIVEKIT_URL` tiene que ser **exactamente** la URL que ven los clientes
  (`wss://sea.tudominio.com/livekit`): Tuwunel compara la cadena y rechaza
  cualquier otra al pedir token.
- Con `LIVEKIT_URL` configurado, Tuwunel publica solo el foco en
  `/.well-known/matrix/client` (`org.matrix.msc4143.rtc_foci`). Ese endpoint
  **debe** llegar al homeserver y no a Element; de ahí la ruta explícita en Caddy.

## 5. TURN (redes universitarias)

Campus, eduroam y muchas VPN bloquean UDP. Sin TURN, la gente se queda con el
vídeo en negro y culpa a Matrix. Deja el TURN de LiveKit activado (§4) o monta
`coturn` en la misma instancia con `turns:5349` y certificado de Let's Encrypt.

## 6. Google SSO

1. Google Cloud Console → *Credentials* → *OAuth client ID* → **Web application**.
2. *Authorized redirect URIs*:
   `https://sea.tudominio.com/_tuwunel/sso/callback/<CLIENT_ID>`
3. Si tu universidad usa Google Workspace, marca la pantalla de consentimiento
   como **Internal**: Google rechaza a cualquiera de fuera del dominio y ya no
   depende del gatekeeper.
4. `./scripts/up.sh` regenera la config y reinicia Tuwunel.
5. `python3 scripts/gatekeeper.py` en un `systemd` unit o `docker compose` aparte.

## 7. Panel de avisos

Dos formas, las dos válidas:

- **Simple (recomendada para el demo):** `hub/server.py` en el mismo EC2,
  detrás de Caddy en `/panel`, con `systemd`:

  ```ini
  [Unit]
  Description=SEA Hub panel
  After=docker.service
  [Service]
  WorkingDirectory=/home/ubuntu/SEAcom
  ExecStart=/usr/bin/python3 hub/server.py
  Restart=always
  [Install]
  WantedBy=multi-user.target
  ```

- **"AWS de verdad":** Lambda con Function URL + tabla DynamoDB (`avisos` y
  `entregas`) + SES para el digest. La lógica ya está separada en `hub/core.py`
  justo para poder empaquetarla tal cual en la Lambda.

## 8. Element en S3 + CloudFront (opcional)

```bash
docker create --name el vectorim/element-web:latest
docker cp el:/app ./element-dist && docker rm el
# mete tu config.json en element-dist/config.json
aws s3 sync element-dist s3://sea-element --delete
```

CloudFront con origen S3 (OAC), `DefaultRootObject: index.html` y una
distribución por comportamiento: `/_matrix/*`, `/_tuwunel/*`,
`/.well-known/*`, `/livekit/*` → origen EC2, el resto → S3. Si esto te suena a
demasiado para hoy, sirve Element desde el propio Caddy (como en local).

## 9. SES

- Verifica el dominio en SES y saca la cuenta del **sandbox** (o verifica a mano
  los destinatarios del demo). En sandbox solo puedes enviar a emails verificados.
- El digest va a quien no está en Matrix: no lo mandes a los rooms.

## 10. Copias de seguridad

La base de datos vive en el volumen Docker `tuwunel-data` (RocksDB).

```bash
docker compose stop tuwunel
sudo tar czf /tmp/tuwunel-$(date +%F).tgz -C /var/lib/docker/volumes/<proj>_tuwunel-data/_data .
docker compose start tuwunel
```

Más cómodo: snapshot de EBS programado con *Data Lifecycle Manager*. Para un
hackathon, con un snapshot antes de la demo vas sobrado.

## 11. Coste estimado (mes)

| Recurso | Aprox. |
|---|---|
| t3.small 24/7 | ~15 € |
| EBS 20 GB gp3 | ~1,7 € |
| Elastic IP (asociada) | 0 € |
| CloudFront + S3 | < 1 € |
| SES | céntimos |
| **Total** | **~18 €/mes** para toda la asociación |

Compáralo con Slack Pro (~7 €/usuario/mes) o WhatsApp Business API: a partir de
3 personas ya sale a cuenta, y los datos siguen siendo de SEA.

## Checklist antes de dar la URL

- [ ] `docker compose ps` con los cuatro servicios `healthy`
- [ ] `https://sea.tudominio.com/` → Element
- [ ] `https://sea.tudominio.com/_matrix/client/versions` → JSON
- [ ] `https://sea.tudominio.com/.well-known/matrix/client` → con `rtc_foci`
- [ ] `https://sea.tudominio.com/livekit/` → responde (404 de LiveKit es correcto)
- [ ] Login con contraseña de una cuenta del seed
- [ ] Login con Google y **expulsión** de una cuenta fuera de la whitelist
- [ ] Aviso publicado → aparece en los 6 rooms
- [ ] Llamada de dos personas en Element Call (una en 4G, no en la misma wifi)
- [ ] Snapshot de EBS hecho
