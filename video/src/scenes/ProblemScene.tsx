import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame} from 'remotion';
import {C, MONO, SANS, sceneDuration} from '../theme';
import {useSceneOpacity, useSpringIn} from '../lib';
import {Reveal} from '../components/Reveal';
import {SectionHeader} from '../components/SectionHeader';

type Chat = {
  club: string;
  short: string;
  time: string;
  unread: number;
  messages: [string, string];
  unanswered: boolean;
};

const CHATS: Chat[] = [
  {
    club: 'Emprendimiento',
    short: 'EMP',
    time: '18:02',
    unread: 17,
    messages: ['¿La fiesta es el viernes o el sábado?', 'Nadie me ha dicho nada.'],
    unanswered: true,
  },
  {
    club: 'Finanzas',
    short: 'FIN',
    time: '18:04',
    unread: 9,
    messages: ['¿A las 21:00 o a las 22:00?', 'En el otro grupo pone 21:00.'],
    unanswered: true,
  },
  {
    club: 'Marketing',
    short: 'MKT',
    time: '18:05',
    unread: 12,
    messages: ['¿Sala 3 o aula 0.A.07?', 'En el cartel pone otra cosa.'],
    unanswered: true,
  },
  {
    club: 'Tecnología',
    short: 'TEC',
    time: '18:07',
    unread: 3,
    messages: ['Sala 3, 21:00. Confirmado.', 'Vale, pero ¿y la bebida?'],
    unanswered: false,
  },
  {
    club: 'Sostenibilidad',
    short: 'SOS',
    time: '18:09',
    unread: 21,
    messages: ['Yo había entendido el jueves.', '¿Alguien tiene el mensaje original?'],
    unanswered: true,
  },
  {
    club: 'Derecho',
    short: 'DER',
    time: '18:11',
    unread: 6,
    messages: ['¿Cuál es el cartel bueno?', 'Me han llegado tres versiones.'],
    unanswered: true,
  },
];

const ChatCard: React.FC<{chat: Chat; index: number; overlayAt: number}> = ({
  chat,
  index,
  overlayAt,
}) => {
  const start = 12 + index * 8;
  const p = useSpringIn(start, 24);
  const frame = useCurrentFrame();
  const dim = interpolate(frame, [overlayAt, overlayAt + 14], [1, 0.28], {
    extrapolateLeft: 'clamp', extrapolateRight: 'clamp',
  });

  return (
    <div
      style={{
        width: 540,
        height: 238,
        border: `1px solid ${C.line}`,
        backgroundColor: C.paper,
        display: 'flex',
        flexDirection: 'column',
        opacity: p * dim,
        transform: `translateY(${(1 - p) * 30}px)`,
      }}
    >
      <div
        style={{
          height: 44,
          padding: '0 16px',
          borderBottom: `1px solid ${C.line}`,
          display: 'flex',
          alignItems: 'center',
          gap: 10,
        }}
      >
        <div
          style={{
            width: 26,
            height: 26,
            border: `1px solid ${C.ink}`,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            fontFamily: MONO,
            fontSize: 8,
            letterSpacing: '0.04em',
            color: C.ink,
          }}
        >
          {chat.short}
        </div>
        <span
          style={{
            fontFamily: SANS,
            fontSize: 13,
            fontWeight: 600,
            color: C.ink,
          }}
        >
          {chat.club}
        </span>
        <span
          style={{
            marginLeft: 'auto',
            fontFamily: MONO,
            fontSize: 9,
            color: C.muted,
          }}
        >
          {chat.time}
        </span>
        <div
          style={{
            minWidth: 19,
            height: 19,
            padding: '0 4px',
            backgroundColor: chat.unanswered ? C.sea : C.ink,
            color: '#fff',
            fontFamily: MONO,
            fontSize: 9,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
          }}
        >
          {chat.unread}
        </div>
      </div>

      <div
        style={{
          padding: '13px 16px 0',
          display: 'flex',
          flexDirection: 'column',
          gap: 7,
          flex: 1,
        }}
      >
        <div
          style={{
            backgroundColor: C.faint,
            padding: '9px 11px',
            fontFamily: SANS,
            fontSize: 13.5,
            lineHeight: 1.4,
            color: C.ink,
          }}
        >
          {chat.messages[0]}
        </div>
        <div
          style={{
            backgroundColor: C.faint,
            padding: '9px 11px',
            fontFamily: SANS,
            fontSize: 13.5,
            lineHeight: 1.4,
            color: C.muted,
          }}
        >
          {chat.messages[1]}
        </div>
      </div>

      <div
        style={{
          height: 31,
          padding: '0 16px',
          display: 'flex',
          alignItems: 'center',
          fontFamily: MONO,
          fontSize: 8.5,
          letterSpacing: '0.08em',
          textTransform: 'uppercase',
          color: C.muted,
        }}
      >
        visto por {7 + chat.unread}
        {chat.unanswered ? (
          <span style={{marginLeft: 'auto', color: C.sea}}>sin respuesta</span>
        ) : (
          <span style={{marginLeft: 'auto', color: C.muted}}>3 versiones</span>
        )}
      </div>
    </div>
  );
};

