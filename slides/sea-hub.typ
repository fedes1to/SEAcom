// ============================================================
//  SEA HUB — Hackathon AWS × SEA
//  16:9 · 1920 × 1080 pt · Typst 0.15
// ============================================================

#set page(width: 1920pt, height: 1080pt, margin: 0pt, fill: white)
#set text(font: ("Fira Sans",), size: 24pt, fill: rgb("#161D26"), lang: "es", hyphenate: false)
#set par(leading: 0.62em, justify: false)

// Permite `text(leading: …)` en todo el documento (Typst lo pone en `par`).
#let base-text = text
#let text(..args) = {
  let named = args.named()
  let pos = args.pos().map(x => if type(x) == int { str(x) } else { x })
  if "leading" in named {
    let lead = named.at("leading")
    if type(lead) != length { lead = lead * 1em }
    set par(leading: lead)
    base-text(..pos, ..named.pairs().filter(p => p.at(0) != "leading").to-dict())
  } else {
    base-text(..pos, ..named)
  }
}

// ---------- paleta ----------
#let ink   = rgb("#161D26")
#let ink2  = rgb("#525A66")
#let ink3  = rgb("#8A9099")
#let red   = rgb("#FF462E")
#let orange = rgb("#FF9900")
#let blue  = rgb("#42B4FF")
#let hair  = rgb("#DEDEE3")
#let paper = rgb("#FFFFFF")
#let wash  = rgb("#F4F5F7")

#let mono = ("Fira Mono",)
#let sans = ("Fira Sans",)

// ---------- medidas ----------
#let M  = 104pt          // margen lateral
#let CW = 1712pt         // ancho de contenido
#let TOTAL = 11

// ---------- primitivas ----------
#let hline(x, y, w, col: hair, t: 0.8pt) = place(top + left, dx: x, dy: y, line(length: w, stroke: t + col))
#let vline(x, y, h, col: hair, t: 0.8pt) = place(top + left, dx: x, dy: y, line(start: (0pt, 0pt), end: (0pt, h), stroke: t + col))

#let label(s, size: 13pt, col: ink2, track: 0.14em, weight: "regular") = text(
  font: mono, size: size, fill: col, tracking: track, weight: weight, upper(s)
)

#let h1(s, size: 45pt) = text(font: mono, size: size, weight: "bold", tracking: 0.005em, upper(s))

// cabecera común
#let head(n, kicker, badge: true) = {
  hline(M, 100pt, CW)
  place(top + left, dx: M, dy: 58pt, text(font: mono, size: 15pt, weight: "bold", fill: red, if n < 10 { "0" + str(n) } else { str(n) }))
  place(top + left, dx: M + 48pt, dy: 58pt, label(kicker, size: 15pt, col: ink, track: 0.18em))
  if badge {
    place(top + right, dx: -M, dy: 58pt, label("AWS Student Builder Group at UC3M × SEA", size: 11.5pt, col: ink3, track: 0.12em))
  }
}

#let foot(n) = {
  hline(M, 1004pt, CW)
  place(bottom + left, dx: M, dy: -62pt, label("SEA HUB · Módulo 06 · Comunicación entre clubs", size: 11.5pt, col: ink3, track: 0.12em))
  place(bottom + right, dx: -M, dy: -62pt, label(str(n) + " / " + str(TOTAL), size: 11.5pt, col: ink3, track: 0.12em))
}

#let slide(n, kicker, body) = page(margin: 0pt, fill: paper, {
  head(n, kicker)
  foot(n)
  body
})

#let arrow(w, col: ink) = block(width: w, height: 12pt, {
  place(left + horizon, line(length: w - 13pt, stroke: 1.3pt + col))
  place(right + horizon, polygon((0pt, 0pt), (13pt, 6pt), (0pt, 12pt), fill: col))
})

// caja de diagrama
#let dbox(num, titulo, cuerpo, foot: none, accent: ink, alto: 250pt) = block(
  width: 100%, height: alto, stroke: 0.8pt + hair, inset: 0pt,
  {
    place(top + left, dx: 0pt, dy: 0pt, rect(width: 100%, height: 3pt, fill: accent))
    place(top + left, dx: 20pt, dy: 22pt, text(font: mono, size: 12pt, weight: "bold", fill: red, num))
    place(top + left, dx: 20pt, dy: 46pt, text(font: mono, size: 18pt, weight: "bold", upper(titulo)))
    place(top + left, dx: 20pt, dy: 88pt, block(width: 100% - 40pt, text(size: 15pt, fill: ink2, leading: 1.45, cuerpo)))
    if foot != none {
      place(top + left, dx: 20pt, dy: alto - 52pt, line(length: 100% - 40pt, stroke: 0.8pt + hair))
      place(top + left, dx: 20pt, dy: alto - 36pt, text(font: mono, size: 11.5pt, fill: ink3, foot))
    }
  }
)

// pastilla de room
#let chip(name, hi: false) = block(
  width: 100%, height: 32pt,
  fill: if hi { ink } else { paper },
  stroke: 0.8pt + (if hi { ink } else { hair }),
  {
    place(left + horizon, dx: 12pt, text(font: mono, size: 13.5pt, fill: if hi { paper } else { ink }, name))
    place(right + horizon, dx: -11pt, text(font: mono, size: 12pt, fill: if hi { paper } else { red }, "✓"))
  }
)

