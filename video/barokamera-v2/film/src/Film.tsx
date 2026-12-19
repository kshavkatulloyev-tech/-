import React from "react";
import { AbsoluteFill, Easing, Img, Sequence, interpolate, staticFile, useCurrentFrame } from "remotion";
import { Audio } from "@remotion/media";
import { loadFont } from "@remotion/fonts";
import wordsRaw from "../public/words.json";
import { Opening, OPENING_FRAMES, REVEAL } from "./Opening";

const FONTS: [string, string, string][] = [
  ["Barlow Condensed", "barlow-condensed-latin-300-normal", "300"],
  ["Barlow Condensed", "barlow-condensed-latin-500-normal", "500"],
  ["Barlow Condensed", "barlow-condensed-latin-600-normal", "600"],
  ["IBM Plex Mono", "ibm-plex-mono-latin-400-normal", "400"],
  ["IBM Plex Mono", "ibm-plex-mono-latin-500-normal", "500"],
  ["Noto Sans", "noto-sans-latin-500-normal", "500"],
  ["Noto Sans", "noto-sans-latin-600-normal", "600"],
  ["Noto Sans", "noto-sans-latin-700-normal", "700"],
  ["Montserrat", "montserrat-latin-800-normal", "800"],
  ["Montserrat", "montserrat-latin-900-normal", "900"],
];
for (const [family, file, weight] of FONTS) loadFont({ family, url: staticFile(`${file}.woff2`), weight });

const FPS = 30;
export const FILM_FRAMES = Math.round(33.6 * FPS);
const C = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const EOUT = Easing.bezier(0.22, 1, 0.36, 1);
const ESMOOTH = Easing.bezier(0.65, 0, 0.35, 1);

// ---------- palette (STYLE.md §3) ----------
const GLASS = "#F4F1EC";
const INK = "#181B1F";
const PANEL = "rgba(12,14,17,0.82)";
const MINT = "rgb(120,240,205)";
const MINT_GLASS = "rgb(0,122,99)";
const WARM = "#F4F1EC";

// ---------- the specimen in one world frame (level-0 pixels, 0.499 µm) ----------
const MPP = 0.499;
const L0 = { w: 2220, h: 2967 };
// slide photo registered from the scanner's AOI box, refined by cross-correlation (FACTS.md)
const MAC = { ox: 733, oy: 111, sx: 132.54, sy: 126.49, cropX: 290, cropY: 40, w: 760, h: 372 };
const SLIDE = {
  x: (MAC.cropX - MAC.ox) * MAC.sx,
  y: (MAC.cropY - MAC.oy) * MAC.sy,
  w: MAC.w * MAC.sx,
  h: MAC.h * MAC.sy,
};
const SLIDE_C = { x: SLIDE.x + SLIDE.w / 2, y: SLIDE.y + SLIDE.h / 2 };
const TARGET = { x: 1250, y: 2010 };
const NUC = { x: 1219.6, y: 1973.5, d: 12.9 };
const GLASS_TITLE = { x: SLIDE.x + 516 * MAC.sx, y: SLIDE.y + 186 * MAC.sy };

