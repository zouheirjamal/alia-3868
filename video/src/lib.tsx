import React from 'react';
import {
  AbsoluteFill,
  Easing,
  Img,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import {loadFont} from '@remotion/fonts';

// Brand lock: every value here is copied from public/tour/city-to-home-v1/index.html
export const T = {
  wine: '#6e2b3a',
  cream: '#f7f2ea',
  ink: '#231a1d',
  night: '#140e10',
  rose: '#c9919d', // wine lifted for small text on dark; same hue
  serif: "'Playfair Display', Amiri, serif",
  sans: "Manrope, 'Plex Arabic', sans-serif",
  arSerif: "Amiri, 'Playfair Display', serif",
};

const f = (family: string, file: string, weight: string) =>
  loadFont({family, url: staticFile(`fonts/${file}`), weight});
f('Playfair Display', 'playfair.woff2', '400 900');
f('Manrope', 'manrope.woff2', '200 800');
f('Amiri', 'amiri.woff2', '400');
f('Plex Arabic', 'plex-ar-400.woff2', '400');
f('Plex Arabic', 'plex-ar-600.woff2', '600');

export const HEAVY = {mass: 1.2, damping: 18, stiffness: 140};
export const LIGHT = {mass: 0.6, damping: 14, stiffness: 220};
const clamp = (v: number, a: number, b: number) => Math.min(b, Math.max(a, v));
const CL = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
export const ease = Easing.bezier(0.22, 0.7, 0.2, 1);
export const tween = (fr: number, a: number, b: number, from = 0, to = 1, e = ease) =>
  interpolate(fr, [a, b], [from, to], {...CL, easing: e});

type V = {x: number; y: number};
// True while a Flight is blurring: glass inside it drops its backdrop blur for those frames
// (a backdrop filter under a filtered parent renders unreliably in headless Chromium).
const Moving = React.createContext(false);

/** An element that flies in on an arc, banks with its speed, hovers at rest and leaves fast. */
export const Flight: React.FC<{
  delay?: number;
  from?: V;
  exit?: V;
  out?: number;
  light?: boolean;
  phase?: number;
  plane?: number;
  style?: React.CSSProperties;
  children: React.ReactNode;
}> = ({delay = 0, from = {x: 0, y: 80}, exit, out, light, phase = 0, plane = 1, style, children}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const cfg = light ? LIGHT : HEAVY;
  const ex = exit ?? {x: -from.x * 0.6, y: -Math.abs(from.y) * 0.5 - 60};
  const at = (fr: number) => {
    const a = fr - delay;
    // x and y ride different springs, so the path is a curve, not a line
    const px = spring({frame: a, fps, config: cfg});
    const py = spring({frame: a - 3, fps, config: {...cfg, stiffness: cfg.stiffness * 0.62}});
    let x = from.x * (1 - px);
    let y = from.y * (1 - py);
    let o = tween(a, 0, 12);
    if (out !== undefined && fr >= out) {
      const e = tween(fr, out, out + 20, 0, 1, Easing.bezier(0.55, 0, 0.9, 0.45));
      const ey = tween(fr, out + 2, out + 20, 0, 1, Easing.bezier(0.7, 0, 0.95, 0.6));
      x += ex.x * e;
      y += ex.y * ey;
      o *= 1 - tween(fr, out + 6, out + 20);
    }
    return {x, y, o, settle: px};
  };
  const p = at(frame);
  const a = at(frame - 1);
  const b = at(frame + 1);
  const vx = (b.x - a.x) / 2;
  const vy = (b.y - a.y) / 2;
  const sp = clamp(Math.hypot(vx, vy) / 28, 0, 1);
  const bank = clamp(vx * 0.07, -2, 2);
  const hover = Math.sin((frame + phase) / 25) * 4 * p.settle;
  const camX = Math.sin(frame / 140) * 18 * (plane - 1);
  const camY = Math.cos(frame / 170) * 10 * (plane - 1);
  if (frame < delay) return null;
  return (
    <div
      style={{
        position: 'absolute',
        ...style,
        opacity: p.o,
        transform: `translate(${p.x + camX}px, ${p.y + hover + camY}px) rotate(${bank}deg) scale(${1 + 0.03 * sp}, ${1 - 0.02 * sp})`,
        filter: sp > 0.04 ? `blur(${(sp * 5).toFixed(2)}px)` : undefined,
        willChange: 'transform',
      }}
    >
      <Moving.Provider value={sp > 0.04}>{children}</Moving.Provider>
    </div>
  );
};

/** Wind tunnel: bezier streamlines with dashes travelling down them. Background plane, 0.3x. */
export const Airflow: React.FC = () => {
  const frame = useCurrentFrame();
  const gust = 900 * tween(frame, 318, 392, 0, 1, Easing.bezier(0.4, 0, 0.2, 1));
  const lines = new Array(16).fill(0).map((_, i) => {
    const y = 60 + i * 66 + Math.sin(i * 2.3) * 22;
    const a = Math.sin(frame / 90 + i * 0.7) * 90;
    const b = Math.cos(frame / 110 + i * 1.1) * 120;
    const c = Math.sin(frame / 130 + i * 0.4) * 70;
    const d = `M -200 ${y} C 480 ${y + a}, 1300 ${y - b}, 2120 ${y + c}`;
    const speed = 5 + (i % 5) * 1.6;
    const len = 160 + (i % 4) * 70;
    return (
      <g key={i}>
        <path d={d} stroke={T.cream} strokeOpacity={0.05} strokeWidth={1} fill="none" />
        <path
          d={d}
          stroke="url(#flow)"
          strokeOpacity={0.15 + (i % 3) * 0.05}
          strokeWidth={i % 4 === 0 ? 2.2 : 1.4}
          strokeLinecap="round"
          strokeDasharray={`${len} ${1500 - len}`}
          strokeDashoffset={-(frame * speed + gust + i * 331)}
          fill="none"
        />
      </g>
    );
  });
  const gx = 50 + Math.sin(frame / 200) * 22;
  const gy = 46 + Math.cos(frame / 260) * 16;
  return (
    <AbsoluteFill
      style={{
        background: `radial-gradient(1300px 900px at ${gx}% ${gy}%, rgba(110,43,58,.58), transparent 62%), radial-gradient(900px 700px at ${100 - gx}% ${110 - gy}%, rgba(110,43,58,.22), transparent 60%), ${T.night}`,
      }}
    >
      <svg
        width={1920}
        height={1080}
        style={{transform: `translate(${Math.sin(frame / 140) * -13}px, ${Math.cos(frame / 170) * -7}px) scale(1.04)`}}
      >
        <defs>
          <linearGradient id="flow" x1="0" x2="1">
            <stop offset="0" stopColor={T.cream} stopOpacity={0} />
            <stop offset="0.5" stopColor={T.cream} />
            <stop offset="1" stopColor="#e7b9c2" />
          </linearGradient>
        </defs>
        {lines}
      </svg>
    </AbsoluteFill>
  );
};

export const Finish: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <>
      <AbsoluteFill
        style={{background: 'radial-gradient(ellipse at 50% 45%, transparent 52%, rgba(8,4,6,.62) 100%)'}}
      />
      <AbsoluteFill
        style={{
          backgroundImage: `url(${staticFile('img/grain.png')})`,
          backgroundPosition: `${(frame * 71) % 256}px ${(frame * 113) % 256}px`,
          mixBlendMode: 'overlay',
          opacity: 0.1,
        }}
      />
    </>
  );
};

