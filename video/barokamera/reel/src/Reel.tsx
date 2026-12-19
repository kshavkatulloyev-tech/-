import React from "react";
import {
  AbsoluteFill,
  Img,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
  Easing,
} from "remotion";
import { Audio } from "@remotion/media";
import { loadFont } from "@remotion/fonts";
import wordsRaw from "../public/words.json";

// ---------- brand ----------
const BLUE = "#0B3D91";
const BLUE2 = "#1E88E5";
const GREEN = "#3BA935";
const SKY = "#D6EAF8";
const GOLD = "#F5C518";
const FONT = "Montserrat";

for (const w of [700, 800, 900]) {
  loadFont({
    family: FONT,
    url: staticFile(`montserrat-latin-${w}-normal.woff2`),
    weight: String(w),
  });
}

const FPS = 30;
const s = (sec: number) => Math.round(sec * FPS);
export const REEL_FRAMES = s(33.6);

// Scene boundaries (seconds), taken from the voice-over's word timings
const SC = [0, 3.3, 6.9, 11.6, 14.9, 19.2, 22.6, 33.6];

// ---------- helpers ----------
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ease = Easing.bezier(0.22, 1, 0.36, 1);

const usePop = (delaySec: number, damping = 12) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  return spring({ frame: f - s(delaySec), fps, config: { damping, mass: 0.7 } });
};

const Scene: React.FC<{ dur: number; children: React.ReactNode }> = ({ dur, children }) => {
  const f = useCurrentFrame();
  const inP = interpolate(f, [0, 10], [0, 1], { ...clamp, easing: ease });
  const outP = interpolate(f, [dur - 7, dur], [1, 0], clamp);
  return (
    <AbsoluteFill
      style={{
        opacity: Math.min(inP, outP),
        transform: `translateY(${(1 - inP) * 60}px) scale(${0.97 + 0.03 * inP})`,
      }}
    >
      {children}
    </AbsoluteFill>
  );
};

const Headline: React.FC<{ children: React.ReactNode; top: number; size?: number; color?: string; delay?: number }> = ({
  children,
  top,
  size = 96,
  color = BLUE,
  delay = 0,
}) => {
  const p = usePop(delay);
  return (
    <div
      style={{
        position: "absolute",
        top,
        left: 80,
        right: 80,
        textAlign: "center",
        fontFamily: FONT,
        fontWeight: 900,
        fontSize: size,
        lineHeight: 1.05,
        color,
        opacity: p,
        transform: `translateY(${(1 - p) * 40}px) scale(${0.9 + 0.1 * p})`,
      }}
    >
      {children}
    </div>
  );
};

const O2: React.FC<{ size?: number; color?: string }> = ({ size = 1, color = "#fff" }) => (
  <span style={{ fontFamily: FONT, fontWeight: 900, color }}>
    O<span style={{ fontSize: `${0.6 * size}em`, verticalAlign: "-0.25em" }}>2</span>
  </span>
);

const CheckIcon: React.FC<{ size: number }> = ({ size }) => (
  <svg width={size} height={size} viewBox="0 0 100 100">
    <circle cx="50" cy="50" r="50" fill={GREEN} />
    <path d="M28 52 L44 67 L73 36" stroke="#fff" strokeWidth="10" fill="none" strokeLinecap="round" strokeLinejoin="round" />
  </svg>
);

// ---------- background ----------
const Background: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: `linear-gradient(180deg, ${SKY} 0%, #F4FAFF 55%, #FFFFFF 100%)` }}>
      <svg width="1080" height="1920" style={{ position: "absolute" }}>
        {[0, 1, 2, 3, 4, 5, 6, 7].map((i) => {
          const y = 1900 - ((f * (1.2 + (i % 3) * 0.4) + i * 260) % 2100);
          const x = 90 + ((i * 137) % 900);
          return <circle key={i} cx={x + Math.sin((f + i * 40) / 40) * 20} cy={y} r={10 + (i % 4) * 6} fill={BLUE2} opacity={0.08} />;
        })}
        <path d="M0 1720 C 300 1660, 700 1800, 1080 1700 L1080 1920 L0 1920 Z" fill={GREEN} opacity={0.1} />
        <path d="M0 1790 C 360 1730, 760 1860, 1080 1770 L1080 1920 L0 1920 Z" fill={BLUE} opacity={0.08} />
      </svg>
    </AbsoluteFill>
  );
};