// ============================================================
//  01 · PORTADA
// ============================================================
#page(margin: 0pt, fill: paper, {
  hline(M, 104pt, CW)
  place(top + left, dx: M, dy: 62pt, label("Hackathon AWS × SEA", size: 13pt, col: ink, track: 0.18em, weight: "bold"))
  place(top + left, dx: M + 246pt, dy: 62pt, text(font: mono, size: 13pt, fill: ink3)[·])
  place(top + left, dx: M + 268pt, dy: 62pt, label("4 dic 2026 · 2 horas", size: 13pt, col: ink2, track: 0.16em))
  place(top + right, dx: -M, dy: 62pt, label("UC3M Puerta de Toledo · aula 0.A.07", size: 13pt, col: ink2, track: 0.16em))

  place(top + left, dx: M, dy: 196pt, image("assets/sea.svg", width: 76pt))

  place(top + left, dx: M - 6pt, dy: 306pt, text(font: mono, size: 228pt, weight: "bold", tracking: -0.015em, "SEA HUB"))

  place(top + left, dx: M, dy: 606pt, rect(width: 288pt, height: 9pt, fill: red))

  place(top + left, dx: M, dy: 650pt, block(width: 1180pt, text(font: sans, size: 54pt, weight: "medium", leading: 1.1)[
    Avisos y canales entre los clubs.
  ]))
  place(top + left, dx: M, dy: 736pt, block(width: 980pt, text(size: 22pt, fill: ink2, leading: 1.45)[
    Seis clubs, un room por club y un room transversal. El aviso se escribe una vez,
    se publica en el mismo instante y queda registrado.
  ]))

  // módulo, a la derecha
  place(top + right, dx: -M, dy: 200pt, block({
    place(top + right, dx: 0pt, dy: 0pt, label("Módulo del reto", size: 11.5pt, col: ink3, track: 0.16em))
    place(top + right, dx: 0pt, dy: 26pt, text(font: mono, size: 132pt, weight: "bold", fill: ink, "06"))
    place(top + right, dx: 0pt, dy: 190pt, block(width: 300pt, text(font: mono, size: 13pt, fill: ink2, tracking: 0.12em)[COMUNICACIÓN ENTRE CLUBS]))
    place(top + right, dx: 0pt, dy: 236pt, block(width: 300pt, text(size: 15pt, fill: ink3, leading: 1.35)[
      El reto pedía avisos entre clubs. La respuesta: un homeserver propio y un panel que publica en él.
    ]))
  }, width: 300pt, height: 300pt))

  hline(M, 892pt, CW)
  place(top + left, dx: M, dy: 920pt, block(width: 460pt, {
    place(top + left, dx: 0pt, dy: 0pt, label("Desplegado", size: 11pt, col: ink3, track: 0.16em))
    place(top + left, dx: 0pt, dy: 24pt, text(size: 17pt, leading: 1.4)[Tuwunel · Element · Caddy\ LiveKit · gatekeeper])
  }))
  place(top + left, dx: M + 500pt, dy: 920pt, block(width: 460pt, {
    place(top + left, dx: 0pt, dy: 0pt, label("Identidad", size: 11pt, col: ink3, track: 0.16em))
    place(top + left, dx: 0pt, dy: 24pt, text(size: 17pt, leading: 1.4)[Google OIDC + whitelist\ 7 dominios, auditoría JSONL])
  }))
  place(top + left, dx: M + 1000pt, dy: 920pt, block(width: 560pt, {
    place(top + left, dx: 0pt, dy: 0pt, label("Coste", size: 11pt, col: ink3, track: 0.16em))
    place(top + left, dx: 0pt, dy: 24pt, text(size: 17pt, leading: 1.4)[0 € de licencias · free tier\ salvo una instancia pequeña])
  }))
  place(top + right, dx: -M, dy: 920pt, block(width: 240pt, {
    place(top + right, dx: 0pt, dy: 0pt, label("SEA · UC3M", size: 11pt, col: red, track: 0.16em))
  }))
})

// ============================================================
//  02 · EL PROBLEMA
// ============================================================
#slide(2, "El problema", {
  place(top + left, dx: M, dy: 140pt, block(width: 1500pt, h1("Seis clubs, seis grupos y ningún sitio donde mirar")))

  place(top + left, dx: M, dy: 316pt, block(width: 1120pt, text(size: 23pt, fill: ink2, leading: 1.5)[
    Cada club vive en su grupo de WhatsApp. La información importante no se pierde por mala
    voluntad: se pierde porque no hay un sitio único donde publicarla, verla y demostrar que se publicó.
  ]))

  // tres fallos
  let item(n, t, b) = {
    hline(0pt, 0pt, 528pt)
    place(top + left, dx: 0pt, dy: 16pt, text(font: mono, size: 12pt, weight: "bold", fill: red, n))
    place(top + left, dx: 0pt, dy: 40pt, block(width: 500pt, text(size: 24pt, weight: "medium", leading: 1.2, t)))
    place(top + left, dx: 0pt, dy: 100pt, block(width: 508pt, text(size: 18.5pt, fill: ink2, leading: 1.45, b)))
  }

  place(top + left, dx: M, dy: 486pt, block(width: 528pt, height: 230pt, item("01", "El aviso no llega", "El cambio de aula se manda al grupo de la asociación. Tres clubs se enteran el lunes, cuando ya han subido a Puerta de Toledo.")))
  place(top + left, dx: M + 592pt, dy: 486pt, block(width: 528pt, height: 230pt, item("02", "Nadie sabe quién lo ha visto", "No hay acuse por club. O lo lees entre doscientos mensajes, o se queda ahí. Y el que lo mandó no puede saberlo.")))
  place(top + left, dx: M + 1184pt, dy: 486pt, block(width: 528pt, height: 230pt, item("03", "El archivo se va con la gente", "Cuando quien administra el grupo se gradúa, el historial se va con su móvil. La asociación empieza de cero cada curso.")))

  // banda
  place(top + left, dx: 0pt, dy: 836pt, block(width: 1920pt, height: 122pt, fill: ink, {
    place(left + horizon, dx: M, text(font: mono, size: 13pt, weight: "bold", fill: red, tracking: 0.16em)[RESULTADO])
    place(left + horizon, dx: M + 146pt, block(width: 1300pt, text(size: 24pt, fill: paper, leading: 1.25)[
      Avisos duplicados, los importantes enterrados y cero registro de lo que la asociación comunicó.
    ]))
  }))
})

