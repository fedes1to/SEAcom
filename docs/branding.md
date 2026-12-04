# Branding de SEA Hub

Cómo está personalizada esta instancia Matrix (Tuwunel + Element Web) para que
parezca **SEA Hub** y no un Element de fábrica. Todo lo que hay aquí se puede
repetir sobre otra instancia cambiando el fichero de cuentas y los assets.

## 1. Sistema de marca

| Token | Valor | Uso |
|---|---|---|
| Rojo SEA | `#FF462E` | logo, botón principal, acentos |
| Tinta | `#161D26` | fondos de avatares, texto, placas |
| Papel | `#FFFFFF` | fondos, texto sobre rojo |
| Retícula | `#DEDEE3` | cuadrículas y líneas |
| Naranja AWS | `#FF9900` | club Emprendimiento |
| Azul AWS | `#42B4FF` | club Tecnología |

Tipografía: **Fira Mono** (monoespaciada) para titulares, monogramas y lockups.
El logo de SEA no se reinterpreta: `brand/sea-logo.svg` es el SVG original del
favicon de `seabuilds.com`, extraído de `/tmp/reto.html` (el `data:image/svg+xml`
del `<link rel="icon">`). Solo se le añadió la declaración XML al guardarlo.

Cada club tiene un color propio sobre una placa de tinta:

| Club | Clave | Monograma | Color |
|---|---|---|---|
| Emprendimiento | `emp` | EMP | `#FF9900` |
| Finanzas | `fin` | FIN | `#FFC53D` |
| Marketing | `mkt` | MKT | `#FF6B9A` |
| Tecnología | `tec` | TEC | `#42B4FF` |
| Sostenibilidad | `sos` | SOS | `#3DDC97` |
| Derecho | `der` | DER | `#A78BFA` |
| Anuncios SEA | `anuncios` | SEA | rojo `#FF462E` |

## 2. Assets (`brand/`)

### Logos y variantes

| Fichero | Formato | Tamaño | Para qué |
|---|---|---|---|
| `brand/sea-logo.svg` | SVG 64×64 | 1,1 KB | logo auténtico de SEA (cuadrado rojo + SEA) |
| `brand/sea-mark.svg` | SVG 512×512 | 1,2 KB | mark cuadrado escalable |
| `brand/sea-logo-horizontal.svg` | SVG 440×160 | 1,5 KB | lockup mark + «SEA HUB» (tinta + rojo) |
| `brand/sea-logo-white.svg` | SVG 440×160 | 1,7 KB | monocromo blanco (fondo oscuro) |
| `brand/sea-logo-black.svg` | SVG 440×160 | 1,7 KB | monocromo tinta (fondo claro) |
| `brand/png/sea-logo-horizontal.png` | PNG 880×320 | 15 KB | lockup a 2× |
| `brand/png/sea-logo-white.png` | PNG 880×320 | 12 KB | lockup blanco |
| `brand/png/sea-logo-black.png` | PNG 880×320 | 16 KB | lockup negro |

### Iconos y favicons

`brand/png/sea-icon-{24,32,64,120,144,152,180,192,512,1024}.png` (606 B–29 KB)
y `brand/favicon.ico` multi-tamaño (16/32/48/64).

### Avatares Matrix

| Fichero | Tamaño | Uso |
|---|---|---|
| `brand/rooms/{emp,fin,mkt,tec,sos,der}.png` | 512×512 | avatar del room de cada club |
| `brand/rooms/anuncios.png` | 512×512 | room «Anuncios SEA» |
| `brand/users/hub.png` | 512×512 | bot `@hub` |
| `brand/users/admin.png` | 512×512 | `@admin` |
| `brand/users/{emp,fin,mkt,tec,sos,der}.png` | 512×512 | avatar de cada cuenta de club |
| `brand/rooms/*.svg`, `brand/users/*.svg` | SVG | fuentes editables de los avatares |

El mapeo clave → fichero está en `brand/branding.json`. Las claves coinciden con
`seed/accounts.json` (`rooms.tec`, `accounts.tec`, etc.), así que el script no
necesita IDs hardcodeados.

Los PNG se generan con `scripts/make_brand_assets.py` (usa `rsvg-convert`; si no
está, deja solo los SVG). También se pueden usar imágenes generadas por IA para
fondos, pero el logo y los avatares de club salen de este generador para que sean
consistentes y reproducibles.

## 3. Avatares en Matrix

Script: **`scripts/branding.py`** (solo stdlib, sin dependencias).

```bash
python3 scripts/branding.py                 # rooms + perfiles
python3 scripts/branding.py --only rooms
python3 scripts/branding.py --dry-run       # no hace login ni escribe nada
python3 scripts/branding.py --base-url https://matrix.example.org \
    --accounts seed/accounts.json --brand-dir brand
```

Qué hace, en orden:

1. Login con `POST /_matrix/client/v3/login` (bot `@hub` y admin como plan B;
   cada cuenta de club para su propio perfil).