export const ProblemScene: React.FC = () => {
  const opacity = useSceneOpacity(sceneDuration('problem'), 10, 12);
  const frame = useCurrentFrame();
  const overlayAt = 150;
  const overlay = interpolate(frame, [overlayAt, overlayAt + 16], [0, 1], {
    extrapolateLeft: 'clamp', extrapolateRight: 'clamp',
  });

  return (
    <AbsoluteFill style={{opacity, fontFamily: SANS}}>
      <SectionHeader
        kicker="01 / El problema"
        title="Seis grupos. Seis versiones."
        titleSize={60}
        start={6}
        annotation="6 chats · 47 mensajes · 0 certezas"
      />

      <div
        style={{
          position: 'absolute',
          left: 120,
          top: 300,
          width: 1680,
          display: 'grid',
          gridTemplateColumns: 'repeat(3, 540px)',
          gap: '22px 30px',
        }}
      >
        {CHATS.map((chat, i) => (
          <ChatCard key={chat.club} chat={chat} index={i} overlayAt={overlayAt} />
        ))}
      </div>

      <div
        style={{
          position: 'absolute',
          left: 0,
          right: 0,
          top: 88,
          bottom: 76,
          backgroundColor: `rgba(255,255,255,${0.88 * overlay})`,
          zIndex: 10,
        }}
      />

      <div
        style={{
          position: 'absolute',
          left: 120,
          top: 350,
          zIndex: 20,
          opacity: overlay,
          transform: `translateY(${(1 - overlay) * 24}px)`,
        }}
      >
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
          El resultado
        </div>

        <div
          style={{
            marginTop: 26,
            fontFamily: MONO,
            fontSize: 104,
            fontWeight: 500,
            lineHeight: 0.98,
            letterSpacing: '-0.06em',
            color: C.ink,
          }}
        >
          ¿Quién dijo qué?
        </div>

        <div
          style={{
            width: 620,
            height: 1,
            backgroundColor: C.line,
            marginTop: 42,
          }}
        />

        <div
          style={{
            marginTop: 24,
            fontSize: 24,
            lineHeight: 1.5,
            color: C.muted,
            letterSpacing: '-0.01em',
          }}
        >
          La versión buena no está en ningún sitio.
        </div>
      </div>

      <div
        style={{
          position: 'absolute',
          left: 120,
          right: 120,
          top: 812,
          paddingTop: 16,
          borderTop: `1px solid ${C.line}`,
          display: 'flex',
          alignItems: 'baseline',
          zIndex: 20,
          opacity: overlay,
          fontFamily: MONO,
          fontSize: 9,
          letterSpacing: '0.15em',
          textTransform: 'uppercase',
          color: C.muted,
        }}
      >
        <span>Mismo aviso · seis hilos distintos</span>
        <span style={{marginLeft: 'auto', color: C.sea}}>
          47 mensajes · 6 grupos · 0 fuente de verdad
        </span>
      </div>

    </AbsoluteFill>
  );
};