const CornerLogo: React.FC = () => {
  const f = useCurrentFrame();
  const o = interpolate(f, [s(SC[6]) - 8, s(SC[6])], [1, 0], clamp);
  return (
    <div style={{ position: "absolute", top: 70, left: 70, display: "flex", alignItems: "center", gap: 18, opacity: o }}>
      <Img src={staticFile("img/logo-gold-spine.png")} style={{ width: 140, height: 140 }} />
    </div>
  );
};

// ---------- the chamber ----------
export const Chamber: React.FC<{ width: number; needle: number; bubbles: number; glow?: number }> = ({ width, needle, bubbles, glow = 0 }) => {
  const f = useCurrentFrame();
  const bub = Array.from({ length: 14 }, (_, i) => i);
  return (
    <svg width={width} viewBox="0 0 900 470" style={{ overflow: "visible" }}>
      <defs>
        <linearGradient id="body" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#FFFFFF" />
          <stop offset="0.55" stopColor="#E8EEF5" />
          <stop offset="1" stopColor="#C9D5E3" />
        </linearGradient>
        <linearGradient id="glass" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#E3F4FF" />
          <stop offset="1" stopColor="#A9D8F7" />
        </linearGradient>
        <clipPath id="win">
          <rect x="170" y="112" width="560" height="196" rx="98" />
        </clipPath>
      </defs>
      {/* glow */}
      <ellipse cx="450" cy="210" rx="460" ry="200" fill={BLUE2} opacity={0.12 * glow} />
      {/* stand */}
      <rect x="170" y="352" width="40" height="80" rx="10" fill="#9FB1C6" />
      <rect x="690" y="352" width="40" height="80" rx="10" fill="#9FB1C6" />
      <rect x="120" y="420" width="660" height="26" rx="13" fill="#7F93AB" />
      {/* body */}
      <rect x="40" y="60" width="820" height="300" rx="150" fill="url(#body)" stroke={BLUE} strokeWidth="7" />
      <rect x="40" y="196" width="820" height="10" fill={GREEN} opacity="0.85" />
      {/* door ring */}
      <circle cx="112" cy="210" r="78" fill="#F7FAFD" stroke={BLUE} strokeWidth="7" />
      <circle cx="112" cy="210" r="52" fill="url(#glass)" stroke={BLUE2} strokeWidth="5" />
      <rect x="64" y="203" width="96" height="14" rx="7" fill={BLUE} opacity="0.7" />
      {/* window */}
      <rect x="170" y="112" width="560" height="196" rx="98" fill="url(#glass)" stroke={BLUE} strokeWidth="6" />
      <g clipPath="url(#win)">
        {/* patient lying */}
        <rect x="200" y="250" width="500" height="30" rx="15" fill="#FFFFFF" opacity="0.9" />
        <circle cx="262" cy="222" r="30" fill="#E9B98F" />
        <path d="M240 205 Q262 180 286 205 Z" fill="#3B2A20" />
        <rect x="292" y="200" width="380" height="54" rx="27" fill={BLUE2} />
        <rect x="292" y="200" width="380" height="14" rx="7" fill="#fff" opacity="0.35" />
        {/* oxygen bubbles */}
        {bub.map((i) => {
          const speed = 1.4 + (i % 4) * 0.35;
          const y = 320 - ((f * speed + i * 37) % 240);
          const x = 205 + ((i * 71) % 500) + Math.sin((f + i * 20) / 12) * 8;
          const r = 9 + (i % 3) * 5;
          return <circle key={i} cx={x} cy={y} r={r} fill="#fff" stroke={BLUE2} strokeWidth="3" opacity={bubbles * 0.9} />;
        })}
        <rect x="170" y="112" width="560" height="40" fill="#fff" opacity="0.25" />
      </g>
      {/* gauge */}
      <g transform="translate(790,60)">
        <circle r="62" fill="#fff" stroke={BLUE} strokeWidth="7" />
        <path d="M -40 30 A 50 50 0 1 1 40 30" stroke="#DDE6F0" strokeWidth="10" fill="none" />
        <path d="M 18 -45 A 50 50 0 0 1 40 30" stroke={GREEN} strokeWidth="10" fill="none" />
        <g transform={`rotate(${needle})`}>
          <rect x="-4" y="-44" width="8" height="48" rx="4" fill="#E53935" />
        </g>
        <circle r="9" fill={BLUE} />
      </g>
    </svg>
  );
};