2. Sube el PNG con `POST /_matrix/media/v3/upload?filename=...` y el
   `Content-Type` correcto. Si esa ruta no existe, prueba
   `POST /_matrix/client/v1/media/upload`.
3. `PUT /_matrix/client/v3/rooms/{roomId}/state/m.room.avatar` con
   `{"url": "mxc://..."}`. El bot tiene power level 50, suficiente para este
   estado; si el servidor devolviera `M_FORBIDDEN`, reintenta con el admin.
4. `PUT /_matrix/client/v3/profile/{userId}/avatar_url` con
   `{"avatar_url": "mxc://..."}` para el bot, el admin y las cuentas de club.
5. Relee el estado `m.room.avatar` de cada room y comprueba que coincide.

No cambia nombres, alias, temas, power levels ni secretos. No guarda tokens en
disco. No hace falta tocar `.env` ni `config/tuwunel.toml`.

> Tuwunel limita los intentos de login por contraseña (`M_LIMIT_EXCEEDED`). No
> ejecutes el script en bucle: una pasada es suficiente. Si necesitas repetir,
> espera el `retry_after_ms` que devuelve la API.

### Resultado en esta instancia

| Room | `m.room.avatar` |
|---|---|
| Tecnología · SEA | `mxc://seabuilds.local/QstBorTWSC9DbEXHINwrhA5kSYQm05mb` |
| Anuncios SEA | `mxc://seabuilds.local/B2khTWhKKLwQHlejWgUfwIt2dfgpKa77` |
| Emprendimiento | `mxc://seabuilds.local/ew1cMB8bgqUeK58MnSg2EuUQUxIzYm0k` |
| Finanzas | `mxc://seabuilds.local/YAEtumo2DEAAnmz9Eo7T4ykCTfCtBxLw` |
| Marketing | `mxc://seabuilds.local/Z1HVsfjHIODHNRakPSpHUJHnM6SzPsXp` |
| Sostenibilidad | `mxc://seabuilds.local/xze5WC02Cq6ChhPUmU5YGdtwPT9oHA53` |
| Derecho | `mxc://seabuilds.local/6a9pWNE4EU98Bh8xW0jTUIGCFdojYLUM` |

Perfiles: `@hub` → `mxc://seabuilds.local/kXHFdv4zSBwvbt5Ilihc8usdCBGp6NCn`,
`@admin` → `mxc://seabuilds.local/bDFVaqHiDHsrROU1Hqxn4JRaoIUX5ASr`,
`@tec` → el mismo mxc que el room de Tecnología.

## 4. Element Web

### Lo que se puede personalizar sin recompilar

| Pieza | Cómo | Fichero |
|---|---|---|
| Nombre de marca | `brand` en la config | `web/config.json` y `web/config.json.tmpl` |
| Tema claro por defecto | `default_theme: "light"` | ídem |
| Título de pestaña / PWA | copia de `index.html` con `<title>SEA Hub</title>` | `web/element/index.html` |
| Favicons / apple-touch | copia del index apuntando a `/seahub/icon-*.png` | `web/element/index.html` |
| Manifest PWA | nombre, color y iconos SEA | `web/element/manifest.json` |
| Logo de login/welcome | montaje sobre `themes/element/img/logos/element-logo.svg` | `brand/sea-mark.svg` |
| Icono de app | montaje sobre `themes/element/img/logos/element-app-logo.png` | `brand/png/sea-icon-1024.png` |
| Fondo de acceso | montaje sobre `themes/.../backgrounds/lake.jpg` + CSS | `web/element/auth-bg.jpg` |
| CSS de marca | hoja extra cargada desde el index | `web/element/branding.css` |
| Botón de login, acentos, titulares | reglas CSS sobre tokens de Compound | `web/element/branding.css` |

Montajes en `docker-compose.yml` (servicio `element`, todos `:ro`):

```yaml
- ./web/element/index.html:/app/index.html:ro
- ./web/element/manifest.json:/app/manifest.json:ro
- ./web/element:/app/seahub:ro
- ./brand/sea-mark.svg:/app/themes/element/img/logos/element-logo.svg:ro
- ./brand/png/sea-icon-1024.png:/app/themes/element/img/logos/element-app-logo.png:ro
- ./web/element/auth-bg.jpg:/app/themes/element/img/backgrounds/lake.jpg:ro
```

`/usr/share/nginx/html` es un symlink a `/app` en la imagen de Element, así que
estos ficheros se sirven directamente. `/seahub/` es un directorio nuevo: no
tapa nada de la imagen.

Detalle importante: el entrypoint de Element **copia** `/app/config.json` a
`/tmp/element-web-config/config.json` al arrancar, y nginx sirve esa copia en
`/config.json`. Por eso un cambio de `web/config.json` no se ve hasta
`docker compose restart element` (o recrear el contenedor). Los montajes
estáticos sí se ven al instante.

### Lo que está hardcodeado y no se toca