// ============================================================
//  03 · LA SOLUCIÓN
// ============================================================
#slide(3, "La solución", {
  place(top + left, dx: M, dy: 188pt, block(width: 1580pt, text(font: mono, size: 56pt, weight: "bold", leading: 1.16, upper[
    Escribes el aviso una vez. Marcas los clubs. Aparece en su room en el mismo instante.
  ])))
  // acento
  place(top + left, dx: M, dy: 470pt, rect(width: 160pt, height: 8pt, fill: red))

  place(top + left, dx: M, dy: 512pt, block(width: 1180pt, text(size: 24pt, fill: ink2, leading: 1.5)[
    Un panel propio publica contra el homeserver Matrix: un mensaje por room, con acuse de entrega
    room a room y un archivo histórico que no depende de ningún móvil. El resto lo hace Matrix.
  ]))

  // pila técnica
  let spec(n, t, b) = {
    hline(0pt, 0pt, 384pt)
    place(top + left, dx: 0pt, dy: 14pt, text(font: mono, size: 11.5pt, fill: red, tracking: 0.14em, n))
    place(top + left, dx: 0pt, dy: 38pt, text(font: mono, size: 17pt, weight: "bold", tracking: 0.04em, upper(t)))
    place(top + left, dx: 0pt, dy: 70pt, block(width: 360pt, text(size: 15.5pt, fill: ink2, leading: 1.4, b)))
  }

  place(top + left, dx: M, dy: 736pt, block(width: 384pt, height: 150pt, spec("01 — SERVIDOR", "Tuwunel", "Homeserver Matrix en Rust. Un binario, SQLite, sin federación.")))
  place(top + left, dx: M + 420pt, dy: 736pt, block(width: 384pt, height: 150pt, spec("02 — CLIENTE", "Element Web", "Servido por Caddy en el mismo origen que el homeserver.")))
  place(top + left, dx: M + 840pt, dy: 736pt, block(width: 384pt, height: 150pt, spec("03 — PUBLICACIÓN", "Panel + API", "Un POST por aviso y un mensaje por room, con su ID.")))
  place(top + left, dx: M + 1260pt, dy: 736pt, block(width: 384pt, height: 150pt, spec("04 — VOZ", "LiveKit", "MatrixRTC para llamadas, tokens emitidos por el homeserver.")))
})

// ============================================================
//  04 · CÓMO FUNCIONA
// ============================================================
#slide(4, "Cómo funciona", {
  place(top + left, dx: M, dy: 140pt, block(width: 1400pt, h1("El panel habla Matrix. Matrix habla con los rooms")))

  place(top + left, dx: M, dy: 282pt, block(width: 380pt, height: 250pt, dbox("01", "Panel de avisos", [Título, cuerpo y clubs.\ `POST` contra la API de Matrix.\ HTML + JS, sin build.], foot: "usuario hub · token propio", accent: red)))
  place(top + left, dx: M + 380pt, dy: 282pt, block(width: 76pt, height: 250pt, place(center + horizon, arrow(56pt))))
  place(top + left, dx: M + 456pt, dy: 282pt, block(width: 380pt, height: 250pt, dbox("02", "Caddy · :8080", [Un solo origin.\ `/_matrix/*` → homeserver.\ El resto → Element.], foot: "localhost:8080", accent: ink)))
  place(top + left, dx: M + 836pt, dy: 282pt, block(width: 76pt, height: 250pt, place(center + horizon, arrow(56pt))))
  place(top + left, dx: M + 912pt, dy: 282pt, block(width: 380pt, height: 250pt, dbox("03", "Tuwunel", [Homeserver Matrix en Rust.\ Sin federación · SQLite.\ OIDC con Google.], foot: "server_name · seabuilds.local", accent: ink)))
  place(top + left, dx: M + 1292pt, dy: 282pt, block(width: 76pt, height: 250pt, place(center + horizon, arrow(56pt))))

  // rooms
  place(top + left, dx: M + 1368pt, dy: 282pt, block(width: 344pt, {
    place(top + left, dx: 0pt, dy: -22pt, label("Un room por club", size: 11pt, col: ink3, track: 0.14em))
    block(width: 344pt, height: 250pt, {
      place(top + left, dx: 0pt, dy: 0pt, chip("Emprendimiento"))
      place(top + left, dx: 0pt, dy: 36pt, chip("Finanzas"))
      place(top + left, dx: 0pt, dy: 72pt, chip("Marketing"))
      place(top + left, dx: 0pt, dy: 108pt, chip("Tecnología"))
      place(top + left, dx: 0pt, dy: 144pt, chip("Sostenibilidad"))
      place(top + left, dx: 0pt, dy: 180pt, chip("Derecho"))
      place(top + left, dx: 0pt, dy: 218pt, chip("Anuncios SEA", hi: true))
    })
  }))

  hline(M, 590pt, CW)
  place(top + left, dx: M, dy: 614pt, block(width: 520pt, text(size: 15.5pt, fill: ink2, leading: 1.45)[
    *Un mensaje por room.* El panel recorre los rooms elegidos y publica con el token del usuario `hub`: no hay atajo ni tabla intermedia.
  ]))
  place(top + left, dx: M + 596pt, dy: 614pt, block(width: 520pt, text(size: 15.5pt, fill: ink2, leading: 1.45)[
    *Sin CORS que configurar.* Caddy sirve Element y el homeserver en el mismo dominio; el cliente solo conoce `localhost:8080`.
  ]))
  place(top + left, dx: M + 1192pt, dy: 614pt, block(width: 520pt, text(size: 15.5pt, fill: ink2, leading: 1.45)[
    *Red privada.* `federation.enable = false`: este servidor no habla con ningún otro. Los datos no salen de la máquina.
  ]))

  // el mensaje, literal
  place(top + left, dx: M, dy: 742pt, block(width: CW, {
    place(top + left, dx: 0pt, dy: 0pt, label("El mensaje, literalmente · uno por room", size: 11pt, col: ink3, track: 0.14em))
    place(top + left, dx: 0pt, dy: 26pt, block(width: CW, height: 150pt, fill: wash, inset: (x: 24pt, y: 18pt), text(font: mono, size: 15pt, fill: ink, leading: 1.5)[
      PUT /\_matrix/client/v3/rooms/\{roomId\}/send/m.room.message/\{txnId\} \
      \{ "msgtype": "m.text", "body": "Cambio de aula: la sesión pasa a la 0.A.07" \}
    ]))
  }))
})

