// Opening 0–6.9 s, built from the video-shotcraft card `stroke-segment-build`
// (断笔成字): the title is split into disconnected neon tubes that light out of order;
// the word stays unreadable until the last three "key" segments land, on the spoken
// word «barokamera» (4.96 s). Adapted: vertical frame, two lines BARO / KAMERA,
// graphite wall and the microscope film's mint accent instead of the demo's pink,
// and a push through the O into the microscope part.
import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame, Easing } from "remotion";

const C = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const EOUT = Easing.bezier(0.22, 1, 0.36, 1);
const ESNAP = Easing.bezier(0.16, 1, 0.3, 1);
const EIN = Easing.bezier(0.7, 0, 0.84, 0);

export const OPENING_FRAMES = 207; // 6.9 s

const TUBE = "rgb(120,240,205)";
const GLOW = "rgb(70,210,180)";
const CORE = "#F2FFFB";

// glyphs in a 100×150 unit box; `k` marks the segment that makes the letter readable
type G = { d: string[]; k?: number };
const GL: Record<string, G> = {
  B: { d: ["M10 8 L10 72", "M10 78 L10 142", "M20 8 L55 8 C80 8 88 22 88 39 C88 56 80 72 55 72 L20 72", "M20 78 L60 78 C86 78 94 94 94 110 C94 128 86 142 60 142 L20 142"] },
  A: { d: ["M8 142 L29 75", "M31 69 L50 8", "M50 8 L92 142", "M28 100 L72 100"] },
  R: { d: ["M10 8 L10 72", "M10 78 L10 142", "M20 8 L55 8 C82 8 90 22 90 40 C90 58 82 72 55 72 L20 72", "M50 80 L90 142"], k: 3 },
  O: { d: ["M50 8 A42 67 0 0 1 92 75", "M92 75 A42 67 0 0 1 50 142", "M50 142 A42 67 0 0 1 8 75", "M8 75 A42 67 0 0 1 50 8"] },
  K: { d: ["M10 8 L10 72", "M10 78 L10 142", "M88 8 L22 76", "M42 62 L92 142"] },
  M: { d: ["M8 142 L8 8", "M16 12 L50 92", "M50 92 L84 12", "M92 8 L92 142"], k: 2 },
  E: { d: ["M10 8 L10 72", "M10 78 L10 142", "M20 8 L90 8", "M20 75 L80 75", "M20 142 L90 142"], k: 3 },
};

const SC = 1.3; // unit → px
const LW = 100 * SC;
const LH = 150 * SC;
const GAP = 26;
const LINE1 = "BARO";
const LINE2 = "KAMERA";
const Y1 = 640;
const Y2 = Y1 + LH + 70;
const lineX = (n: number) => (1080 - (n * LW + (n - 1) * GAP)) / 2;

type Seg = { d: string; x: number; y: number; key: boolean };
const SEGS: Seg[] = [];
const place = (word: string, y: number, keyLetters: number[]) => {
  const x0 = lineX(word.length);
  [...word].forEach((ch, i) => {
    const g = GL[ch];
    g.d.forEach((d, j) => SEGS.push({ d, x: x0 + i * (LW + GAP), y, key: keyLetters.includes(i) && g.k === j }));
  });
};
place(LINE1, Y1, [2]); // R leg
place(LINE2, Y2, [2, 3]); // M diagonal, E middle bar