/** Glass: 14px backdrop blur, 1px specular edge, a light that orbits the rim. */
export const Glass: React.FC<{
  r?: number;
  pad?: number | string;
  tint?: string;
  style?: React.CSSProperties;
  phase?: number;
  children: React.ReactNode;
}> = ({r = 26, pad = 10, tint = 'rgba(22,16,18,.5)', style, phase = 0, children}) => {
  const frame = useCurrentFrame();
  const ang = (frame * 1.6 + phase) % 360;
  const moving = React.useContext(Moving);
  return (
    <div
      style={{
        position: 'relative',
        borderRadius: r,
        padding: pad,
        background: tint,
        backdropFilter: moving ? undefined : 'blur(14px)',
        WebkitBackdropFilter: moving ? undefined : 'blur(14px)',
        border: '1px solid rgba(255,255,255,0.18)',
        boxShadow: '0 50px 110px rgba(0,0,0,.5), inset 0 1px 0 rgba(255,255,255,.12)',
        ...style,
      }}
    >
      {children}
      <div
        style={{
          position: 'absolute',
          inset: -1,
          borderRadius: r,
          padding: 1.5,
          background: `conic-gradient(from ${ang}deg, transparent 0deg, rgba(255,255,255,.85) 26deg, transparent 60deg, transparent 360deg)`,
          WebkitMask: 'linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0)',
          WebkitMaskComposite: 'xor',
          pointerEvents: 'none',
        }}
      />
    </div>
  );
};