// ============================================================
//  05 · DEMO
// ============================================================
#slide(5, "Demo", {
  place(top + left, dx: M, dy: 140pt, block(width: 1100pt, h1("Tres pasos, nada que instalar")))

  let step(n, t, b) = {
    hline(0pt, 0pt, 268pt, col: ink, t: 2pt)
    place(top + left, dx: 0pt, dy: 18pt, text(font: mono, size: 12pt, weight: "bold", fill: red, n))
    place(top + left, dx: 0pt, dy: 44pt, text(font: mono, size: 21pt, weight: "bold", upper(t)))
    place(top + left, dx: 0pt, dy: 86pt, block(width: 250pt, text(size: 16pt, fill: ink2, leading: 1.4, b)))
  }

  place(top + left, dx: M, dy: 300pt, block(width: 268pt, height: 250pt, step("01", "Entrar", [Element en `localhost:8080`. Google o la cuenta local del seed.])))
  place(top + left, dx: M + 318pt, dy: 300pt, block(width: 268pt, height: 250pt, step("02", "Publicar", [Título, cuerpo y clubs en el panel. Un clic y sale por la API.])))
  place(top + left, dx: M + 636pt, dy: 300pt, block(width: 268pt, height: 250pt, step("03", "Comprobar", [El room recibe el mensaje; el panel marca el ✓ de cada room.])))

  // nota de demo en directo
  place(top + left, dx: M, dy: 536pt, block(width: 940pt, stroke: (left: 4pt + red), inset: (left: 22pt), {
    place(top + left, dx: 0pt, dy: 8pt, label("En directo", size: 11pt, col: red, track: 0.16em))
    place(top + left, dx: 0pt, dy: 32pt, block(width: 900pt, text(size: 27pt, weight: "medium", leading: 1.25)[
      «Cambio de aula: la sesión del viernes pasa a la 0.A.07». Un aviso, tres clubs y el transversal.
    ]))
    place(top + left, dx: 0pt, dy: 118pt, block(width: 900pt, text(size: 16.5pt, fill: ink2, leading: 1.4)[
      El mismo texto que se copiaría cinco veces en cinco grupos, pero publicado una vez y con acuse.
    ]))
  }))

  place(top + left, dx: M, dy: 748pt, block(width: 940pt, text(size: 16pt, fill: ink2, leading: 1.45)[
    *Qué mirar:* que el mensaje aparece sin recargar, que el room es el correcto y que el archivo del panel guarda la entrega y la hora.
  ]))

  // captura real
  place(top + left, dx: 1300pt, dy: 296pt, block(width: 420pt, {
    place(top + left, dx: 0pt, dy: -26pt, label("Captura real · Element Web", size: 11pt, col: ink3, track: 0.14em))
    block(width: 420pt, height: 612pt, stroke: 0.8pt + hair, clip: true, {
      place(top + left, dx: 0pt, dy: 0pt, image("assets/element-crop.png", width: 420pt))
    })
    place(top + left, dx: 0pt, dy: 622pt, block(width: 420pt, text(size: 13.5pt, fill: ink3, leading: 1.4)[
      Room «Tecnología»: los dos avisos publicados por el usuario `hub`, con el canal de anuncios al lado.
    ]))
  }))
})