// ---------- camera: similarity transform (zoom, roll, centre) ----------
type Cam = { x: number; y: number; z: number; r: number };
const t0 = OPENING_FRAMES / FPS; // 6.9
const T = { bench: t0, dive: 11.0, land: 14.9, climb: 19.2, title: 22.6 };
const Z = { bench0: 0.0122, bench1: 0.0134, land: 1.45, hold: 1.5, title: 0.026 };
const rot = (x: number, y: number, deg: number) => {
  const a = (deg * Math.PI) / 180;
  return { x: x * Math.cos(a) - y * Math.sin(a), y: x * Math.sin(a) + y * Math.cos(a) };
};
// a dive towards a point: the point's screen offset decays while log-zoom runs
const dive = (u: number, from: Cam, to: Cam, pivot: { x: number; y: number }, pivotFromStart: boolean): Cam => {
  const e = ESMOOTH(u);
  const z = Math.exp(Math.log(from.z) + (Math.log(to.z) - Math.log(from.z)) * e);
  const r = from.r + (to.r - from.r) * e;
  // screen offset of the pivot at start and end
  const off0 = rot((pivot.x - from.x) * from.z, (pivot.y - from.y) * from.z, from.r);
  const off1 = rot((pivot.x - to.x) * to.z, (pivot.y - to.y) * to.z, to.r);
  const w = pivotFromStart ? Math.pow(e, 0.6) : 1 - Math.pow(1 - e, 0.6);
  const off = { x: off0.x + (off1.x - off0.x) * w, y: off0.y + (off1.y - off0.y) * w };
  const back = rot(off.x / z, off.y / z, -r);
  return { x: pivot.x - back.x, y: pivot.y - back.y, z, r };
};
const camAt = (t: number): Cam => {
  const benchA: Cam = { x: SLIDE_C.x, y: SLIDE_C.y, z: Z.bench0, r: -90 };
  const benchB: Cam = { x: SLIDE_C.x + 1500, y: SLIDE_C.y, z: Z.bench1, r: -87 };
  const landed: Cam = { x: TARGET.x, y: TARGET.y, z: Z.land, r: 0 };
  const held: Cam = { x: TARGET.x - 6, y: TARGET.y - 10, z: Z.hold, r: 0.6 };
  const title: Cam = { x: GLASS_TITLE.x, y: GLASS_TITLE.y, z: Z.title, r: -90 };
  if (t < T.dive) {
    const u = (t - T.bench) / (T.dive - T.bench);
    const e = ESMOOTH(Math.min(1, Math.max(0, u)));
    return { x: benchA.x + (benchB.x - benchA.x) * e, y: benchA.y, z: benchA.z * Math.pow(benchB.z / benchA.z, e), r: benchA.r + (benchB.r - benchA.r) * e };
  }
  if (t < T.land) return dive((t - T.dive) / (T.land - T.dive), benchB, landed, TARGET, false);
  if (t < T.climb) {
    const e = ESMOOTH((t - T.land) / (T.climb - T.land));
    return { x: landed.x + (held.x - landed.x) * e, y: landed.y + (held.y - landed.y) * e, z: landed.z * Math.pow(held.z / landed.z, e), r: landed.r + (held.r - landed.r) * e };
  }
  if (t < T.title) return dive((t - T.climb) / (T.title - T.climb), held, title, TARGET, true);
  const e = (t - T.title) / (33.6 - T.title);
  return { ...title, z: title.z * (1 + 0.03 * e), r: title.r + 0.8 * e };
};
const toScreen = (cam: Cam, x: number, y: number) => {
  const p = rot((x - cam.x) * cam.z, (y - cam.y) * cam.z, cam.r);
  return { x: 540 + p.x, y: 960 + p.y };
};
// when the slide photo hands over to the 20× scan (photo upsampled 4×)
const SWITCH_Z = 4 / MAC.sx;
const findTime = (a: number, b: number, pred: (t: number) => boolean) => {
  for (let t = a; t <= b; t += 1 / FPS) if (pred(t)) return t;
  return b;
};
const T_SWITCH_IN = findTime(T.dive, T.land, (t) => camAt(t).z >= SWITCH_Z);
const T_SWITCH_OUT = findTime(T.climb, T.title, (t) => camAt(t).z <= SWITCH_Z);

// ---------- frosted glass panel ----------
const Panel: React.FC<{ style?: React.CSSProperties; children: React.ReactNode; o?: number }> = ({ style, children, o = 1 }) => (
  <div
    style={{
      position: "absolute",
      background: PANEL,
      borderRadius: 22,
      border: "1px solid rgba(255,255,255,0.10)",
      color: WARM,
      opacity: o,
      ...style,
    }}
  >
    {children}
  </div>
);

// ---------- instruments ----------
const niceBar = (umPerPx: number) => {
  const steps = [1, 2, 5];
  for (let k = -1; k < 7; k++)
    for (const s of steps) {
      const um = s * Math.pow(10, k);
      if (um / umPerPx >= 90) return { um, px: um / umPerPx };
    }
  return { um: 1e6, px: 100 };
};
const fmtLen = (um: number) => (um >= 1000 ? `${(um / 1000).toLocaleString("uz-UZ", { maximumFractionDigits: 1 })} mm` : `${Math.round(um)} µm`);

