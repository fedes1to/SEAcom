import React, {CSSProperties, ReactNode} from 'react';
import {Easing, interpolate, useCurrentFrame} from 'remotion';
import {useSpringIn} from '../lib';

type RevealProps = {
  children: ReactNode;
  start: number;
  duration?: number;
  y?: number;
  x?: number;
  style?: CSSProperties;
};

/** Entrada sobria: fundido + desplazamiento corto. */
export const Reveal: React.FC<RevealProps> = ({
  children,
  start,
  duration = 22,
  y = 26,
  x = 0,
  style,
}) => {
  const p = useSpringIn(start, duration);
  return (
    <div
      style={{
        ...style,
        opacity: p,
        transform: `translate3d(${(1 - p) * x}px, ${(1 - p) * y}px, 0)`,
      }}
    >
      {children}
    </div>
  );
};

type LineRevealProps = {
  children: ReactNode;
  start: number;
  duration?: number;
  style?: CSSProperties;
  innerStyle?: CSSProperties;
  distance?: number;
};

/** Titular que sube desde una máscara. */
export const LineReveal: React.FC<LineRevealProps> = ({
  children,
  start,
  duration = 26,
  style,
  innerStyle,
  distance = 110,
}) => {
  const p = useSpringIn(start, duration);
  return (
    <div style={{overflow: 'hidden', ...style}}>
      <div
        style={{
          ...innerStyle,
          transform: `translateY(${(1 - p) * distance}%)`,
          opacity: interpolate(p, [0, 0.35], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}),
        }}
      >
        {children}
      </div>
    </div>
  );
};

type RuleProps = {
  start: number;
  width?: number | string;
  color?: string;
  thickness?: number;
  style?: CSSProperties;
};

/** Hairline que se dibuja de izquierda a derecha. */
export const Rule: React.FC<RuleProps> = ({
  start,
  width = '100%',
  color = '#DEDEE3',
  thickness = 1,
  style,
}) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [start, start + 26], [0, 1], {
    extrapolateLeft: 'clamp', extrapolateRight: 'clamp',
    easing: Easing.out(Easing.cubic),
  });
  return (
    <div
      style={{
        width,
        height: thickness,
        backgroundColor: color,
        transform: `scaleX(${p})`,
        transformOrigin: 'left center',
        ...style,
      }}
    />
  );
};
