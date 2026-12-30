import React, { useState } from 'react';
import { AbsoluteFill, Audio, Easing, Img, continueRender, delayRender, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { ThreeCanvas } from '@remotion/three';
import { Figure, Look } from './Figure';
import { mix, smooth } from './rig';
import { stand, birdDog, sidePlank } from './poses';

export const FPS = 30, TOTAL = 1185;
// Овоз бўлаклари орасига 0,45 с пауза: src/timing билан tools/mix.py бир хил
const CUT = [0, 5.0, 12.7, 20.75, 29.4]; const LEAD = 0.25, GAP = 0.45;
const T = (s: number) => { let k = 0; CUT.forEach((c, i) => { if (s >= c) k = i; }); return s + LEAD + GAP * k; };
const S = [0, 5.55, 13.7, 22.2, 31.3, TOTAL / FPS];
const E = (t: number, a: number, b: number) => interpolate(t, [a, b], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.bezier(0.45, 0, 0.15, 1) });
const kf = (t: number, x: number[], y: number[]) => { if (t <= x[0]) return y[0]; for (let i = 1; i < x.length; i++) if (t <= x[i]) return mix(y[i - 1], y[i], smooth(t, x[i - 1], x[i])); return y[y.length - 1]; };

const RED = '#E11D3F', GREEN = '#1F9A48', GOLD = '#F5C518', FONT = 'InterD';

const look = (t: number): Look => {
  const k = t < S[1] ? 0 : t < S[2] ? 1 : t < S[3] ? 2 : t < S[4] ? 3 : 4;
  // сканер: янги ҳолат пастдан юқорига «чизилади», охирида ўчирилади
  const a = S[k], b = S[k + 1], H = [2, 2.05, 1.15, 0.95, 2.05][k];
  const inn = k === 0 ? 1 : E(t, a, a + 0.6), out = k === 4 ? 0 : E(t, b - 0.28, b);
  const scan = { scanY: H * inn * (1 - out) - 0.02, scanOn: (inn < 1 ? 1 : 0) || (out > 0 ? 1 : 0) };
  const base = { ...scan, glowColor: '#22d96b', bodyAlpha: 1, ribs: 1, shorts: 1, axis: 0, wall: 0, t, arrow: 0, glow: [0, 0, 0, 0] as Look['glow'] };
  if (k === 0) {
    const g = E(t, T(3.75), T(4.75));
    return { ...base, solved: stand(mix(0.35, 1, g), mix(1, 0.28, g)), good: g, axis: 1 - E(t, b - 0.35, b - 0.12), glow: [0.55 * g, 0, 0, 0], cam: { az: kf(t, [0, 3.5, 5.6], [166, 184, 178]), el: 4, dist: kf(t, [0, 3.6, 5.6], [2.55, 2.25, 2.4]), target: [0, 1.22, 0], fov: 32, shiftY: -195 } };
  }
  if (k === 1) {
    const u = E(t, T(7.9), T(9.4)), br = u * (0.5 + 0.5 * Math.cos((t - T(9.4)) * 1.9)), p = u < 1 ? u : 0.88 + 0.12 * br;
    return { ...base, solved: stand(p, mix(0.62, 0.3, u)), good: u, glow: [E(t, T(8.4), T(10)) * 0.8, 0, 0, 0], wall: E(t, a, a + 0.7) * (1 - out), arrow: E(t, T(8.2), T(8.6)) * (1 - E(t, T(9.3), T(9.64))), cam: { az: kf(t, [a, T(7.8), T(11.6), b], [58, 72, 158, 168]), el: 7, dist: kf(t, [a, T(8), T(11)], [5.3, 5.0, 4.7]), target: [0, 0.93, 0], fov: 32, shiftY: -185 } };
  }
  if (k === 2) {
    const r = E(t, T(15.1), T(16.5)) - E(t, T(17.7), T(18.5)), l = E(t, T(18.5), T(19.5));
    const g = Math.max(r, l);
    return { ...base, solved: birdDog(r, l, 0.3), good: 0.35 + 0.65 * smooth(t, T(15), T(17)), glow: [0.35 * g, 0.85 * g, 0, 0], cam: { az: kf(t, [a, T(17.6), T(19.4), b], [40, 54, 128, 136]), el: kf(t, [a, T(17.6), T(19.4)], [13, 16, 20]), dist: kf(t, [a, T(15), T(16.6), T(17.6), T(18.5), T(19.5)], [4.9, 5.1, 6.3, 6.3, 6.6, 6.2]), target: [0, 0.42, kf(t, [T(15), T(16.5), T(17.7), T(19.4)], [0.06, 0.2, 0.2, 0.08])], fov: 32, shiftY: 45 } };
  }
  if (k === 3) {
    const u = E(t, T(24.0), T(25.2)), tr = u * 0.02 * Math.sin(t * 7);
    return { ...base, solved: sidePlank(u - Math.abs(tr), 0.3), snap: false, good: 0.3 + 0.7 * u, glow: [0.25 * u, 0, 0, Math.min(1, 0.1 + u)], cam: { az: kf(t, [a, T(24), T(27.5), b], [42, 34, 8, -4]), el: kf(t, [a, b], [14, 9]), dist: kf(t, [a, T(24), T(27.5)], [4.9, 5.2, 5.9]), target: [-0.02, 0.36, 0], fov: 32, shiftY: 0 } };
  }
  return { ...base, solved: stand(1, 0.22), good: 1, glow: [0.5 * E(t, a + 0.6, a + 1.4), 0, 0, 0], cam: { az: kf(t, [a, S[5]], [150, 205]), el: 6, dist: kf(t, [a, T(33.5), T(34.3)], [4.9, 4.9, 5.5]), target: [0, 0.95, 0], fov: 32, shiftY: Math.round(kf(t, [T(33.3), T(34)], [-90, 110])) } };
};