const Instruments: React.FC<{ cam: Cam; t: number; o: number }> = ({ cam, t, o }) => {
  const umPerPx = MPP / cam.z;
  const bar = niceBar(umPerPx);
  const fov = 1080 * umPerPx;
  const scan = cam.z >= SWITCH_Z;
  const turn = (t >= T_SWITCH_IN ? 90 : 0) + (t >= T_SWITCH_OUT ? 90 : 0);
  return (
    <Panel o={o} style={{ left: 60, top: 70, padding: "18px 24px", minWidth: 300 }}>
      <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
        <svg width="34" height="34" viewBox="-17 -17 34 34" style={{ transform: `rotate(${turn}deg)` }}>
          <circle r="15" fill="none" stroke={WARM} strokeWidth="2" />
          {[0, 90, 180, 270].map((a) => (
            <circle key={a} cx={10 * Math.cos((a * Math.PI) / 180)} cy={10 * Math.sin((a * Math.PI) / 180)} r={a === 0 ? 4 : 2.5} fill={a === 0 ? MINT : WARM} />
          ))}
        </svg>
        <div style={{ fontFamily: "Barlow Condensed", fontWeight: 600, fontSize: 46, lineHeight: 1 }}>{scan ? "20×" : "makro"}</div>
      </div>
      <div style={{ marginTop: 14 }}>
        <div style={{ height: 6, width: bar.px, background: WARM, borderRadius: 3 }} />
        <div style={{ fontFamily: "IBM Plex Mono", fontSize: 22, marginTop: 6 }}>{fmtLen(bar.um)}</div>
      </div>
      <div style={{ fontFamily: "IBM Plex Mono", fontSize: 20, marginTop: 6, opacity: 0.85 }}>maydon {fmtLen(fov)}</div>
    </Panel>
  );
};

// ---------- the bench and the plates ----------
const FEATHER = "linear-gradient(to right, transparent, black 8%, black 92%, transparent), linear-gradient(to bottom, transparent, black 6%, black 94%, transparent)";
const World: React.FC<{ cam: Cam; t: number }> = ({ cam, t }) => {
  const slideO = interpolate(cam.z, [0.12, 0.4], [1, 0], C);
  const scanO = interpolate(cam.z, [SWITCH_Z * 0.9, SWITCH_Z * 1.25], [0, 1], C);
  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        top: 0,
        width: 0,
        height: 0,
        transformOrigin: "0 0",
        transform: `translate(540px, 960px) rotate(${cam.r}deg) scale(${cam.z}) translate(${-cam.x}px, ${-cam.y}px)`,
      }}
    >
      {/* soft shadow under the slide, only while the whole slide is in view */}
      {cam.z < 0.03 && <div
        style={{
          position: "absolute",
          left: SLIDE.x + 1500,
          top: SLIDE.y + 2500,
          width: SLIDE.w,
          height: SLIDE.h,
          background: "rgba(0,0,0,0.55)",
          filter: `blur(${3000}px)`,
          opacity: slideO,
        }}
      />}
      {/* clean glass that takes over where the photo would be upsampled */}
      <div style={{ position: "absolute", left: SLIDE.x, top: SLIDE.y, width: SLIDE.w, height: SLIDE.h, background: GLASS }} />
      <Img src={staticFile("plates/slide.png")} style={{ position: "absolute", left: SLIDE.x, top: SLIDE.y, width: SLIDE.w, height: SLIDE.h, opacity: slideO }} />
      <Img src={staticFile("plates/level0.jpg")} style={{ position: "absolute", left: 0, top: 0, width: L0.w, height: L0.h, opacity: scanO, WebkitMaskImage: FEATHER, maskImage: FEATHER, WebkitMaskComposite: "source-in", maskComposite: "intersect" }} />
    </div>
  );
};

const Bench: React.FC<{ t: number }> = ({ t }) => {
  const x = 50 + 18 * Math.sin(t * 0.35);
  const y = 45 + 10 * Math.cos(t * 0.27);
  return (
    <AbsoluteFill
      style={{
        background: `radial-gradient(ellipse 70% 45% at ${x}% ${y}%, #2A3036 0%, #161A1E 55%, #0B0D0F 100%)`,
      }}
    />
  );
};

