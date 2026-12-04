import '@fontsource/noto-sans-mono/400.css';
import '@fontsource/noto-sans-mono/500.css';
import '@fontsource/noto-sans-mono/600.css';
import '@fontsource/noto-sans/400.css';
import '@fontsource/noto-sans/500.css';
import '@fontsource/noto-sans/600.css';
import '@fontsource/noto-sans/700.css';

import React, {useEffect, useState} from 'react';
import {continueRender, delayRender} from 'remotion';

const FONT_SPECS = [
  '400 16px "Noto Sans Mono"',
  '500 16px "Noto Sans Mono"',
  '600 16px "Noto Sans Mono"',
  '400 16px "Noto Sans"',
  '500 16px "Noto Sans"',
  '600 16px "Noto Sans"',
  '700 16px "Noto Sans"',
];

let fontsPromise: Promise<void> | null = null;

const loadFonts = (): Promise<void> => {
  if (!fontsPromise) {
    fontsPromise = Promise.all(FONT_SPECS.map((spec) => document.fonts.load(spec)))
      .then(() => document.fonts.ready)
      .then(() => undefined);
  }
  return fontsPromise;
};

/**
 * Remotion fotografía frames sueltos: esperamos a que las fuentes locales
 * estén disponibles antes de dejar renderizar el primer frame.
 */
export const FontGate: React.FC<{children: React.ReactNode}> = ({children}) => {
  const [handle] = useState(() => delayRender('Cargando Noto Sans / Noto Sans Mono'));
  const [ready, setReady] = useState(false);

  useEffect(() => {
    let cancelled = false;
    loadFonts()
      .catch(() => undefined)
      .then(() => {
        if (!cancelled) {
          setReady(true);
          continueRender(handle);
        }
      });
    return () => {
      cancelled = true;
    };
  }, [handle]);

  return (
    <div style={{opacity: ready ? 1 : 0, width: '100%', height: '100%'}}>{children}</div>
  );
};