// ============================================================
//  06 · POR QUÉ MATRIX  (la diapositiva importante)
// ============================================================
#slide(6, "Por qué Matrix", {
  place(top + left, dx: M, dy: 136pt, block(width: 1560pt, h1("El chat es la interfaz. Lo que montamos es la infraestructura", size: 42pt)))

  let cell(n, t, b, flag: false) = block(width: 100%, {
    hline(0pt, 0pt, 528pt, col: if flag { red } else { hair }, t: if flag { 1.6pt } else { 0.8pt })
    place(top + left, dx: 0pt, dy: 10pt, text(font: mono, size: 10.5pt, weight: "bold", fill: if flag { red } else { ink3 }, tracking: 0.1em, n))
    place(top + left, dx: 30pt, dy: 6pt, block(width: 498pt, text(font: mono, size: 15.5pt, weight: "bold", tracking: 0.03em, upper(t))))
    place(top + left, dx: 30pt, dy: 34pt, block(width: 498pt, text(size: 15pt, fill: ink2, leading: 1.38, b)))
  })

  let cells = (
    ("01", "Protocolo abierto", "Matrix es un estándar abierto. Hoy el servidor es Tuwunel; mañana Synapse o Dendrite. Los clientes no cambian."),
    ("02", "Soberanía del dato", "Rooms, mensajes, miembros y auditoría viven en el servidor de la asociación. RGPD sin terceros de por medio."),
    ("03", "Cifrado E2E", "Megolm/Olm por room y opcional. El homeserver guarda el mensaje, pero no puede leerlo."),
    ("04", "Cuentas de la asociación", [`@ana.uc3m.es` no es un móvil: sobrevive a la graduación y al cambio de número.]),
    ("05", "Clientes de primera", "Element Web, Element móvil y Element X. No hay que escribir ni mantener un cliente propio."),
    ("06", "Una API, no un hack", "El hub publica con la Client-Server API y su propio token: es un usuario más. Bots y scripts sin puertas traseras."),
    ("07", "Federación opcional", [Hoy `federation.enable = false`: red privada. Abrirla con otras asociaciones es una línea.]),
    ("08", "Puentes a donde ya están", "matrix-appservice-bridge conecta WhatsApp, Telegram y Slack: el aviso llega también a quien no se instala nada."),
    ("09", "Permisos por room", "Power levels: quién publica, quién invita, quién modera. Cada club manda en su room."),
    ("10", "Voz y vídeo", "MatrixRTC con LiveKit: llamadas y grupos de llamada desde Element, con tokens del homeserver."),
    ("11", "Coste", "Open source y sin licencias por usuario. Cabe en una instancia pequeña; el resto, free tier.", true),
    ("12", "La letra pequeña", "Alguien tiene que operarlo: actualizar, copias, disco. Es el precio de tener las llaves.", true),
  )

  place(top + left, dx: M, dy: 268pt, block(width: CW, height: 664pt, grid(
    columns: (1fr, 1fr, 1fr), column-gutter: 40pt, row-gutter: 28pt,
    ..cells.map(c => block(height: 130pt, cell(c.at(0), c.at(1), c.at(2), flag: c.len() > 3)))
  )))

  place(top + left, dx: M, dy: 946pt, block(width: CW, {
    hline(0pt, 0pt, CW, col: ink, t: 1.2pt)
    place(top + left, dx: 0pt, dy: 14pt, block(width: 1560pt, text(size: 15.5pt, fill: ink2, leading: 1.4)[
      Doce razones, ninguna de marketing: todas se pueden comprobar en el servidor que está corriendo detrás de esta diapositiva.
      El precio real no es la licencia, es el tiempo de quien lo mantiene.
    ]))
  }))
})

