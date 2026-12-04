import React from 'react';
import {C, MONO} from '../theme';
import {Reveal} from './Reveal';

type Props = {
  kicker: string;
  title: React.ReactNode;
  start?: number;
  titleSize?: number;
  annotation?: React.ReactNode;
  style?: React.CSSProperties;
};

/** Cabecera de escena: etiqueta mono + titular. */
export const SectionHeader: React.FC<Props> = ({
  kicker,
  title,
  start = 8,
  titleSize = 62,
  annotation,
  style,
}) => {
  return (
    <div style={{position: 'absolute', left: 120, right: 120, top: 128, ...style}}>
      <Reveal start={start} y={12} duration={20}>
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
          {kicker}
        </div>
      </Reveal>

      <Reveal start={start + 6} y={30} duration={26}>
        <div
          style={{
            marginTop: 18,
            fontFamily: MONO,
            fontWeight: 500,
            fontSize: titleSize,
            lineHeight: 1.02,
            letterSpacing: '-0.05em',
            color: C.ink,
            whiteSpace: 'pre-line',
          }}
        >
          {title}
        </div>
      </Reveal>

      {annotation ? (
        <Reveal
          start={start + 20}
          y={10}
          duration={22}
          style={{
            position: 'absolute',
            right: 0,
            bottom: 6,
            fontFamily: MONO,
            fontSize: 11,
            letterSpacing: '0.1em',
            textTransform: 'uppercase',
            color: C.muted,
            textAlign: 'right',
          }}
        >
          {annotation}
        </Reveal>
      ) : null}
    </div>
  );
};
