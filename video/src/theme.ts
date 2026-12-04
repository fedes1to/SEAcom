/**
 * Lenguaje visual de SEA Hub.
 * Papel blanco, tinta, retícula hairline, mono para titulares y etiquetas.
 * Coherente con seabuilds.com y con el panel de avisos del proyecto.
 */

export const VIDEO = {
  width: 1920,
  height: 1080,
  fps: 30,
  durationInFrames: 1080, // 36 s
} as const;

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

export type Scene = {
  id: string;
  from: number;
  duration: number;
  label: string;
};

export const SCENES: Scene[] = [
  {id: 'hook', from: 0, duration: 120, label: 'ARRANQUE'},
  {id: 'problem', from: 120, duration: 180, label: 'PROBLEMA'},
  {id: 'solution', from: 300, duration: 300, label: 'SOLUCIÓN'},
  {id: 'matrix', from: 600, duration: 240, label: 'MATRIX'},
  {id: 'outro', from: 840, duration: 240, label: 'CIERRE'},
];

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