- El bundle de Element (`bundles/.../bundle.js`, `bundle.css`) no se recompila.
  El texto alternativo del logo del login sigue diciendo «Element» y algunas
  cadenas internas usan «Element» aunque `brand` cambie el título y los textos
  principales.
- El tema no es un tema propio de Element: `default_theme` solo admite los temas
  incluidos (`light`, `dark`, etc.). El acento verde se sustituye por rojo vía
  tokens CSS (`--cpd-color-text-action-accent`, etc.); los verdes de estado
  (online, éxito) se dejan como están a propósito.
- El logo del welcome enlaza a `element.io` en el bundle. No se puede cambiar el
  `href` sin tocar el bundle; se neutraliza con `pointer-events: none` y se deja
  como imagen de marca.
- El pie con «Blog / Mastodon / GitHub / Powered by Matrix» se oculta por CSS.
  El botón «Create account» también se oculta: el alta la hace `scripts/seed.py`.
- El favicon de la imagen original usa nombres con hash
  (`vector-icons/24.97ab000.png`). En vez de montar esos nombres tan frágiles,
  nuestro `index.html` apunta a `/seahub/icon-*.png` con nombres estables.

### Aviso al actualizar la imagen de Element

`vectorim/element-web:latest` no está pinneada. `web/element/index.html` es una
copia del index de **Element 1.12.36** y referencia el hash del bundle
`01c6e217573294591005`. Si se hace `docker compose pull` y cambia la versión,
hay que regenerar esa copia:

```bash
docker create --name tmp-element vectorim/element-web:latest
docker cp tmp-element:/app/index.html web/element/index.html
docker rm tmp-element
# volver a aplicar los cambios de <head> (title, iconos /seahub, CSS, og)
# o quitar el montaje de index.html y quedarse solo con logo/favicon/config
```

Si no se regenera, el index viejo puede pedir bundles que ya no existen y la app
no cargaría. Para una demo con la versión actual no hay problema; para producción,
pinnea la imagen y versiona el index junto a ella.

## 5. Cómo re-ejecutar el branding

```bash
# 1. Regenerar SVG/PNG y copias para Element (opcional si no cambian los assets)
python3 scripts/make_brand_assets.py

# 2. Subir avatares y ponerlos en rooms/perfiles
python3 scripts/branding.py

# 3. Aplicar montajes/config (solo si cambió docker-compose.yml o config.json)
docker compose up -d

# 4. Si solo cambió web/config.json, basta con reiniciar Element:
docker compose restart element
```

Para otra instancia: copia `brand/`, ajusta `seed/accounts.json` (IDs de rooms y
usuarios) y ejecuta `scripts/branding.py --base-url ...`. Si los clubs cambian,
edita `CLUBS` en `scripts/make_brand_assets.py` y `brand/branding.json`.

## 6. Verificación

```bash
$ docker compose ps
# caddy, element, livekit y tuwunel: Up; element y tuwunel (healthy)

$ curl -s -o /dev/null -w '%{http_code}\n' http://localhost:8080/
200

$ curl -s -o /dev/null -w '%{http_code} %{content_type}\n' \
    http://localhost:8080/seahub/branding.css
200 text/css
```

Avatares (con token de admin/tec):

```text
GET /_matrix/client/v3/rooms/{roomId}/state/m.room.avatar   -> 200 {"url":"mxc://..."}
GET /_matrix/client/v3/profile/@hub:seabuilds.local/avatar_url -> 200
GET /_matrix/client/v3/profile/@tec:seabuilds.local/avatar_url -> 200
```

Media:

```text
GET /_matrix/client/v1/media/download/seabuilds.local/{id}   -> 200 image/png (bytes = PNG local)
GET /_matrix/client/v1/media/thumbnail/seabuilds.local/{id}?width=96&height=96&method=crop
                                                             -> 200 image/png 96x96
GET /_matrix/media/v3/download/seabuilds.local/{id}         -> 403 M_FORBIDDEN
GET /_matrix/media/v3/thumbnail/...                         -> 403 M_FORBIDDEN
```

En Tuwunel 2.1.0 la media no autenticada está desactivada: la ruta legacy
`/_matrix/media/v3/...` devuelve **403** («Unauthenticated media is disabled»)
aunque lleves el token, y la que funciona es la autenticada
`/_matrix/client/v1/media/...` (**200**). Element usa esa ruta v1, así que los
avatares se ven correctamente.

Captura de la instancia con la marca aplicada: `docs/element-branded.png`.

## 7. Notas

- No se ha tocado `.env`, `config/tuwunel.toml`, `seed/accounts.json` (solo se
  lee), `slides/`, `video/`, `hub/` ni `web/admin.html`.
- `docker-compose.yml` se respaldó en `/tmp/compose.bak` antes de editarlo.
- Los navegadores que ya hubieran visitado la instancia pueden conservar en
  caché el logo y el fondo antiguos: un recarga forzada (Ctrl+Shift+R) lo
  resuelve. El CSS del fondo usa `/seahub/auth-bg.jpg` para no depender de la
  caché de `lake.jpg`.