// ---------- marks ----------
const Ring: React.FC<{ cam: Cam; t: number }> = ({ cam, t }) => {
  const p = toScreen(cam, NUC.x, NUC.y);
  const r0 = (NUC.d / 2) * cam.z;
  const R = r0 + 16;
  const draw = interpolate(t, [15.3, 15.8], [0, 1], { ...C, easing: EOUT });
  const out = interpolate(t, [T.climb - 0.1, T.climb + 0.3], [1, 0], C);
  const lead = interpolate(t, [15.6, 15.95], [0, 1], { ...C, easing: EOUT });
  const pr = { x: p.x + 170, y: p.y - 230 };
  if (draw <= 0 || out <= 0) return null;
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, opacity: out }}>
      <g fill="none" strokeLinecap="round">
        <circle cx={p.x} cy={p.y} r={R} stroke="rgba(0,0,0,0.45)" strokeWidth={5} pathLength={1} strokeDasharray={`${draw} 1`} transform={`rotate(-90 ${p.x} ${p.y})`} />
        <circle cx={p.x} cy={p.y} r={R} stroke={MINT} strokeWidth={2.5} pathLength={1} strokeDasharray={`${draw} 1`} transform={`rotate(-90 ${p.x} ${p.y})`} />
        {draw >= 1 &&
          [0, 90, 180, 270].map((a) => {
            const c = Math.cos((a * Math.PI) / 180);
            const s = Math.sin((a * Math.PI) / 180);
            return <line key={a} x1={p.x + c * (R - 5)} y1={p.y + s * (R - 5)} x2={p.x + c * (R + 7)} y2={p.y + s * (R + 7)} stroke={MINT} strokeWidth={2.5} />;
          })}
        {lead > 0 && (
          <polyline
            points={`${p.x + R * 0.7},${p.y - R * 0.7} ${p.x + 60},${pr.y + 40} ${pr.x},${pr.y + 40}`}
            stroke={MINT}
            strokeWidth={2.5}
            pathLength={1}
            strokeDasharray={`${lead} 1`}
          />
        )}
      </g>
    </svg>
  );
};

const Reading: React.FC<{ cam: Cam; t: number }> = ({ cam, t }) => {
  const p = toScreen(cam, NUC.x, NUC.y);
  const a = interpolate(t, [15.8, 16.15], [0, 1], { ...C, easing: EOUT });
  const out = interpolate(t, [16.8, 17.1], [1, 0], C);
  const roll = interpolate(t, [15.8, 16.3], [0, 6.4], { ...C, easing: EOUT });
  if (a <= 0 || out <= 0) return null;
  return (
    <Panel o={a * out} style={{ left: p.x + 170, top: p.y - 250, padding: "16px 24px", transform: `scale(${0.92 + 0.08 * a})`, transformOrigin: "0 100%" }}>
      <div style={{ fontFamily: "Noto Sans", fontWeight: 600, fontSize: 26, opacity: 0.9 }}>hujayra yadrosi</div>
      <div style={{ fontFamily: "Barlow Condensed", fontWeight: 500, fontSize: 76, color: MINT, lineHeight: 1.05 }}>
        {roll.toFixed(1).replace(".", ",")} µm
      </div>
      <div style={{ fontFamily: "IBM Plex Mono", fontSize: 20, opacity: 0.8 }}>130 piksel × 0,499 µm</div>
    </Panel>
  );
};

const Label: React.FC<{ t: number; at: number; until: number; top: number; n?: string; title: React.ReactNode; sub?: string }> = ({ t, at, until, top, n, title, sub }) => {
  const a = interpolate(t, [at, at + 0.35], [0, 1], { ...C, easing: EOUT });
  const o = interpolate(t, [until - 0.3, until], [1, 0], C);
  if (a <= 0 || o <= 0) return null;
  return (
    <Panel o={a * o} style={{ left: 80, right: 80, top, padding: "22px 30px", display: "flex", alignItems: "center", gap: 24, transform: `translateY(${(1 - a) * 24}px)` }}>
      {n ? (
        <div style={{ fontFamily: "Barlow Condensed", fontWeight: 600, fontSize: 58, color: MINT, width: 40, textAlign: "center" }}>{n}</div>
      ) : (
        <div style={{ width: 8, alignSelf: "stretch", background: MINT, borderRadius: 4 }} />
      )}
      <div>
        <div style={{ fontFamily: "Noto Sans", fontWeight: 700, fontSize: 50, lineHeight: 1.1 }}>{title}</div>
        {sub && <div style={{ fontFamily: "Noto Sans", fontWeight: 500, fontSize: 32, opacity: 0.85, marginTop: 4 }}>{sub}</div>}
      </div>
    </Panel>
  );
};