// ============================================================
//  07 · IDENTIDAD: GOOGLE + WHITELIST
// ============================================================
#slide(7, "Identidad", {
  place(top + left, dx: M, dy: 140pt, block(width: 1000pt, h1("Google dice quién eres. La asociación dice si entras", size: 40pt)))

  let layer(n, t, b) = {
    hline(0pt, 0pt, 900pt)
    place(top + left, dx: 0pt, dy: 14pt, text(font: mono, size: 11.5pt, weight: "bold", fill: red, tracking: 0.12em, n))
    place(top + left, dx: 0pt, dy: 38pt, text(font: mono, size: 20pt, weight: "bold", upper(t)))
    place(top + left, dx: 0pt, dy: 76pt, block(width: 880pt, text(size: 17.5pt, fill: ink2, leading: 1.45, b)))
  }

  place(top + left, dx: M, dy: 292pt, block(width: 900pt, height: 150pt, layer("CAPA 1 — LA QUE NO DEJA LLEGAR", "Consentimiento Internal", [
    Si UC3M usa Google Workspace, la pantalla de consentimiento se marca como *Internal*: Google rechaza a quien no es del dominio y aquí no llega ni una petición.
  ])))
  place(top + left, dx: M, dy: 452pt, block(width: 900pt, height: 150pt, layer("CAPA 2 — LA QUE SIEMPRE ESTÁ", "Gatekeeper cada 15 s", [
    Revisa los miembros de los rooms y expulsa a las cuentas de Google que no están en `auth/whitelist.json`. Deja rastro en `data/gatekeeper.jsonl`.
  ])))

  place(top + left, dx: M, dy: 622pt, block(width: 900pt, stroke: (left: 4pt + ink), inset: (left: 22pt), {
    place(top + left, dx: 0pt, dy: 6pt, block(width: 856pt, text(size: 17.5pt, leading: 1.5)[
      Un homeserver no sabe imponer «solo estos emails»: si el proveedor puede crear cuentas, crea cuentas.
      Por eso la whitelist se aplica en dos capas y no en una. Los IDs salen del email, así que el dominio institucional se ve a simple vista en cada room.
    ]))
  }))

  // lo que se ve en el demo
  place(top + left, dx: M, dy: 812pt, block(width: 900pt, {
    hline(0pt, 0pt, 900pt, col: ink, t: 1.2pt)
    place(top + left, dx: 0pt, dy: 16pt, label("Lo que se ve en el demo", size: 11pt, col: red, track: 0.16em))
    place(top + left, dx: 0pt, dy: 40pt, block(width: 880pt, text(size: 19pt, leading: 1.45)[
      Entra una cuenta de Google de fuera y, en menos de 15 segundos, está fuera de todos los rooms con el motivo escrito en el log.
    ]))
  }))

  // panel de configuración
  place(top + left, dx: 1120pt, dy: 246pt, block(width: 696pt, height: 570pt, stroke: 0.8pt + hair, {
    place(top + left, dx: -1pt, dy: -1pt, block(width: 698pt, height: 41pt, fill: ink))
    place(top + left, dx: 21pt, dy: 12pt, text(font: mono, size: 11pt, fill: paper, tracking: 0.14em)[CONFIGURACIÓN REAL])

    place(top + left, dx: 22pt, dy: 58pt, block(width: 650pt, text(font: mono, size: 13.5pt, fill: ink, leading: 1.6)[
      `[[global.identity_provider]]` \
      `brand = "google"` \
      `client_id = "…apps.googleusercontent.com"`
    ]))

    place(top + left, dx: 22pt, dy: 152pt, line(length: 650pt, stroke: 0.8pt + hair))
    place(top + left, dx: 22pt, dy: 168pt, text(font: mono, size: 11pt, fill: ink3, tracking: 0.12em)[EL ID SALE DEL EMAIL])
    place(top + left, dx: 22pt, dy: 190pt, text(font: mono, size: 15.5pt, weight: "bold", "@ana.uc3m.es:seabuilds.local"))

    place(top + left, dx: 22pt, dy: 232pt, line(length: 650pt, stroke: 0.8pt + hair))
    place(top + left, dx: 22pt, dy: 248pt, text(font: mono, size: 11pt, fill: ink3, tracking: 0.12em)[WHITELIST · 7 DOMINIOS])
    place(top + left, dx: 22pt, dy: 271pt, block(width: 650pt, text(font: mono, size: 13pt, fill: ink2, leading: 1.65)[
      uc3m.es · alumnos.uc3m.es · upm.es · icade.es \ ucjc.edu · ucm.es · cunef.edu
    ]))
    place(top + left, dx: 22pt, dy: 326pt, block(width: 630pt, text(size: 14pt, fill: ink2, leading: 1.4)[
      La lista la edita la asociación: añadir o quitar un club no depende de ningún proveedor.
    ]))

    place(top + left, dx: 22pt, dy: 386pt, line(length: 650pt, stroke: 0.8pt + hair))
    place(top + left, dx: 22pt, dy: 402pt, text(font: mono, size: 11pt, fill: ink3, tracking: 0.12em)[ENTRADA])
    place(top + left, dx: 22pt, dy: 424pt, block(width: 650pt, text(font: mono, size: 12.5pt, fill: ink2, leading: 1.6)[
      «Continuar con Google» · OIDC \ usuario y contraseña de la base de datos
    ]))

    place(top + left, dx: 22pt, dy: 486pt, line(length: 650pt, stroke: 0.8pt + hair))
    place(top + left, dx: 22pt, dy: 502pt, text(font: mono, size: 11pt, fill: ink3, tracking: 0.12em)[AUDITORÍA · JSONL])
    place(top + left, dx: 22pt, dy: 524pt, block(width: 650pt, text(font: mono, size: 12.5pt, fill: ink2, leading: 1.6)[
      {"ts": "…", "event": "kick", "room": "…", \
      #h(22pt)"reason": "not in whitelist"}
    ]))
  }))
})

// ============================================================
//  08 · ARQUITECTURA AWS
// ============================================================
#slide(8, "Despliegue", {
  place(top + left, dx: M, dy: 140pt, block(width: 1400pt, h1("El mismo hub, con el transporte de AWS")))

  place(top + left, dx: M, dy: 286pt, block(width: 620pt, text(size: 19pt, fill: ink2, leading: 1.5)[
    El transporte (homeserver, SFU, cliente) pide cómputo; el hub (publicación, índice y avisos por email)
    encaja en servicios gestionados. La API no cambia: el panel es el mismo.
  ]))

  let fbox(y, n, t, b) = place(top + left, dx: 0pt, dy: y, block(width: 620pt, height: 84pt, stroke: 0.8pt + hair, {
    place(top + left, dx: 16pt, dy: 16pt, text(font: mono, size: 11pt, weight: "bold", fill: red, n))
    place(top + left, dx: 52pt, dy: 12pt, text(font: mono, size: 14.5pt, weight: "bold", upper(t)))
    place(top + left, dx: 52pt, dy: 38pt, block(width: 546pt, text(size: 14pt, fill: ink2, b)))
  }))

  place(top + left, dx: M, dy: 400pt, block(width: 620pt, height: 340pt, {
    fbox(0pt, "01", "Panel de avisos", "Título, cuerpo y clubs. Un `POST` con el token del hub.")
    place(top + left, dx: 300pt, dy: 88pt, line(start: (0pt, 0pt), end: (0pt, 26pt), stroke: 1.2pt + ink3))
    fbox(114pt, "02", "Lambda + Function URL", "Fan-out: escribe el índice y publica un mensaje por room.")
    place(top + left, dx: 300pt, dy: 202pt, line(start: (0pt, 0pt), end: (0pt, 26pt), stroke: 1.2pt + ink3))
    fbox(228pt, "03", "Destinos", "Rooms de Matrix · DynamoDB · SES para quien no está en Matrix.")
  }))

  // tabla de servicios
  let row(name, desc, tag) = (
    table.cell(align: left, inset: (x: 0pt, y: 20pt), text(font: mono, size: 14.5pt, weight: "bold", name)),
    table.cell(align: left, inset: (x: 0pt, y: 20pt), text(size: 15pt, fill: ink2, leading: 1.35, desc)),
    table.cell(align: left, inset: (x: 0pt, y: 20pt), text(font: mono, size: 10.5pt, fill: ink3, tracking: 0.1em, upper(tag))),
  )

  place(top + left, dx: 800pt, dy: 286pt, block(width: 1016pt, {
    table(
      columns: (214pt, 562pt, 240pt),
      stroke: (x, y) => if y == 0 { (top: 1.2pt + ink) } else { (top: 0.8pt + hair) },
      inset: (x: 0pt),
      table.header(
        table.cell(align: left, inset: (x: 0pt, y: 12pt), text(font: mono, size: 10.5pt, fill: ink3, tracking: 0.14em)[SERVICIO]),
        table.cell(align: left, inset: (x: 0pt, y: 12pt), text(font: mono, size: 10.5pt, fill: ink3, tracking: 0.14em)[PARA QUÉ]),
        table.cell(align: left, inset: (x: 0pt, y: 12pt), text(font: mono, size: 10.5pt, fill: ink3, tracking: 0.14em)[TRAMO]),
      ),
      ..row("EC2", [Tuwunel + LiveKit detrás de Caddy.], "cómputo"),
      ..row("S3 + CloudFront", [Element estático y los assets del panel.], "estático"),
      ..row("Lambda + API Gateway", [Fan-out del aviso: una invocación por publicación.], "serverless"),
      ..row("DynamoDB", [Índice de avisos y entrega por room.], "datos"),
      ..row("SES", [Digest por email para los clubs que aún no están en Matrix.], "email"),
    )
  }))

  place(top + left, dx: 800pt, dy: 700pt, block(width: 1016pt, text(size: 15pt, fill: ink2, leading: 1.45)[
    *Hoy* esto corre en Docker en una máquina. *En AWS* se reparte así, sin reescribir el panel: la API es la misma.
  ]))

  // tres cifras
  let cifra(x, num, cap) = place(top + left, dx: x, dy: 848pt, block(width: 500pt, {
    place(top + left, dx: 0pt, dy: 0pt, text(font: mono, size: 68pt, weight: "bold", num))
    place(top + left, dx: 0pt, dy: 88pt, block(width: 480pt, text(size: 15pt, fill: ink2, leading: 1.4, cap)))
  }))
  hline(M, 824pt, CW, col: ink, t: 1.2pt)
  cifra(M, "0 €", [de licencias: todo el software del hub es open source.])
  cifra(M + 560pt, "6", [servicios gestionados dentro del free tier de AWS.])
  cifra(M + 1120pt, "1", [instancia fija. Es el único coste mensual que no es cero.])
})