// ---------- scenes ----------
const S1Hook: React.FC = () => {
  const f = useCurrentFrame();
  const p1 = usePop(0.15);
  const p2 = usePop(1.55);
  const level = interpolate(f, [s(0.3), s(1.4)], [1, 0.15], clamp);
  const card = (p: number, x: number, child: React.ReactNode, label: string) => (
    <div
      style={{
        position: "absolute",
        top: 700,
        left: x,
        width: 400,
        height: 470,
        borderRadius: 48,
        background: "#fff",
        boxShadow: "0 24px 60px rgba(11,61,145,0.18)",
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        gap: 34,
        opacity: p,
        transform: `scale(${0.6 + 0.4 * p}) rotate(${(1 - p) * -8}deg)`,
      }}
    >
      {child}
      <div style={{ fontFamily: FONT, fontWeight: 800, fontSize: 52, color: BLUE }}>{label}</div>
    </div>
  );
  return (
    <AbsoluteFill>
      <Headline top={380} size={100}>
        Sizda ham
        <br />
        shundaymi?
      </Headline>
      {card(
        p1,
        100,
        <svg width="230" height="130" viewBox="0 0 230 130">
          <rect x="6" y="6" width="196" height="118" rx="22" fill="#fff" stroke={BLUE} strokeWidth="10" />
          <rect x="204" y="42" width="20" height="46" rx="6" fill={BLUE} />
          <rect x="22" y="22" width={164 * level} height="86" rx="12" fill={level < 0.35 ? "#E53935" : GREEN} />
        </svg>,
        "Charchoq",
      )}
      {card(
        p2,
        580,
        <svg width="220" height="220" viewBox="0 0 220 220">
          <g transform="rotate(-35 110 110)">
            <rect x="10" y="72" width="200" height="76" rx="38" fill="#F3C9A1" stroke="#C98F5E" strokeWidth="6" />
            <rect x="78" y="72" width="64" height="76" fill="#FBE3CC" />
            {[0, 1, 2].map((i) => [0, 1].map((j) => <circle key={`${i}${j}`} cx={92 + i * 18} cy={96 + j * 28} r="4" fill="#C98F5E" />))}
          </g>
        </svg>,
        "Jarohat",
      )}
    </AbsoluteFill>
  );
};

const S2Reveal: React.FC = () => {
  const p = usePop(0.1, 14);
  const ch = usePop(0.45, 13);
  const line = interpolate(useCurrentFrame(), [s(0.5), s(1.2)], [0, 1], { ...clamp, easing: ease });
  return (
    <AbsoluteFill>
      <div style={{ position: "absolute", top: 360, left: 0, right: 0, textAlign: "center", opacity: p }}>
        <div style={{ fontFamily: FONT, fontWeight: 800, fontSize: 50, color: GREEN }}>Habibullo Shams klinikasida</div>
        <div
          style={{
            fontFamily: FONT,
            fontWeight: 900,
            fontSize: 132,
            color: BLUE,
            letterSpacing: 2,
            marginTop: 14,
            transform: `scale(${0.85 + 0.15 * p})`,
          }}
        >
          BAROKAMERA
        </div>
        <div style={{ margin: "18px auto 0", height: 12, width: 640 * line, background: GOLD, borderRadius: 6 }} />
      </div>
      <div
        style={{
          position: "absolute",
          top: 860,
          left: 70,
          opacity: ch,
          transform: `translateY(${(1 - ch) * 260}px)`,
        }}
      >
        <Chamber width={940} needle={-120} bubbles={0} glow={ch} />
      </div>
    </AbsoluteFill>
  );
};