// out-of-order lighting: a fixed shuffle of the non-key segments, keys last
const shuffle = (n: number) => {
  const a = Array.from({ length: n }, (_, i) => i);
  let s = 7;
  for (let i = n - 1; i > 0; i--) {
    s = (s * 9301 + 49297) % 233280;
    const j = Math.floor((s / 233280) * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
};
const nonKey = SEGS.map((s, i) => (s.key ? -1 : i)).filter((i) => i >= 0);
const keys = SEGS.map((s, i) => (s.key ? i : -1)).filter((i) => i >= 0);
const ORDER = [...shuffle(nonKey.length).map((i) => nonKey[i]), ...keys];
const FIRST = 9;
const SPAN = 108; // non-key starts spread over 9–117, sparse → dense
const KEY_AT = [132, 138, 144];
export const REVEAL = 149; // 4.96 s, the word «barokamera»
const STRIKE = 7;
const startOf = (rank: number) =>
  rank < nonKey.length ? FIRST + EOUT(rank / (nonKey.length - 1)) * SPAN : KEY_AT[rank - nonKey.length];
const START = SEGS.map((_, i) => startOf(ORDER.indexOf(i)));
export const SEGMENT_STARTS = [...START].sort((a, b) => a - b);

const strike = (f: number, s: number) =>
  interpolate(f, [s, s + 1, s + 2, s + 3, s + 4, s + 5, s + STRIKE], [0, 1, 0.12, 0.95, 0.4, 1, 0.58], C);
const hum = (f: number, i: number) => 1 + 0.035 * Math.sin(f * 0.9 + i * 2.3) * Math.sin(f * 0.37 + i);

const Sign: React.FC<{ f: number; surge: number; reveal: number; id: string }> = ({ f, surge, reveal, id }) => {
  const lit = SEGS.map((seg, i) => {
    const s = START[i];
    if (f < s) return null;
    const settled = f >= s + STRIKE;
    const level = settled ? 0.58 + 0.42 * reveal : strike(f, s);
    return { i, seg, b: level * (settled ? hum(f, i) : 1) * (1 + 0.25 * surge) };
  }).filter((x): x is NonNullable<typeof x> => x !== null);
  const dash = { pathLength: 1, strokeDasharray: "0.92 1", strokeDashoffset: -0.04 } as const;
  const sw = 20 / SC;
  const layer = (stroke: string, w: number, op: (b: number) => number) =>
    lit.map((g) => (
      <g key={g.i} transform={`translate(${g.seg.x} ${g.seg.y}) scale(${SC})`}>
        <path d={g.seg.d} stroke={stroke} strokeWidth={w} opacity={op(g.b)} {...dash} />
      </g>
    ));
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, overflow: "visible" }}>
      <defs>
        <filter id={`${id}w`} x="-30%" y="-30%" width="160%" height="160%">
          <feGaussianBlur stdDeviation="20" />
        </filter>
        <filter id={`${id}n`} x="-30%" y="-30%" width="160%" height="160%">
          <feGaussianBlur stdDeviation="5" />
        </filter>
      </defs>
      <g fill="none" strokeLinecap="round" strokeLinejoin="round">
        <g filter={`url(#${id}w)`}>{layer(GLOW, sw + 34, (b) => Math.min(1, 0.4 * b + 0.4 * surge))}</g>
        <g filter={`url(#${id}n)`}>{layer(TUBE, sw + 9, (b) => Math.min(1, 0.75 * b))}</g>
        {layer(TUBE, sw, (b) => Math.min(1, 0.35 + 0.65 * b))}
        {layer(CORE, sw * 0.32, (b) => Math.min(1, b))}
      </g>
    </svg>
  );
};

// centre of the O in BARO: the camera flies through it into the microscope
const O_X = lineX(4) + 3 * (LW + GAP) + 50 * SC;
const O_Y = Y1 + 75 * SC;

export const Opening: React.FC = () => {
  const f = useCurrentFrame();
  const litCount = START.filter((s) => f >= s + 1).length;
  const reveal = ESNAP(Math.min(1, Math.max(0, (f - REVEAL) / 8)));
  const surge = interpolate(f, [REVEAL, REVEAL + 3, REVEAL + 22], [0, 1, 0], { ...C, easing: EOUT });
  const ambient = 0.12 + 0.45 * (litCount / SEGS.length) + 0.3 * reveal + 0.3 * surge;
  const kicker = EOUT(Math.min(1, Math.max(0, (f - (REVEAL + 8)) / 16)));
  // creep, then the push through the O (exponential)
  const creep = 1 + 0.035 * (f / OPENING_FRAMES);
  const fly = interpolate(f, [186, OPENING_FRAMES], [0, 1], { ...C, easing: EIN });
  const zoom = creep * Math.pow(9, fly);
  const fade = interpolate(f, [194, OPENING_FRAMES], [1, 0], C);
  const pulse = 1 + 0.02 * surge;
  return (
    <AbsoluteFill style={{ background: "#0B0D0F", opacity: fade }}>
      <AbsoluteFill style={{ transform: `scale(${zoom})`, transformOrigin: `${O_X}px ${O_Y}px` }}>
        <AbsoluteFill style={{ background: "linear-gradient(180deg, #2A3036 0%, #14181C 55%, #0B0D0F 100%)" }} />
        <div
          style={{
            position: "absolute",
            left: -200,
            top: 300,
            width: 1480,
            height: 1200,
            opacity: Math.min(1, ambient),
            background: "radial-gradient(ellipse 45% 42% at 50% 48%, rgba(70,210,180,0.26) 0%, rgba(120,240,205,0.08) 45%, rgba(0,0,0,0) 72%)",
          }}
        />
        <div style={{ position: "absolute", inset: 0, transform: `scale(${pulse})`, transformOrigin: "540px 860px" }}>
          <Sign f={f} surge={surge} reveal={reveal} id="ob" />
        </div>
        <div
          style={{
            position: "absolute",
            left: 0,
            right: 0,
            top: Y2 + LH + 70,
            textAlign: "center",
            fontFamily: "Noto Sans",
            fontWeight: 600,
            fontSize: 44,
            letterSpacing: "0.02em",
            color: "#DDE6E3",
            opacity: kicker,
            transform: `translateY(${(1 - kicker) * 14}px)`,
          }}
        >
          Habibullo Shams klinikasida
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
