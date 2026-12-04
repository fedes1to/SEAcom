import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame} from 'remotion';
import {C, CLUBS, MONO, SANS} from '../theme';
import {LineReveal, Reveal, Rule} from '../components/Reveal';

const COLUMNS = [
  {
    label: 'Evento',
    value: 'Hackathon AWS × SEA',
    detail: '4 dic 2026 · UC3M',
  },
  {
    label: 'Stack',
    value: 'Element + Matrix + AWS',
    detail: 'Tuwunel · LiveKit · SES',
  },
  {
    label: 'Hecho en',
    value: '2 horas',
    detail: 'Equipo SEA',
  },
];

export const OutroScene: React.FC = () => {
  const frame = useCurrentFrame();
  const opacity = interpolate(frame, [0, 10], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  return (
    <AbsoluteFill style={{opacity, fontFamily: SANS}}>
      <Reveal start={8} y={10} duration={18}>
        <div
          style={{
            position: 'absolute',
            left: 120,
            top: 150,
            display: 'flex',
            alignItems: 'center',
            gap: 10,
            fontFamily: MONO,
            fontSize: 10,
            letterSpacing: '0.17em',
            textTransform: 'uppercase',
            color: C.muted,
          }}
        >
          <span style={{width: 8, height: 8, backgroundColor: C.sea}} />
          04 / Cierre
        </div>
      </Reveal>

      <div
        style={{
          position: 'absolute',
          left: 120,
          top: 268,
          display: 'flex',
          alignItems: 'center',
          gap: 28,
        }}
      >
        <LineReveal
          start={16}
          duration={28}
          style={{width: 44, height: 190}}
          distance={130}
          innerStyle={{width: 44, height: 190, backgroundColor: C.sea}}
        >
          {''}
        </LineReveal>
        <LineReveal
          start={16}
          duration={30}
          style={{height: 190}}
          distance={110}
          innerStyle={{
            fontFamily: MONO,
            fontSize: 178,
            fontWeight: 500,
            lineHeight: 1,
            letterSpacing: '-0.07em',
            color: C.ink,
            whiteSpace: 'nowrap',
          }}
        >
          SEA Hub<span style={{color: C.sea}}>.</span>
        </LineReveal>
      </div>

      <Reveal start={34} y={20} duration={24}>
        <div
          style={{
            position: 'absolute',
            left: 120,
            top: 510,
            fontFamily: MONO,
            fontSize: 38,
            letterSpacing: '-0.04em',
            color: C.ink,
          }}
        >
          6 clubs. 1 aviso. <span style={{color: C.sea}}>0 fricción.</span>
        </div>
      </Reveal>

      <Rule start={50} width={1680} style={{position: 'absolute', left: 120, top: 606}} />

      <div style={{position: 'absolute', left: 120, top: 646, display: 'flex'}}>
        {COLUMNS.map((col, i) => (
          <Reveal
            key={col.label}
            start={58 + i * 7}
            y={18}
            duration={22}
            style={{width: 560, paddingRight: 40}}
          >
            <div
              style={{
                fontFamily: MONO,
                fontSize: 9,
                letterSpacing: '0.16em',
                textTransform: 'uppercase',
                color: C.muted,
              }}
            >
              {col.label}
            </div>
            <div
              style={{
                marginTop: 12,
                fontFamily: MONO,
                fontSize: 19,
                letterSpacing: '-0.02em',
                color: C.ink,
              }}
            >
              {col.value}
            </div>
            <div
              style={{
                marginTop: 6,
                fontFamily: MONO,
                fontSize: 10,
                letterSpacing: '0.04em',
                color: C.muted,
              }}
            >
              {col.detail}
            </div>
          </Reveal>
        ))}
      </div>

      <div
        style={{
          position: 'absolute',
          left: 120,
          top: 806,
          display: 'flex',
          alignItems: 'center',
          gap: 22,
        }}
      >
        {CLUBS.map((club, i) => (
          <Reveal key={club.id} start={96 + i * 3} y={10} duration={18}>
            <div style={{display: 'flex', alignItems: 'center', gap: 7}}>
              <span style={{width: 6, height: 6, backgroundColor: C.orange}} />
              <span
                style={{
                  fontFamily: MONO,
                  fontSize: 9,
                  letterSpacing: '0.13em',
                  color: C.muted,
                }}
              >
                {club.short}
              </span>
            </div>
          </Reveal>
        ))}
        <Reveal start={114} y={10} duration={18}>
          <div style={{display: 'flex', alignItems: 'center', gap: 22}}>
            <span style={{width: 1, height: 11, backgroundColor: C.line}} />
            <div style={{display: 'flex', alignItems: 'center', gap: 7}}>
              <span style={{width: 6, height: 6, backgroundColor: C.sea}} />
              <span
                style={{
                  fontFamily: MONO,
                  fontSize: 9,
                  letterSpacing: '0.13em',
                  color: C.ink,
                }}
              >
                ANUNCIOS SEA
              </span>
            </div>
          </div>
        </Reveal>
      </div>

      <Reveal
        start={120}
        y={8}
        duration={18}
        style={{
          position: 'absolute',
          right: 120,
          top: 806,
          display: 'flex',
          alignItems: 'center',
          gap: 8,
          fontFamily: MONO,
          fontSize: 10,
          letterSpacing: '0.1em',
          color: C.ink,
        }}
      >
        seabuilds.com
        <span style={{color: C.sea}}>↗</span>
      </Reveal>

      <div
        style={{
          position: 'absolute',
          left: 120,
          top: 916,
          fontFamily: MONO,
          fontSize: 8.5,
          letterSpacing: '0.12em',
          textTransform: 'uppercase',
          color: C.muted,
          opacity: Math.min(1, Math.max(0, (frame - 138) / 20)),
        }}
      >
        AWS × SEA · Comunicación entre clubs · 4 dic 2026
      </div>
    </AbsoluteFill>
  );
};
