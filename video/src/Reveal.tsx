import React from 'react';
import {AbsoluteFill, Audio, Easing, Img, OffthreadVideo, Sequence, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {Airflow, Finish, Flight, Glass, Phone, Screen, T, tween, Wordmark} from './lib';
import {Cam, Cursor, Enter, Full, Reveal2, Say, Scrim, Shot, Streaks, TAIL} from './cine';

// The grid: 100 BPM, one beat = 36 frames, one bar = 144 frames at 60 fps.
// Every cut, click and wipe sits on it; score.py carries the same numbers.
const BAR = 144;
const CUTS = {
  open: [0, 432],
  title: [432, 144],
  inside: [576, 288],
  looks: [864, 576],
  walk1: [1440, 216],
  walk2: [1656, 216],
  walk3: [1872, 216],
  tower: [2088, 360],
  buyer: [2448, 288],
  offer: [2736, 288],
  sales: [3024, 288],
  city: [3312, 288],
  model: [3600, 216],
  reach: [3816, 216],
  outro: [4032, 864],
} as const;
export const TOTAL = 4896;
const S = 'shots2/';
const S1 = 'shots/';
// Product screens are shown whole: the camera stays within a few percent of full frame
// so no control or figure is cropped. Only the offer sheet and the dashboard get a modest move in.
const WHOLE = {s: 1.02, x: 960, y: 540};

const Open: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <>
      <Airflow />
      <AbsoluteFill style={{opacity: tween(f, 20, 300) * 0.5}}>
        <Cam keys={[{f: 0, s: 1.2, x: 1000, y: 520}]} push={[432, 0.1]}>
          <Full src={S + 'salon_original.jpg'} style={{filter: 'saturate(.75)'}} />
        </Cam>
      </AbsoluteFill>
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 50%, rgba(20,14,16,.35), rgba(20,14,16,.94) 78%)'}} />
      <Say at={30} out={140} y={486} size={76} align="center">
        A home in Tripoli.
      </Say>
      <Say at={162} out={272} y={486} size={76} align="center" italic>
        A buyer in Sydney.
      </Say>
      <Say at={296} out={404} y={486} size={76} align="center">
        Nine hours apart.
      </Say>
    </>
  );
};

