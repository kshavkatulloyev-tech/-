import * as THREE from 'three';
import { Pose, Solved, solve, translate, jointPos, quat, mix, clamp, IDX, BONES } from './rig';
const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const lerpDir = (a: THREE.Vector3, b: THREE.Vector3, t: number) => { // сферик ўтиш
  const A = a.clone().normalize(), q = new THREE.Quaternion().setFromUnitVectors(A, b.clone().normalize());
  return A.applyQuaternion(new THREE.Quaternion().slerp(q, clamp(t)));
};
const armsDown = (sp = 0.13) => ({
  'upperarm01.L': [v(sp, -1, -0.02)], 'lowerarm01.L': [v(sp * 0.7, -1, 0.16)], 'wrist.L': [v(0, -1, 0.15), 0, v(-1, 0, 0)],
  'upperarm01.R': [v(-sp, -1, -0.02)], 'lowerarm01.R': [v(-sp * 0.7, -1, 0.16)], 'wrist.R': [v(0, -1, 0.15), 0, v(1, 0, 0)],
}) as Pose['aim'];
const legsDown = { 'upperleg01.L': [v(0.03, -1, 0)], 'lowerleg01.L': [v(0.01, -1, -0.02)], 'foot.L': [v(0.08, -0.5, 1)], 'upperleg01.R': [v(-0.03, -1, 0)], 'lowerleg01.R': [v(-0.01, -1, -0.02)], 'foot.R': [v(-0.08, -0.5, 1)] } as Pose['aim'];

/** Тик туриш. t: 0 = букчайган, 1 = чўзилган */
export const stand = (t: number, curve: number): Solved => solve({
  root: quat(0, 0, 0), curve, stretch: mix(-0.012, 0.04, t),
  local: { spine03: [mix(3, 0, t), 0, 0], spine02: [mix(4, -1, t), 0, 0], spine01: [mix(7, -3, t), 0, 0], neck01: [mix(6, 0, t), 0, 0], neck02: [mix(4, -2, t), 0, 0], head: [mix(-9, 4, t), 0, 0] },
  aim: { ...armsDown(mix(0.1, 0.16, t)), ...legsDown },
});

/** Тўрт оёқлаш. r: ўнг қўл + чап оёқ, l: чап қўл + ўнг оёқ (0..1) */
export const birdDog = (r: number, l: number, curve: number): Solved => {
  const down = v(0, -1, 0.0), fwd = v(0, 0.16, 1), aim: Pose['aim'] = {};
  const arm = (s: 'L' | 'R', e: number) => {
    const k = s === 'L' ? 1 : -1;
    aim![`upperarm01.${s}`] = [lerpDir(down, fwd.clone().setX(k * 0.12), e)]; aim![`lowerarm01.${s}`] = [lerpDir(down, fwd.clone().setX(k * 0.02), Math.min(1, e * 1.08))];
    aim![`wrist.${s}`] = [lerpDir(v(k * 0.1, -0.1, 1), v(0, 0.1, 1), e), 0, v(0, -1, 0)];
  };
  const leg = (s: 'L' | 'R', e: number) => {
    aim![`upperleg01.${s}`] = [lerpDir(v(0, -1, 0.02), v(0, 0.06, -1), e)]; aim![`lowerleg01.${s}`] = [lerpDir(v(0, -0.07, -1), v(0, 0.05, -1), e)];
    aim![`foot.${s}`] = [lerpDir(v(0, -0.25, -1), v(0, -1, -0.35), e)];
  };
  arm('R', r); arm('L', l); leg('L', r); leg('R', l);
  return solve({ root: quat(84, 0, 0), curve, aim, stretch: 0.01, local: { spine03: [-1, 0, 0], neck02: [-4, 0, 0], head: [-12, 0, 0] } });
};

/** Ён планка (ўнг тирсакда). t: 0 = тос полда, 1 = тана тўғри чизиқда. Елка ушлаб турилади. */
export const sidePlank = (t: number, curve: number): Solved => {
  const th = mix(9, 17.5, t), bend = mix(-34, 0, t);
  const a = (deg: number) => v(Math.cos((deg * Math.PI) / 180), Math.sin((deg * Math.PI) / 180), 0);
  const basis = (deg: number) => { const up = a(deg), f = v(0, 0, -1), x = up.clone().cross(f).normalize(); return new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, up, f)); };
  let top = a(180 + th); // юқори қўл сон устида
  const mkp = (g: number): Solved => solve({
    root: basis(th), curve, stretch: 0.015,
    local: { spine05: [0, 0, bend * 0.25], spine04: [0, 0, bend * 0.25], spine03: [0, 0, bend * 0.25], spine02: [0, 0, bend * 0.25], 'clavicle.R': [0, 0, 0], neck02: [0, 0, -bend * 0.3], head: [0, 0, -bend * 0.4] },
    aim: {
      'upperarm01.R': [v(0, -1, 0.0)], 'lowerarm01.R': [v(0.12, -0.05, -1)], 'wrist.R': [v(0.1, -0.05, -1), 0, v(0, -1, 0)],
      'upperarm01.L': [top.clone().add(v(0, 0.14, 0.05))], 'lowerarm01.L': [top.clone().add(v(0, -0.1, -0.1))], 'wrist.L': [top, 0, v(0, -1, 0)],
      'upperleg01.R': [a(180 + g)], 'lowerleg01.R': [a(180 + g)], 'foot.R': [v(-0.35, -0.1, -1)],
      'upperleg01.L': [a(180 + g + 5.5)], 'lowerleg01.L': [a(180 + g + 4)], 'foot.L': [v(-0.35, -0.02, -1)],
    },
  });
  // тирсак полда, тўпиқ полда: оёқ бурчагини топамиз
  { const q = mkp(5); top = jointPos(q, 'upperleg01.L').clone().add(v(-0.06, 0.09, 0)).sub(jointPos(q, 'upperarm01.L')).normalize(); }
  let lo = -25, hi = 45, s = mkp(0);
  for (let i = 0; i < 22; i++) {
    const g = (lo + hi) / 2; s = mkp(g); const base = jointPos(s, 'lowerarm01.R').y - 0.045, an = jointPos(s, 'foot.R').y - 0.045 - base;
    if (an > 0) lo = g; else hi = g;
  }
  const e = jointPos(s, 'lowerarm01.R'); translate(s, v(0.52 - e.x, 0.045 - e.y, 0 - e.z));
  return s;
};
export { IDX, BONES };
