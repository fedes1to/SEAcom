import React from 'react';
import {Composition} from 'remotion';
import {SeaHubVideo} from './Video';
import {VIDEO} from './theme';

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="SeaHub"
      component={SeaHubVideo}
      durationInFrames={VIDEO.durationInFrames}
      fps={VIDEO.fps}
      width={VIDEO.width}
      height={VIDEO.height}
    />
  );
};