const Chip: React.FC<{ delay: number; top: number; n: string; children: React.ReactNode }> = ({ delay, top, n, children }) => {
  const p = usePop(delay);
  return (
    <div
      style={{
        position: "absolute",
        top,
        left: 80,
        right: 80,
        display: "flex",
        alignItems: "center",
        gap: 26,
        padding: "24px 34px",
        background: "#fff",
        borderRadius: 36,
        boxShadow: "0 16px 40px rgba(11,61,145,0.14)",
        opacity: p,
        transform: `translateX(${(1 - p) * -120}px)`,
      }}
    >
      <div
        style={{
          width: 78,
          height: 78,
          borderRadius: 39,
          background: GREEN,
          color: "#fff",
          fontFamily: FONT,
          fontWeight: 900,
          fontSize: 44,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          flexShrink: 0,
        }}
      >
        {n}
      </div>
      <div style={{ fontFamily: FONT, fontWeight: 800, fontSize: 50, color: BLUE, lineHeight: 1.15 }}>{children}</div>
    </div>
  );
};

const S3HowItWorks: React.FC = () => {
  const f = useCurrentFrame();
  const needle = interpolate(f, [s(0.4), s(2.4)], [-120, 35], { ...clamp, easing: ease });
  const bubbles = interpolate(f, [s(2.2), s(2.9)], [0, 1], clamp);
  return (
    <AbsoluteFill>
      <div style={{ position: "absolute", top: 330, left: 60 }}>
        <Chamber width={960} needle={needle} bubbles={bubbles} glow={0.6} />
      </div>
      <Chip delay={0.3} top={950} n="1">
        Bosim biroz oshiriladi
      </Chip>
      <Chip delay={2.5} top={1135} n="2">
        <span>
          <O2 color={BLUE2} /> bilan nafas olasiz
        </span>
      </Chip>
    </AbsoluteFill>
  );
};

const S4Blood: React.FC = () => {
  const f = useCurrentFrame();
  const cellsGreen = interpolate(f, [s(1.0), s(3.0)], [0, 1], clamp);
  const head = usePop(0.1);
  const red = Array.from({ length: 9 }, (_, i) => i);
  const oxy = Array.from({ length: 8 }, (_, i) => i);
  return (
    <AbsoluteFill>
      <div style={{ position: "absolute", top: 360, left: 80, right: 80, textAlign: "center", opacity: head }}>
        <div style={{ fontFamily: FONT, fontWeight: 900, fontSize: 92, color: BLUE, lineHeight: 1.05 }}>
          <O2 color={BLUE2} /> qon orqali
        </div>
        <div style={{ fontFamily: FONT, fontWeight: 800, fontSize: 60, color: GREEN, marginTop: 10 }}>toʻqimalarga yetadi</div>
      </div>
      <svg width="1080" height="760" viewBox="0 0 1080 760" style={{ position: "absolute", top: 650 }}>
        <defs>
          <clipPath id="vessel">
            <rect x="40" y="250" width="700" height="200" rx="100" />
          </clipPath>
        </defs>
        <rect x="40" y="250" width="700" height="200" rx="100" fill="#F9D5D5" stroke="#C62828" strokeWidth="8" />
        <g clipPath="url(#vessel)">
          {red.map((i) => {
            const x = ((f * 6 + i * 95) % 860) - 60;
            const y = 300 + ((i * 53) % 100);
            return <ellipse key={`r${i}`} cx={x} cy={y} rx="40" ry="24" fill="#E53935" stroke="#B71C1C" strokeWidth="4" />;
          })}
          {oxy.map((i) => {
            const x = ((f * 7 + i * 110 + 40) % 860) - 60;
            const y = 290 + ((i * 71) % 120);
            return (
              <g key={`o${i}`} transform={`translate(${x},${y})`}>
                <circle r="22" fill="#fff" stroke={BLUE2} strokeWidth="5" />
                <text x="-12" y="9" fontFamily={FONT} fontWeight={900} fontSize="24" fill={BLUE2}>
                  O
                </text>
                <text x="6" y="16" fontFamily={FONT} fontWeight={900} fontSize="14" fill={BLUE2}>
                  2
                </text>
              </g>
            );
          })}
        </g>
        {/* arrow toward tissue */}
        <path d="M760 350 L835 350" stroke={BLUE} strokeWidth="14" strokeLinecap="round" />
        <path d="M820 318 L858 350 L820 382" stroke={BLUE} strokeWidth="14" fill="none" strokeLinecap="round" strokeLinejoin="round" />
        {/* tissue cells */}
        {[
          [930, 250],
          [1000, 330],
          [930, 410],
          [1000, 490],
          [930, 570],
          [1000, 170],
        ].map(([cx, cy], i) => {
          const g = interpolate(cellsGreen, [i * 0.12, i * 0.12 + 0.4], [0, 1], clamp);
          const fill = g > 0.5 ? "#BFE8B9" : "#E3E3E3";
          return (
            <g key={i} transform={`translate(${cx},${cy}) scale(${1 + 0.08 * g})`}>
              <circle r="46" fill={fill} stroke={g > 0.5 ? GREEN : "#AAAAAA"} strokeWidth="6" />
              <circle r="14" fill={g > 0.5 ? GREEN : "#999"} />
            </g>
          );
        })}
      </svg>
    </AbsoluteFill>
  );
};

