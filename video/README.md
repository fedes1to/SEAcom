# Vídeo de demo · SEA Hub

49 segundos, 1920×1080, 30 fps, con una cama de jazz sintetizada a bajo volumen
(el vídeo se entiende igual sin audio: la música es un adorno, no un narrador).

**Fichero final: [`out/sea-hub.mp4`](out/sea-hub.mp4)**

## Ver y renderizar

```bash
npm install
python3 scripts/make-music.py  # regenera public/music.wav (síntesis propia)
npx remotion studio            # previsualización en el navegador
npx remotion render SeaHub out/sea-hub.mp4 --concurrency=4
npx remotion still SeaHub out/poster.png --frame=330   # miniatura
```

El render tarda ~2 minutos en una máquina normal y no necesita GPU. Remotion
descarga su propio Chromium la primera vez.

## Estructura

```
src/
  Root.tsx              composición SeaHub (1470 frames, 30 fps)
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
  music.wav             cama de jazz sintetizada (44,1 kHz estéreo, pico -20 dBFS)
  sea.svg               logo de SEA
scripts/
  make-music.py         síntesis de music.wav con numpy (sin samples ni licencias)
```

## Guion

Los `from` se derivan en `src/theme.ts` acumulando duraciones (`SCENES` es un
`reduce` sobre `SCENE_SPECS`), así que no hay offsets escritos a mano.

| Escena | Inicio | Duración | Fin |
|---|---|---|---|
| 00 · ARRANQUE (hook) | 0,00 s | 8,00 s | 8,00 s |
| 01 · PROBLEMA (problem) | 8,00 s | 9,00 s | 17,00 s |
| 02 · SOLUCIÓN (solution) | 17,00 s | 13,33 s | 30,33 s |
| 03 · MATRIX (matrix) | 30,33 s | 10,67 s | 41,00 s |
| 04 · CIERRE (outro) | 41,00 s | 8,00 s | 49,00 s |

Total: **1470 frames = 49,0 s a 30 fps**.

Contenido de cada tramo:

| Tiempo | Escena |
|---|---|
| 0–8 s | Hook: seis clubs, un aviso |
| 8–17 s | Problema: seis grupos, mensajes que se pierden |
| 17–30,3 s | Solución: el panel publica y los seis rooms reciben, con checks en cascada |
| 30,3–41 s | Matrix: protocolo abierto, datos propios, E2E, sin cuotas |
| 41–49 s | Cierre: SEA Hub · AWS × SEA · 4 dic 2026 |

## Ritmo y tiempos de lectura

La composición va a 30 fps desde el principio: las animaciones (springs de 18–30
frames, es decir 0,6–1 s) tienen velocidad natural. Lo que se amplió fue la línea
de tiempo, no el reloj.

Presupuesto aplicado dentro de cada escena:

- cada línea de texto permanece ≥ 1,2 s después de terminar de entrar; los
  titulares, ≥ 1,5 s;
- el último elemento de una escena entra al menos 1 s (30 frames) antes del
  corte, y las entradas se escalonan para que no haya huecos de imagen quieta;
- las entradas de una misma escena se reparten (p. ej. la cascada de entregas
  de `solution`, 18 frames entre room y room) en lugar de amontonarse al inicio.

## Música

`public/music.wav` se genera desde cero con `scripts/make-music.py` (numpy, sin
muestras ni licencias de terceros): piano eléctrico aditivo, bajo caminando y
brushing de ruido filtrado, a 76 BPM sobre ii–V–I–vi en Do (Dm7 – G7 – Cmaj7 –
Am7). Dura 66 s para cubrir el montaje y se recorta en la composición.

- Pico **-20 dBFS**, integrado ≈ **-29,5 LUFS**: se nota que hay música, pero no
  compite con el texto.
- En `src/Video.tsx` entra con `volume` interpolado: 1,5 s de fade-in y 2 s de
  fade-out al final.
- Si se cambia el tempo o el nivel, edita las constantes del script y vuelve a
  ejecutarlo; no hay dependencias externas.

## Dirección de arte

Misma paleta que la web de SEA: papel `#FFFFFF`, tinta `#161D26`, rojo SEA
`#FF462E`, naranja AWS `#FF9900`, azul AWS `#42B4FF`. Titulares en Noto Sans
Mono, cuerpo en Noto Sans. Movimiento sobrio: fades y desplazamientos cortos,
sin rebotes. Hay una barra de progreso y un contador de tiempo discretos en el
pie, como en un vídeo editorial.
