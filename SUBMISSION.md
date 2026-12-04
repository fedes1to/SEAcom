# Entrega · SEA Hub

Ficha lista para copiar en el formulario de la plataforma del hackathon.

## Datos

| Campo | Valor |
|---|---|
| **Módulo del reto** | 6 · Comunicación entre clubs |
| **Repositorio** | https://git.fedesito.me/fedes1to/SEAcom |
| **Demo desplegada** | (pegar la URL de AWS al desplegar — ver `docs/aws-deploy.md`) |
| **Vídeo** | `video/out/sea-hub.mp4` |
| **Presentación** | `slides/sea-hub.pdf` |

## Servicios de AWS usados

Desplegado en la cuenta de la asociación:

| Servicio | Uso |
|---|---|
| **EC2** (`t3.small`, Ubuntu 24.04) | Homeserver Matrix (Tuwunel), Element, Caddy y LiveKit |
| **EBS** (20 GB gp3) | Base de datos RocksDB del homeserver y snapshots |
| **Elastic IP** | IP fija para DNS y para el SFU de las llamadas |
| **Security Group** | 443/tcp, 7881/tcp y 50000–50100/udp (media de las llamadas) |

Componentes opcionales, ya preparados en el repo:

| Servicio | Uso |
|---|---|
| **S3 + CloudFront** | Servir Element como estáticos en el borde |
| **Lambda + DynamoDB** | Fan-out de avisos y archivo de entregas (`hub/core.py` está separado para empaquetarlo tal cual) |
| **SES** | Digest por email para quien no está en Matrix |

## Qué hemos hecho

Construimos la red de mensajería propia de SEA: un homeserver **Matrix**
(Tuwunel 2.1, Rust) con **Element** como cliente, servido en un único dominio
detrás de Caddy, para que los seis clubs de la asociación dejen de coordinarse en
seis grupos distintos.

El núcleo es el **hub de avisos**: un panel publica un aviso una vez y lo reparte
por la Client-Server API de Matrix al room de cada club, devolviendo acuse de
entrega room a room con el `event_id` de cada evento y dejando archivo histórico.
Los envíos los firma un usuario más del homeserver (`@hub`, power level 50), no
un atajo contra la base de datos: la misma API que usaría cualquier bot.

Encima montamos **identidad**: login con **Google** por OIDC delegado desde el
propio homeserver (`[[global.identity_provider]]`), con el ID de Matrix derivado
del email, más una **whitelist** de dominios universitarios en dos capas (consentimiento
*Internal* de Google Workspace cuando está disponible, y un gatekeeper que expulsa
de los rooms a cualquier cuenta fuera de la lista, dejando registro de auditoría).
Las cuentas locales del homeserver siguen funcionando como alternativa.

Completamos con **Element Call** sobre LiveKit: el homeserver firma los tokens de
MatrixRTC y publica el foco en `/.well-known/matrix/client`, de modo que las
videollamadas de grupo funcionan sin instalar nada.

Decisiones que nos ahorraron tiempo: **sin federación** (red privada; una línea
para abrirla el día que haga falta) y **una sola origin** para Matrix y Element
(cero problemas de CORS). Y el resultado es barato: toda la asociación cabe en una
`t3.small` de ~18 €/mes, sin cuota por usuario.
