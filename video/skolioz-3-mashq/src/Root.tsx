import React from 'react';
import { Composition } from 'remotion';
import { Main, FPS, TOTAL } from './Main';
import { PoseTest } from './PoseTest';
export const Root: React.FC = () => (<>
  <Composition id="Skolioz" component={Main} defaultProps={{ music: true }} width={1080} height={1920} fps={FPS} durationInFrames={TOTAL} />
  <Composition id="PoseTest" component={PoseTest} width={1080} height={1920} fps={30} durationInFrames={12} />
</>);
