// SEA Hub · Hackathon AWS × SEA · 4 dic 2026
// Deck corto: 7 diapositivas, una idea por diapositiva.
// Compilar:  typst compile sea-hub.typ sea-hub.pdf

#set page(width: 1920pt, height: 1080pt, margin: 0pt, fill: rgb("#FFFFFF"))
#set text(font: "Liberation Sans", size: 26pt, fill: rgb("#161D26"))

#let ink = rgb("#161D26")
#let sea = rgb("#FF462E")
#let orange = rgb("#FF9900")
#let blue = rgb("#42B4FF")
#let ln = rgb("#DEDEE3")
#let muted = rgb("#69727E")
#let paper = rgb("#FFFFFF")
#let tint = rgb("#FFF8EC")
#let mono = "DejaVu Sans Mono"

// ---------- piezas ----------
#let kicker(t, col: sea) = text(font: mono, size: 19pt, fill: col)[#upper(t)]

#let h(t, size: 76pt) = text(font: mono, size: size, fill: ink, weight: 400)[#t]

#let hr(w) = block(width: w, height: 1pt, fill: ln)

#let meta(l, r) = {
  place(bottom + left, dx: 110pt, dy: -72pt, hr(1700pt))
  place(bottom + left, dx: 110pt, dy: -46pt,
    text(font: mono, size: 17pt, fill: muted)[#upper(l)])
  place(bottom + right, dx: -110pt, dy: -46pt,
    text(font: mono, size: 17pt, fill: muted)[#upper(r)])
}

#let head(k, sub: none) = {
  place(top + left, dx: 110pt, dy: 86pt, kicker(k))
  if sub != none {
    place(top + right, dx: -110pt, dy: 86pt,
      text(font: mono, size: 17pt, fill: muted)[#upper(sub)])
  }
}

// ============================================================= 01 · portada
#place(top + left, dx: 110pt, dy: 84pt, kicker("Hackathon AWS × SEA · 4 diciembre 2026"))
#place(top + right, dx: -110pt, dy: 84pt,
  text(font: mono, size: 17pt, fill: muted)[MÓDULO 06 · COMUNICACIÓN ENTRE CLUBS])

#place(top + left, dx: 110pt, dy: 300pt, {
  text(font: mono, size: 190pt, fill: ink, weight: 400, tracking: -4pt)[SEA Hub]
})

#place(top + left, dx: 118pt, dy: 480pt, {
  block(width: 150pt, height: 7pt, fill: sea)
})

#place(top + left, dx: 110pt, dy: 545pt, {
  text(size: 54pt, fill: ink)[Un aviso. ]
  text(size: 54pt, fill: sea)[Todos los clubs.]
})

#place(top + left, dx: 110pt, dy: 678pt, {
  block(width: 980pt,
    text(size: 26pt, fill: muted)[
      La red de mensajería propia de SEA: escribes una vez y el aviso aparece en
      el canal de cada club, con acuse de entrega y archivo.
    ])
})

#meta("AWS Student Builder Group at UC3M × SEA", "seabuilds.com")

#pagebreak()

// =========================================================== 02 · el problema
#head("01 / hoy en SEA")

#place(top + left, dx: 110pt, dy: 250pt, block[
  #h[Seis clubs.]
  #v(18pt)
  #h[Seis grupos.]
  #v(18pt)
  #h(text(fill: sea)[Seis versiones] + [ del mismo aviso.])
])

#place(top + left, dx: 110pt, dy: 715pt, {
  block(width: 1150pt, text(size: 30pt, fill: muted)[
    Un aviso se copia y se pega seis veces. Al tercero ya está editado, y nadie
    sabe quién lo ha visto. Lo importante se pierde en el ruido.
  ])
})

#meta("El problema", "02")

#pagebreak()

// =============================================================== 03 · la idea
#head("02 / la idea")

#place(top + left, dx: 110pt, dy: 330pt, block[
  #text(font: mono, size: 92pt, fill: ink, tracking: -2pt)[Escribes una vez.]
  #v(24pt)
  #text(font: mono, size: 92pt, fill: sea, tracking: -2pt)[Llega a todos.]
])

#place(top + left, dx: 120pt, dy: 720pt, {
  block(width: 1300pt, text(size: 32pt, fill: muted)[
    Un panel publica el aviso en el canal de cada club al instante. Cada uno con su
    acuse de entrega, y todo queda archivado y buscable.
  ])
})

