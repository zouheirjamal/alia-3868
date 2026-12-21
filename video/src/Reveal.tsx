import React from 'react';
import {
  AbsoluteFill,
  Easing,
  Img,
  OffthreadVideo,
  Sequence,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import {
  Airflow,
  Caption,
  Finish,
  Flight,
  Glass,
  LIGHT,
  Phone,
  Pill,
  PillRow,
  Screen,
  T,
  tween,
  Wordmark,
} from './lib';

// Beat sheet: [start, duration] in frames at 60 fps. See STORYBOARD.md.
export const BEATS = {
  hook: [0, 210],
  friction: [210, 240],
  buyer: [450, 300],
  city: [750, 300],
  building: [1050, 360],
  inside: [1410, 270],
  looks: [1680, 420],
  rooms: [2100, 300],
  offer: [2400, 360],
  sales: [2760, 300],
  reach: [3060, 300],
  model: [3360, 300],
  payoff: [3660, 300],
} as const;
export const TOTAL = 3960;

const S = 'shots/';
const CARD_W = 1100;

const Line: React.FC<{children: React.ReactNode; size?: number; italic?: boolean}> = ({children, size = 64, italic}) => (
  <div
    style={{
      fontFamily: T.serif,
      fontWeight: 500,
      fontSize: size,
      color: T.cream,
      fontStyle: italic ? 'italic' : 'normal',
      whiteSpace: 'nowrap',
      textAlign: 'center',
    }}
  >
    {children}
  </div>
);

const Center: React.FC<{y: number; children: React.ReactNode}> = ({y, children}) => (
  <div style={{position: 'absolute', left: 0, right: 0, top: y, display: 'flex', justifyContent: 'center'}}>
    {children}
  </div>
);

const Hook: React.FC = () => {
  const out = 182;
  return (
    <AbsoluteFill>
      <Center y={300}>
        <Flight delay={8} from={{x: -260, y: 120}} out={out} style={{position: 'relative'}}>
          <Wordmark size={132} />
        </Flight>
      </Center>
      <Center y={590}>
        <Flight light delay={64} from={{x: 220, y: 70}} out={out + 3} phase={30} style={{position: 'relative'}}>
          <Line size={58}>A home in Tripoli.</Line>
        </Flight>
      </Center>
      <Center y={672}>
        <Flight light delay={96} from={{x: -220, y: 70}} out={out + 6} phase={70} style={{position: 'relative'}}>
          <Line size={58} italic>
            A buyer in Sydney.
          </Line>
        </Flight>
      </Center>
    </AbsoluteFill>
  );
};

const Friction: React.FC = () => {
  const pills = [
    {t: 'A PDF brochure', x: 250, y: 300},
    {t: 'Static renders', x: 1120, y: 250},
    {t: 'Prices in the wrong currency', x: 420, y: 560},
    {t: 'A nine-hour time difference', x: 980, y: 730},
  ];
  return (
    <AbsoluteFill>
      <Center y={120}>
        <Flight light delay={4} from={{x: 0, y: 50}} out={112} style={{position: 'relative'}}>
          <div
            style={{
              fontFamily: T.sans,
              fontWeight: 700,
              fontSize: 22,
              letterSpacing: 5,
              textTransform: 'uppercase',
              color: T.rose,
            }}
          >
            What stands between them
          </div>
        </Flight>
      </Center>
      {pills.map((p, i) => (
        <Flight
          key={p.t}
          light
          plane={1.35}
          delay={12 + i * 5}
          from={{x: -420, y: 120 - i * 50}}
          out={116 + i * 4}
          exit={{x: 2100, y: -260 + i * 110}}
          phase={i * 41}
          style={{left: p.x, top: p.y}}
        >
          <Pill size={38} phase={i * 80}>
            {p.t}
          </Pill>
        </Flight>
      ))}
      <Center y={390}>
        <Flight delay={146} from={{x: -320, y: 110}} out={212} style={{position: 'relative'}}>
          <Line size={150}>City to Home</Line>
        </Flight>
      </Center>
      <Center y={600}>
        <Flight light delay={156} from={{x: 240, y: 70}} out={215} phase={50} style={{position: 'relative'}}>
          <div style={{fontFamily: T.sans, fontSize: 32, color: 'rgba(247,242,234,.78)', letterSpacing: 0.4}}>
            The whole sale, in one link.
          </div>
        </Flight>
      </Center>
    </AbsoluteFill>
  );
};

/** Product beat: a screen card on one side, caption and pills on the other. */
const Product: React.FC<{
  dur: number;
  side: 1 | -1; // 1: card on the right
  n: string;
  label: string;
  head: React.ReactNode;
  sub?: string;
  pills?: {t: string; tag?: string; solid?: boolean}[];
  children: React.ReactNode;
}> = ({dur, side, n, label, head, sub, pills, children}) => {
  const out = dur - 28;
  const cardX = side === 1 ? 1920 - 96 - CARD_W - 20 : 96;
  const textX = side === 1 ? 104 : 96 + CARD_W + 20 + 64;
  return (
    <AbsoluteFill>
      <Flight delay={0} from={{x: 620 * side, y: 190}} out={out} exit={{x: -900 * side, y: -160}} style={{left: cardX, top: 226}}>
        {children}
      </Flight>
      <Caption n={n} label={label} head={head} sub={sub} x={textX} y={236} w={560} out={out - 4} side={side} />
      {pills ? <PillRow items={pills} x={textX} y={712} w={590} delay={34} out={out - 6} side={side} /> : null}
    </AbsoluteFill>
  );
};

const Buyer: React.FC<{dur: number}> = ({dur}) => (
  <Product
    dur={dur}
    side={1}
    n="01"
    label="The buyer"
    head="It starts with where they live."
    sub="Prices in their currency. Calls in their time zone."
    pills={['Australia', 'Emirates', 'Saudi Arabia', 'Canada', 'Germany', 'Lebanon'].map((t) => ({t}))}
  >
    <Screen src={S + 'start.jpg'} w={CARD_W} dur={dur} />
  </Product>
);

const City: React.FC<{dur: number}> = ({dur}) => (
  <Product
    dur={dur}
    side={-1}
    n="02"
    label="The city"
    head="Tripoli, in 3D."
    sub="The building, the places around it and the street it stands on."
    pills={[{t: 'Building'}, {t: 'Places'}, {t: 'Street'}, {t: 'City'}]}
  >
    <Screen src={S + 'city.jpg'} w={CARD_W} dur={dur} phase={60} />
  </Product>
);

/** Images stacked in one card, each revealed by a wipe with a bright edge. */
const Wipes: React.FC<{srcs: string[]; at: number[]}> = ({srcs, at}) => {
  const frame = useCurrentFrame();
  return (
    <>
      {srcs.map((s, i) => {
        const p = i === 0 ? 1 : tween(frame, at[i], at[i] + 34, 0, 1, Easing.bezier(0.65, 0, 0.2, 1));
        if (p <= 0) return null;
        return (
          <React.Fragment key={s}>
            <Img
              src={staticFile(s)}
              style={{
                position: 'absolute',
                inset: 0,
                width: '100%',
                height: '100%',
                objectFit: 'cover',
                clipPath: `inset(0 ${(1 - p) * 100}% 0 0)`,
              }}
            />
            {p > 0 && p < 1 ? (
              <div
                style={{
                  position: 'absolute',
                  top: 0,
                  bottom: 0,
                  left: `${p * 100}%`,
                  width: 3,
                  marginLeft: -2,
                  background: T.cream,
                  boxShadow: `0 0 28px 6px rgba(247,242,234,.55)`,
                }}
              />
            ) : null}
          </React.Fragment>
        );
      })}
    </>
  );
};

const Building: React.FC<{dur: number}> = ({dur}) => (
  <Product
    dur={dur}
    side={1}
    n="03"
    label="The building"
    head="Every home, on the facade."
    sub="Filter by bedrooms, garden and budget. See it by day or in the evening."
    pills={[{t: 'Bedrooms'}, {t: 'Garden'}, {t: 'Budget'}, {t: 'Day'}, {t: 'Evening'}, {t: 'See the view'}]}
  >
    <Screen w={CARD_W} dur={dur} phase={120}>
      <Wipes srcs={[S + 'tower_ad.jpg', S + 'tower_b3.jpg', S + 'tower_evening.jpg']} at={[0, 118, 224]} />
    </Screen>
  </Product>
);

const Inside: React.FC<{dur: number}> = ({dur}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const g = spring({frame: frame - 26, fps, config: {mass: 1.2, damping: 22, stiffness: 90}});
  const inn = spring({frame, fps, config: {mass: 1.2, damping: 18, stiffness: 140}});
  const w = 1180 + (1920 - 1180) * g;
  const h = w * (9 / 16);
  const r = 26 * (1 - g);
  const fade = tween(frame, dur - 20, dur - 2);
  return (
    <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}>
      <div
        style={{
          width: w,
          height: h,
          borderRadius: r,
          overflow: 'hidden',
          opacity: tween(frame, 0, 12) * (1 - fade),
          transform: `translateY(${(1 - inn) * 140}px) scale(${0.9 + 0.1 * inn})`,
          boxShadow: '0 60px 130px rgba(0,0,0,.6)',
          border: `1px solid rgba(255,255,255,${0.18 * (1 - g)})`,
        }}
      >
        <OffthreadVideo
          muted
          playbackRate={0.88}
          src={staticFile('clip/street-to-salon.mp4')}
          style={{width: '100%', height: '100%', objectFit: 'cover'}}
        />
        <div
          style={{
            position: 'absolute',
            inset: 0,
            background: 'linear-gradient(180deg, transparent 55%, rgba(12,7,9,.72) 100%)',
          }}
        />
      </div>
      <Flight delay={44} from={{x: -240, y: 80}} out={dur - 34} style={{left: 110, top: 818}}>
        <div style={{fontFamily: T.serif, fontWeight: 500, fontSize: 96, color: T.cream}}>Step inside.</div>
      </Flight>
      <Flight light plane={1.35} delay={56} from={{x: 240, y: 80}} out={dur - 32} style={{right: 110, top: 880}}>
        <Pill size={22}>From the street to the salon</Pill>
      </Flight>
    </AbsoluteFill>
  );
};

