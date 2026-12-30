// Скелет, ҳолатлар ва тери (CPU skinning). Ҳаммаси кадрга боғлиқ, тасодиф йўқ.
import * as THREE from 'three';
import data from './body.json';

const dec = (s: string) => { const b = atob(s); const u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u; };
const f32 = (s: string) => new Float32Array(dec(s).buffer);
const V = (a: number[] | readonly number[]) => new THREE.Vector3(a[0], a[1], a[2]);
export const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const smooth = (x: number, a = 0, b = 1) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export const mix = (a: number, b: number, t: number) => a + (b - a) * t;

type M = { p: string; i: string; bi: string; bw: string; m: string; n: number };
const mk = (m: M) => ({ p: f32(m.p), i: new Uint32Array(dec(m.i).buffer), bi: dec(m.bi), bw: f32(m.bw), m: f32(m.m), n: m.n });
export const BODY = mk(data.body as M);
export const SHORTS = mk(data.shorts as M);
export const BONES = (data.bones as { n: string; p: number; h: number[]; t: number[] }[]).map((b) => ({ n: b.n, p: b.p, h: V(b.h), t: V(b.t) }));
export const IDX: Record<string, number> = {}; BONES.forEach((b, i) => (IDX[b.n] = i));
const SPINE = ['spine05', 'spine04', 'spine03', 'spine02', 'spine01', 'neck01', 'neck02', 'neck03', 'head'];
const isSpine = BONES.map((b) => SPINE.includes(b.n));
const NEXT: Record<string, string> = { upperarm01: 'lowerarm01', upperarm02: 'lowerarm01', lowerarm01: 'wrist', lowerarm02: 'wrist', upperleg01: 'lowerleg01', upperleg02: 'lowerleg01', lowerleg01: 'foot', lowerleg02: 'foot' };

export const L5 = BONES[IDX.spine05].h.y, C7 = BONES[IDX.neck01].h.y;
// Сколиоз эгрилиги (S шакли), x бўйича силжиш; amp = 1 тахминан кўргазмали эгрилик
const bump = (u: number, c: number, w: number) => Math.exp(-((u - c) ** 2) / (2 * w * w));
export const curveX = (y: number, amp: number) => {
  const u = (y - L5) / (C7 - L5);
  return amp * 0.05 * (bump(u, 0.62, 0.17) - 0.62 * bump(u, 0.14, 0.13)) * smooth(u, -0.25, 0.05) * smooth(u, 1.25, 0.95);
};

export type Pose = {
  root: THREE.Quaternion;
  local?: Record<string, [number, number, number]>; // градус, танага нисбатан
  aim?: Record<string, [THREE.Vector3, number?, THREE.Vector3?]>;   // дунё йўналиши, ўз ўқи атрофида бураш (градус)
  stretch?: number; curve?: number;
};
export type Solved = { R: THREE.Quaternion[]; P: THREE.Vector3[]; curve: number };
const D2R = Math.PI / 180;
export const quat = (x: number, y: number, z: number) => new THREE.Quaternion().setFromEuler(new THREE.Euler(x * D2R, y * D2R, z * D2R));

export const solve = (pose: Pose): Solved => {
  const R: THREE.Quaternion[] = [], P: THREE.Vector3[] = [];
  BONES.forEach((b, i) => {
    if (b.p < 0) { R.push(pose.root.clone()); P.push(b.h.clone()); return; }
    const pr = R[b.p], off = b.h.clone().sub(BONES[b.p].h);
    if (isSpine[i]) off.multiplyScalar(1 + (pose.stretch ?? 0));
    P.push(off.applyQuaternion(pr).add(P[b.p]));
    let q = pr.clone();
    const l = pose.local?.[b.n]; if (l) q.multiply(quat(...l));
    const a = pose.aim?.[b.n];
    if (a) {
      const [nm, sd] = b.n.split('.');
      const nx = NEXT[nm] ? BONES[IDX[`${NEXT[nm]}.${sd}`]].h : b.t;
      const hd = nm === 'wrist' ? data.hand[sd as 'L' | 'R'] : null;
      const rest = (hd ? V(hd.d) : nx.clone().sub(b.h)).normalize().applyQuaternion(q);
      const to = a[0].clone().normalize();
      q = new THREE.Quaternion().setFromUnitVectors(rest, to).multiply(q);
      if (hd && a[2]) { // кафт керакли томонга қарасин
        const n = V(hd.n).applyQuaternion(q), w = a[2].clone().addScaledVector(to, -a[2].dot(to)).normalize(); n.addScaledVector(to, -n.dot(to)).normalize();
        q = new THREE.Quaternion().setFromAxisAngle(to, Math.atan2(n.clone().cross(w).dot(to), n.dot(w))).multiply(q);
      }
      if (a[1]) q = new THREE.Quaternion().setFromAxisAngle(to, a[1] * D2R).multiply(q);
    }
    R.push(q);
  });
  return { R, P, curve: pose.curve ?? 0 };
};
export const translate = (s: Solved, v: THREE.Vector3) => s.P.forEach((p) => p.add(v));
export const jointPos = (s: Solved, n: string) => s.P[IDX[n]];

