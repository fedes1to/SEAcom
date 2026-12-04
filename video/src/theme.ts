/**
 * Lenguaje visual de SEA Hub.
 * Papel blanco, tinta, retícula hairline, mono para titulares y etiquetas.
 * Coherente con seabuilds.com y con el panel de avisos del proyecto.
 */

/** Composición a 30 fps: las animaciones van a velocidad natural. */
export const FPS = 30;

/**
 * Línea de tiempo. Duraciones en frames a 30 fps (1 s = 30 frames).
 *
 * Presupuesto de lectura: cada línea de texto gana ≥ 1,2 s de permanencia
 * después de terminar de entrar (un titular, ≥ 1,5 s) y cada escena deja
 * ≥ 1 s de respiro antes del corte. Los `from` se derivan de la duración
 * anterior; nunca se escriben a mano.
 *
 *   hook      240 f =  8,0 s
 *   problem   270 f =  9,0 s
 *   solution  400 f = 13,3 s
 *   matrix    320 f = 10,7 s
 *   outro     240 f =  8,0 s
 *   total    1470 f = 49,0 s
 */
export type SceneSpec = {id: string; duration: number; label: string};
export type Scene = SceneSpec & {from: number};

export const SCENE_SPECS: SceneSpec[] = [
  {id: 'hook', duration: 240, label: 'ARRANQUE'},
  {id: 'problem', duration: 270, label: 'PROBLEMA'},
  {id: 'solution', duration: 400, label: 'SOLUCIÓN'},
  {id: 'matrix', duration: 320, label: 'LO QUE ES POSIBLE'},
  {id: 'outro', duration: 240, label: 'CIERRE'},
];

export const SCENES: Scene[] = SCENE_SPECS.reduce<Scene[]>((acc, spec) => {
  const previous = acc[acc.length - 1];
  acc.push({...spec, from: previous ? previous.from + previous.duration : 0});
  return acc;
}, []);

export const TOTAL_FRAMES = SCENES.reduce(
  (total, scene) => total + scene.duration,
  0,
);

export const VIDEO = {
  width: 1920,
  height: 1080,
  fps: FPS,
  durationInFrames: TOTAL_FRAMES,
} as const;

/** Duración de una escena por id, para que las escenas no repitan números. */
export const sceneDuration = (id: string): number => {
  const scene = SCENES.find((s) => s.id === id);
  if (!scene) {
    throw new Error(`Escena desconocida: ${id}`);
  }
  return scene.duration;
};

export const C = {
  paper: '#FFFFFF',
  ink: '#161D26',
  sea: '#FF462E',
  orange: '#FF9900',
  blue: '#42B4FF',
  line: '#DEDEE3',
  lineSoft: '#ECECEF',
  muted: '#69727E',
  faint: '#F5F5F3',
  tint: '#FFF8EC',
  ok: '#0B7A4B',
} as const;

export const MONO = '"Noto Sans Mono", "Fira Mono", ui-monospace, monospace';
export const SANS = '"Noto Sans", system-ui, -apple-system, sans-serif';

/** Márgenes editoriales del lienzo. */
export const M = 120;
export const CONTENT_W = VIDEO.width - M * 2; // 1680
export const TOP = 150;
export const CONTENT_BOTTOM = 940;

export type Club = {
  id: string;
  name: string;
  short: string;
};

export const CLUBS: Club[] = [
  {id: 'emp', name: 'Emprendimiento', short: 'EMP'},
  {id: 'fin', name: 'Finanzas', short: 'FIN'},
  {id: 'mkt', name: 'Marketing', short: 'MKT'},
  {id: 'tec', name: 'Tecnología', short: 'TEC'},
  {id: 'sos', name: 'Sostenibilidad', short: 'SOS'},
  {id: 'der', name: 'Derecho', short: 'DER'},
];

export const TRANSVERSAL: Club = {id: 'sea', name: 'Anuncios SEA', short: 'SEA'};

export const NOTICE = {
  title: 'Fiesta de Navidad SEA',
  body: 'Viernes 20 dic · 21:00 · Sala 3 del Campus. Traed algo para compartir; la organización pone la bebida.',
  full:
    'Fiesta de Navidad SEA\nViernes 20 dic · 21:00 · Sala 3 del Campus.\nTraed algo para compartir; la organización pone la bebida.',
};

export const seconds = (frames: number) => frames / VIDEO.fps;