// ============================================================
//  09 · COMPARATIVA
// ============================================================
#slide(9, "Comparativa", {
  place(top + left, dx: M, dy: 136pt, block(width: 1400pt, h1("Por qué esto y no Slack, WhatsApp o Discord", size: 42pt)))

  let hc(s, hi: false) = table.cell(align: left, inset: (x: 0pt, y: 14pt), text(font: mono, size: 10.5pt, fill: if hi { red } else { ink3 }, weight: if hi { "bold" } else { "regular" }, tracking: 0.14em, upper(s)))
  let rc(s, hi: false) = table.cell(align: left, inset: (x: 0pt, y: 22pt), text(size: 15.5pt, fill: if hi { ink } else { ink2 }, weight: if hi { "medium" } else { "regular" }, leading: 1.3, s))
  let rk(s) = table.cell(align: left, inset: (x: 0pt, y: 22pt), text(font: mono, size: 11.5pt, fill: ink, tracking: 0.08em, upper(s)))

  place(top + left, dx: M, dy: 286pt, block(width: CW, {
    table(
      columns: (250pt, 340pt, 360pt, 330pt, 432pt),
      stroke: (x, y) => if y == 0 { (top: 1.4pt + ink, bottom: 0.8pt + ink) } else { (top: 0.8pt + hair) },
      inset: (x: 0pt),
      table.header(
        hc("Criterio"),
        hc("WhatsApp"),
        hc("Slack"),
        hc("Discord"),
        hc("SEA Hub", hi: true),
      ),
      rk("Coste"), rc("Gratis, sin control"), rc("Gratis con 90 días de historial"), rc("Gratis, sin control"), rc("Free tier + 1 instancia", hi: true),
      rk("Dueño del dato"), rc("Meta"), rc("Salesforce"), rc("Discord Inc."), rc("La asociación", hi: true),
      rk("Identidad UC3M"), rc("No"), rc("SSO solo en planes de pago"), rc("No"), rc("Google OIDC, sin coste", hi: true),
      rk("Historial"), rc("En el móvil de quien lo mandó"), rc("90 días en el plan gratuito"), rc("Ilimitado, en sus servidores"), rc("En tu servidor, sin límite", hi: true),
      rk("API y bots"), rc("Business API de pago"), rc("API potente, apps de terceros"), rc("Bots y webhooks"), rc("Client-Server API abierta", hi: true),
      rk("Cifrado E2E"), rc("Sí, por defecto"), rc("No"), rc("No en los mensajes"), rc("Sí, por room y opcional", hi: true),
      rk("Puentes"), rc("Es el destino"), rc("Conector de pago"), rc("Webhooks"), rc("WhatsApp, Telegram, Slack", hi: true),
    )
  }))

  place(top + left, dx: M, dy: 848pt, block(width: 1400pt, stroke: (left: 4pt + red), inset: (left: 24pt), text(size: 19pt, leading: 1.45)[
    Slack es mejor producto que Matrix y no hace falta disimularlo. Lo que no puede darte es que el dato,
    la identidad y las reglas sean de la asociación. Eso no se compra: se monta.
  ]))
})

