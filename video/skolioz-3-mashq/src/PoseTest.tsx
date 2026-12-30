import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { ThreeCanvas } from '@remotion/three';
import { Figure, Look } from './Figure';
import { stand, birdDog, sidePlank } from './poses';
export const PoseTest: React.FC = () => {
  const f = useCurrentFrame();
  const S = [() => stand(0, 1), () => stand(1, .25), () => stand(0, .5), () => stand(1, .2), () => birdDog(0, 0, .3), () => birdDog(1, 0, .3), () => birdDog(1, 0, .3), () => birdDog(0, 1, .3), () => sidePlank(0, .3), () => sidePlank(1, .3), () => sidePlank(1, .3), () => sidePlank(1, .3)][f]();
  const az = [180, 180, 70, 150, 60, 60, 130, 90, 25, 25, 0, 150][f], ty = [1.3, 1.3, .85, .85, .5, .5, .5, .5, .35, .35, .35, .35][f], d = [2.2, 2.2, 5, 5, 4.6, 4.6, 4.6, 5, 5.9, 5.9, 6.2, 5.9][f];
  const look: Look = { solved: S, snap: f < 8, glow: f < 4 ? [f % 2, 0, 0, 0] : f < 8 ? [.4, 1, 0, 0] : [0, 0, 0, 1], glowColor: '#2fe37c', good: f % 2, scanY: 9, scanOn: 0, bodyAlpha: 1, ribs: 1, shorts: 1, axis: f < 2 ? 1 : 0, wall: f === 2 || f === 3 ? 1 : 0, t: 0, arrow: f === 3 ? 1 : 0, cam: { az, el: 10, dist: d, target: [0, ty, f >= 4 && f < 8 ? .1 : 0], fov: 32, shiftY: 0 } };
  return <AbsoluteFill style={{ background: 'radial-gradient(circle at 50% 45%, #12306a, #050d20 70%)' }}><ThreeCanvas width={1080} height={1920}><Figure look={look} /></ThreeCanvas></AbsoluteFill>;
};