const LOOKS = [
  {name: 'Original', add: 0, src: 'salon_original.jpg'},
  {name: 'Dark luxury', add: 52000, src: 'salon_luxury.jpg'},
  {name: 'Modern classic', add: 48000, src: 'salon_classic.jpg'},
  {name: 'Levantine', add: 45000, src: 'salon_levantine.jpg'},
];
const LOOK_AT = [0, 104, 198, 292];
const usd = (n: number) => '$' + Math.round(n).toLocaleString('en-US');

const Looks: React.FC<{dur: number}> = ({dur}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const out = dur - 28;
  let total = 800000;
  let active = 0;
  for (let i = 1; i < LOOKS.length; i++) {
    const s = spring({frame: frame - LOOK_AT[i] - 8, fps, config: {mass: 0.6, damping: 20, stiffness: 160}});
    total += (LOOKS[i].add - LOOKS[i - 1].add) * s;
    if (frame >= LOOK_AT[i] + 12) active = i;
  }
  const W = 1240;
  return (
    <AbsoluteFill>
      <Flight delay={0} from={{x: 520, y: 200}} out={out} exit={{x: -900, y: -160}} style={{left: 96, top: 150}}>
        <Screen w={W} dur={dur} phase={30}>
          <Wipes srcs={LOOKS.map((l) => S + l.src)} at={LOOK_AT} />
        </Screen>
      </Flight>
      <Caption n="04" label="The interior" head="Four designs. One tap." x={1420} y={170} w={420} out={out - 4} side={-1} />
      <div style={{position: 'absolute', left: 1420, top: 470, width: 420, display: 'flex', flexDirection: 'column', gap: 14}}>
        {LOOKS.map((l, i) => {
          const on = active === i;
          return (
            <Flight
              key={l.name}
              light
              plane={1.35}
              delay={30 + i * 4}
              out={out - 6 + i * 2}
              from={{x: 260, y: 80 + i * 14}}
              phase={i * 37}
              style={{position: 'relative'}}
            >
              <Glass
                r={18}
                pad="14px 22px"
                phase={i * 90}
                tint={on ? T.cream : 'rgba(34,24,27,.62)'}
                style={{display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', width: 372}}
              >
                <span style={{fontFamily: T.sans, fontWeight: 600, fontSize: 24, color: on ? T.ink : T.cream}}>{l.name}</span>
                <span style={{fontFamily: T.sans, fontWeight: 500, fontSize: 20, color: on ? T.wine : 'rgba(247,242,234,.66)'}}>
                  {l.add ? '+' + usd(l.add) : 'Included'}
                </span>
              </Glass>
            </Flight>
          );
        })}
      </div>
      <Flight plane={1.35} delay={48} from={{x: 200, y: 120}} out={out - 2} phase={90} style={{left: 1420, top: 800}}>
        <div style={{fontFamily: T.sans, fontWeight: 700, fontSize: 17, letterSpacing: 3, color: T.rose, textTransform: 'uppercase'}}>
          Running total · sample price
        </div>
        <div style={{fontFamily: T.serif, fontWeight: 500, fontSize: 78, color: T.cream, fontVariantNumeric: 'tabular-nums lining-nums', marginTop: 6}}>
          {usd(total)}
        </div>
      </Flight>
    </AbsoluteFill>
  );
};

const Rooms: React.FC<{dur: number}> = ({dur}) => {
  const out = dur - 28;
  const rooms = [
    {n: 'Salon', s: 'salon_original.jpg'},
    {n: 'Garden', s: 'garden.jpg'},
    {n: 'Kitchen', s: 'kitchen.jpg'},
    {n: 'Living room', s: 'living.jpg'},
  ];
  const w = 396;
  return (
    <AbsoluteFill>
      <Center y={118}>
        <Flight light delay={4} from={{x: 0, y: 50}} out={out - 6} style={{position: 'relative'}}>
          <div style={{fontFamily: T.sans, fontWeight: 700, fontSize: 19, letterSpacing: 4, textTransform: 'uppercase', color: T.rose}}>
            05 · Room to room
          </div>
        </Flight>
      </Center>
      <Center y={166}>
        <Flight delay={8} from={{x: -200, y: 70}} out={out - 3} phase={40} style={{position: 'relative'}}>
          <Line size={72}>Walk the whole home.</Line>
        </Flight>
      </Center>
      {rooms.map((r, i) => (
        <Flight
          key={r.n}
          delay={22 + i * 5}
          from={{x: 700 + i * 60, y: (i % 2 ? -1 : 1) * 200}}
          out={out + i * 3}
          exit={{x: -1300, y: (i % 2 ? 1 : -1) * 140}}
          phase={i * 39}
          style={{left: 104 + i * (w + 18 + 24), top: 372 + (i % 2) * 44}}
        >
          <Screen src={S + r.s} w={w} ratio={4 / 5} dur={dur} phase={i * 50} r={22} />
          <div style={{fontFamily: T.serif, fontSize: 34, color: T.cream, marginTop: 20, textAlign: 'center'}}>{r.n}</div>
        </Flight>
      ))}
    </AbsoluteFill>
  );
};

const Offer: React.FC<{dur: number}> = ({dur}) => (
  <Product
    dur={dur}
    side={-1}
    n="06"
    label="The offer"
    head="An offer they can send home."
    sub="A payment plan they shape themselves, and a video call booked in their own time."
    pills={[
      {t: '$23,333 a month', tag: 'Sample', solid: true},
      {t: '30% down'},
      {t: '24 payments'},
      {t: 'Video call'},
      {t: 'Send on WhatsApp'},
    ]}
  >
    <Screen src={S + 'offer.jpg'} w={CARD_W} dur={dur} phase={90} />
  </Product>
);

const Sales: React.FC<{dur: number}> = ({dur}) => (
  <Product
    dur={dur}
    side={1}
    n="07"
    label="The sales team"
    head="Demand, as it happens."
    sub="Who is looking, from where, at which home and in which design."
    pills={[
      {t: '14 new this week', tag: 'Sample'},
      {t: '$15,205,000 of interest', tag: 'Sample'},
      {t: '10 video calls', tag: 'Sample'},
    ]}
  >
    <Screen w={CARD_W} dur={dur} phase={150}>
      <Wipes srcs={[S + 'sales.jpg', S + 'sales_demand.jpg']} at={[0, 150]} />
    </Screen>
  </Product>
);

const Reach: React.FC<{dur: number}> = ({dur}) => {
  const out = dur - 28;
  const phones = ['m_start.jpg', 'm_tower.jpg', 'm_salon.jpg'];
  return (
    <AbsoluteFill>
      <Flight delay={0} from={{x: -620, y: 180}} out={out} exit={{x: 900, y: -160}} style={{left: 96, top: 330}}>
        <Screen w={900} dur={dur} phase={20}>
          <Wipes srcs={[S + 'ar_start.jpg', S + 'ar_tower.jpg']} at={[0, 150]} />
        </Screen>
      </Flight>
      <Caption n="08" label="Reach" head={<>Arabic and English.<br />Phone and desktop.</>} x={104} y={90} w={1100} out={out - 4} />
      {phones.map((p, i) => (
        <Flight
          key={p}
          plane={1.35}
          delay={26 + i * 5}
          from={{x: 560, y: (i % 2 ? 1 : -1) * 220}}
          out={out + i * 3}
          exit={{x: 700, y: -220}}
          phase={i * 43}
          style={{left: 1050 + i * 264, top: 300 + (i % 2) * 70}}
        >
          <Phone src={S + p} w={232} phase={i * 100} />
        </Flight>
      ))}
    </AbsoluteFill>
  );
};

const Model: React.FC<{dur: number}> = ({dur}) => {
  const out = dur - 28;
  return (
    <AbsoluteFill>
      <Flight delay={0} from={{x: 560, y: -180}} out={out} exit={{x: -900, y: -120}} style={{left: 760, top: 150}}>
        <Screen src={S + 'v_unit.jpg'} w={840} dur={dur} phase={10} />
      </Flight>
      <Flight plane={1.35} delay={8} from={{x: 700, y: 220}} out={out + 4} exit={{x: -1000, y: 160}} phase={50} style={{left: 1060, top: 520}}>
        <Screen w={740} dur={dur} phase={140}>
          <Wipes srcs={[S + 'v_walk_salon.jpg', S + 'v_walk_dining.jpg']} at={[0, 150]} />
        </Screen>
      </Flight>
      <Caption
        n="09"
        label="The model"
        head="Underneath, the building itself."
        sub="Fifteen homes modelled from the architect's plans. Pick one, then walk it."
        x={104}
        y={250}
        w={580}
        out={out - 4}
      />
      <PillRow items={[{t: 'Orbit'}, {t: 'Pick a home'}, {t: 'Walk inside'}]} x={104} y={742} w={600} delay={34} out={out - 6} />
    </AbsoluteFill>
  );
};

const Payoff: React.FC<{dur: number}> = ({dur}) => {
  const frame = useCurrentFrame();
  const k = tween(frame, 0, dur, 1.0, 1.09, Easing.bezier(0.25, 0.1, 0.4, 1));
  return (
    <AbsoluteFill style={{opacity: tween(frame, 0, 40)}}>
      <AbsoluteFill style={{transform: `scale(${k})`, transformOrigin: '50% 60%'}}>
        <Img src={staticFile('img/alia-evening-3840.webp')} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
      </AbsoluteFill>
      <AbsoluteFill
        style={{
          background:
            'linear-gradient(90deg, rgba(14,8,10,.9) 0%, rgba(14,8,10,.62) 38%, rgba(14,8,10,.12) 70%), linear-gradient(0deg, rgba(14,8,10,.7), transparent 40%)',
        }}
      />
      <Flight delay={34} from={{x: -300, y: 120}} style={{left: 120, top: 300}}>
        <Wordmark size={118} align="left" />
      </Flight>
      <Flight light delay={62} from={{x: -220, y: 80}} phase={40} style={{left: 124, top: 540}}>
        <div style={{fontFamily: T.serif, fontStyle: 'italic', fontSize: 58, color: T.cream, whiteSpace: 'nowrap'}}>
          From the skyline to the sofa.
        </div>
      </Flight>
      <Flight light plane={1.35} delay={92} from={{x: -200, y: 80}} phase={80} style={{left: 124, top: 672}}>
        <Pill size={24}>City to Home · an Advantage Spaces experience</Pill>
      </Flight>
      <div
        style={{
          position: 'absolute',
          left: 124,
          bottom: 70,
          fontFamily: T.sans,
          fontSize: 22,
          letterSpacing: 0.4,
          color: 'rgba(247,242,234,.82)',
          opacity: tween(frame, 110, 150),
        }}
      >
        Artist&rsquo;s impressions. Sample prices and data.
      </div>
    </AbsoluteFill>
  );
};

export const Reveal: React.FC = () => {
  const B = BEATS;
  const seq = (k: keyof typeof BEATS, el: (d: number) => React.ReactNode) => (
    <Sequence from={B[k][0]} durationInFrames={B[k][1]} name={k}>
      {el(B[k][1])}
    </Sequence>
  );
  return (
    <AbsoluteFill style={{background: T.night}}>
      <Airflow />
      {seq('hook', () => <Hook />)}
      {seq('friction', () => <Friction />)}
      {seq('buyer', (d) => <Buyer dur={d} />)}
      {seq('city', (d) => <City dur={d} />)}
      {seq('building', (d) => <Building dur={d} />)}
      {seq('inside', (d) => <Inside dur={d} />)}
      {seq('looks', (d) => <Looks dur={d} />)}
      {seq('rooms', (d) => <Rooms dur={d} />)}
      {seq('offer', (d) => <Offer dur={d} />)}
      {seq('sales', (d) => <Sales dur={d} />)}
      {seq('reach', (d) => <Reach dur={d} />)}
      {seq('model', (d) => <Model dur={d} />)}
      {seq('payoff', (d) => <Payoff dur={d} />)}
      <Finish />
    </AbsoluteFill>
  );
};