const O2 = () => (
  <span>
    O<span style={{ fontSize: "0.6em", verticalAlign: "-0.25em" }}>2</span>
  </span>
);

const FocalSweep: React.FC<{ cam: Cam; t: number }> = ({ cam, t }) => {
  // a tilted sharp front crosses a softened copy of the frame
  const u = interpolate(t, [T.land - 0.05, T.land + 0.75], [0, 1], { ...C, easing: EOUT });
  if (u <= 0 || u >= 1) return null;
  const pos = -30 + u * 160;
  return (
    <AbsoluteFill
      style={{
        filter: "blur(7px)",
        WebkitMaskImage: `linear-gradient(115deg, transparent ${pos}%, black ${pos + 18}%)`,
        maskImage: `linear-gradient(115deg, transparent ${pos}%, black ${pos + 18}%)`,
      }}
    >
      <World cam={cam} t={t} />
    </AbsoluteFill>
  );
};

const Doctor: React.FC<{ t: number }> = ({ t }) => {
  const a = interpolate(t, [20.3, 20.75], [0, 1], { ...C, easing: EOUT });
  const o = interpolate(t, [T.title - 0.1, T.title + 0.3], [1, 0], C);
  if (a <= 0 || o <= 0) return null;
  return (
    <Panel o={a * o} style={{ left: 150, right: 150, top: 330, padding: 16, transform: `scale(${0.94 + 0.06 * a})` }}>
      <div style={{ height: 820, borderRadius: 14, overflow: "hidden" }}>
        <Img src={staticFile("plates/doctor-at-desk.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 40%", transform: `scale(${1 + 0.05 * (t - 20.3)})` }} />
      </div>
      <div style={{ display: "flex", alignItems: "center", gap: 16, padding: "18px 10px 6px" }}>
        <div style={{ width: 8, height: 44, background: MINT, borderRadius: 4 }} />
        <div style={{ fontFamily: "Noto Sans", fontWeight: 700, fontSize: 44 }}>Avval shifokor koʻrigi</div>
      </div>
    </Panel>
  );
};

// title written on the glass: a wipe like a pen line, left to right
const Written: React.FC<{ t: number; at: number; dur?: number; children: React.ReactNode; style?: React.CSSProperties }> = ({ t, at, dur = 0.6, children, style }) => {
  const w = interpolate(t, [at, at + dur], [0, 100], { ...C, easing: EOUT });
  if (w <= 0) return null;
  return <div style={{ position: "absolute", left: 0, right: 0, textAlign: "center", clipPath: `inset(-20% ${100 - w}% -20% 0)`, ...style }}>{children}</div>;
};

