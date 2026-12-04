import React from 'react';
import {AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {C, MONO, SANS, sceneDuration} from '../theme';
import {useSceneOpacity, useSpringIn} from '../lib';
import {Reveal, Rule} from '../components/Reveal';
import {SectionHeader} from '../components/SectionHeader';

const POINTS = [
  {
    n: '01',
    title: 'Protocolo abierto',
    body: 'Matrix es un estándar abierto: cliente, servidor y protocolo libres.',
  },
  {
    n: '02',
    title: 'Tus datos, en tu servidor',
    body: 'Tuwunel (Rust) sobre Docker. Sin federación con terceros.',
  },
  {
    n: '03',
    title: 'Cifrado de extremo a extremo',
    body: 'Salas y llamadas con MatrixRTC + LiveKit.',
  },
  {
    n: '04',
    title: 'Sin cuotas por usuario',
    body: 'Pagas infraestructura, no asientos. Seis clubs, cero licencias.',
  },
];

const Point: React.FC<{point: (typeof POINTS)[number]; index: number}> = ({
  point,
  index,
}) => {
  const p = useSpringIn(26 + index * 12, 26);
  return (
    <div
      style={{
        height: 132,
        borderTop: `1px solid ${C.line}`,
        paddingTop: 18,
        opacity: p,
        transform: `translateY(${(1 - p) * 22}px)`,
        ...(index === POINTS.length - 1
          ? {borderBottom: `1px solid ${C.line}`}
          : {}),
      }}
    >
      <div style={{display: 'flex', alignItems: 'baseline', gap: 22}}>
        <span
          style={{
            fontFamily: MONO,
            fontSize: 10,
            letterSpacing: '0.1em',
            color: C.sea,
            width: 22,
          }}
        >
          {point.n}
        </span>
        <span
          style={{
            fontFamily: MONO,
            fontSize: 30,
            fontWeight: 500,
            letterSpacing: '-0.04em',
            color: C.ink,
          }}
        >
          {point.title}
        </span>
      </div>
      <div
        style={{
          marginTop: 8,
          marginLeft: 44,
          fontFamily: SANS,
          fontSize: 15.5,
          lineHeight: 1.45,
          color: C.muted,
          maxWidth: 780,
        }}
      >
        {point.body}
      </div>
    </div>
  );
};

export const MatrixScene: React.FC = () => {
  const duration = sceneDuration('matrix');
  const opacity = useSceneOpacity(duration, 10, 12);
  const frame = useCurrentFrame();
  const zoom = interpolate(frame, [0, duration], [1.02, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});

  return (
    <AbsoluteFill style={{opacity, fontFamily: SANS}}>
      <SectionHeader
        kicker="03 / Matrix"
        title="El protocolo, no la plataforma."
        titleSize={58}
        start={6}
        annotation="Tuwunel · Rust · sin federación"
      />

      <div style={{position: 'absolute', left: 120, top: 300, width: 880}}>
        {POINTS.map((point, i) => (
          <Point key={point.n} point={point} index={i} />
        ))}
      </div>

      <Reveal
        start={190}
        y={10}
        duration={20}
        style={{
          position: 'absolute',
          left: 120,
          top: 858,
          width: 880,
          display: 'flex',
          alignItems: 'center',
          fontFamily: MONO,
          fontSize: 8.5,
          letterSpacing: '0.1em',
          textTransform: 'uppercase',
          color: C.muted,
        }}
      >
        <span style={{width: 6, height: 6, backgroundColor: C.orange, marginRight: 9}} />
        Google SSO · whitelist UC3M · gatekeeper
        <span style={{marginLeft: 'auto'}}>Element Call · LiveKit</span>
      </Reveal>

      <Reveal
        start={96}
        y={30}
        duration={30}
        style={{
          position: 'absolute',
          left: 1240,
          top: 240,
          width: 560,
        }}
      >
        <div
          style={{
            height: 30,
            border: `1px solid ${C.line}`,
            borderBottom: 'none',
            display: 'flex',
            alignItems: 'center',
            padding: '0 10px',
            fontFamily: MONO,
            fontSize: 8,
            letterSpacing: '0.12em',
            textTransform: 'uppercase',
            color: C.muted,
            backgroundColor: C.paper,
          }}
        >
          <span style={{width: 5, height: 5, backgroundColor: C.orange, marginRight: 7}} />
          Element Web
          <span style={{marginLeft: 'auto'}}>Room · Tecnología</span>
        </div>
        <div
          style={{
            width: 560,
            height: 630,
            border: `1px solid ${C.line}`,
            overflow: 'hidden',
            backgroundColor: '#0E1216',
            position: 'relative',
          }}
        >
          <Img
            src={staticFile('element-anuncios.png')}
            style={{
              width: 560,
              height: 630,
              objectFit: 'cover',
              objectPosition: '50% 40%',
              display: 'block',
              transform: `scale(${zoom})`,
            }}
          />
          <div
            style={{
              position: 'absolute',
              left: 0,
              right: 0,
              bottom: 0,
              height: 32,
              padding: '0 12px',
              backgroundColor: C.ink,
              borderTop: '1px solid rgba(255,255,255,0.16)',
              display: 'flex',
              alignItems: 'center',
              fontFamily: MONO,
              fontSize: 7.5,
              letterSpacing: '0.1em',
              textTransform: 'uppercase',
              color: '#fff',
            }}
          >
            <span style={{width: 5, height: 5, backgroundColor: C.orange, marginRight: 8}} />
            Tuwunel · entrega real
            <span style={{marginLeft: 'auto', color: 'rgba(255,255,255,0.6)'}}>18:31</span>
          </div>
        </div>
        <div
          style={{
            marginTop: 9,
            display: 'flex',
            justifyContent: 'space-between',
            fontFamily: MONO,
            fontSize: 8,
            letterSpacing: '0.08em',
            textTransform: 'uppercase',
            color: C.muted,
          }}
        >
          <span>Homeserver propio · Docker</span>
          <span>4 dic 2026</span>
        </div>
      </Reveal>
    </AbsoluteFill>
  );
};
