import {Config} from '@remotion/cli/config';

// Render determinista y silencioso: JPEG para los frames, sin caché de bundles.
Config.setVideoImageFormat('jpeg');
Config.setJpegQuality(96);
Config.setOverwriteOutput(true);
Config.setConcurrency(4);

// En Linux sin GPU el renderizador software de ANGLE es el más estable.
Config.setChromiumOpenGlRenderer('swangle');

// Deja margen a la carga de fuentes locales en el primer frame.
Config.setDelayRenderTimeoutInMilliseconds(60000);