const BenefitCard: React.FC<{ delay: number; top: number; title: string; sub: string; icon: React.ReactNode }> = ({
  delay,
  top,
  title,
  sub,
  icon,
}) => {
  const p = usePop(delay);
  return (
    <div
      style={{
        position: "absolute",
        top,
        left: 80,
        right: 80,
        height: 250,
        display: "flex",
        alignItems: "center",
        gap: 40,
        padding: "0 48px",
        background: "#fff",
        borderRadius: 44,
        boxShadow: "0 20px 50px rgba(11,61,145,0.16)",
        opacity: p,
        transform: `translateX(${(1 - p) * 160}px)`,
      }}
    >
      <div
        style={{
          width: 150,
          height: 150,
          borderRadius: 75,
          background: GREEN,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          flexShrink: 0,
        }}
      >
        {icon}
      </div>
      <div>
        <div style={{ fontFamily: FONT, fontWeight: 900, fontSize: 60, color: BLUE, lineHeight: 1.05 }}>{title}</div>
        <div style={{ fontFamily: FONT, fontWeight: 700, fontSize: 42, color: "#3E5C8A", marginTop: 10 }}>{sub}</div>
      </div>
    </div>
  );
};

const S5Benefits: React.FC = () => {
  const f = useCurrentFrame();
  const beat = 1 + 0.08 * Math.max(0, Math.sin((f / FPS) * Math.PI * 2.2));
  return (
    <AbsoluteFill>
      <Headline top={370} size={92}>
        Foydasi
      </Headline>
      <BenefitCard
        delay={0.35}
        top={650}
        title="Tiklanish"
        sub="tezlashishiga yordam"
        icon={
          <svg width="96" height="96" viewBox="0 0 100 100">
            <path d="M20 60 L42 38 L56 52 L80 26" stroke="#fff" strokeWidth="11" fill="none" strokeLinecap="round" strokeLinejoin="round" />
            <path d="M62 24 L82 24 L82 44" stroke="#fff" strokeWidth="11" fill="none" strokeLinecap="round" strokeLinejoin="round" />
          </svg>
        }
      />
      <BenefitCard
        delay={2.0}
        top={960}
        title="Qon aylanishi"
        sub="yaxshilanishiga yordam"
        icon={
          <svg width="96" height="96" viewBox="0 0 100 100" style={{ transform: `scale(${beat})` }}>
            <path d="M50 86 C 10 58, 8 30, 28 20 C 40 14, 48 22, 50 30 C 52 22, 60 14, 72 20 C 92 30, 90 58, 50 86 Z" fill="#fff" />
          </svg>
        }
      />
    </AbsoluteFill>
  );
};

const S6Doctor: React.FC = () => {
  const f = useCurrentFrame();
  const z = interpolate(f, [0, s(3.4)], [1.0, 1.1], clamp);
  const p = usePop(0.05, 14);
  const c = usePop(0.9);
  return (
    <AbsoluteFill>
      <div
        style={{
          position: "absolute",
          top: 250,
          left: 110,
          width: 860,
          height: 980,
          borderRadius: 56,
          overflow: "hidden",
          boxShadow: "0 30px 70px rgba(11,61,145,0.25)",
          border: "10px solid #fff",
          opacity: p,
          transform: `scale(${0.92 + 0.08 * p})`,
        }}
      >
        <Img
          src={staticFile("img/doctor-at-desk.jpg")}
          style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 42%", transform: `scale(${z})`, transformOrigin: "50% 40%" }}
        />
      </div>
      <div
        style={{
          position: "absolute",
          top: 1130,
          left: 150,
          right: 150,
          display: "flex",
          alignItems: "center",
          gap: 24,
          padding: "24px 34px",
          background: BLUE,
          borderRadius: 36,
          opacity: c,
          transform: `translateY(${(1 - c) * 50}px)`,
        }}
      >
        <CheckIcon size={78} />
        <div style={{ fontFamily: FONT, fontWeight: 800, fontSize: 50, color: "#fff", lineHeight: 1.1 }}>Avval shifokor koʻrigi</div>
      </div>
    </AbsoluteFill>
  );
};

