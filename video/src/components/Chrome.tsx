import React from 'react';
import {Img, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {C, M, MONO, SCENES, VIDEO} from '../theme';
import {formatTimecode} from '../lib';

const TopBar: React.FC = () => {
  return (
    <div
      style={{
        position: 'absolute',
        top: 0,
        left: 0,
        right: 0,
        height: 88,
        padding: `0 ${M}px`,
        display: 'flex',
        alignItems: 'center',
        gap: 14,
        backgroundColor: C.paper,
        borderBottom: `1px solid ${C.line}`,
        zIndex: 40,
      }}
    >
      <Img
        src={staticFile('sea.svg')}
        style={{width: 26, height: 26, display: 'block'}}
      />
      <span
        style={{
          fontFamily: MONO,
          fontSize: 15,
          fontWeight: 500,
          letterSpacing: '-0.02em',
          color: C.ink,
        }}
      >
        SEA · HUB
      </span>
      <div
        style={{
          marginLeft: 'auto',
          display: 'flex',
          alignItems: 'center',
          gap: 16,
          fontFamily: MONO,
          fontSize: 10,
          letterSpacing: '0.14em',
          textTransform: 'uppercase',
          color: C.muted,
        }}
      >
        <span style={{display: 'inline-flex', alignItems: 'center', gap: 9}}>
          <span style={{width: 7, height: 7, backgroundColor: C.sea}} />
          Hackathon AWS × SEA
        </span>
        <span style={{width: 1, height: 12, backgroundColor: C.line}} />
        <span>04 · 12 · 2026</span>
      </div>
    </div>
  );
};

const BottomBar: React.FC = () => {
  const frame = useCurrentFrame();
  const total = VIDEO.durationInFrames - 1;
  const sceneIndex = Math.max(
    0,
    SCENES.findIndex((s) => frame >= s.from && frame < s.from + s.duration),
  );
  const scene = SCENES[sceneIndex] ?? SCENES[SCENES.length - 1];
  const p = Math.min(1, Math.max(0, frame / total));
  const width = 300;

  return (
    <div
      style={{
        position: 'absolute',
        top: 1004,
        left: 0,
        right: 0,
        height: 76,
        padding: `0 ${M}px`,
        display: 'flex',
        alignItems: 'center',
        backgroundColor: C.paper,
        borderTop: `1px solid ${C.line}`,
        zIndex: 40,
      }}
    >
      <span
        style={{
          width: 7,
          height: 7,
          backgroundColor: C.sea,
          marginRight: 10,
        }}
      />
      <span
        style={{
          fontFamily: MONO,
          fontSize: 11,
          letterSpacing: '0.14em',
          textTransform: 'uppercase',
          color: C.ink,
        }}
      >
        <span style={{color: C.sea}}>{String(sceneIndex + 1).padStart(2, '0')}</span>
        <span style={{color: C.muted}}> / {scene.label}</span>
      </span>

      <div style={{marginLeft: 'auto', display: 'flex', alignItems: 'center', gap: 22}}>
        <span
          style={{
            fontFamily: MONO,
            fontSize: 10,
            letterSpacing: '0.1em',
            color: C.muted,
          }}
        >
          1920 × 1080 · 30 FPS
        </span>
        <div style={{position: 'relative', width, height: 8}}>
          <div
            style={{
              position: 'absolute',
              left: 0,
              top: 3,
              width,
              height: 1,
              backgroundColor: C.line,
            }}
          />
          <div
            style={{
              position: 'absolute',
              left: 0,
              top: 3,
              width: width * p,
              height: 1,
              backgroundColor: C.sea,
            }}
          />
          {[0.2, 0.4, 0.6, 0.8].map((t) => (
            <div
              key={t}
              style={{
                position: 'absolute',
                left: width * t,
                top: 1,
                width: 1,
                height: 5,
                backgroundColor: C.line,
              }}
            />
          ))}
        </div>
        <span
          style={{
            fontFamily: MONO,
            fontSize: 10,
            letterSpacing: '0.08em',
            color: C.ink,
            minWidth: 92,
            textAlign: 'right',
          }}
        >
          {formatTimecode(frame)}
        </span>
      </div>
    </div>
  );
};

/** Reglas de margen, detrás de las escenas. */
export const GridLines: React.FC = () => {
  return (
    <div style={{position: 'absolute', inset: 0}}>
      <div
        style={{
          position: 'absolute',
          left: M,
          top: 88,
          width: 1,
          height: 916,
          backgroundColor: C.lineSoft,
        }}
      />
      <div
        style={{
          position: 'absolute',
          right: M,
          top: 88,
          width: 1,
          height: 916,
          backgroundColor: C.lineSoft,
        }}
      />
    </div>
  );
};

/** Barras fijas del vídeo, por encima de las escenas. */
export const Bars: React.FC = () => {
  const frame = useCurrentFrame();
  const opacity = interpolate(frame, [0, 14], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <div style={{position: 'absolute', inset: 0, opacity, pointerEvents: 'none'}}>
      <TopBar />
      <BottomBar />
    </div>
  );
};
