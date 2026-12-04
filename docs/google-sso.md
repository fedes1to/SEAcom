# Login con Google (SSO) + whitelist

El chat acepta **dos formas de entrar**, en la misma pantalla de Element:

1. **Cuenta local** de la base de datos del homeserver (usuario + contraseña).
   Es la que crea `scripts/seed.py` para el demo.
2. **Cuenta de Google** con un email de la whitelist. Tuwunel delega el login
   en Google y el ID de Matrix se deriva del email (`ana.uc3m.es`), así que la
   whitelist se ve a simple vista en cualquier room.

## Lo que solo puedes hacer tú (2 minutos)

Google no deja crear credenciales por API sin un proyecto tuyo, así que esto
es lo único que no puedo automatizar:

1. <https://console.cloud.google.com/apis/credentials> → *Create credentials*
   → *OAuth client ID* → **Web application**.
2. En **Authorized redirect URIs** pega exactamente (con tu `BASE_URL`):
   ```
   http://localhost:8080/_tuwunel/sso/callback/TU_CLIENT_ID
   ```
   Si luego abres el demo por el túnel, añade también:
   ```
   https://TU-TUNEL.trycloudflare.com/_tuwunel/sso/callback/TU_CLIENT_ID
   ```
3. Copia el *Client ID* y el *Client secret* a `.env`:
   ```
   GOOGLE_CLIENT_ID=...apps.googleusercontent.com
   GOOGLE_CLIENT_SECRET=...
   ```
4. `./scripts/up.sh` — regenera la config con el proveedor y reinicia Tuwunel.
5. `python3 scripts/gatekeeper.py` — arranca el vigilante de la whitelist.

Element mostrará entonces **"Continuar con Google"** además del usuario y la
contraseña. No hay que tocar nada más: Tuwunel habla OIDC directamente con
Google (`[[global.identity_provider]] brand = "google"`).

## Por qué hace falta el gatekeeper

Un homeserver Matrix no sabe imponer "solo estos emails": si el proveedor puede
crear cuentas, crea cuentas. La whitelist se aplica por tanto en dos capas:

- **Capa 1 (preferida):** si tu universidad usa Google Workspace, marca la
  pantalla de consentimiento como *Internal*. Google rechaza a cualquiera que
  no sea del dominio y aquí no llega ni una petición.
- **Capa 2 (siempre):** `scripts/gatekeeper.py` revisa cada 15 s los miembros de
  los rooms y expulsa a las cuentas con forma de email que no estén en
  `auth/whitelist.json` o en `ALLOWED_DOMAINS`. Las cuentas locales no se tocan
  nunca.

La capa 2 es la que se ve en el demo: entra una cuenta de fuera, y en segundos
aparece fuera de todos los rooms con el motivo escrito. Queda registrado en
`data/gatekeeper.jsonl`, que es el "log de auditoría" que se puede enseñar.
