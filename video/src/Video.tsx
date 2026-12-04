import React from 'react';
import {AbsoluteFill, Sequence} from 'remotion';
import {C, SCENES} from './theme';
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
      </AbsoluteFill>
    </FontGate>
  );
};
