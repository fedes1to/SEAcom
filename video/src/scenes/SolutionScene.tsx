import React from 'react';
import {
  AbsoluteFill,
  Easing,
  interpolate,
  interpolateColors,
  useCurrentFrame,
} from 'remotion';
import {C, CLUBS, Club, MONO, NOTICE, SANS, TRANSVERSAL, sceneDuration} from '../theme';
import {progress, useSceneOpacity, useSpringIn} from '../lib';
import {CheckMark} from '../components/CheckMark';
import {Reveal} from '../components/Reveal';
import {SectionHeader} from '../components/SectionHeader';

const PANEL = {left: 120, top: 250, width: 680, height: 680};
const CARD = {left: 900, top: 290, width: 438, height: 196, gapX: 24, gapY: 20};
const SEND = 200;

const selectedAt = (index: number) => 116 + index * 5;
const deliveredAt = (index: number) => SEND + 6 + index * 18;
const ALL_DELIVERED = deliveredAt(CLUBS.length - 1) + 8;

const ClubChip: React.FC<{club: Club; index: number}> = ({club, index}) => {
  const frame = useCurrentFrame();
  const at = selectedAt(index);
  const on = frame >= at;
  const check = progress(frame, at, at + 9, Easing.out(Easing.quad));

  return (
    <div
      style={{
        height: 44,
        border: `1px solid ${on ? C.orange : C.line}`,
        backgroundColor: on ? C.tint : C.paper,
        display: 'flex',
        alignItems: 'center',
        gap: 9,
        padding: '0 11px',
      }}
    >
      <CheckMark progress={check} size={14} color={C.orange} stroke={C.ink} />
      <span
        style={{
          fontFamily: SANS,
          fontSize: 12.5,
          fontWeight: 500,
          color: on ? C.ink : C.muted,
          whiteSpace: 'nowrap',
        }}
      >
        {club.name}
      </span>
      <span
        style={{
          marginLeft: 'auto',
          fontFamily: MONO,
          fontSize: 8,
          letterSpacing: '0.08em',
          color: C.muted,
        }}
      >
        {club.short}
      </span>
    </div>
  );
};

const RoomCard: React.FC<{club: Club; index: number}> = ({club, index}) => {
  const frame = useCurrentFrame();
  const at = deliveredAt(index);
  const content = useSpringIn(at + 2, 16);
  const check = progress(frame, at + 3, at + 12, Easing.out(Easing.quad));
  const border = interpolateColors(
    frame,
    [at, at + 3],
    [C.line, C.orange],
  );
  const flash =
    frame < at
      ? 0
      : interpolate(frame, [at, at + 26], [0.1, 0], {
          extrapolateLeft: 'clamp',
          extrapolateRight: 'clamp',
          easing: Easing.out(Easing.quad),
        });
  const delivered = frame >= at + 8;

  return (
    <div
      style={{
        width: CARD.width,
        height: CARD.height,
        border: `1px solid ${border}`,
        display: 'flex',
        flexDirection: 'column',
        position: 'relative',
      }}
    >
      <div
        style={{
          height: 42,
          borderBottom: `1px solid ${C.line}`,
          padding: '0 14px',
          display: 'flex',
          alignItems: 'center',
          gap: 9,
          backgroundColor: C.paper,
        }}
      >
        <div
          style={{
            width: 22,
            height: 22,
            border: `1px solid ${C.ink}`,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            fontFamily: MONO,
            fontSize: 7.5,
            color: C.ink,
          }}
        >
          {club.short}
        </div>
        <span style={{fontFamily: SANS, fontSize: 12.5, fontWeight: 600, color: C.ink}}>
          {club.name}
        </span>
        <span
          style={{
            marginLeft: 'auto',
            fontFamily: MONO,
            fontSize: 8,
            letterSpacing: '0.1em',
            color: C.muted,
          }}
        >
          ROOM · MATRIX
        </span>
      </div>

      <div
        style={{
          flex: 1,
          padding: '12px 14px 0',
          backgroundColor: `rgba(255,153,0,${flash})`,
          overflow: 'hidden',
        }}
      >
        {delivered ? (
          <div
            style={{
              opacity: content,
              transform: `translateY(${(1 - content) * 8}px)`,
            }}
          >
            <div
              style={{
                fontFamily: SANS,
                fontSize: 13,
                fontWeight: 600,
                color: C.ink,
                letterSpacing: '-0.01em',
              }}
            >
              {NOTICE.title}
            </div>
            <div
              style={{
                marginTop: 3,
                fontFamily: SANS,
                fontSize: 11.5,
                lineHeight: 1.45,
                color: C.muted,
              }}
            >
              {NOTICE.body}
            </div>
            <div
              style={{
                marginTop: 6,
                fontFamily: MONO,
                fontSize: 8,
                letterSpacing: '0.06em',
                color: C.muted,
              }}
            >
              — SEA Hub
            </div>
          </div>
        ) : (
          <div
            style={{
              height: '100%',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontFamily: MONO,
              fontSize: 8.5,
              letterSpacing: '0.14em',
              color: C.line,
            }}
          >
            ESPERANDO AVISO
          </div>
        )}
      </div>

      <div
        style={{
          height: 38,
          padding: '0 14px',
          display: 'flex',
          alignItems: 'center',
          gap: 8,
          backgroundColor: C.paper,
          borderTop: `1px solid ${C.line}`,
        }}
      >
        <span
          style={{
            fontFamily: MONO,
            fontSize: 8.5,
            letterSpacing: '0.12em',
            color:
              frame >= at + 8 ? C.ink : frame >= at ? C.orange : C.muted,
          }}
        >
          {frame >= at + 8 ? 'ENTREGADO' : frame >= at ? 'ENTREGANDO' : 'SIN ENTREGAR'}
        </span>
        <span
          style={{
            marginLeft: 'auto',
            fontFamily: MONO,
            fontSize: 8.5,
            color: C.muted,
          }}
        >
          {frame >= at ? `18:31:${String(5 + index).padStart(2, '0')}` : '—'}
        </span>
        <CheckMark
          progress={frame >= at ? check : 0}
          size={21}
          color={C.orange}
          stroke={C.ink}
        />
      </div>
    </div>
  );
};

