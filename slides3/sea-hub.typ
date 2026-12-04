// SEA Hub — presentación corta para el hackathon AWS × SEA (4 dic 2026)
// Método: cada diapositiva se añade y se compila una a una.
// Nota técnica: `set block(spacing: 0pt)` + bloques separados con `v()`.
// Sin eso, Typst colapsa el interlineado y el contenido se desborda de página.

#let W = 1920pt
#let H = 1080pt
#let PAD = 110pt

#let papel    = rgb("#FFFFFF")
#let tinta    = rgb("#161D26")
#let rojo     = rgb("#FF462E")
#let naranja  = rgb("#FF9900")
#let azul     = rgb("#42B4FF")
#let reticula = rgb("#DEDEE3")

#let mono = "Noto Sans Mono"
#let sans = "Noto Sans"

#let ticks() = grid(
  columns: (1fr,) * 12,
  ..range(12).map(i => if i > 0 { line(length: 7pt, angle: 90deg, stroke: 0.8pt + reticula) } else { [] }),
)

#let slide(num: none, body) = {
  set page(width: W, height: H, margin: PAD, fill: papel)
  pagebreak(weak: true)
  set text(font: sans, size: 38pt, fill: tinta, lang: "es")
  set block(spacing: 0pt)
  set par(leading: 0.6em, spacing: 0pt)

  stack(
    dir: ttb,
    spacing: 0pt,
    if num == none {
      none
    } else {
      stack(
        dir: ttb,
        spacing: 0pt,
        grid(
          columns: (1fr, auto),
          align: (left + horizon, right + horizon),
          text(font: mono, size: 26pt, fill: rojo, num),
          text(font: mono, size: 18pt, fill: reticula, tracking: 0.18em, weight: "regular")[SEA HUB],
        ),
        v(10pt),
        ticks(),
        v(2pt),
        line(length: 100%, stroke: 0.8pt + reticula),
        v(52pt),
      )
    },
    body,
  )
}

// ------------------------------------------------------------ 1. portada
#slide[
  #stack(
    dir: ttb,
    spacing: 0pt,
    text(font: mono, size: 26pt, fill: rojo, tracking: 0.18em)[AWS × SEA · 4 DIC 2026],
    v(26pt),
    text(font: mono, size: 168pt, weight: "bold")[SEA Hub],
    v(18pt),
    line(length: 240pt, stroke: 12pt + rojo),
    v(40pt),
    text(size: 72pt)[Un aviso. Todos los clubs.],
  )
]

// ------------------------------------------------------------ 2. problema
#slide(num: "01")[
  #stack(
    dir: ttb,
    spacing: 0pt,
    text(font: mono, size: 84pt, weight: "bold")[Seis clubs. Seis grupos.],
    v(26pt),
    text(size: 44pt)[El mismo aviso, copiado seis veces.],
  )
]
