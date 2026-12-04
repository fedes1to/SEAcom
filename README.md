<p align="center"><img src="brand/sea-logo.svg" width="64" alt="SEA"></p>

# SEA Hub

<p align="center"><em>Un aviso. Todos los clubs.</em></p>

<p align="center">
  Hackathon AWS × SEA · AWS Student Builder Group at UC3M × SEA · 4 dic 2026<br>
  Módulo 6 del reto: <strong>comunicación entre clubs</strong>
</p>

---

## Qué es

La comunicación de SEA vivía repartida en seis grupos distintos: un aviso se
copiaba en cada uno, se editaba a mitad de camino y no quedaba registro de quién
se había enterado. **SEA Hub** es la red de mensajería propia de la asociación:
el panel escribe una vez, Matrix reparte, y cada club recibe en su room con acuse
de entrega individual.

Está construido, no es una idea: cuatro contenedores que arrancan juntos y un
homeserver Matrix real en la cuenta de AWS de la asociación.

| | |
|---|---|
| **Chat** | Element Web sobre Tuwunel 2.1 (Rust), sin federación |
| **Avisos** | Panel propio → fan-out por la Client-Server API de Matrix → acuse por room |
| **Login** | Google (OIDC delegado) + whitelist de emails · o cuenta local del homeserver |
| **Vídeo** | Element Call con LiveKit y tokens de MatrixRTC (MSC4143) |
| **AWS** | Una EC2 `t3.small` + EBS + Elastic IP (todo el stack en una instancia) |
| **Coste** | ~18 €/mes para toda la asociación. Sin cuota por usuario |

📄 **Documentación con el diseño de la web de SEA: [`docs/index.html`](docs/index.html)**
☁️ **Despliegue en AWS: [`docs/aws-deploy.md`](docs/aws-deploy.md)**
🔐 **Login con Google y whitelist: [`docs/google-sso.md`](docs/google-sso.md)**

---

## Arrancar

Docker y Python 3. Nada más.

```bash
git clone https://git.fedesito.me/fedes1to/SEAcom && cd SEAcom
cp .env.example .env        # token de registro, dominio y (opcional) Google
./scripts/up.sh             # Element + homeserver + Caddy + LiveKit
python3 scripts/seed.py     # 6 clubs, sus rooms y el bot de avisos
python3 hub/server.py       # panel en http://localhost:8090
```

| Servicio | URL | Qué hay |
|---|---|---|
| Element | <http://localhost:8080> · <https://sea.soytonto.com> | Chat completo. `tec` / `club-tec-2026` |
| Panel | <http://localhost:8090> · <https://sea.soytonto.com/panel> | Publicar avisos y ver entregas |
| Matrix | `/_matrix` en el mismo origin | Sin CORS |
| LiveKit | `/livekit` en el mismo origin | SFU de las llamadas |

En producción todo vive en **https://sea.soytonto.com** (TLS de Let's Encrypt);
el panel se sirve en `/panel` y su API en `/api`, detrás de la misma puerta.

`./scripts/up.sh` genera solo el token de registro y las claves de LiveKit si
faltan, y renderiza `config/tuwunel.toml` y `web/config.json` a partir de `.env`
(ninguno de los dos se versiona).

---

## Publicar un aviso desde la terminal

```bash
python3 scripts/publish.py "Fiesta de Navidad" "20 dic, 21:00, sala 3." --clubs all
python3 scripts/publish.py "Cambio de aula" "Pasamos a la 0.A.07." --clubs tec,emp --urgente
```

```
Fiesta de Navidad  (6/6 rooms)
  ✓ Emprendimiento       $aLQyy3W7W5An2vVzr3wUPlz1lX2hcV5PBYEfCmprgXk
  ✓ Finanzas             $bMpCPMYx0uYGlT5nDJ6Ej9pTF9dDa_dN6MQB_dTaY1E
  ✓ Marketing            $R0BdPl-gi497-4dnhKVLaNRnEWExp4B663QLeCXVbLk
  ...
```

