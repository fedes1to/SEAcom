import {Easing, interpolate, spring, useCurrentFrame} from 'remotion';
import {VIDEO} from './theme';

/** Progreso 0→1 con spring suave y sin rebote. */
export const useSpringIn = (start: number, durationInFrames = 22): number => {
  const frame = useCurrentFrame();
  return spring({
    frame: frame - start,
    fps: VIDEO.fps,
    config: {damping: 200, mass: 0.6, stiffness: 120},
    durationInFrames,
  });
};

/** Progreso lineal recortado entre dos frames. */
export const progress = (
  frame: number,
  start: number,
  end: number,
  easing: (t: number) => number = Easing.inOut(Easing.quad),
): number =>
  interpolate(frame, [start, end], [0, 1], {
    extrapolateLeft: 'clamp', extrapolateRight: 'clamp',
    easing,
  });

/** Opacidad de escena: fundido de entrada y salida sobre papel blanco. */
export const useSceneOpacity = (duration: number, fadeIn = 10, fadeOut = 12): number => {
  const frame = useCurrentFrame();
  return interpolate(
    frame,
    [0, fadeIn, duration - fadeOut, duration - 1],
    [0, 1, 1, 0],
    {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.quad)},
  );
};

export const formatTimecode = (
  frame: number,
  fps = VIDEO.fps,
  total = VIDEO.durationInFrames,
): string => {
  const fmt = (seconds: number) => {
    const m = Math.floor(seconds / 60);
    const s = Math.floor(seconds % 60);
    return `${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`;
  };
  return `${fmt(frame / fps)} / ${fmt(total / fps)}`;
};