export const SolutionScene: React.FC = () => {
  const opacity = useSceneOpacity(sceneDuration('solution'), 10, 12);
  const frame = useCurrentFrame();

  const typed = Math.floor(
    interpolate(frame, [62, 140], [0, NOTICE.body.length], {
      extrapolateLeft: 'clamp', extrapolateRight: 'clamp',
      easing: Easing.linear,
    }),
  );
  const typing = frame >= 62 && frame < 140;
  const caretOn = typing || Math.floor(frame / 9) % 2 === 0;
  const sent = frame >= SEND;
  const allDelivered = frame >= ALL_DELIVERED;
  const selectedCount = CLUBS.filter((_, i) => frame >= selectedAt(i)).length;
  const publishProgress = interpolate(frame, [SEND, ALL_DELIVERED], [0, 1], {
    extrapolateLeft: 'clamp', extrapolateRight: 'clamp',
    easing: Easing.out(Easing.quad),
  });

  return (
    <AbsoluteFill style={{opacity, fontFamily: SANS}}>
      <SectionHeader
        kicker="02 / La solución"
        title="Publicas una vez. Llega a todos."
        titleSize={58}
        start={4}
        annotation="6 rooms de Matrix · 1 solo panel"
      />

      {/* ---------- Panel de avisos ---------- */}
      <Reveal
        start={14}
        y={30}
        duration={26}
        style={{
          position: 'absolute',
          left: PANEL.left,
          top: PANEL.top,
          width: PANEL.width,
          height: PANEL.height,
          border: `1px solid ${C.ink}`,
          backgroundColor: C.paper,
        }}
      >
        <div
          style={{
            height: 44,
            backgroundColor: C.ink,
            color: '#fff',
            display: 'flex',
            alignItems: 'center',
            padding: '0 18px',
            fontFamily: MONO,
            fontSize: 9,
            letterSpacing: '0.16em',
          }}
        >
          PANEL DE AVISOS
          <span
            style={{
              marginLeft: 'auto',
              display: 'inline-flex',
              alignItems: 'center',
              gap: 7,
              color: 'rgba(255,255,255,0.72)',
            }}
          >
            <span style={{width: 6, height: 6, backgroundColor: C.orange}} />
            SEA · HUB
          </span>
        </div>

        <div style={{padding: '20px 24px 0'}}>
          <div
            style={{
              display: 'flex',
              justifyContent: 'space-between',
              fontFamily: MONO,
              fontSize: 9,
              letterSpacing: '0.14em',
              color: C.muted,
              textTransform: 'uppercase',
            }}
          >
            <span>Aviso</span>
            <span>Nuevo</span>
          </div>

          <div
            style={{
              marginTop: 8,
              height: 214,
              border: `1px solid ${C.line}`,
              padding: '12px 14px',
              overflow: 'hidden',
            }}
          >
            <div
              style={{
                fontFamily: SANS,
                fontSize: 18,
                fontWeight: 600,
                color: C.ink,
                letterSpacing: '-0.015em',
                opacity: interpolate(frame, [44, 58], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}),
              }}
            >
              {NOTICE.title}
            </div>
            <div
              style={{
                marginTop: 8,
                fontFamily: SANS,
                fontSize: 14.5,
                lineHeight: 1.55,
                color: C.ink,
                whiteSpace: 'pre-wrap',
              }}
            >
              {NOTICE.body.slice(0, typed)}
              {frame >= 44 && frame < 158 ? (
                <span
                  style={{
                    display: 'inline-block',
                    width: 7,
                    height: 15,
                    marginLeft: 2,
                    transform: 'translateY(2px)',
                    backgroundColor: C.sea,
                    opacity: caretOn ? 1 : 0,
                  }}
                />
              ) : null}
            </div>
          </div>

          <div
            style={{
              marginTop: 18,
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'baseline',
              fontFamily: MONO,
              fontSize: 9,
              letterSpacing: '0.14em',
              color: C.muted,
              textTransform: 'uppercase',
            }}
          >
            <span>Rooms</span>
            <span style={{color: C.ink}}>
              {selectedCount}/6 clubs
              {frame >= selectedAt(6) ? ' + transversal' : ''}
            </span>
          </div>

          <div
            style={{
              display: 'grid',
              gridTemplateColumns: '312px 312px',
              gap: 8,
              marginTop: 9,
            }}
          >
            {CLUBS.map((club, i) => (
              <ClubChip key={club.id} club={club} index={i} />
            ))}
          </div>

          <div style={{marginTop: 8}}>
            <ClubChip club={TRANSVERSAL} index={6} />
          </div>

          <div
            style={{
              marginTop: 20,
              display: 'flex',
              alignItems: 'center',
              gap: 18,
            }}
          >
            <div
              style={{
                fontFamily: MONO,
                fontSize: 8.5,
                lineHeight: 1.8,
                letterSpacing: '0.08em',
                textTransform: 'uppercase',
                color: C.muted,
              }}
            >
              Acuse de entrega room a room
              <br />
              <span style={{color: C.ink}}>Tuwunel · Element Web</span>
            </div>

            <div
              style={{
                marginLeft: 'auto',
                width: 246,
                height: 46,
                backgroundColor: sent && !allDelivered ? C.sea : C.ink,
                color: '#fff',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                gap: 9,
                fontFamily: MONO,
                fontSize: 9.5,
                letterSpacing: '0.14em',
                position: 'relative',
                overflow: 'hidden',
                transform: `scale(${
                  frame >= SEND - 8 && frame < SEND - 3 ? 0.97 : 1
                })`,
              }}
            >
              {allDelivered ? 'PUBLICADO' : sent ? 'PUBLICANDO' : 'PUBLICAR AVISO'}
              <span style={{fontSize: 12}}>{allDelivered ? '✓' : '→'}</span>
              {sent ? (
                <div
                  style={{
                    position: 'absolute',
                    left: 0,
                    bottom: 0,
                    height: 2,
                    width: `${publishProgress * 100}%`,
                    backgroundColor: C.orange,
                  }}
                />
              ) : null}
            </div>
          </div>
        </div>
      </Reveal>

      {/* ---------- Contador ---------- */}
      <Reveal
        start={16}
        y={14}
        duration={20}
        style={{
          position: 'absolute',
          left: CARD.left,
          top: 236,
          width: CARD.width * 2 + CARD.gapX,
          display: 'flex',
          alignItems: 'baseline',
          fontFamily: MONO,
          textTransform: 'uppercase',
        }}
      >
        <span
          style={{
            fontSize: 9,
            letterSpacing: '0.16em',
            color: C.muted,
          }}
        >
          Rooms de Matrix
        </span>
        <span
          style={{
            marginLeft: 'auto',
            display: 'inline-flex',
            alignItems: 'baseline',
            gap: 8,
          }}
        >
          <span style={{fontSize: 9, letterSpacing: '0.14em', color: C.muted}}>
            Entregados
          </span>
          <span style={{fontSize: 24, color: C.ink, letterSpacing: '-0.02em'}}>
            {CLUBS.filter((_, i) => frame >= deliveredAt(i) + 8).length}
            <span style={{color: C.muted}}>/6</span>
          </span>
          {allDelivered ? (
            <span
              style={{
                fontSize: 8,
                letterSpacing: '0.12em',
                color: C.ink,
                border: `1px solid ${C.orange}`,
                backgroundColor: C.tint,
                padding: '3px 6px',
                marginLeft: 6,
              }}
            >
              acuse completo
            </span>
          ) : null}
        </span>
      </Reveal>

      <div
        style={{
          position: 'absolute',
          left: CARD.left,
          top: CARD.top,
          width: CARD.width * 2 + CARD.gapX,
          display: 'grid',
          gridTemplateColumns: `${CARD.width}px ${CARD.width}px`,
          gap: `${CARD.gapY}px ${CARD.gapX}px`,
        }}
      >
        {CLUBS.map((club, i) => (
          <RoomCard key={club.id} club={club} index={i} />
        ))}
      </div>
    </AbsoluteFill>
  );
};
