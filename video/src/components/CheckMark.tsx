import React from 'react';
import {C} from '../theme';

type Props = {
  progress: number;
  size?: number;
  color?: string;
  stroke?: string;
  style?: React.CSSProperties;
};

/** Check cuadrado que se enciende en naranja AWS. */
export const CheckMark: React.FC<Props> = ({
  progress,
  size = 22,
  color = C.orange,
  stroke = C.ink,
  style,
}) => {
  const p = Math.min(1, Math.max(0, progress));
  const scale = 0.86 + p * 0.14;
  return (
    <div
      style={{
        width: size,
        height: size,
        flex: '0 0 auto',
        border: `1px solid ${p > 0.02 ? color : C.ink}`,
        backgroundColor: p > 0.02 ? color : 'transparent',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        transform: `scale(${scale})`,
        ...style,
      }}
    >
      <svg
        width={size * 0.7}
        height={size * 0.7}
        viewBox="0 0 20 20"
        fill="none"
        style={{opacity: p}}
      >
        <path
          d="M3.6 10.4 L7.7 14.4 L16.4 4.9"
          stroke={stroke}
          strokeWidth={2.4}
          strokeLinecap="square"
          strokeLinejoin="miter"
          strokeDasharray={22}
          strokeDashoffset={22 * (1 - p)}
        />
      </svg>
    </div>
  );
};
