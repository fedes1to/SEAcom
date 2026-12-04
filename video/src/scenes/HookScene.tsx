import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame} from 'remotion';
import {C, CLUBS, MONO, SANS, TRANSVERSAL, sceneDuration} from '../theme';
import {useSceneOpacity, useSpringIn} from '../lib';
import {LineReveal, Reveal, Rule} from '../components/Reveal';

const ClubRow: React.FC<{
  index: number;
  name: string;
  tag: string;
  start: number;
  accent: string;
}> = ({index, name, tag, start, accent}) => {
  const p = useSpringIn(start, 20);
  const dot = useSpringIn(start + 10, 14);
  return (
    <div
      style={{
        height: 62,
        borderTop: `1px solid ${C.line}`,
        display: 'flex',
        alignItems: 'center',
        gap: 16,
        opacity: p,
        transform: `translateX(${(1 - p) * 18}px)`,
      }}
    >
      <span
        style={{
          fontFamily: MONO,
          fontSize: 10,
          color: C.muted,
          width: 26,
          letterSpacing: '0.08em',
        }}
      >
        {String(index).padStart(2, '0')}
      </span>
      <span
        style={{
          fontFamily: SANS,
          fontSize: 19,
          fontWeight: 500,
          color: C.ink,
          letterSpacing: '-0.01em',
        }}
      >
        {name}
      </span>
      <span
        style={{
          marginLeft: 'auto',
          fontFamily: MONO,
          fontSize: 9,
          letterSpacing: '0.12em',
          color: C.muted,
        }}
      >
        {tag}
      </span>
      <span
        style={{
          width: 8,
          height: 8,
          backgroundColor: accent,
          opacity: dot,
          transform: `scale(${0.4 + dot * 0.6})`,
        }}
      />
    </div>
  );
};

export const HookScene: React.FC = () => {
  const opacity = useSceneOpacity(sceneDuration('hook'), 8, 12);
  const frame = useCurrentFrame();
  const chips = ['TUWUNEL · RUST', 'ELEMENT WEB', 'AWS'];

  return (
    <AbsoluteFill style={{opacity, fontFamily: SANS}}>
      <div style={{position: 'absolute', left: 120, top: 156}}>
        <Reveal start={6} y={10} duration={18}>
          <div
            style={{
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
            Comunicación entre clubs · Módulo del reto
          </div>
        </Reveal>

        <div style={{marginTop: 44}}>
          <LineReveal
            start={14}
            duration={26}
            style={{height: 170}}
            innerStyle={{
              fontFamily: MONO,
              fontSize: 170,
              fontWeight: 500,
              lineHeight: 0.94,
              letterSpacing: '-0.065em',
              color: C.ink,
            }}
          >
            6 clubs.
          </LineReveal>
          <LineReveal
            start={22}
            duration={28}
            style={{height: 170}}
            innerStyle={{
              fontFamily: MONO,
              fontSize: 170,
              fontWeight: 500,
              lineHeight: 0.94,
              letterSpacing: '-0.065em',
              color: C.sea,
            }}
          >
            1 aviso.
          </LineReveal>
        </div>

        <Rule start={48} width={760} style={{marginTop: 46}} />

        <Reveal start={64} y={18} duration={24}>
          <div
            style={{
              marginTop: 26,
              width: 780,
              fontSize: 20,
              lineHeight: 1.6,
              color: C.muted,
              letterSpacing: '-0.005em',
            }}
          >
            Escribes el aviso una vez, eliges los clubs y aparece en el room de
            Matrix de cada uno.{' '}
            <span style={{color: C.ink}}>Con acuse de entrega room a room.</span>
          </div>
        </Reveal>

        <div style={{display: 'flex', gap: 10, marginTop: 46}}>
          {chips.map((chip, i) => (
            <Reveal key={chip} start={84 + i * 4} y={12} duration={18}>
              <div
                style={{
                  border: `1px solid ${C.line}`,
                  padding: '8px 12px',
                  fontFamily: MONO,
                  fontSize: 9,
                  letterSpacing: '0.13em',
                  color: C.muted,
                }}
              >
                {chip}
              </div>
            </Reveal>
          ))}
        </div>
      </div>

      <div style={{position: 'absolute', left: 1300, top: 250, width: 500}}>
        <Reveal start={20} y={12} duration={18}>
          <div
            style={{
              display: 'flex',
              alignItems: 'baseline',
              justifyContent: 'space-between',
              fontFamily: MONO,
              fontSize: 10,
              letterSpacing: '0.14em',
              textTransform: 'uppercase',
              color: C.muted,
              paddingBottom: 14,
            }}
          >
            <span>Rooms en Matrix</span>
            <span style={{color: C.ink}}>6 + 1</span>
          </div>
        </Reveal>

        {CLUBS.map((club, i) => (
          <ClubRow
            key={club.id}
            index={i + 1}
            name={club.name}
            tag={club.short}
            start={26 + i * 4}
            accent={C.orange}
          />
        ))}
        <ClubRow
          index={7}
          name={TRANSVERSAL.name}
          tag="TRANSVERSAL"
          start={50}
          accent={C.sea}
        />

        <Reveal start={58} y={10} duration={18}>
          <div
            style={{
              marginTop: 24,
              paddingTop: 14,
              borderTop: `1px solid ${C.line}`,
              fontFamily: MONO,
              fontSize: 9,
              lineHeight: 1.8,
              letterSpacing: '0.1em',
              textTransform: 'uppercase',
              color: C.muted,
            }}
          >
            Homeserver propio · sin federación
            <br />
            <span style={{color: C.ink}}>Tuwunel · Element Web</span>
          </div>
        </Reveal>
      </div>

      <div
        style={{
          position: 'absolute',
          left: 120,
          top: 900,
          fontFamily: MONO,
          fontSize: 9,
          letterSpacing: '0.14em',
          color: C.muted,
          opacity: interpolate(frame, [96, 112], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}),
        }}
      >
        HACKATHON AWS × SEA · 4 DIC 2026 · UC3M
      </div>
    </AbsoluteFill>
  );
};