/** A real capture of the running product inside a glass frame, with a slow push-in and a passing sheen. */
export const Screen: React.FC<{
  src?: string;
  w: number;
  ratio?: number;
  dur?: number;
  r?: number;
  phase?: number;
  children?: React.ReactNode;
}> = ({src, w, ratio = 16 / 9, dur = 300, r = 24, phase = 0, children}) => {
  const frame = useCurrentFrame();
  const k = tween(frame, 0, dur, 1, 1.045, Easing.bezier(0.3, 0, 0.5, 1));
  const sheen = tween((frame + phase) % 210, 30, 120, -60, 160, Easing.bezier(0.4, 0, 0.3, 1));
  return (
    <Glass r={r} pad={9} phase={phase}>
      <div
        style={{
          width: w,
          height: w / ratio,
          borderRadius: r - 8,
          overflow: 'hidden',
          position: 'relative',
          background: T.night,
        }}
      >
        <div style={{position: 'absolute', inset: 0, transform: `scale(${k})`}}>
          {src ? (
            <Img src={staticFile(src)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
          ) : null}
          {children}
        </div>
        <div
          style={{
            position: 'absolute',
            inset: 0,
            background: `linear-gradient(105deg, transparent ${sheen - 16}%, rgba(255,255,255,.13) ${sheen}%, transparent ${sheen + 16}%)`,
          }}
        />
      </div>
    </Glass>
  );
};

export const Pill: React.FC<{
  children: React.ReactNode;
  tag?: string;
  size?: number;
  solid?: boolean;
  phase?: number;
}> = ({children, tag, size = 25, solid, phase = 0}) => (
  <Glass
    r={999}
    pad={`${size * 0.56}px ${size * 1.1}px`}
    phase={phase}
    tint={solid ? T.cream : 'rgba(34,24,27,.62)'}
    style={{display: 'inline-flex', alignItems: 'center', gap: size * 0.5, whiteSpace: 'nowrap'}}
  >
    <span
      style={{
        fontFamily: T.sans,
        fontWeight: 600,
        fontSize: size,
        letterSpacing: 0.2,
        color: solid ? T.ink : T.cream,
      }}
    >
      {children}
    </span>
    {tag ? (
      <span
        style={{
          fontFamily: T.sans,
          fontWeight: 700,
          fontSize: size * 0.56,
          letterSpacing: 1.6,
          textTransform: 'uppercase',
          color: T.cream,
          background: T.wine,
          borderRadius: 999,
          padding: `${size * 0.16}px ${size * 0.44}px`,
        }}
      >
        {tag}
      </span>
    ) : null}
  </Glass>
);

export const Wordmark: React.FC<{size?: number; align?: 'left' | 'center'}> = ({size = 120, align = 'center'}) => (
  <div style={{textAlign: align, color: T.cream, lineHeight: 1}}>
    <div style={{fontFamily: T.serif, fontWeight: 600, fontSize: size, letterSpacing: size / 24}}>ALÏA 3868</div>
    <div
      style={{
        fontFamily: T.sans,
        fontWeight: 600,
        fontSize: size * 0.2,
        letterSpacing: size * 0.075,
        marginTop: size * 0.22,
        opacity: 0.78,
      }}
    >
      ADIBUILD · TRIPOLI
    </div>
  </div>
);

/** Left or right text column: step, headline and a line of explanation, drafting 4 frames apart. */
export const Caption: React.FC<{
  n: string;
  label: string;
  head: React.ReactNode;
  sub?: string;
  x: number;
  y: number;
  w?: number;
  out: number;
  side?: 1 | -1;
}> = ({n, label, head, sub, x, y, w = 540, out, side = 1}) => {
  const from = {x: -120 * side, y: 50};
  return (
    <div style={{position: 'absolute', left: x, top: y, width: w}}>
      <Flight light delay={6} from={from} out={out} style={{position: 'relative'}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 16, marginBottom: 26}}>
          <span style={{fontFamily: T.serif, fontSize: 30, color: T.rose, fontStyle: 'italic'}}>{n}</span>
          <span style={{width: 54, height: 1, background: T.rose, opacity: 0.7}} />
          <span
            style={{
              fontFamily: T.sans,
              fontWeight: 700,
              fontSize: 19,
              letterSpacing: 4,
              textTransform: 'uppercase',
              color: T.rose,
            }}
          >
            {label}
          </span>
        </div>
      </Flight>
      <Flight delay={10} from={from} out={out + 3} phase={40} style={{position: 'relative'}}>
        <div style={{fontFamily: T.serif, fontWeight: 500, fontSize: 66, lineHeight: 1.08, color: T.cream}}>
          {head}
        </div>
      </Flight>
      {sub ? (
        <Flight light delay={14} from={from} out={out + 6} phase={80} style={{position: 'relative'}}>
          <div
            style={{
              fontFamily: T.sans,
              fontWeight: 400,
              fontSize: 27,
              lineHeight: 1.45,
              color: 'rgba(247,242,234,.74)',
              marginTop: 26,
            }}
          >
            {sub}
          </div>
        </Flight>
      ) : null}
    </div>
  );
};