// ============================================================
//  10 · SIGUIENTES PASOS
// ============================================================
#slide(10, "Qué falta", {
  place(top + left, dx: M, dy: 136pt, block(width: 1400pt, h1("Qué falta, dicho sin adornos", size: 42pt)))

  let col(tag, titulo, items, accent: hair) = block(width: 100%, {
    hline(0pt, 0pt, 528pt, col: accent, t: 2pt)
    place(top + left, dx: 0pt, dy: 16pt, label(tag, size: 11pt, col: if accent == hair { ink3 } else { red }, track: 0.14em))
    place(top + left, dx: 0pt, dy: 40pt, text(font: mono, size: 21pt, weight: "bold", upper(titulo)))
    place(top + left, dx: 0pt, dy: 92pt, block(width: 500pt, {
      for (i, it) in items.enumerate() {
        place(top + left, dx: 0pt, dy: i * 54pt, block(width: 500pt, {
          place(top + left, dx: 0pt, dy: 2pt, text(font: mono, size: 10.5pt, fill: ink3, if i < 9 { "0" + str(i + 1) } else { str(i + 1) }))
          place(top + left, dx: 34pt, dy: 0pt, block(width: 466pt, text(size: 16.5pt, fill: ink2, leading: 1.35, it)))
        }))
      }
    }))
  })

  place(top + left, dx: M, dy: 286pt, block(width: 528pt, height: 500pt, col("Ya corre", "Hoy", (
    [Tuwunel y Element tras Caddy, en `:8080`.],
    "6 clubs y el room transversal, con seed reproducible.",
    "Panel con fan-out, acuse por room y archivo.",
    "Google OIDC y gatekeeper con auditoría en JSONL.",
    "LiveKit para las llamadas desde Element.",
  ))))
  place(top + left, dx: M + 592pt, dy: 286pt, block(width: 528pt, height: 500pt, col("Semanas", "Lo siguiente", (
    "Dominio y TLS en EC2; Caddy ya emite el certificado.",
    "Copias de SQLite y RocksDB a S3, con restauración probada.",
    "Digest por SES para quien no está en Matrix.",
    "Terraform para levantar todo en una tarde.",
  ), accent: ink)))
  place(top + left, dx: M + 1184pt, dy: 286pt, block(width: 528pt, height: 500pt, col("Curso", "Lo que viene", (
    "Federación con las demás asociaciones de UC3M.",
    "Puente al WhatsApp que ya usa cada club.",
    "Consentimiento Internal en Google Workspace.",
    "Métricas de entrega por room y por club.",
  ))))

  place(top + left, dx: M, dy: 850pt, block(width: CW, {
    hline(0pt, 0pt, CW, col: ink, t: 1.2pt)
    place(top + left, dx: 0pt, dy: 16pt, block(width: 900pt, text(size: 16pt, fill: ink2, leading: 1.4)[
      *Coste objetivo:* 1 instancia pequeña + free tier. *Sin licencias*, sin límite de usuarios y sin pedir cuota a los clubs.\
      *Lo que no vamos a hacer:* cobrar por club, cerrar el código ni mudar los datos a un proveedor.
    ]))
  }))
})

// ============================================================
//  11 · CIERRE
// ============================================================
#page(margin: 0pt, fill: paper, {
  hline(M, 104pt, CW)
  place(top + left, dx: M, dy: 62pt, label("Gracias", size: 13pt, col: ink3, track: 0.18em))
  place(top + right, dx: -M, dy: 62pt, label("Hackathon AWS × SEA · 4 dic 2026", size: 12pt, col: ink3, track: 0.14em))

  place(top + left, dx: M, dy: 240pt, text(font: mono, size: 176pt, weight: "bold", tracking: -0.01em, "GRACIAS."))
  place(top + left, dx: M, dy: 520pt, rect(width: 288pt, height: 8pt, fill: red))
  place(top + left, dx: M, dy: 566pt, block(width: 900pt, text(size: 30pt, weight: "medium", leading: 1.25)[
    Seis clubs, un hub y ninguna excusa para no enterarse.
  ]))
  place(top + left, dx: M, dy: 660pt, block(width: 860pt, text(size: 19pt, fill: ink2, leading: 1.5)[
    El hub está corriendo en `localhost:8080`: el demo se puede repetir delante de quien haga falta,
    con el gatekeeper y el archivo incluidos.
  ]))

  place(top + left, dx: M, dy: 800pt, block(width: 860pt, {
    hline(0pt, 0pt, 860pt, col: ink, t: 1.2pt)
    place(top + left, dx: 0pt, dy: 16pt, label("Por dentro", size: 11pt, col: red, track: 0.16em))
    place(top + left, dx: 140pt, dy: 12pt, block(width: 700pt, text(size: 15pt, fill: ink3, leading: 1.4)[
      Tuwunel · Element · Caddy · LiveKit · gatekeeper · Lambda · DynamoDB · SES
    ]))
  }))

  // QR
  place(top + right, dx: -M, dy: 300pt, block(width: 300pt, {
    place(top + right, dx: 0pt, dy: 0pt, label("La asociación", size: 11pt, col: ink3, track: 0.14em))
    place(top + right, dx: 0pt, dy: 28pt, image("assets/qr.svg", width: 300pt))
    place(top + right, dx: 0pt, dy: 344pt, text(font: mono, size: 21pt, weight: "bold")[seabuilds.com])
    place(top + right, dx: 0pt, dy: 378pt, block(width: 300pt, text(size: 13.5pt, fill: ink3, leading: 1.4)[
      AWS Student Builder Group at UC3M × SEA
    ]))
  }))

  place(top + left, dx: M, dy: 980pt, image("assets/sea.svg", width: 40pt))
  place(top + left, dx: M + 56pt, dy: 992pt, label("SEA · AWS Student Builder Group at UC3M", size: 11pt, col: ink3, track: 0.14em))
})
