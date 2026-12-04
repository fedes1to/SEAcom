# Vídeo de demo · SEA Hub

36 segundos, 1920×1080, 30 fps, sin audio (se entiende solo con el texto).

**Fichero final: [`out/sea-hub.mp4`](out/sea-hub.mp4)**

## Ver y renderizar

```bash
npm install
npx remotion studio            # previsualización en el navegador
npx remotion render SeaHub out/sea-hub.mp4 --concurrency=4
npx remotion still SeaHub out/poster.png --frame=330   # miniatura
```

El render tarda ~2 minutos en una máquina normal y no necesita GPU. Remotion
descarga su propio Chromium la primera vez.

## Estructura

```
src/
  Root.tsx              composición SeaHub (1080 frames, 30 fps)
  SeaHub.tsx            secuencia de escenas
  scenes/
    HookScene.tsx       "6 clubs. 1 aviso."
    ProblemScene.tsx    el ruido de los seis grupos
    SolutionScene.tsx   el panel publicando y los seis rooms acuse a acuse
    MatrixScene.tsx     las ventajas de Matrix + captura real de Element
    OutroScene.tsx      cierre y stack
  components/           tipografía, marcas de verificación, cabecera editorial
public/
  element-anuncios.png  captura real del chat (no es un mock)
  sea.svg               logo de SEA
```

## Guion

| Tiempo | Escena |
|---|---|
| 0–4 s | Hook: seis clubs, un aviso |
| 4–10 s | Problema: seis grupos, mensajes que se pierden |
| 10–22 s | Solución: el panel publica y los seis rooms reciben, con checks en cascada |
| 22–30 s | Matrix: protocolo abierto, datos propios, E2E, sin cuotas |
| 30–36 s | Cierre: SEA Hub · AWS × SEA · 4 dic 2026 |

## Dirección de arte

Misma paleta que la web de SEA: papel `#FFFFFF`, tinta `#161D26`, rojo SEA
`#FF462E`, naranja AWS `#FF9900`, azul AWS `#42B4FF`. Titulares en Noto Sans
Mono, cuerpo en Noto Sans. Movimiento sobrio: fades y desplazamientos cortos,
sin rebotes. Hay una barra de progreso y un contador de tiempo discretos en el
pie, como en un vídeo editorial.