#meta("La idea", "03")

#pagebreak()

// ================================================== 04 · lo que ahora es posible
#head("03 / lo que ahora es posible")

#let card(title, body, accent: sea) = block(
  width: 100%, height: 230pt, stroke: 0.8pt + ln, inset: 30pt,
  {
    block(width: 46pt, height: 5pt, fill: accent)
    v(22pt)
    text(font: mono, size: 30pt, fill: ink)[#title]
    v(12pt)
    text(size: 23pt, fill: muted)[#body]
  }
)

#place(top + left, dx: 110pt, dy: 210pt, block(width: 1700pt, {
  grid(
    columns: (1fr, 1fr), rows: (auto, auto), column-gutter: 26pt, row-gutter: 26pt,
    card("Avisos que llegan", "Y sabes quién lo recibió, club por club."),
    card("Nadie pregunta «¿lo viste?»", "Un solo sitio, con archivo buscable.", accent: orange),
    card("Los nuevos se enteran el día uno", "El histórico ya está ahí cuando entran.", accent: blue),
    card("La próxima junta lo hereda", "Las cuentas son de SEA, no de una persona."),
  )
}))

#place(top + left, dx: 110pt, dy: 740pt, {
  text(font: mono, size: 19pt, fill: muted)[
    ELEMENT CALL: VIDEOLAMADAS DENTRO DEL CHAT  ·  ENTRADA CON EL EMAIL DE LA UNIVERSIDAD  ·  MÓVIL Y WEB
  ]
})

#meta("Lo que ahora es posible", "04")

#pagebreak()

// ============================================================= 05 · cómo se ve
#head("04 / cómo se ve")

#place(top + left, dx: 110pt, dy: 205pt, {
  grid(
    columns: (auto, auto), column-gutter: 28pt, align: left + top,
    {
      set par(spacing: 0pt)
      image("assets/panel-entrega.png", height: 630pt)
      v(14pt)
      text(font: mono, size: 17pt, fill: muted)[UN AVISO · SEIS CLUBS ENTREGADOS]
    },
    {
      set par(spacing: 0pt)
      image("assets/element-anuncios.png", height: 630pt)
      v(14pt)
      text(font: mono, size: 17pt, fill: muted)[EL MISMO AVISO, YA EN EL CHAT]
    },
  )
})

#meta("Cómo se ve", "05")

#pagebreak()

// ================================================================ 06 · por qué
#head("05 / por qué así y no un grupo más")

#place(top + left, dx: 110pt, dy: 250pt, block[
  #text(font: mono, size: 40pt)[Los datos son de SEA.]
  #v(30pt)
  #text(font: mono, size: 40pt)[Y se puede llamar por vídeo sin salir del chat.]
  #v(30pt)
  #text(font: mono, size: 40pt)[Mañana, un puente a WhatsApp si hace falta.]
])

#place(top + left, dx: 110pt, dy: 700pt, {
  block(width: 1250pt, text(size: 27pt, fill: muted)[
    No es un grupo más grande: es un sitio propio, donde el histórico no se pierde
    cuando cambia la junta. Y las llamadas son Element Call: videollamada de grupo
    dentro del propio chat, sin enlaces ni aplicaciones aparte.
  ])
})

#meta("Por qué así", "06")

#pagebreak()

// ================================================================ 07 · cierre
#place(top + left, dx: 110pt, dy: 250pt, block[
  #text(font: mono, size: 86pt, fill: ink, tracking: -2pt)[Seis clubs.]
  #v(20pt)
  #text(font: mono, size: 86pt, fill: ink, tracking: -2pt)[Un aviso.]
  #v(20pt)
  #text(font: mono, size: 86pt, fill: sea, tracking: -2pt)[Ninguna excusa.]
])

#place(top + left, dx: 118pt, dy: 755pt, {
  block(width: 150pt, height: 7pt, fill: sea)
})

#place(top + left, dx: 110pt, dy: 800pt, {
  text(size: 28pt, fill: muted)[para no enterarse.]
})

#place(top + right, dx: -110pt, dy: 700pt, block[
  #set align(right)
  #text(font: mono, size: 20pt, fill: ink)[seabuilds.com]
  #v(10pt)
  #text(font: mono, size: 17pt, fill: muted)[HECHO EN 2 HORAS EN EL HACKATHON]
])

#meta("SEA Hub · AWS Student Builder Group at UC3M × SEA", "4 dic 2026")