const TitleCard: React.FC<{ t: number }> = ({ t }) => {
  if (t < T.title - 0.2) return null;
  const logo = interpolate(t, [T.title, T.title + 0.6], [0, 1], { ...C, easing: EOUT });
  const phone = interpolate(t, [25.5, 25.9], [0, 1], { ...C, easing: EOUT });
  return (
    <AbsoluteFill>
      <div style={{ position: "absolute", top: 170, left: 0, right: 0, display: "flex", justifyContent: "center", opacity: logo }}>
        <Img src={staticFile("plates/logo-gold-spine.png")} style={{ width: 340, height: 340, transform: `scale(${0.9 + 0.1 * logo})` }} />
      </div>
      <Written t={t} at={23.3} style={{ top: 560, fontFamily: "Noto Sans", fontWeight: 700, fontSize: 52, color: MINT_GLASS }}>
        Barokamera muolajasi
      </Written>
      <Written t={t} at={24.3} style={{ top: 650, fontFamily: "Noto Sans", fontWeight: 600, fontSize: 44, color: INK }}>
        Vobkent tumani
      </Written>
      <Panel o={phone} style={{ left: 130, right: 130, top: 740, padding: "26px 0", textAlign: "center", transform: `scale(${0.9 + 0.1 * phone})` }}>
        <div style={{ fontFamily: "Montserrat", fontWeight: 900, fontSize: 66, color: WARM, letterSpacing: 1 }}>+998 93 963 10 95</div>
      </Panel>
      <Written t={t} at={26.6} style={{ top: 920, fontFamily: "IBM Plex Mono", fontWeight: 500, fontSize: 38, color: INK }}>
        t.me/HabibulloShams
      </Written>
      <Written t={t} at={31.0} dur={0.8} style={{ top: 1000, fontFamily: "Montserrat", fontWeight: 900, fontSize: 64, color: MINT_GLASS }}>
        «Jonga shifo ham oro!»
      </Written>
      <Written t={t} at={27.6} style={{ top: 1110, fontFamily: "Noto Sans", fontWeight: 500, fontSize: 30, color: "#4A5058" }}>
        Mutaxassis bilan maslahatlashing
      </Written>
    </AbsoluteFill>
  );
};

const Credit: React.FC<{ o: number }> = ({ o }) => (
  <Panel o={o} style={{ right: 60, top: 70, padding: "12px 18px", maxWidth: 330 }}>
    <div style={{ fontFamily: "IBM Plex Mono", fontSize: 20, lineHeight: 1.35 }}>
      toʻqima namunasi
      <br />
      Aperio CMU-1 · CC0
    </div>
  </Panel>
);