const InfoRow: React.FC<{ delay: number; icon: React.ReactNode; text: string; size?: number }> = ({ delay, icon, text, size = 50 }) => {
  const p = usePop(delay);
  return (
    <div style={{ display: "flex", alignItems: "center", gap: 22, opacity: p, transform: `translateY(${(1 - p) * 30}px)` }}>
      {icon}
      <div style={{ fontFamily: FONT, fontWeight: 800, fontSize: size, color: BLUE }}>{text}</div>
    </div>
  );
};

const S7End: React.FC = () => {
  const f = useCurrentFrame();
  const logo = usePop(0.1, 11);
  const phone = usePop(2.3, 10);
  const slogan = usePop(7.4);
  const pulse = 1 + 0.04 * Math.sin((f / FPS) * Math.PI * 2);
  const rays = f * 0.6;
  return (
    <AbsoluteFill>
      <svg width="1080" height="900" style={{ position: "absolute", top: 40, opacity: 0.35 * logo }}>
        {Array.from({ length: 18 }, (_, i) => (
          <rect key={i} x="535" y="60" width="10" height="200" rx="5" fill={GOLD} transform={`rotate(${i * 20 + rays} 540 400)`} />
        ))}
      </svg>
      <div style={{ position: "absolute", top: 130, left: 0, right: 0, display: "flex", justifyContent: "center" }}>
        <Img src={staticFile("img/logo-gold-spine.png")} style={{ width: 520, height: 520, transform: `scale(${0.5 + 0.5 * logo})`, opacity: logo }} />
      </div>
      <div style={{ position: "absolute", top: 660, left: 0, right: 0, textAlign: "center", opacity: logo }}>
        <div style={{ fontFamily: FONT, fontWeight: 800, fontSize: 46, color: GREEN }}>Barokamera muolajasi</div>
      </div>
      <div style={{ position: "absolute", top: 780, left: 120, right: 80, display: "flex", flexDirection: "column", gap: 28 }}>
        <InfoRow
          delay={1.4}
          text="Vobkent tumani"
          icon={
            <svg width="64" height="64" viewBox="0 0 100 100">
              <path d="M50 94 C 30 66, 16 52, 16 36 A 34 34 0 0 1 84 36 C 84 52, 70 66, 50 94 Z" fill={GREEN} />
              <circle cx="50" cy="36" r="13" fill="#fff" />
            </svg>
          }
        />
        <InfoRow
          delay={3.2}
          text="t.me/HabibulloShams"
          size={46}
          icon={
            <svg width="64" height="64" viewBox="0 0 100 100">
              <circle cx="50" cy="50" r="48" fill="#229ED9" />
              <path d="M22 50 L76 28 L66 76 L48 62 L40 72 L40 58 L68 36 L36 56 Z" fill="#fff" />
            </svg>
          }
        />
      </div>
      <div
        style={{
          position: "absolute",
          top: 1010,
          left: 110,
          right: 110,
          padding: "30px 0",
          borderRadius: 60,
          background: GOLD,
          textAlign: "center",
          fontFamily: FONT,
          fontWeight: 900,
          fontSize: 70,
          color: BLUE,
          boxShadow: "0 20px 50px rgba(245,197,24,0.45)",
          opacity: phone,
          transform: `scale(${(0.7 + 0.3 * phone) * (phone > 0.98 ? pulse : 1)})`,
        }}
      >
        +998 93 963 10 95
      </div>
      <div
        style={{
          position: "absolute",
          top: 1190,
          left: 0,
          right: 0,
          textAlign: "center",
          fontFamily: FONT,
          fontWeight: 900,
          fontStyle: "italic",
          fontSize: 66,
          color: GREEN,
          opacity: slogan,
          transform: `scale(${0.8 + 0.2 * slogan})`,
        }}
      >
        «Jonga shifo ham oro!»
      </div>
      <div
        style={{
          position: "absolute",
          bottom: 80,
          left: 0,
          right: 0,
          textAlign: "center",
          fontFamily: FONT,
          fontWeight: 700,
          fontSize: 30,
          color: "#5A6F8E",
        }}
      >
        Mutaxassis bilan maslahatlashing
      </div>
    </AbsoluteFill>
  );
};

