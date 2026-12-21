import React from 'react';
import {AbsoluteFill, Audio, Easing, OffthreadVideo, Sequence, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {Airflow, Finish, Flight, Glass, Phone, Screen, T, tween, Wordmark} from './lib';
import {Cam, Cursor, Enter, Full, Reveal2, Say, Scrim, Shot, Streaks, TAIL} from './cine';

// The grid: 100 BPM, one bar = 144 frames at 60 fps. Every cut, click and wipe sits on it (see score.py).
const BAR = 144;
const CUTS = {
  open: [0, 3 * BAR],
  title: [432, BAR],
  buyer: [576, 2 * BAR],
  city: [864, 2 * BAR],
  tower: [1152, 3 * BAR],
  inside: [1584, 2 * BAR],
  looks: [1872, 4 * BAR],
  garden: [2448, 72],
  kitchen: [2520, 72],
  living: [2592, BAR],
  offer: [2736, 2 * BAR],
  sales: [3024, 2 * BAR],
  reach: [3312, 2 * BAR],
  model: [3600, 2 * BAR],
  payoff: [3888, 3 * BAR],
} as const;
export const TOTAL = 4320;
const S = 'shots2/';
const S1 = 'shots/';

const Open: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <>
      <Airflow />
      <AbsoluteFill style={{opacity: tween(f, 60, 400) * 0.34}}>
        <Cam keys={[{f: 0, s: 1.3, x: 960, y: 620}]} push={[432, 0.12]}>
          <Full src="img/alia-evening-3840.webp" style={{filter: 'saturate(.7)'}} />
        </Cam>
      </AbsoluteFill>
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 50%, rgba(20,14,16,.2), rgba(20,14,16,.92) 75%)'}} />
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

const Buyer: React.FC = () => (
  <>
    <Cam
      keys={[
        {f: 0, s: 1.05, x: 960, y: 540},
        {f: 96, s: 1.55, x: 620, y: 800},
      ]}
    >
      <Full src={S + 'start.jpg'} />
      <Cursor start={[1240, 560]} from={70} path={[{f: 216, x: 200, y: 989, click: true}]} />
    </Cam>
  </>
);

const City: React.FC = () => (
  <>
    <Cam
      keys={[
        {f: 0, s: 1.08, x: 900, y: 520},
        {f: 150, s: 1.22, x: 1010, y: 640},
      ]}
      push={[288, 0.05]}
    >
      <Full src={S1 + 'city.jpg'} />
      <Cursor start={[420, 380]} from={120} path={[{f: 252, x: 1145, y: 1031, click: true}]} />
    </Cam>
    <Scrim side="top" k={0.8} />
    <Say at={34} out={206} x={110} y={132} size={70}>
      Tripoli, in three dimensions.
    </Say>
  </>
);

const Tower: React.FC = () => (
  <>
    <Cam
      keys={[
        {f: 0, s: 1.04, x: 960, y: 540},
        {f: 150, s: 1.5, x: 960, y: 860},
        {f: 236, s: 1.04, x: 960, y: 540},
        {f: 356, s: 1.5, x: 1180, y: 850},
      ]}
    >
      <Full src={S + 'tower_b3.jpg'} />
      <Reveal2 src={S + 'tower_ad.jpg'} at={144} len={12} />
      <Reveal2 src={S + 'tower_evening_ad.jpg'} at={288} wipe len={44} />
      <Cursor
        start={[1380, 420]}
        from={40}
        path={[
          {f: 132, x: 560, y: 770, click: true},
          {f: 276, x: 1650, y: 40, click: true},
          {f: 404, x: 1370, y: 999, click: true},
        ]}
      />
    </Cam>
  </>
);

const Inside: React.FC<{dur: number}> = ({dur}) => (
  <>
    <OffthreadVideo
      muted
      playbackRate={240 / (dur + TAIL + 4)}
      src={staticFile('clip/street-to-salon.mp4')}
      style={{position: 'absolute', width: 1920, height: 1080, objectFit: 'cover'}}
    />
    <Scrim side="bottom" k={0.6} />
    <Say at={40} out={dur - 50} x={110} y={850} size={120}>
      Step inside.
    </Say>
  </>
);

const LOOKS = [
  {n: 'Original', d: 'Included in the price', s: 'salon_original.jpg', x: 78, w: 92},
  {n: 'Dark luxury', d: '+ $52,000', s: 'salon_luxury.jpg', x: 187, w: 118},
  {n: 'Modern classic', d: '+ $48,000', s: 'salon_classic.jpg', x: 322, w: 147},
  {n: 'Levantine', d: '+ $45,000', s: 'salon_levantine.jpg', x: 454, w: 108},
];

