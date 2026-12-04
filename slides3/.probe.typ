#set page(width: 1920pt, height: 1080pt, margin: 0pt, fill: white)
#set text(font: "Liberation Sans", size: 26pt)
#place(top+left, dx: 0pt, dy: 0pt, {
  grid(columns: (auto, auto), column-gutter: 28pt, align: left+top,
    {
      block(height: 630pt, clip: true, image("assets/panel-entrega.png", height: 630pt))
      v(10pt)
      text(font: "DejaVu Sans Mono", size: 17pt)[CAPTION IZQ]
    },
    {
      block(height: 630pt, clip: true, image("assets/element-anuncios.png", height: 630pt))
      v(10pt)
      text(font: "DejaVu Sans Mono", size: 17pt)[CAPTION DCHA]
    },
  )
})