const spW = (m: ReturnType<typeof mk>) => { const o = new Float32Array(m.n); for (let i = 0; i < m.n; i++) for (let k = 0; k < 4; k++) if (isSpine[m.bi[i * 4 + k]] || m.bi[i * 4 + k] === 0) o[i] += m.bw[i * 4 + k]; return o; };
const SW = new Map<unknown, Float32Array>([[BODY, spW(BODY)], [SHORTS, spW(SHORTS)]]);

export const skin = (m: ReturnType<typeof mk>, s: Solved, out: Float32Array) => {
  const nb = BONES.length, A = new Float64Array(nb * 12), e = new THREE.Matrix4();
  for (let b = 0; b < nb; b++) {
    e.makeRotationFromQuaternion(s.R[b]); const q = e.elements, h = BONES[b].h, p = s.P[b];
    for (let r = 0; r < 3; r++) { A[b * 12 + r * 4] = q[r]; A[b * 12 + r * 4 + 1] = q[4 + r]; A[b * 12 + r * 4 + 2] = q[8 + r]; A[b * 12 + r * 4 + 3] = p.getComponent(r) - (q[r] * h.x + q[4 + r] * h.y + q[8 + r] * h.z); }
  }
  const sw = SW.get(m)!; let lo = 1e9;
  for (let i = 0; i < m.n; i++) {
    const y = m.p[i * 3 + 1], z = m.p[i * 3 + 2], x = m.p[i * 3] + curveX(y, s.curve) * sw[i] * 0.75;
    let X = 0, Y = 0, Z = 0;
    for (let k = 0; k < 4; k++) {
      const w = m.bw[i * 4 + k]; if (w < 1e-4) continue; const o = m.bi[i * 4 + k] * 12;
      X += w * (A[o] * x + A[o + 1] * y + A[o + 2] * z + A[o + 3]); Y += w * (A[o + 4] * x + A[o + 5] * y + A[o + 6] * z + A[o + 7]); Z += w * (A[o + 8] * x + A[o + 9] * y + A[o + 10] * z + A[o + 11]);
    }
    out[i * 3] = X; out[i * 3 + 1] = Y; out[i * 3 + 2] = Z; if (Y < lo) lo = Y;
  }
  return lo;
};

// Rest ҳолатдаги умуртқа чизиғи -> ҳолатдаги нуқта ва йўналиш
const PTS = ['spine05', 'spine04', 'spine03', 'spine02', 'spine01', 'neck01', 'neck02', 'neck03', 'head'];
const RESTY = PTS.map((n) => BONES[IDX[n]].h.y);
const zc = (y: number) => { // орқа юзага яқин табиий қайрилиш
  const Y = data.midY, Z = data.midZ, f = clamp((y - Y[0]) / (Y[Y.length - 1] - Y[0])) * (Y.length - 1); let a = 0, w = 0;
  for (let i = 0; i < Z.length; i++) { const k = Math.exp(-(((i - f) / 1.6) ** 2)); a += k * Z[i]; w += k; }
  const u = (y - L5) / (C7 - L5); return a / w + mix(0.056, 0.047, smooth(u, 0, 0.6));
};
export const spineFrame = (s: Solved, y: number) => {
  const map = (yy: number) => {
    const p = new THREE.Vector3(curveX(yy, s.curve), yy, zc(yy)), acc = new THREE.Vector3(); let tw = 0;
    for (let i = 0; i < PTS.length; i++) {
      const c = i < PTS.length - 1 ? (RESTY[i] + RESTY[i + 1]) / 2 : RESTY[i] + 0.05; const w = Math.exp(-(((yy - c) / 0.055) ** 2)) + 1e-9;
      const b = IDX[PTS[i]]; acc.addScaledVector(p.clone().sub(BONES[b].h).applyQuaternion(s.R[b]).add(s.P[b]), w); tw += w;
    }
    return acc.multiplyScalar(1 / tw);
  };
  const o = map(y), up = map(y + 0.006).sub(map(y - 0.006)).normalize();
  let bi = 0; for (let i = 0; i < PTS.length; i++) if (RESTY[i] <= y) bi = i;
  const a = s.R[IDX[PTS[bi]]].clone(); const nx = Math.min(bi + 1, PTS.length - 1);
  if (nx > bi) a.slerp(s.R[IDX[PTS[nx]]], clamp((y - RESTY[bi]) / (RESTY[nx] - RESTY[bi])));
  a.multiply(quat(0, -curveX(y, s.curve) * 420, 0)); // умуртқа буралиши
  const x = new THREE.Vector3(1, 0, 0).applyQuaternion(a); const z = x.clone().cross(up).normalize(); x.copy(up).cross(z).normalize();
  return { o, m: new THREE.Matrix4().makeBasis(x, up, z).setPosition(o) };
};