const Txt: React.CSSProperties = { fontFamily: FONT, color: '#fff', letterSpacing: '-0.01em', wordSpacing: '0.09em' };
const usePop = (at: number) => { const f = useCurrentFrame(); return spring({ frame: f - at * FPS, fps: FPS, config: { damping: 15, stiffness: 190, mass: 0.7 } }); };

const Pill: React.FC<{ at: number; bg: string; size?: number; children: React.ReactNode }> = ({ at, bg, size = 47, children }) => {
  const p = usePop(at); if (p <= 0.001) return null;
  return <div style={{ ...Txt, fontWeight: 700, fontSize: size, lineHeight: 1.12, whiteSpace: 'pre-line', background: bg, borderRadius: 34, padding: '19px 34px 21px', opacity: Math.min(1, p * 1.6), transform: `translateX(${(1 - p) * -70}px) scale(${0.86 + 0.14 * p})`, transformOrigin: 'left center', width: 'fit-content', boxShadow: '0 12px 34px rgba(0,0,10,.45)' }}>{children}</div>;
};
// marker-underline-title картаси: сўздан кейин ~10 кадрда бир ҳаракатда чизилади
const Marker: React.FC<{ at: number; w: number; color: string }> = ({ at, w, color }) => {
  const f = useCurrentFrame(), p = interpolate(f, [at * FPS, at * FPS + 10], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.quad) });
  return <svg width={w} height={40} viewBox={`0 0 ${w} 40`} style={{ position: 'absolute', left: 0, bottom: -26, overflow: 'visible' }}>
    <defs><filter id="rough"><feTurbulence type="fractalNoise" baseFrequency="0.03 0.2" numOctaves="2" seed="4" /><feDisplacementMap in="SourceGraphic" scale="5" /></filter><clipPath id="mk"><rect x={-10} y={-20} width={(w + 20) * p} height={90} /></clipPath></defs>
    <path clipPath="url(#mk)" filter="url(#rough)" d={`M2 25 C ${w * 0.3} 13, ${w * 0.7} 10, ${w - 2} 11 C ${w * 0.8} 20, ${w * 0.4} 27, 2 32 Z`} fill={color} /></svg>;
};
// айланиб жойига тушадиган рақам
const Roll: React.FC<{ at: number; n: number }> = ({ at, n }) => {
  const f = useCurrentFrame(); const h = 132;
  return <span style={{ display: 'inline-flex', height: h, overflow: 'hidden', verticalAlign: 'bottom', fontVariantNumeric: 'tabular-nums' }}>{String(n).split('').map((d, i) => {
    const p = interpolate(f, [at * FPS + i * 3, at * FPS + 15 + i * 4], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic) }); const list = Array.from({ length: 9 }, (_, j) => (Number(d) + 2 + j) % 10); list[8] = Number(d);
    return <span key={i} style={{ display: 'block', transform: `translateY(${-8 * h * p}px)` }}>{list.map((x, j) => <span key={j} style={{ display: 'block', height: h, lineHeight: `${h}px` }}>{x}</span>)}</span>;
  })}</span>;
};
const Count: React.FC<{ at: number; n: number; label: string }> = ({ at, n, label }) => {
  const p = usePop(at); if (p < 0.001) return null;
  return <div style={{ ...Txt, display: 'flex', alignItems: 'center', gap: 16, opacity: Math.min(1, p * 1.5), transform: `translateY(${(1 - p) * 30}px)` }}>
    <span style={{ fontWeight: 900, fontSize: 124, color: GOLD, letterSpacing: '-0.04em' }}><Roll at={at} n={n} /></span><span style={{ fontWeight: 700, fontSize: 46, lineHeight: 1.02, whiteSpace: 'pre' }}>{label}</span></div>;
};