const Looks: React.FC<{dur: number}> = ({dur}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  // a small camera kick on every change of design
  let kick = 0;
  for (let i = 1; i < 4; i++) {
    const a = f - i * BAR;
    if (a >= 0) kick += 0.035 * Math.exp(-a / 14) * Math.cos(a / 9);
  }
  void fps;
  return (
    <>
      <AbsoluteFill style={{transform: `scale(${1 + kick})`}}>
        <Cam keys={[{f: 0, s: 1.06, x: 1010, y: 520}]} push={[dur, 0.07]}>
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
      </AbsoluteFill>
      <Scrim side="top" k={0.6} />
      <AbsoluteFill style={{background: 'radial-gradient(900px 520px at 12% 16%, rgba(14,8,10,.6), transparent 70%)'}} />
      {LOOKS.map((l, i) => {
        const at = i * BAR + (i ? 14 : 30);
        const out = (i + 1) * BAR - (i === 3 ? 30 : 18);
        return (
          <React.Fragment key={l.n}>
            <Say at={at} out={out} x={110} y={120} size={128}>
              {l.n}
            </Say>
            <Say at={at + 10} out={out} x={116} y={286} size={36} sans weight={500} color="rgba(247,242,234,.86)">
              {l.d}
            </Say>
          </React.Fragment>
        );
      })}
    </>
  );
};

const Room: React.FC<{src: string; name: string; dur: number; from: [number, number]; to: [number, number]}> = ({
  src,
  name,
  dur,
  from,
  to,
}) => (
  <>
    <Cam
      keys={[
        {f: 0, s: 1.16, x: from[0], y: from[1]},
        {f: 4, s: 1.16, x: to[0], y: to[1]},
      ]}
      push={[dur, 0.04]}
    >
      <Full src={S + src} />
    </Cam>
    <Scrim side="bottom" k={0.62} />
    <Say at={12} out={dur - 8} x={110} y={880} size={84}>
      {name}
    </Say>
  </>
);

const Offer: React.FC = () => (
  <>
    <Cam
      keys={[
        {f: 0, s: 1.04, x: 960, y: 540},
        {f: 34, s: 1.85, x: 1640, y: 330},
        {f: 150, s: 1.85, x: 1640, y: 800},
      ]}
    >
      <Full src={S + 'offer.jpg'} />
      <Cursor start={[1560, 620]} from={120} path={[{f: 216, x: 1690, y: 929, click: true}]} />
    </Cam>
    <Scrim side="left" k={0.66} />
    <Say at={52} out={236} x={110} y={436} size={72}>
      An offer they shape
    </Say>
    <Say at={62} out={236} x={110} y={528} size={72} italic>
      themselves.
    </Say>
    <Say at={84} out={236} x={114} y={640} size={26} sans weight={500} color="rgba(247,242,234,.7)">
      Sample figures
    </Say>
  </>
);

const Sales: React.FC = () => (
  <>
    <Cam
      keys={[
        {f: 0, s: 1.5, x: 760, y: 300},
        {f: 20, s: 1.6, x: 1050, y: 330},
        {f: 150, s: 1.5, x: 980, y: 600},
      ]}
    >
      <Full src={S + 'sales.jpg'} />
      <Reveal2 src={S + 'sales_demand.jpg'} at={144} len={18} />
    </Cam>
    <div style={{position: 'absolute', left: 0, right: 0, top: 940, display: 'flex', justifyContent: 'center'}}>
      <Flight light plane={1.35} delay={30} out={250} from={{x: -260, y: 90}} style={{position: 'relative'}}>
        <Glass r={999} pad="20px 40px" tint="rgba(34,24,27,.78)" style={{display: 'flex', alignItems: 'center', gap: 22}}>
          <span style={{fontFamily: T.serif, fontSize: 42, color: T.cream, whiteSpace: 'nowrap'}}>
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
            delay={14 + i * 5}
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
      <Say at={44} out={out - 6} y={896} size={66} align="center">
        In Arabic. In English. In their hand.
      </Say>
    </>
  );
};

const Model: React.FC<{dur: number}> = ({dur}) => (
  <>
    <Cam
      keys={[
        {f: 0, s: 1.05, x: 960, y: 540},
        {f: 30, s: 1.42, x: 1180, y: 560},
        {f: 150, s: 1.1, x: 960, y: 560},
      ]}
      push={[dur, 0.05]}
    >
      <Full src={S1 + 'v_unit.jpg'} />
      <Reveal2 src={S1 + 'v_walk_dining.jpg'} at={144} len={14} />
      <Cursor start={[900, 300]} from={40} until={150} path={[{f: 132, x: 1741, y: 958, click: true}]} />
    </Cam>
    <Scrim side="bottom" k={0.78} />
    <Say at={36} out={dur - 34} y={916} size={60} align="center">
      Underneath it all, the building you can walk.
    </Say>
  </>
);

