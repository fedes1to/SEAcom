import React from 'react';
import {
  AbsoluteFill,
  Audio,
  Easing,
  interpolate,
  Sequence,
  staticFile,
  useCurrentFrame,
} from 'remotion';
import {C, SCENES, VIDEO} from './theme';
import {GridLines, Bars} from './components/Chrome';
import {FontGate} from './components/Fonts';
import {HookScene} from './scenes/HookScene';
import {ProblemScene} from './scenes/ProblemScene';
import {SolutionScene} from './scenes/SolutionScene';
import {MatrixScene} from './scenes/MatrixScene';
import {OutroScene} from './scenes/OutroScene';

const BY_ID: Record<string, React.FC> = {
  hook: HookScene,
  problem: ProblemScene,
  solution: SolutionScene,
  matrix: MatrixScene,
  outro: OutroScene,
};

/** Fade de 1,5 s al entrar y 2 s al salir; la cama no debe notarse al cortar. */
const FADE_IN_FRAMES = Math.round(1.5 * VIDEO.fps);
const FADE_OUT_FRAMES = Math.round(2 * VIDEO.fps);

const Soundtrack: React.FC = () => {
  const frame = useCurrentFrame();
  const volume = interpolate(
    frame,
    [
      0,
      FADE_IN_FRAMES,
      VIDEO.durationInFrames - FADE_OUT_FRAMES,
      VIDEO.durationInFrames - 1,
    ],
    [0, 1, 1, 0],
    {
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
      easing: Easing.inOut(Easing.quad),
    },
  );

  return <Audio src={staticFile('music.wav')} volume={volume} />;
};

/** Composición principal: retícula + escenas + barras fijas. */
export const SeaHubVideo: React.FC = () => {
  return (
    <FontGate>
      <AbsoluteFill style={{backgroundColor: C.paper, color: C.ink}}>
        <GridLines />
        {SCENES.map((scene) => {
          const Scene = BY_ID[scene.id];
          return (
            <Sequence
              key={scene.id}
              from={scene.from}
              durationInFrames={scene.duration}
              name={scene.label}
            >
              <Scene />
            </Sequence>
          );
        })}
        <Bars />
        <Soundtrack />
      </AbsoluteFill>
    </FontGate>
  );
};