/** Pills on the foreground plane (1.35x), entering one after another. */
export const PillRow: React.FC<{
  items: {t: string; tag?: string; solid?: boolean}[];
  x: number;
  y: number;
  w?: number;
  delay: number;
  out: number;
  gap?: number;
  size?: number;
  side?: 1 | -1;
}> = ({items, x, y, w = 600, delay, out, gap = 14, size = 24, side = 1}) => (
  <div style={{position: 'absolute', left: x, top: y, width: w, display: 'flex', flexWrap: 'wrap', gap}}>
    {items.map((it, i) => (
      <Flight
        key={it.t}
        light
        plane={1.35}
        delay={delay + i * 4}
        out={out + i * 2}
        from={{x: 260 * side, y: 90 + i * 14}}
        phase={i * 37}
        style={{position: 'relative'}}
      >
        <Pill tag={it.tag} solid={it.solid} size={size} phase={i * 70}>
          {it.t}
        </Pill>
      </Flight>
    ))}
  </div>
);

export const Phone: React.FC<{src: string; w?: number; phase?: number}> = ({src, w = 270, phase = 0}) => (
  <Glass r={w * 0.17} pad={7} phase={phase} tint="rgba(8,5,6,.9)">
    <div style={{width: w, height: (w * 844) / 390, borderRadius: w * 0.145, overflow: 'hidden'}}>
      <Img src={staticFile(src)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
    </div>
  </Glass>
);