const Title: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const k = spring({frame: f, fps, config: {mass: 1.2, damping: 18, stiffness: 140}});
  const flash = 1 - tween(f, 0, 26);
  return (
    <>
      <Airflow />
      <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 50%, rgba(247,242,234,${0.34 * flash}), transparent 60%)`}} />
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}>
        <div
          style={{
            fontFamily: T.serif,
            fontWeight: 500,
            fontSize: 190,
            color: T.cream,
            whiteSpace: 'nowrap',
            letterSpacing: (1 - k) * 26,
            transform: `scale(${1.28 - 0.28 * k + 0.012 * Math.sin(f / 25)})`,
            filter: k < 0.97 ? `blur(${(1 - k) * 18}px)` : undefined,
            opacity: tween(f, 0, 8),
            textShadow: '0 0 90px rgba(201,145,157,.35)',
          }}
        >
          City to Home
        </div>
      </AbsoluteFill>
    </>
  );
};

/** One of the tour's own walking clips, full frame. */
const Clip: React.FC<{src: string; len: number; dur: number; label?: string; labelAt?: number; big?: boolean}> = ({
  src,
  len,
  dur,
  label,
  labelAt = 40,
  big,
}) => (
  <>
    <OffthreadVideo
      muted
      playbackRate={(len * 60) / (dur + TAIL + 4)}
      src={staticFile('clip/' + src)}
      style={{position: 'absolute', width: 1920, height: 1080, objectFit: 'cover'}}
    />
    <Scrim side="bottom" k={0.6} />
    {label ? (
      <Say at={labelAt} out={dur - 26} x={110} y={big ? 850 : 880} size={big ? 120 : 84}>
        {label}
      </Say>
    ) : null}
  </>
);

const LOOKS = [
  {n: 'Original', d: 'Included in the price', s: 'salon_original.jpg', x: 78},
  {n: 'Dark luxury', d: '+ $52,000', s: 'salon_luxury.jpg', x: 187},
  {n: 'Modern classic', d: '+ $48,000', s: 'salon_classic.jpg', x: 322},
  {n: 'Levantine', d: '+ $45,000', s: 'salon_levantine.jpg', x: 454},
];

const Looks: React.FC<{dur: number}> = ({dur}) => (
  <>
    <Cam keys={[{f: 0, ...WHOLE}]} push={[dur, 0.012]} drift={0.5}>
      <Full src={S + LOOKS[0].s} />
      {LOOKS.slice(1).map((l, i) => (
        <Reveal2 key={l.n} src={S + l.s} at={(i + 1) * BAR} wipe len={40} />
      ))}
      <Cursor
        start={[700, 760]}
        from={70}
        path={LOOKS.slice(1).map((l, i) => ({f: (i + 1) * BAR - 12, x: l.x + 20, y: 1020, click: true}))}
      />
    </Cam>
    <AbsoluteFill style={{background: 'radial-gradient(1000px 560px at 14% 20%, rgba(14,8,10,.62), transparent 70%)'}} />
    {LOOKS.map((l, i) => {
      const at = i * BAR + (i ? 14 : 30);
      const out = (i + 1) * BAR - (i === 3 ? 30 : 18);
      return (
        <React.Fragment key={l.n}>
          <Say at={at} out={out} x={110} y={150} size={118}>
            {l.n}
          </Say>
          <Say at={at + 10} out={out} x={116} y={304} size={34} sans weight={500} color="rgba(247,242,234,.88)">
            {l.d}
          </Say>
        </React.Fragment>
      );
    })}
  </>
);

const Tower: React.FC<{dur: number}> = ({dur}) => (
  <Cam keys={[{f: 0, ...WHOLE}]} push={[dur, 0.012]} drift={0.5}>
    <Full src={S + 'tower_b3.jpg'} />
    <Reveal2 src={S + 'tower_ad.jpg'} at={96} len={12} />
    <Reveal2 src={S + 'tower_evening_ad.jpg'} at={228} wipe len={46} />
    <Cursor
      start={[1380, 420]}
      from={30}
      until={300}
      path={[
        {f: 84, x: 560, y: 770, click: true},
        {f: 216, x: 1650, y: 40, click: true},
      ]}
    />
  </Cam>
);

const Buyer: React.FC<{dur: number}> = ({dur}) => (
  <Cam keys={[{f: 0, ...WHOLE}]} push={[dur, 0.012]} drift={0.5}>
    <Full src={S + 'start.jpg'} />
    <Cursor start={[1240, 520]} from={60} path={[{f: 216, x: 200, y: 989, click: true}]} />
  </Cam>
);

const Offer: React.FC = () => (
  <>
    <Cam
      keys={[
        {f: 0, ...WHOLE},
        {f: 40, s: 1.3, x: 1500, y: 415},
        {f: 150, s: 1.3, x: 1500, y: 700},
      ]}
      drift={0.5}
    >
      <Full src={S + 'offer.jpg'} />
      <Cursor start={[1560, 560]} from={120} path={[{f: 216, x: 1690, y: 929, click: true}]} />
    </Cam>
    <Scrim side="left" k={0.62} />
    <Say at={56} out={236} x={110} y={436} size={72}>
      An offer they shape
    </Say>
    <Say at={66} out={236} x={110} y={528} size={72} italic>
      themselves.
    </Say>
    <Say at={88} out={236} x={114} y={640} size={26} sans weight={500} color="rgba(247,242,234,.75)">
      Sample figures
    </Say>
  </>
);

const Sales: React.FC = () => (
  <>
    <Cam
      keys={[
        {f: 0, s: 1.14, x: 960, y: 470},
        {f: 150, s: 1.14, x: 960, y: 560},
      ]}
      drift={0.5}
    >
      <Full src={S + 'sales.jpg'} />
      <Reveal2 src={S + 'sales_demand.jpg'} at={144} len={18} />
    </Cam>
    <div style={{position: 'absolute', left: 0, right: 0, top: 946, display: 'flex', justifyContent: 'center'}}>
      <Flight light plane={1.35} delay={30} out={250} from={{x: -260, y: 90}} style={{position: 'relative'}}>
        <Glass r={999} pad="18px 38px" tint="rgba(34,24,27,.82)" style={{display: 'flex', alignItems: 'center', gap: 22}}>
          <span style={{fontFamily: T.serif, fontSize: 40, color: T.cream, whiteSpace: 'nowrap'}}>
            The sales team watches demand form.
          </span>
          <span
            style={{
              fontFamily: T.sans,
              fontWeight: 700,
              fontSize: 16,
              letterSpacing: 2,
              textTransform: 'uppercase',
              color: T.cream,
              background: T.wine,
              borderRadius: 999,
              padding: '6px 14px',
              whiteSpace: 'nowrap',
            }}
          >
            Sample data
          </span>
        </Glass>
      </Flight>
    </div>
  </>
);

const City: React.FC<{dur: number}> = ({dur}) => (
  <>
    <Cam keys={[{f: 0, s: 1.03, x: 960, y: 540}]} push={[dur, 0.05]}>
      <Full src={S1 + 'city.jpg'} />
    </Cam>
    <Scrim side="top" k={0.8} />
    <Say at={30} out={dur - 40} x={110} y={132} size={66}>
      And the city around it, in three dimensions.
    </Say>
  </>
);

const Model: React.FC<{dur: number}> = ({dur}) => (
  <>
    <Cam keys={[{f: 0, ...WHOLE}]} push={[dur, 0.03]} drift={0.5}>
      <Full src={S1 + 'v_unit.jpg'} />
      <Reveal2 src={S1 + 'v_walk_dining.jpg'} at={108} len={14} />
      <Cursor start={[900, 300]} from={24} until={112} path={[{f: 96, x: 1741, y: 958, click: true}]} />
    </Cam>
    <Scrim side="bottom" k={0.78} />
    <Say at={30} out={dur - 30} y={916} size={58} align="center">
      Underneath it all, the building you can walk.
    </Say>
  </>
);

const Reach: React.FC<{dur: number}> = ({dur}) => {
  const out = dur - 30;
  const phones = ['m_start.jpg', 'm_tower.jpg', 'm_salon.jpg'];
  return (
    <>
      <Airflow />
      <AbsoluteFill style={{perspective: 2200}}>
        <Flight delay={0} from={{x: -700, y: 160}} out={out} exit={{x: -900, y: -120}} style={{left: 96, top: 172}}>
          <div style={{transform: 'rotateY(13deg) rotateX(2deg)', transformOrigin: '0 50%'}}>
            <Screen src={S1 + 'ar_tower.jpg'} w={1040} dur={dur} phase={20} />
          </div>
        </Flight>
        {phones.map((p, i) => (
          <Flight
            key={p}
            plane={1.35}
            delay={10 + i * 5}
            from={{x: 640, y: (i % 2 ? 1 : -1) * 240}}
            out={out + i * 3}
            exit={{x: 800, y: -200}}
            phase={i * 43}
            style={{left: 1060 + i * 262, top: 150 + (i % 2) * 86}}
          >
            <div style={{transform: `rotateY(${-16 + i * 3}deg) rotateX(2deg)`}}>
              <Phone src={S1 + p} w={236} phase={i * 100} />
            </div>
          </Flight>
        ))}
      </AbsoluteFill>
      <Say at={36} out={out - 6} y={896} size={66} align="center">
        In Arabic. In English. In their hand.
      </Say>
    </>
  );
};

// ------------------------------------------------------------------ trailer outro
const CARDS = [
  {t: 'EVERY HOME', img: S + 'tower_evening_ad.jpg'},
  {t: 'EVERY ROOM', img: S + 'garden.jpg'},
  {t: 'EVERY DESIGN', img: S + 'salon_luxury.jpg'},
  {t: 'ONE LINK', img: S + 'salon_levantine.jpg'},
];
const HIT = Easing.bezier(0.1, 0.9, 0.2, 1);
const CREEP = Easing.bezier(0.1, 0.7, 0.3, 1);

/** Text that hits on the beat, creeps forward while it holds, and is gone before the next one. */
const Card: React.FC<{at: number; hold: number; size?: number; track?: number; children: React.ReactNode}> = ({
  at,
  hold,
  size = 92,
  track = 22,
  children,
}) => {
  const f = useCurrentFrame();
  if (f < at || f > at + hold) return null;
  const a = f - at;
  const o = tween(a, 0, 4, 0, 1, HIT) * (1 - tween(a, hold - 7, hold - 1));
  const glow = 1 - tween(a, 0, 18);
  return (
    <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', opacity: o}}>
      <div
        style={{
          fontFamily: T.sans,
          fontWeight: 500,
          fontSize: size,
          letterSpacing: track + tween(a, 0, hold, 0, 6, CREEP),
          paddingLeft: track,
          color: T.cream,
          whiteSpace: 'nowrap',
          transform: `scale(${tween(a, 0, hold, 1.07, 1.0, CREEP)})`,
          textShadow: `0 0 ${40 + glow * 60}px rgba(247,242,234,${0.15 + glow * 0.6})`,
        }}
      >
        {children}
      </div>
    </AbsoluteFill>
  );
};

/** A burst of picture between two cards. */
const Burst: React.FC<{at: number; len: number; src: string}> = ({at, len, src}) => {
  const f = useCurrentFrame();
  if (f < at || f > at + len) return null;
  const a = f - at;
  const o = tween(a, 0, 3, 0, 1, HIT) * (1 - tween(a, len - 6, len));
  return (
    <AbsoluteFill style={{opacity: o, transform: `scale(${tween(a, 0, len, 1.14, 1.04, CREEP)})`}}>
      <Full src={src} />
      <AbsoluteFill style={{background: `rgba(247,242,234,${0.35 * (1 - tween(a, 0, 8))})`}} />
    </AbsoluteFill>
  );
};

const Outro: React.FC<{dur: number}> = ({dur}) => {
  const f = useCurrentFrame();
  const W = 288; // the project's wordmark
  const BY = 432;
  const LOGO = 504;
  const lf = f - LOGO;
  const sweep = tween(lf, 20, 110, -20, 120, Easing.bezier(0.4, 0, 0.3, 1));
  return (
    <AbsoluteFill style={{background: '#000'}}>
      {CARDS.map((c, i) => (
        <React.Fragment key={c.t}>
          <Card at={i * 72} hold={47}>
            {c.t}
          </Card>
          <Burst at={i * 72 + 47} len={25} src={c.img} />
        </React.Fragment>
      ))}
      {f >= W && f < BY ? (
        <AbsoluteFill style={{opacity: tween(f, W, W + 4, 0, 1, HIT) * (1 - tween(f, BY - 10, BY - 2))}}>
          <AbsoluteFill style={{transform: `scale(${tween(f, W, BY, 1.1, 1.02, CREEP)})`}}>
            <Full src="img/alia-evening-3840.webp" style={{filter: 'brightness(.42)'}} />
          </AbsoluteFill>
          <AbsoluteFill style={{background: `rgba(247,242,234,${0.3 * (1 - tween(f, W, W + 12))})`}} />
          <AbsoluteFill
            style={{alignItems: 'center', justifyContent: 'center', transform: `scale(${tween(f, W, BY, 1.06, 1.0, CREEP)})`}}
          >
            <Wordmark size={170} />
          </AbsoluteFill>
        </AbsoluteFill>
      ) : null}
      <Card at={BY} hold={70} size={34} track={16}>
        AN INTERACTIVE EXPERIENCE BY
      </Card>
      {lf >= 0 ? (
        <AbsoluteFill style={{opacity: 1 - tween(f, dur - 62, dur - 8, 0, 1, Easing.bezier(0.4, 0, 0.8, 0.6))}}>
          <AbsoluteFill
            style={{
              alignItems: 'center',
              justifyContent: 'center',
              opacity: tween(lf, 0, 5, 0, 1, HIT),
              transform: `scale(${tween(lf, 0, 360, 1.0, 1.07, Easing.bezier(0.1, 0.6, 0.4, 1))})`,
            }}
          >
            <Img src={staticFile('img/spaces-by-advantage.png')} style={{width: 1080, height: 1080, mixBlendMode: 'screen'}} />
          </AbsoluteFill>
          <AbsoluteFill
            style={{
              background: `linear-gradient(105deg, transparent ${sweep - 10}%, rgba(255,236,200,.16) ${sweep}%, transparent ${sweep + 10}%)`,
              mixBlendMode: 'screen',
            }}
          />
          <AbsoluteFill style={{background: `rgba(255,244,225,${0.5 * (1 - tween(lf, 0, 22))})`}} />
          <div
            style={{
              position: 'absolute',
              left: 0,
              right: 0,
              bottom: 64,
              textAlign: 'center',
              fontFamily: T.sans,
              fontSize: 20,
              letterSpacing: 0.6,
              color: 'rgba(247,242,234,.72)',
              opacity: tween(lf, 90, 130),
            }}
          >
            Artist&rsquo;s impressions. Sample prices and data.
          </div>
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};

type K = keyof typeof CUTS;
// How each shot arrives. The shot before it leaves the matching way.
const ENTER: Record<K, Enter> = {
  open: 'fade',
  title: 'zoom',
  inside: 'zoom',
  looks: 'zoom',
  walk1: 'left',
  walk2: 'right',
  walk3: 'left',
  tower: 'up',
  buyer: 'left',
  offer: 'zoom',
  sales: 'left',
  city: 'zoom',
  model: 'right',
  reach: 'zoom',
  outro: 'cut',
};
const INTO: Partial<Record<K, [number, number]>> = {buyer: [200, 989]};
const ORDER = Object.keys(CUTS) as K[];

export const Reveal: React.FC = () => {
  const f = useCurrentFrame();
  const body = (k: K, d: number) => {
    switch (k) {
      case 'open':
        return <Open />;
      case 'title':
        return <Title />;
      case 'inside':
        return <Clip src="street-to-salon.mp4" len={4} dur={d} label="Step inside." big />;
      case 'looks':
        return <Looks dur={d} />;
      case 'walk1':
        return <Clip src="salon-to-garden.mp4" len={4.24} dur={d} label="The garden" labelAt={96} />;
      case 'walk2':
        return <Clip src="salon-to-kitchen.mp4" len={4.24} dur={d} label="The kitchen" labelAt={96} />;
      case 'walk3':
        return <Clip src="kitchen-to-living.mp4" len={4.24} dur={d} label="The living room" labelAt={96} />;
      case 'tower':
        return <Tower dur={d} />;
      case 'buyer':
        return <Buyer dur={d} />;
      case 'offer':
        return <Offer />;
      case 'sales':
        return <Sales />;
      case 'city':
        return <City dur={d} />;
      case 'model':
        return <Model dur={d} />;
      case 'reach':
        return <Reach dur={d} />;
      default:
        return <Outro dur={d} />;
    }
  };
  const outroAt = CUTS.outro[0];
  return (
    <AbsoluteFill style={{background: T.night}}>
      <Audio src={staticFile('audio/score.wav')} />
      {ORDER.map((k, i) => {
        const [from, d] = CUTS[k];
        const next = ORDER[i + 1];
        const last = !next;
        // the outro is a hard cut to black on the downbeat, so the shot before it does not linger
        const cut = next === 'outro';
        return (
          <Sequence key={k} name={k} from={from} durationInFrames={last || cut ? d : d + TAIL}>
            <Shot dur={d} enter={ENTER[k]} leave={last || cut ? 'none' : ENTER[next]} into={INTO[k]}>
              {body(k, d)}
            </Shot>
          </Sequence>
        );
      })}
      <AbsoluteFill style={{opacity: 1 - tween(f, outroAt - 10, outroAt)}}>
        <Streaks gusts={ORDER.slice(1, -1).map((k) => CUTS[k][0])} />
      </AbsoluteFill>
      <Finish />
    </AbsoluteFill>
  );
};