const Payoff: React.FC<{dur: number}> = ({dur}) => {
  const f = useCurrentFrame();
  const flash = 1 - tween(f, 0, 30);
  return (
    <>
      <Cam keys={[{f: 0, s: 1.02, x: 960, y: 600}]} push={[dur, 0.1]} drift={0.6}>
        <Full src="img/alia-evening-3840.webp" />
      </Cam>
      <AbsoluteFill
        style={{
          background:
            'linear-gradient(90deg, rgba(14,8,10,.9) 0%, rgba(14,8,10,.6) 38%, rgba(14,8,10,.1) 70%), linear-gradient(0deg, rgba(14,8,10,.7), transparent 40%)',
        }}
      />
      <AbsoluteFill style={{background: `rgba(247,242,234,${0.22 * flash})`}} />
      <Flight delay={26} from={{x: -300, y: 120}} style={{left: 120, top: 312}}>
        <Wordmark size={124} align="left" />
      </Flight>
      <Say at={74} out={9999} x={124} y={560} size={62} italic>
        From the skyline to the sofa.
      </Say>
      <Say at={126} out={9999} x={126} y={676} size={27} sans weight={500} color="rgba(247,242,234,.86)" track={0.5}>
        City to Home, by Advantage Spaces
      </Say>
      <div
        style={{
          position: 'absolute',
          left: 126,
          bottom: 66,
          fontFamily: T.sans,
          fontSize: 21,
          color: 'rgba(247,242,234,.8)',
          opacity: tween(f, 160, 200),
        }}
      >
        Artist&rsquo;s impressions. Sample prices and data.
      </div>
      <AbsoluteFill style={{background: '#0a0607', opacity: tween(f, dur - 70, dur - 6, 0, 1, Easing.bezier(0.4, 0, 0.8, 0.6))}} />
    </>
  );
};

type K = keyof typeof CUTS;
// How each shot arrives. The shot before it leaves the matching way.
const ENTER: Record<K, Enter> = {
  open: 'fade',
  title: 'zoom',
  buyer: 'zoom',
  city: 'zoom',
  tower: 'left',
  inside: 'zoom',
  looks: 'zoom',
  garden: 'left',
  kitchen: 'right',
  living: 'left',
  offer: 'up',
  sales: 'left',
  reach: 'right',
  model: 'zoom',
  payoff: 'fade',
};
const INTO: Partial<Record<K, [number, number]>> = {
  title: [960, 540],
  buyer: [200, 989],
  tower: [1370, 999],
  inside: [960, 560],
  reach: [960, 540],
};
const ORDER = Object.keys(CUTS) as K[];

export const Reveal: React.FC = () => {
  const body = (k: K, d: number) => {
    switch (k) {
      case 'open':
        return <Open />;
      case 'title':
        return <Title />;
      case 'buyer':
        return <Buyer />;
      case 'city':
        return <City />;
      case 'tower':
        return <Tower />;
      case 'inside':
        return <Inside dur={d} />;
      case 'looks':
        return <Looks dur={d} />;
      case 'garden':
        return <Room src="garden.jpg" name="The garden" dur={d} from={[800, 560]} to={[1040, 540]} />;
      case 'kitchen':
        return <Room src="kitchen.jpg" name="The kitchen" dur={d} from={[1100, 540]} to={[880, 520]} />;
      case 'living':
        return <Room src="living.jpg" name="The living room" dur={d} from={[820, 560]} to={[1040, 520]} />;
      case 'offer':
        return <Offer />;
      case 'sales':
        return <Sales />;
      case 'reach':
        return <Reach dur={d} />;
      case 'model':
        return <Model dur={d} />;
      default:
        return <Payoff dur={d} />;
    }
  };
  return (
    <AbsoluteFill style={{background: T.night}}>
      <Audio src={staticFile('audio/score.wav')} />
      {ORDER.map((k, i) => {
        const [from, d] = CUTS[k];
        const next = ORDER[i + 1];
        const last = !next;
        return (
          <Sequence key={k} name={k} from={from} durationInFrames={last ? d : d + TAIL}>
            <Shot dur={d} enter={ENTER[k]} leave={last ? 'none' : ENTER[next]} into={INTO[k]}>
              {body(k, d)}
            </Shot>
          </Sequence>
        );
      })}
      <Streaks gusts={ORDER.slice(1).map((k) => CUTS[k][0])} />
      <Finish />
    </AbsoluteFill>
  );
};
