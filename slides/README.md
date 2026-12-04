# Presentación · SEA Hub

Once diapositivas 16:9 (1920×1080), en Typst, con la identidad de SEA.

```bash
typst compile sea-hub.typ sea-hub.pdf
```

Requiere Typst 0.15 o superior. Las fuentes son del sistema (Noto Sans / Noto
Sans Mono); si no están, `typst fonts` lista las que hay.

## Diapositivas

| # | Qué cuenta |
|---|---|
| 01 | Portada: SEA Hub, módulo 06, hackathon |
| 02 | El problema: seis clubs, seis grupos, ningún sitio donde mirar |
| 03 | La solución en una frase + piezas del stack |
| 04 | Cómo funciona: panel → Caddy → homeserver → rooms |
| 05 | Tres pasos, nada que instalar (el demo) |
| 06 | **Por qué Matrix**: doce razones, incluida la contrapartida |
| 07 | Identidad: Google OIDC + whitelist en dos capas |
| 08 | Despliegue: una EC2, cero licencias |
| 09 | Comparativa honesta con Slack / WhatsApp / Discord |
| 10 | Qué falta, dicho sin adornos |
| 11 | Cierre con QR |

## Guion (4–5 minutos)

**[0:00 · Portada]** «Somos SEA Hub. El reto pedía comunicación entre clubs; la
respuesta no es un grupo más grande, es un servidor propio.»

**[0:20 · Problema]** «Hoy un aviso se copia en seis grupos. Al tercero ya está
editado. Y no hay forma de saber quién se enteró.» Señala las tres tarjetas:
ruido, memoria, propiedad.

**[0:50 · Solución]** «Escribes una vez, marcas los clubs, y aparece en el room de
cada uno en el mismo instante. Con acuse de entrega por room y archivo.»

**[1:10 · Cómo funciona]** Recorre el diagrama de izquierda a derecha en una
frase: panel → API de Matrix → homeserver → rooms. «No hay truco: el hub es un
usuario más.»

**[1:35 · Demo]** Si hay demo en vivo, aquí. Si no, la diapositiva 05: «entrar,
publicar, comprobar». Menciona que el envío devuelve el `event_id` de cada room.

**[2:10 · Matrix]** La diapositiva importante. No leas las doce: elige cuatro.
«Protocolo abierto, no producto cerrado. Los datos en nuestro servidor, en la UE.
Cuentas de la asociación que sobreviven a la graduación. Y sin cuota por usuario.»
Después gira: «Lo que cuesta es que alguien lo opere. Lo digo porque es verdad.»

**[3:10 · Identidad]** «Entras con Google, con tu email de la UC3M. Y si no estás
en la lista, el gatekeeper te saca de los rooms en quince segundos, dejando
registro. Dos capas: Google y nosotros.»

**[3:40 · AWS]** «Todo en una `t3.small`. Diecisiete euros al mes para toda la
asociación. Sin licencias, sin cuota por usuario.»

**[4:00 · Comparativa]** «Podríamos haberlo hecho con un bot de Telegram. Slack
cuesta siete euros por persona al mes y los datos no son nuestros. La pregunta
no es cuál es más fácil hoy, es de quién es la red dentro de tres años.»

**[4:30 · Qué falta]** «Esto es lo que no está: móvil propio, copias automáticas,
un panel de admins de verdad. Preferimos decirlo a que lo descubra el jurado.»

**[4:50 · Cierre]** «Seis clubs, un hub y ninguna excusa para no enterarse.»

## Notas de diseño

- Paleta: papel `#FFFFFF`, tinta `#161D26`, rojo SEA `#FF462E`, naranja AWS
  `#FF9900`, azul AWS `#42B4FF`, retícula `#DEDEE3`.
- Titulares en mono; el cuerpo en Noto Sans. Nada de degradados.
- Los datos de las diapositivas son reales: 6 rooms, 2 horas, ~17 €/mes.