// ---------- captions ----------
type W = { w: string; s: number; e: number };
const buildChunks = (): W[][] => {
  const raw = wordsRaw as W[];
  const words: W[] = [];
  for (let i = 0; i < raw.length; i++) {
    const w = raw[i];
    // the spoken phone number becomes digits on screen
    if (w.w.startsWith("to'qson") && raw[i - 1]?.w === "Telefon:") {
      let j = i;
      while (j < raw.length && !raw[j].w.startsWith("besh")) j++;
      words.push({ w: "93 963 10 95.", s: w.s, e: raw[j].e });
      i = j;
      continue;
    }
    words.push({ ...w, w: w.w.replace(/'/g, "ʻ") });
  }
  const chunks: W[][] = [];
  let cur: W[] = [];
  for (const w of words) {
    if (cur.length && [...cur, w].map((c) => c.w).join(" ").length > 22) {
      chunks.push(cur);
      cur = [];
    }
    cur.push(w);
    if (/[.?!:,]$/.test(w.w) || cur.length >= 3) {
      chunks.push(cur);
      cur = [];
    }
  }
  if (cur.length) chunks.push(cur);
  return chunks;
};
const CHUNKS = buildChunks();

const Captions: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const idx = CHUNKS.findIndex((c, i) => {
    const start = c[0].s - 0.08;
    const next = CHUNKS[i + 1];
    const end = next ? Math.min(next[0].s - 0.08, c[c.length - 1].e + 0.6) : c[c.length - 1].e + 1.2;
    return t >= start && t < end;
  });
  if (idx < 0) return null;
  const chunk = CHUNKS[idx];
  const local = f - Math.round((chunk[0].s - 0.08) * FPS);
  const p = spring({ frame: local, fps: FPS, config: { damping: 13, mass: 0.6 } });
  return (
    <div style={{ position: "absolute", left: 70, right: 70, bottom: 380, display: "flex", justifyContent: "center" }}>
      <div
        style={{
          background: "rgba(255,255,255,0.96)",
          borderRadius: 34,
          padding: "22px 36px",
          boxShadow: "0 14px 36px rgba(11,61,145,0.2)",
          border: `5px solid ${BLUE}`,
          transform: `scale(${0.85 + 0.15 * p}) translateY(${(1 - p) * 20}px)`,
          opacity: p,
          textAlign: "center",
          lineHeight: 1.15,
        }}
      >
        {chunk.map((w, i) => {
          const active = t >= w.s - 0.05;
          return (
            <span
              key={i}
              style={{
                fontFamily: FONT,
                fontWeight: 900,
                fontSize: 64,
                color: active ? BLUE : "#9AAAC4",
                marginRight: i < chunk.length - 1 ? 18 : 0,
              }}
            >
              {w.w.replace(/[.,!?:]$/, "")}
            </span>
          );
        })}
      </div>
    </div>
  );
};

// ---------- sound effects ----------
const SFX: { at: number; file: string; vol: number }[] = [
  { at: 0.15, file: "pop_1", vol: 0.45 },
  { at: 1.55, file: "pop_2", vol: 0.45 },
  { at: SC[1] - 0.15, file: "whoosh_1", vol: 0.4 },
  { at: SC[1] + 0.45, file: "sparkle_1", vol: 0.35 },
  { at: SC[2] - 0.15, file: "swoosh_transition_1", vol: 0.35 },
  { at: SC[2] + 0.3, file: "click_1", vol: 0.45 },
  { at: SC[2] + 2.5, file: "click_1", vol: 0.45 },
  { at: SC[3] - 0.15, file: "whoosh_2", vol: 0.4 },
  { at: SC[4] - 0.15, file: "whoosh_1", vol: 0.4 },
  { at: SC[4] + 0.35, file: "pop_1", vol: 0.45 },
  { at: SC[4] + 2.0, file: "heartbeat_1", vol: 0.35 },
  { at: SC[5] - 0.15, file: "swoosh_transition_1", vol: 0.35 },
  { at: SC[5] + 0.9, file: "ding_success_1", vol: 0.3 },
  { at: SC[6] - 1.4, file: "riser_1", vol: 0.3 },
  { at: SC[6] + 0.1, file: "sparkle_1", vol: 0.4 },
  { at: SC[6] + 2.3, file: "pop_2", vol: 0.45 },
  { at: SC[6] + 7.4, file: "ding_success_1", vol: 0.35 },
];

// ---------- main ----------
export const Reel: React.FC = () => {
  const scenes = [S1Hook, S2Reveal, S3HowItWorks, S4Blood, S5Benefits, S6Doctor, S7End];
  return (
    <AbsoluteFill style={{ backgroundColor: "#fff" }}>
      <Background />
      {scenes.map((Comp, i) => {
        const from = s(SC[i]);
        const dur = s(SC[i + 1]) - from;
        return (
          <Sequence key={i} from={from} durationInFrames={dur} name={`Scene ${i + 1}`}>
            <Scene dur={i === scenes.length - 1 ? dur + 20 : dur}>
              <Comp />
            </Scene>
          </Sequence>
        );
      })}
      <CornerLogo />
      <Captions />
      <Audio src={staticFile("voice.mp3")} />
      {SFX.map((x, i) => (
        <Sequence key={i} from={Math.max(0, s(x.at))} name={`sfx ${x.file}`}>
          <Audio src={staticFile(`sfx/${x.file}.mp3`)} volume={x.vol} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};

// ---------- cover (Reels thumbnail) ----------
// Key content stays inside the centre 1080x1350 area that the profile grid shows.
export const Cover: React.FC = () => {
  return (
    <AbsoluteFill style={{ background: `linear-gradient(180deg, ${SKY} 0%, #F4FAFF 60%, #FFFFFF 100%)` }}>
      <svg width="1080" height="1920" style={{ position: "absolute" }}>
        {Array.from({ length: 24 }, (_, i) => (
          <rect key={i} x="535" y="120" width="10" height="300" rx="5" fill={GOLD} opacity="0.35" transform={`rotate(${i * 15} 540 1010)`} />
        ))}
        <circle cx="540" cy="1010" r="420" fill="#fff" opacity="0.55" />
        <path d="M0 1720 C 300 1660, 700 1800, 1080 1700 L1080 1920 L0 1920 Z" fill={GREEN} opacity={0.12} />
        <path d="M0 1790 C 360 1730, 760 1860, 1080 1770 L1080 1920 L0 1920 Z" fill={BLUE} opacity={0.1} />
      </svg>
      <div style={{ position: "absolute", top: 330, left: 0, right: 0, display: "flex", justifyContent: "center", alignItems: "center", gap: 18 }}>
        <Img src={staticFile("img/logo-gold-spine.png")} style={{ width: 120, height: 120 }} />
      </div>
      <div style={{ position: "absolute", top: 470, left: 60, right: 60, textAlign: "center" }}>
        <div style={{ fontFamily: FONT, fontWeight: 900, fontSize: 158, color: BLUE, lineHeight: 1, letterSpacing: 1 }}>BARO</div>
        <div style={{ fontFamily: FONT, fontWeight: 900, fontSize: 158, color: BLUE, lineHeight: 1, letterSpacing: 1 }}>KAMERA</div>
        <div style={{ margin: "26px auto 0", height: 14, width: 560, background: GOLD, borderRadius: 7 }} />
      </div>
      <div style={{ position: "absolute", top: 870, left: 60 }}>
        <Chamber width={960} needle={30} bubbles={1} glow={1} />
      </div>
      <div
        style={{
          position: "absolute",
          top: 1390,
          left: 130,
          right: 130,
          padding: "26px 0",
          borderRadius: 60,
          background: GREEN,
          textAlign: "center",
          fontFamily: FONT,
          fontWeight: 900,
          fontSize: 58,
          color: "#fff",
          boxShadow: "0 18px 44px rgba(59,169,53,0.35)",
        }}
      >
        Qanday ishlaydi?
      </div>
      <div style={{ position: "absolute", top: 1540, left: 0, right: 0, textAlign: "center", fontFamily: FONT, fontWeight: 800, fontSize: 44, color: BLUE }}>
        Habibullo Shams klinikasi · Vobkent
      </div>
    </AbsoluteFill>
  );
};