type Ex = { i: number; name: string; steps: [number, string][]; counts: [number, number, string][]; res: [number, string] };
const EX: Ex[] = [
  { i: 1, name: 'DEVORDA CHOʻZILISH', steps: [[T(6.2), 'Devorga suyanib, tik turing'], [T(7.84), 'Boshingizni yuqoriga choʻzing']], counts: [[T(9.64), 10, 'soniya'], [T(10.52), 10, 'marta']], res: [T(11.48), 'Qomat tiklanadi'] },
  { i: 2, name: 'QOʻL-OYOQ CHOʻZISH', steps: [[T(13.88), 'Toʻrt oyoqlab turing'], [T(15.04), 'Qarama-qarshi qoʻl va oyoqni choʻzing']], counts: [[T(17.8), 10, 'martadan\nhar tomonga']], res: [T(19.2), 'Orqa mushaklar kuchayadi'] },
  { i: 3, name: 'YONBOSH PLANKA', steps: [[T(23.12), 'Tirsakka tayaning'], [T(24.16), 'Tosni koʻtaring']], counts: [[T(25.24), 15, 'soniya'], [T(26.32), 3, 'marta']], res: [T(27.24), 'Yon mushaklar umurtqani\nushlab turadi'] },
];
const Exercise: React.FC<{ e: Ex }> = ({ e }) => {
  const t = useCurrentFrame() / FPS, a = S[e.i], b = S[e.i + 1]; const p = usePop(a + 0.2), q = usePop(a + 0.42);
  if (t < a || t >= b) return null; const o = 1 - E(t, b - 0.25, b - 0.05);
  return <AbsoluteFill style={{ opacity: o }}>
    <div style={{ position: 'absolute', top: 130, left: 80, right: 80 }}>
      <div style={{ ...Txt, fontWeight: 900, fontSize: 56, background: RED, width: 'fit-content', padding: '14px 36px 17px', borderRadius: 40, transform: `scale(${p})`, transformOrigin: 'left center' }}>{e.i}-MASHQ</div>
      <div style={{ ...Txt, fontWeight: 900, fontSize: 84, marginTop: 22, lineHeight: 1, letterSpacing: '-0.025em', whiteSpace: 'nowrap', opacity: q, transform: `translateY(${(1 - q) * 34}px)`, textShadow: '0 6px 30px rgba(0,5,25,.7)' }}>{e.name}</div>
      <div style={{ display: 'flex', gap: 56, marginTop: 20 }}>{e.counts.map(([at, n, l]) => <Count key={at} at={at} n={n} label={l} />)}</div>
    </div>
    <div style={{ position: 'absolute', left: 80, top: e.i === 1 ? 1330 : 1270, display: 'flex', flexDirection: 'column', gap: 16, maxWidth: 900 }}>
      {e.steps.map(([at, s]) => <Pill key={s} at={at} bg="rgba(16,58,140,.94)">{s}</Pill>)}
      <Pill at={e.res[0]} bg={GREEN}>{e.res[1]}</Pill>
    </div>
  </AbsoluteFill>;
};