Cada envío sale como el usuario `@hub` del homeserver (power level 50: puede
publicar, no administrar). El archivo queda en `data/avisos.jsonl`.

---

## Por qué Matrix

Podríamos haber hecho un bot de Telegram en veinte minutos. Elegimos Matrix por
lo que significa a medio plazo para una asociación que cambia de junta cada año.

- **Protocolo abierto.** Es un estándar con especificación pública: si un
  cliente desaparece, tu histórico sigue ahí.
- **Los datos, en casa.** Servidor en la cuenta de AWS de SEA, en la UE. RGPD sin
  depender de un tercero.
- **Cuentas de la asociación.** `@ana` de SEA, que sobrevive a la graduación.
- **Cifrado extremo a extremo** por room, cuando haga falta.
- **Federación opcional.** Hoy desactivada (red privada); mañana, hablar con otra
  universidad es una línea de configuración, no una migración.
- **Puentes** a WhatsApp, Telegram, Slack y Discord para llegar a quien sigue en
  su grupo.
- **Una API para todo.** Bots y automatizaciones son usuarios normales: el hub no
  toca la base de datos.
- **Coste.** Open source; toda la asociación cabe en una `t3.small`.

Y lo que cuesta: **alguien tiene que operarlo** (actualizaciones, copias,
certificados). Es la contrapartida honesta de tener el servidor en casa.

---

## Cómo está montado

```
panel (8090) ──▶ hub ──Client-Server API──▶ Tuwunel :8008  (sin federación)
                                              │
              Caddy :8080 ──┬── /                 → Element Web
                            ├── /_matrix/*        → Tuwunel
                            ├── /_tuwunel/*       → Tuwunel   (SSO Google)
                            ├── /.well-known/*    → Tuwunel   (focos MatrixRTC)
                            └── /livekit/*        → LiveKit   (SFU)
```

| Fichero | Qué hace |
|---|---|
| `docker-compose.yml` | Tuwunel, Element, Caddy y LiveKit |
| `config/Caddyfile` | Una sola puerta: Matrix y Element en el mismo origin |
| `config/tuwunel.toml.tmpl` | Plantilla del homeserver (se renderiza desde `.env`) |
| `scripts/up.sh` | Genera config y levanta el stack |
| `scripts/seed.py` | 6 clubs, 7 rooms, bot de avisos y display names |
| `scripts/publish.py` | CLI de avisos |
| `hub/core.py` | Lógica del hub (la misma que iría en la Lambda) |
| `hub/server.py` | Panel HTTP + API de avisos |
| `web/admin.html` | Panel, con la marca de SEA |
| `scripts/gatekeeper.py` | Expulsa de los rooms a quien no está en la whitelist |
| `auth/whitelist.json` | Dominios y emails permitidos |
| `docs/` | Documentación, guía de AWS y capturas |

---

## Estado y límites

- La federación está **desactivada a propósito**: es una red privada de la
  asociación, no una instancia pública.
- En local (`http://localhost:8080`) el `well-known` de MatrixRTC no se publica
  porque Tuwunel exige HTTPS sin puerto. **Las llamadas funcionan al desplegar**,
  con `BASE_URL=https://…` ([ver guía](docs/aws-deploy.md)).
- El registro está abierto solo con token; los usuarios se crean con el seed.
- La whitelist se aplica en dos capas: consentimiento *Internal* de Google
  Workspace (si está disponible) y gatekeeper. Ver [docs/google-sso.md](docs/google-sso.md).

---

## Equipo

Hecho en dos horas en el hackathon AWS × SEA del 4 de diciembre de 2026, aula
0.A.07 de UC3M Puerta de Toledo.

**AWS Student Builder Group at UC3M × SEA** · [seabuilds.com](https://seabuilds.com)