// ---------- captions: frosted strip, Uzbek Latin ----------
type W = { w: string; s: number; e: number };
const CHUNKS: W[][] = (() => {
  const raw = wordsRaw as W[];
  const words: W[] = [];
  for (let i = 0; i < raw.length; i++) {
    const w = raw[i];
    if (w.w.startsWith("to'qson") && raw[i - 1]?.w === "Telefon:") {
      let j = i;
      while (j < raw.length && !raw[j].w.startsWith("besh")) j++;
      words.push({ w: "93 963 10 95.", s: w.s, e: raw[j].e });
      i = j;
      continue;
    }
    words.push({ ...w, w: w.w.replace(/'/g, "ʻ") });
  }
  const out: W[][] = [];
  let cur: W[] = [];
  for (const w of words) {
    if (cur.length && [...cur, w].map((c) => c.w).join(" ").length > 24) {
      out.push(cur);
      cur = [];
    }
    cur.push(w);
    if (/[.?!:,]$/.test(w.w) || cur.length >= 3) {
      out.push(cur);
      cur = [];
    }
  }
  if (cur.length) out.push(cur);
  return out;
})();

const Captions: React.FC<{ t: number }> = ({ t }) => {
  const idx = CHUNKS.findIndex((c, i) => {
    const next = CHUNKS[i + 1];
    const end = next ? Math.min(next[0].s - 0.06, c[c.length - 1].e + 0.6) : c[c.length - 1].e + 1.2;
    return t >= c[0].s - 0.06 && t < end;
  });
  if (idx < 0) return null;
  const chunk = CHUNKS[idx];
  const a = interpolate(t, [chunk[0].s - 0.06, chunk[0].s + 0.12], [0, 1], C);
  return (
    <div style={{ position: "absolute", left: 60, right: 60, bottom: 300, display: "flex", justifyContent: "center" }}>
      <div
        style={{
          background: PANEL,
          borderRadius: 18,
          padding: "16px 30px",
          opacity: a,
          whiteSpace: "nowrap",
        }}
      >
        {chunk.map((w, i) => (
          <span
            key={i}
            style={{
              fontFamily: "Noto Sans",
              fontWeight: 600,
              fontSize: 56,
              color: WARM,
              opacity: t >= w.s - 0.04 ? 1 : 0.45,
              marginRight: i < chunk.length - 1 ? 16 : 0,
            }}
          >
            {w.w.replace(/[.,!?:]$/, "")}
          </span>
        ))}
      </div>
    </div>
  );
};

// ---------- the microscope part ----------
const Microscope: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / FPS;
  if (t < T.bench - 0.05) return null;
  const cam = camAt(t);
  // focus: rack-in at the start, a breath at every real plate change
  const rack = interpolate(t, [T.bench, T.bench + 0.7], [9, 0], C);
  const breath = (tc: number) => interpolate(t, [tc - 0.18, tc, tc + 0.25], [0, 5, 0], C);
  const blur = rack + breath(T_SWITCH_IN) + breath(T_SWITCH_OUT) + (t > T.title ? 1.2 : 0);
  const vign = "radial-gradient(ellipse 75% 60% at 50% 48%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.32) 100%)";
  const instO = interpolate(t, [T.bench + 0.4, T.bench + 0.9], [0, 1], C) * interpolate(t, [T.title - 0.2, T.title + 0.2], [1, 0], C);
  const fadeIn = interpolate(t, [T.bench - 0.05, T.bench + 0.3], [0, 1], C);
  return (
    <AbsoluteFill style={{ opacity: fadeIn }}>
      <Bench t={t} />
      <AbsoluteFill style={{ filter: blur > 0.05 ? `blur(${blur}px)` : undefined }}>
        <World cam={cam} t={t} />
      </AbsoluteFill>
      <FocalSweep cam={cam} t={t} />
      <AbsoluteFill style={{ background: vign, opacity: t > T.title ? 0.4 : 1 }} />
      <Ring cam={cam} t={t} />
      <Reading cam={cam} t={t} />
      <Label t={t} at={7.0} until={11.2} top={330} n="1" title="Bosim biroz oshiriladi" />
      <Label t={t} at={9.3} until={11.2} top={490} n="2" title={<span><O2 /> bilan nafas olasiz</span>} />
      <Label t={t} at={16.9} until={T.climb + 0.2} top={1030} title="Tiklanish" sub="tezlashishiga yordam" />
      <Label t={t} at={17.9} until={T.climb + 0.2} top={1220} title="Qon aylanishi" sub="yaxshilanishiga yordam" />
      <Doctor t={t} />
      <TitleCard t={t} />
      <Instruments cam={cam} t={t} o={instO} />
      <Credit o={instO * interpolate(t, [T.dive, T.dive + 0.5], [0, 1], C)} />
    </AbsoluteFill>
  );
};

// ---------- sound ----------
const SFX: { at: number; file: string; vol: number }[] = [
  { at: 0.3, file: "typing_1", vol: 0.18 },
  { at: REVEAL / FPS - 0.02, file: "sparkle_1", vol: 0.45 },
  { at: 6.25, file: "whoosh_1", vol: 0.4 },
  { at: T.dive - 0.1, file: "riser_1", vol: 0.25 },
  { at: T_SWITCH_IN - 0.05, file: "click_1", vol: 0.6 },
  { at: 15.3, file: "click_1", vol: 0.45 },
  { at: 15.85, file: "ding_success_1", vol: 0.3 },
  { at: 16.9, file: "pop_1", vol: 0.35 },
  { at: 17.9, file: "pop_1", vol: 0.35 },
  { at: T.climb, file: "swoosh_transition_1", vol: 0.35 },
  { at: T_SWITCH_OUT - 0.05, file: "click_1", vol: 0.6 },
  { at: T.title, file: "sparkle_1", vol: 0.4 },
  { at: 25.5, file: "ding_success_1", vol: 0.3 },
];

export const Film: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / FPS;
  return (
    <AbsoluteFill style={{ background: "#0B0D0F" }}>
      <Sequence durationInFrames={OPENING_FRAMES + 2} name="Opening (shotcraft)">
        <Opening />
      </Sequence>
      <Microscope />
      <Captions t={t} />
      <Audio src={staticFile("voice.mp3")} />
      {SFX.map((x, i) => (
        <Sequence key={i} from={Math.max(0, Math.round(x.at * FPS))} durationInFrames={x.file === "typing_1" ? Math.round(3.4 * FPS) : undefined} name={`sfx ${x.file}`}>
          <Audio src={staticFile(`sfx/${x.file}.mp3`)} volume={x.vol} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