// fui-hud-moves · reticle-lock-on картаси: 4 бурчак учиб келиб «қулфланади»
const Reticle: React.FC<{ at: number; x: number; y: number; w: number; h: number; color: string; label: string }> = ({ at, x, y, w, h, color, label }) => {
  const f = useCurrentFrame() - at * FPS; if (f < 0) return null;
  const s = interpolate(f, [0, 9, 13], [2.2, 0.94, 1], { extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic) }), o = interpolate(f, [0, 5], [0, 1], { extrapolateRight: 'clamp' }), lp = interpolate(f, [10, 16], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.back(1.8)) });
  return <div style={{ position: 'absolute', left: x, top: y, width: w, height: h, opacity: o }}>
    <div style={{ position: 'absolute', inset: 0, transform: `scale(${s})` }}>{[0, 1, 2, 3].map((i) => <div key={i} style={{ position: 'absolute', width: 54, height: 54, [i % 2 ? 'right' : 'left']: 0, [i > 1 ? 'bottom' : 'top']: 0, [i % 2 ? 'borderRight' : 'borderLeft']: `7px solid ${color}`, [i > 1 ? 'borderBottom' : 'borderTop']: `7px solid ${color}` }} />)}</div>
    <div style={{ ...Txt, position: 'absolute', left: w + 18, top: h / 2 - 40, fontWeight: 800, fontSize: 48, padding: '10px 24px 13px', borderRadius: 18, background: color, transform: `scale(${lp})`, transformOrigin: 'left center', whiteSpace: 'nowrap' }}>{label}</div>
  </div>;
};
const Hook: React.FC = () => {
  const f = useCurrentFrame(), t = f / FPS;
  const b = interpolate(f, [-12, 4], [0.7, 1], { extrapolateRight: 'clamp', easing: Easing.out(Easing.back(1.5)) }), o = 1 - E(t, S[1] - 0.25, S[1] - 0.05), g = E(t, T(3.75), T(4.6)); const p = usePop(T(3.28)); if (t >= S[1]) return null;
  return <AbsoluteFill style={{ opacity: o }}>
    <div style={{ position: 'absolute', left: 80, right: 80, top: 120, transform: `scale(${b})`, transformOrigin: '10% 100%', background: '#F4F6FB', borderRadius: '44px 44px 44px 10px', padding: '34px 44px 40px', boxShadow: '0 20px 60px rgba(0,0,10,.5)' }}>
      <div style={{ fontFamily: FONT, fontWeight: 600, fontSize: 36, color: '#5A6785', marginBottom: 10 }}>Koʻp beriladigan savol</div>
      <div style={{ fontFamily: FONT, fontWeight: 800, fontSize: 66, lineHeight: 1.1, color: '#0C1A3A', letterSpacing: '-0.02em' }}>Skoliozda uyda qaysi mashqlarni qilsa boʻladi?</div>
    </div>
    <div style={{ opacity: 1 - g }}><Reticle at={0.9} x={300} y={845} w={400} h={470} color="#FF3355" label="Skolioz" /></div>
    {p > 0.001 && <div style={{ position: 'absolute', left: 0, right: 0, top: 1430, display: 'flex', justifyContent: 'center' }}><div style={{ ...Txt, position: 'relative', fontWeight: 900, fontSize: 142, letterSpacing: '-0.035em', lineHeight: 1, whiteSpace: 'nowrap', opacity: Math.min(1, p * 1.4), transform: `scale(${1.25 - 0.25 * p})`, textShadow: '0 8px 40px rgba(0,5,25,.85)' }}>3 TA MASHQ<Marker at={T(3.28) + 0.55} w={790} color={GOLD} /></div></div>}
  </AbsoluteFill>;
};
const End: React.FC = () => {
  const t = useCurrentFrame() / FPS, s = T(33.6); const p = usePop(s), q = usePop(s + 0.35); if (t < S[4]) return null; const o = 1 - E(t, s - 0.25, s);
  return <AbsoluteFill>
    <div style={{ position: 'absolute', left: 80, top: 130, display: 'flex', flexDirection: 'column', gap: 22, opacity: o }}>
      <Pill at={T(29.6)} bg={RED} size={62}>Ogʻriq boʻlsa, toʻxtating</Pill>
      <Pill at={T(31.16)} bg="rgba(16,58,140,.96)" size={56}>Qaysi tomonga qilishni<br />shifokor aytadi</Pill>
    </div>
    {p > 0.001 && <div style={{ position: 'absolute', left: 80, right: 80, top: 140, display: 'flex', justifyContent: 'center' }}><div style={{ ...Txt, fontWeight: 900, fontSize: 88, letterSpacing: '-0.025em', color: '#0C1A3A', background: GOLD, borderRadius: 40, padding: '26px 44px 32px', display: 'flex', gap: 26, alignItems: 'center', transform: `scale(${p})`, whiteSpace: 'nowrap' }}><svg width="58" height="76" viewBox="0 0 58 76"><path d="M6 4h46a3 3 0 0 1 3 3v64L29 52 3 71V7a3 3 0 0 1 3-3Z" fill="#0C1A3A" /></svg>SAQLAB QOʻYING</div></div>}
    {q > 0.001 && <div style={{ position: 'absolute', left: 80, right: 80, top: 1255, background: '#fff', borderRadius: 44, padding: '26px 40px', display: 'flex', alignItems: 'center', gap: 36, transform: `translateY(${(1 - q) * 120}px)`, opacity: Math.min(1, q * 1.4), boxShadow: '0 24px 70px rgba(0,0,12,.6)' }}>
      <Img src={staticFile('img/logo.png')} style={{ width: 268, height: 268 }} />
      <div style={{ fontFamily: FONT, color: '#0B3A8C' }}><div style={{ fontWeight: 700, fontSize: 40, lineHeight: 1.15, color: '#33415F' }}>Fizioterapiya klinikasi<br />Buxoro, Vobkent tumani</div><div style={{ fontWeight: 900, fontSize: 57, marginTop: 14, letterSpacing: '-0.02em', whiteSpace: 'nowrap' }}>+998 93 963 10 95</div></div>
    </div>}
  </AbsoluteFill>;
};

