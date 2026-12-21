import React from 'react';
import {AbsoluteFill, Easing, Img, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {LIGHT, T, tween} from './lib';

const clamp = (v: number, a: number, b: number) => Math.min(b, Math.max(a, v));
export const TAIL = 22; // frames a shot lingers under the next one while it leaves
const OUT_EXPO = Easing.bezier(0.16, 1, 0.3, 1);
const IN_QUART = Easing.bezier(0.6, 0, 0.85, 0.2);

export type Enter = 'zoom' | 'left' | 'right' | 'up' | 'fade' | 'cut';

/** One full-frame shot. It arrives on `enter`, and leaves under whatever `leave` the next shot needs. */
export const Shot: React.FC<{
  dur: number;
  enter: Enter;
  leave: Enter | 'none';
  into?: [number, number]; // point the camera dives into when leaving by zoom
  bg?: string;
  children: React.ReactNode;
}> = ({dur, enter, leave, into = [960, 540], bg = T.night, children}) => {
  const f = useCurrentFrame();
  const a = (fr: number) => tween(fr, 0, 24, 0, 1, OUT_EXPO);
  const p = a(f);
  const v = Math.abs(a(f + 1) - a(f - 1)) / 2; // share of the travel covered this frame
  const o = leave === 'none' ? 0 : tween(f, dur, dur + TAIL - 2, 0, 1, IN_QUART);
  let tx = 0;
  let ty = 0;
  let sc = 1;
  let op = 1;
  let blur = 0;
  if (enter === 'left' || enter === 'right') {
    tx = (1 - p) * 1920 * (enter === 'left' ? 1 : -1);
    blur = v * 220;
  } else if (enter === 'up') {
    ty = (1 - p) * 1080;
    blur = v * 160;
  } else if (enter === 'zoom') {
    sc = 1.45 - 0.45 * p;
    op = tween(f, 0, 10);
    blur = v * 140;
  } else if (enter === 'fade') {
    op = tween(f, 0, 30);
  }
  let origin = '50% 50%';
  let dim = 1;
  if (o > 0) {
    if (leave === 'zoom') {
      sc *= 1 + o * 2.4;
      origin = `${into[0]}px ${into[1]}px`;
      op *= 1 - tween(f, dur + 8, dur + TAIL - 2);
      blur += o * 16;
    } else if (leave === 'left' || leave === 'right') {
      tx += o * -620 * (leave === 'left' ? 1 : -1);
      dim = 1 - o * 0.55;
      sc *= 1 - o * 0.05;
    } else if (leave === 'up') {
      ty += o * -340;
      dim = 1 - o * 0.55;
    } else {
      dim = 1 - o * 0.4;
    }
  }
  return (
    <AbsoluteFill
      style={{
        background: bg,
        overflow: 'hidden',
        opacity: op,
        transform: `translate(${tx}px, ${ty}px) scale(${sc})`,
        transformOrigin: origin,
        filter: blur > 0.4 || dim < 1 ? `blur(${blur.toFixed(1)}px) brightness(${dim})` : undefined,
      }}
    >
      {children}
    </AbsoluteFill>
  );
};

export type Key = {f: number; s: number; x: number; y: number};

/** The camera. It glides between keys on an overdamped spring and never quite stops. */
export const Cam: React.FC<{keys: Key[]; drift?: number; push?: [number, number]; children: React.ReactNode}> = ({
  keys,
  drift = 1,
  push,
  children,
}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  let {s, x, y} = keys[0];
  for (let i = 1; i < keys.length; i++) {
    const k = spring({frame: f - keys[i].f, fps, config: {mass: 1.2, damping: 30, stiffness: 70}});
    s += (keys[i].s - keys[i - 1].s) * k;
    x += (keys[i].x - keys[i - 1].x) * k;
    y += (keys[i].y - keys[i - 1].y) * k;
  }
  if (push) s *= 1 + push[1] * tween(f, 0, push[0], 0, 1, Easing.bezier(0.3, 0, 0.7, 1));
  s *= 1 + 0.006 * drift * Math.sin(f / 60);
  x += Math.sin(f / 47) * 7 * drift;
  y += Math.cos(f / 61) * 4 * drift;
  const tx = clamp(960 - x * s, 1920 * (1 - s), 0);
  const ty = clamp(540 - y * s, 1080 * (1 - s), 0);
  return (
    <div
      style={{
        position: 'absolute',
        left: 0,
        top: 0,
        width: 1920,
        height: 1080,
        transformOrigin: '0 0',
        transform: `translate(${tx}px, ${ty}px) scale(${s})`,
      }}
    >
      {children}
    </div>
  );
};

export const Full: React.FC<{src: string; style?: React.CSSProperties}> = ({src, style}) => (
  <Img
    src={staticFile(src)}
    style={{position: 'absolute', left: 0, top: 0, width: 1920, height: 1080, objectFit: 'cover', ...style}}
  />
);

/** A second state of the same screen, revealed by a wipe with a lit edge or by a quick dissolve. */
export const Reveal2: React.FC<{src: string; at: number; wipe?: boolean; len?: number}> = ({src, at, wipe, len = 30}) => {
  const f = useCurrentFrame();
  const p = tween(f, at, at + len, 0, 1, Easing.bezier(0.65, 0, 0.2, 1));
  if (p <= 0) return null;
  return (
    <>
      <Full src={src} style={wipe ? {clipPath: `inset(0 ${(1 - p) * 100}% 0 0)`} : {opacity: p}} />
      {wipe && p < 1 ? (
        <div
          style={{
            position: 'absolute',
            top: 0,
            height: 1080,
            left: p * 1920 - 2,
            width: 4,
            background: T.cream,
            boxShadow: '0 0 60px 14px rgba(247,242,234,.6)',
          }}
        />
      ) : null}
    </>
  );
};

export type Way = {f: number; x: number; y: number; click?: boolean};

/** The buyer's pointer. It travels on arcs with light-spring physics and leaves a ripple where it clicks. */
export const Cursor: React.FC<{start: [number, number]; path: Way[]; from?: number; until?: number}> = ({
  start,
  path,
  from = 0,
  until = 1e9,
}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  let [x, y] = start;
  let px = start[0];
  let py = start[1];
  for (const w of path) {
    // the click lands when the pointer has arrived: travel starts 26 frames earlier
    const t0 = w.f - 26;
    const kx = spring({frame: f - t0, fps, config: {...LIGHT, damping: 17}});
    const ky = spring({frame: f - t0 - 2, fps, config: {...LIGHT, damping: 17, stiffness: 150}});
    x += (w.x - px) * kx;
    y += (w.y - py) * ky;
    px = w.x;
    py = w.y;
  }
  if (f < from || f > until + 12) return null;
  const clicks = path.filter((w) => w.click);
  let press = 1;
  for (const c of clicks) press -= 0.22 * Math.max(0, 1 - Math.abs(f - c.f) / 5);
  const op = tween(f, from, from + 10) * (1 - tween(f, until, until + 12));
  return (
    <>
      {clicks.map((c) => {
        const r = tween(f, c.f, c.f + 34, 0, 1, OUT_EXPO);
        if (f < c.f || r >= 1) return null;
        return (
          <div
            key={c.f}
            style={{
              position: 'absolute',
              left: c.x - 60,
              top: c.y - 60,
              width: 120,
              height: 120,
              borderRadius: 999,
              border: `2px solid ${T.cream}`,
              background: 'rgba(247,242,234,.14)',
              transform: `scale(${0.2 + r})`,
              opacity: 1 - r,
            }}
          />
        );
      })}
      <div
        style={{
          position: 'absolute',
          left: x - 17,
          top: y - 17 + Math.sin(f / 25) * 2,
          width: 34,
          height: 34,
          borderRadius: 999,
          background: 'rgba(247,242,234,.92)',
          border: '2px solid rgba(35,26,29,.55)',
          boxShadow: '0 6px 22px rgba(0,0,0,.45), 0 0 0 7px rgba(247,242,234,.16)',
          transform: `scale(${press})`,
          opacity: op,
        }}
      />
    </>
  );
};

/** A line of type, spoken once: words arrive in each other's slipstream, then leave together. */
export const Say: React.FC<{
  children: string;
  at: number;
  out: number;
  x?: number;
  y: number;
  size?: number;
  italic?: boolean;
  align?: 'left' | 'center' | 'right';
  sans?: boolean;
  weight?: number;
  color?: string;
  track?: number;
}> = ({children, at, out, x = 0, y, size = 60, italic, align = 'left', sans, weight, color = T.cream, track = 0}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  if (f < at || f > out + 20) return null;
  const words = children.split(' ');
  const leave = tween(f, out, out + 18, 0, 1, IN_QUART);
  const pos: React.CSSProperties =
    align === 'center'
      ? {left: 0, width: 1920, justifyContent: 'center'}
      : align === 'right'
        ? {right: x, justifyContent: 'flex-end'}
        : {left: x};
  return (
    <div
      style={{
        position: 'absolute',
        top: y,
        display: 'flex',
        gap: size * 0.27,
        ...pos,
        opacity: 1 - leave,
        transform: `translateY(${-leave * 26}px)`,
        filter: leave > 0.05 ? `blur(${leave * 6}px)` : undefined,
      }}
    >
      {words.map((w, i) => {
        const k = spring({frame: f - at - i * 4, fps, config: LIGHT});
        const o = tween(f - at - i * 4, 0, 10);
        return (
          <span
            key={i}
            style={{
              fontFamily: sans ? T.sans : T.serif,
              fontWeight: weight ?? (sans ? 600 : 500),
              fontStyle: italic ? 'italic' : 'normal',
              fontSize: size,
              letterSpacing: track,
              color,
              whiteSpace: 'nowrap',
              opacity: o,
              transform: `translate(${(1 - k) * -22}px, ${(1 - k) * 34 + Math.sin((f + i * 30) / 25) * 2.5}px)`,
              filter: o < 1 ? `blur(${(1 - o) * 8}px)` : undefined,
              textShadow: '0 2px 26px rgba(10,5,7,.75), 0 1px 3px rgba(10,5,7,.6)',
            }}
          >
            {w}
          </span>
        );
      })}
    </div>
  );
};

/** Soft darkening where a line sits, so type never fights the picture. */
export const Scrim: React.FC<{side: 'bottom' | 'top' | 'left'; k?: number}> = ({side, k = 0.72}) => {
  const g =
    side === 'bottom'
      ? `linear-gradient(0deg, rgba(14,8,10,${k}) 0%, transparent 34%)`
      : side === 'top'
        ? `linear-gradient(180deg, rgba(14,8,10,${k}) 0%, transparent 34%)`
        : `linear-gradient(90deg, rgba(14,8,10,${k}) 0%, transparent 46%)`;
  return <AbsoluteFill style={{background: g}} />;
};

/** Foreground air: a few bright streamlines on the near plane, gusting on every scene change. */
export const Streaks: React.FC<{gusts: number[]}> = ({gusts}) => {
  const f = useCurrentFrame();
  let push = 0;
  for (const g of gusts) push += 1500 * tween(f, g - 18, g + 22, 0, 1, Easing.bezier(0.5, 0, 0.2, 1));
  return (
    <AbsoluteFill style={{mixBlendMode: 'screen'}}>
      <svg
        width={1920}
        height={1080}
        style={{transform: `translate(${Math.sin(f / 140) * 24}px, ${Math.cos(f / 170) * 13}px) scale(1.06)`}}
      >
        <defs>
          <linearGradient id="streak" x1="0" x2="1">
            <stop offset="0" stopColor={T.cream} stopOpacity={0} />
            <stop offset="0.7" stopColor={T.cream} />
            <stop offset="1" stopColor="#f0c9d0" stopOpacity={0} />
          </linearGradient>
        </defs>
        {new Array(7).fill(0).map((_, i) => {
          const y = 90 + i * 150 + Math.sin(i * 3.1) * 40;
          const a = Math.sin(f / 80 + i) * 80;
          const b = Math.cos(f / 100 + i * 1.7) * 110;
          const len = 240 + (i % 3) * 120;
          return (
            <path
              key={i}
              d={`M -200 ${y} C 500 ${y + a}, 1350 ${y - b}, 2120 ${y + a * 0.5}`}
              stroke="url(#streak)"
              strokeOpacity={0.16 + (i % 3) * 0.04}
              strokeWidth={i % 3 === 0 ? 2.4 : 1.5}
              strokeLinecap="round"
              strokeDasharray={`${len} ${2600 - len}`}
              strokeDashoffset={-(f * (7 + (i % 4) * 2.2) + push * (1 + (i % 3) * 0.3) + i * 517)}
              fill="none"
            />
          );
        })}
      </svg>
    </AbsoluteFill>
  );
};