export const Main: React.FC<{ music?: boolean }> = ({ music = true }) => {
  const f = useCurrentFrame(), { width, height } = useVideoConfig(), t = f / FPS;
  useState(() => { const h = delayRender('шрифт'); Promise.all((['SemiBold:600', 'Bold:700', 'ExtraBold:800', 'Black:900']).map((x) => { const [n, w] = x.split(':'); return new FontFace(FONT, `url(${staticFile(`fonts/InterDisplay-${n}.otf`)})`, { weight: w }).load().then((r) => (document.fonts as unknown as Set<FontFace>).add(r)); })).then(() => continueRender(h)); return 0; });
  const k = look(t), warn = t < S[1] ? 1 - E(t, T(3.75), T(4.75)) : 0;
  return <AbsoluteFill style={{ background: '#040b1c' }}>
    <AbsoluteFill style={{ background: 'radial-gradient(ellipse 75% 48% at 50% 48%, #17407f 0%, #0a1f49 48%, #040b1c 100%)' }} />
    <AbsoluteFill style={{ opacity: warn * 0.85, background: 'radial-gradient(ellipse 60% 36% at 50% 55%, rgba(190,20,45,.42), rgba(120,5,30,.12) 60%, transparent 100%)' }} />
    <ThreeCanvas width={width} height={height} gl={{ antialias: true, stencil: true }}><Figure look={k} /></ThreeCanvas>
    <AbsoluteFill style={{ background: 'linear-gradient(180deg, rgba(3,8,22,.62) 0%, transparent 26%, transparent 66%, rgba(3,8,22,.55) 100%)' }} />
    <Hook />{EX.map((e) => <Exercise key={e.i} e={e} />)}<End />
    <Audio src={staticFile(music ? 'audio/mix.m4a' : 'audio/mix-musiqasiz.m4a')} />
  </AbsoluteFill>;
};
