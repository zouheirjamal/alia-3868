"""Original score and sound design for the reveal film, synthesised from scratch (no samples).

100 BPM, F major (Bb - F - C - Dm). One bar = 2.4 s = 144 frames at 60 fps, so every scene change,
click and wipe in src/Reveal.tsx lands on the grid defined here. Writes public/audio/score.wav.
"""
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile

SR = 48000
BEAT = 0.6
BAR = 4 * BEAT
BARS = 34
N = int(BARS * BAR * SR)
rng = np.random.default_rng(3868)

# Film grid, in frames at 60 fps (mirrors src/Reveal.tsx)
SCENES = [432, 576, 864, 1440, 1656, 1872, 2088, 2448, 2736, 3024, 3312, 3600, 3816]
ROOM_CUTS = [3708]
LOOK_WIPES = [1008, 1152, 1296]
TOWER_WIPES = [2184, 2316]
CLICKS = [996, 1140, 1284, 2172, 2304, 2664, 2952, 3696]
OUTRO = 4032
CARD_HITS = [OUTRO, OUTRO + 72, OUTRO + 144, OUTRO + 216]
BURSTS = [h + 47 for h in CARD_HITS]
WORDMARK = OUTRO + 288
BY = OUTRO + 432
LOGO = OUTRO + 504
fr = lambda f: f / 60.0


def midi(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def bus():
    return np.zeros((N, 2), np.float32)


def put(b, t, sig, gl=1.0, gr=1.0):
    i = int(t * SR)
    if i >= N or i + len(sig) <= 0:
        return
    if i < 0:
        sig = sig[-i:]
        i = 0
    n = min(len(sig), N - i)
    if sig.ndim == 1:
        b[i:i + n, 0] += sig[:n] * gl
        b[i:i + n, 1] += sig[:n] * gr
    else:
        b[i:i + n, 0] += sig[:n, 0] * gl
        b[i:i + n, 1] += sig[:n, 1] * gr


def filt(x, kind, fc, order=2):
    sos = butter(order, np.array(fc) / (SR / 2), kind, output='sos')
    return sosfilt(sos, x, axis=0).astype(np.float32)


def noise(n):
    return rng.standard_normal(n).astype(np.float32)


def tt(d):
    return np.arange(int(d * SR), dtype=np.float32) / SR


def adsr(n, a, r):
    e = np.ones(n, np.float32)
    na, nr = int(a * SR), int(r * SR)
    e[:na] = np.linspace(0, 1, na) ** 1.5
    e[-nr:] *= np.linspace(1, 0, nr) ** 1.5
    return e


# ---------------------------------------------------------------- harmony
CH = {
    'Bb': dict(bass=34, pad=[58, 62, 65, 72], arp=[58, 62, 65, 70, 72, 74, 77]),
    'F': dict(bass=41, pad=[57, 60, 65, 67], arp=[57, 60, 65, 67, 69, 72, 77]),
    'C': dict(bass=36, pad=[55, 60, 64, 67], arp=[55, 60, 64, 67, 72, 74, 76]),
    'Dm': dict(bass=38, pad=[57, 62, 65, 69], arp=[57, 62, 65, 69, 72, 74, 77]),
    'Dsus': dict(bass=38, pad=[50, 57, 62, 64], arp=[62, 64, 69, 74, 76, 81, 86]),
}
cycle = ['Bb', 'F', 'C', 'Dm']
chord_of = ['Dsus', 'Dsus', 'Dsus'] + [cycle[(b - 3) % 4] for b in range(3, 28)] + ['Bb', 'C', 'Dm', 'C', 'F', 'F']

# energy per bar: 0 air, 1 title, 2 groove, 3 breakdown, 4 full, 5 lift, 6 outro, 7 silence before the logo
ENERGY = [0, 0, 0, 1, 2, 2, 4, 4, 4, 4, 4, 4, 4, 4, 3, 2, 2, 2, 2, 4, 4, 4, 4, 5, 5, 5, 5, 5, 6, 6, 6, 7, 6, 6]
assert len(ENERGY) == BARS and len(chord_of) == BARS

pad, bass, pluck, drums, fx, send = bus(), bus(), bus(), bus(), bus(), bus()
kick_times = []


def pad_note(f, d, bright):
    t = tt(d)
    out = np.zeros((len(t), 2), np.float32)
    for det, ch in ((-0.0025, 0), (0.0025, 1), (0.0, 0), (0.0, 1)):
        ph = rng.uniform(0, 6.28)
        for k in range(1, bright + 1):
            out[:, ch] += np.sin(2 * np.pi * f * k * (1 + det) * t + ph * k) / k ** 1.45
    trem = 1 + 0.08 * np.sin(2 * np.pi * 0.31 * t + rng.uniform(0, 6))
    return out * (adsr(len(t), 0.5, 0.9) * trem)[:, None] * 0.25


for b in range(BARS):
    c, e, t0 = CH[chord_of[b]], ENERGY[b], b * BAR
    bright = {0: 3, 1: 7, 2: 6, 3: 5, 4: 8, 5: 10, 6: 8, 7: 4}[e]
    dur = BAR + 0.9 if b < BARS - 1 else BAR
    if b == BARS - 2:
        dur = 2 * BAR
    if b == BARS - 1:
        continue
    for m in c['pad']:
        put(pad, t0 - 0.12, pad_note(midi(m), dur, bright), 0.5, 0.5)
    put(pad, t0 - 0.12, pad_note(midi(c['bass'] + 12), dur, 3), 0.5, 0.5)

    # bass: eighth-note pulse
    if e in (1, 2, 4, 5, 6):
        f = midi(c['bass'] + (12 if c['bass'] < 36 else 0))
        steps = 8 if e in (2, 4, 5) else 1
        for s in range(steps):
            d = BEAT / 2 * 0.92 if steps == 8 else BAR * (2 if b == BARS - 2 else 1)
            t = tt(d)
            sig = (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t) + 0.12 * np.sin(6 * np.pi * f * t))
            env = np.exp(-t / (0.22 if steps == 8 else 1.6)) * adsr(len(t), 0.006, 0.04)
            put(bass, t0 + s * BEAT / 2, (sig * env * (0.5 if s % 2 else 0.62)).astype(np.float32))

    # arpeggio in sixteenths
    pat = [0, 2, 4, 2, 5, 2, 4, 3, 0, 2, 4, 2, 6, 3, 5, 2]
    if e == 0:
        steps = [(0, 3), (6, 5), (10, 4)] if b > 0 else [(8, 4)]
    elif e == 3:
        steps = [(s, pat[s]) for s in range(0, 16, 2)]
    elif e == 7:
        steps = []
    elif e == 6:
        steps = [(s, pat[s]) for s in range(0, 16, 4)] if b >= BARS - 2 else []
    else:
        steps = [(s, pat[s]) for s in range(16)]
    for s, i in steps:
        f = midi(c['arp'][i] + (12 if e == 0 else 0))
        t = tt(0.9)
        br = {0: 0.25, 1: 0.6, 2: 0.5, 3: 0.3, 4: 0.75, 5: 1.0, 6: 0.5, 7: 0.3}[e]
        sig = sum(a * np.sin(2 * np.pi * f * k * t) for k, a in ((1, 1), (2, 0.5 * br), (3, 0.33 * br), (4, 0.2 * br), (6, 0.1 * br)))
        sig = sig * np.exp(-t / (0.16 if e not in (0, 6) else 0.4)) * adsr(len(t), 0.003, 0.05)
        acc = 1.0 if s % 4 == 0 else (0.7 if s % 2 == 0 else 0.5)
        pan = 0.5 + 0.35 * np.sin(s * 1.9 + b)
        g = 0.16 * acc * (0.8 if e == 0 else 1)
        put(pluck, t0 + s * BEAT / 4, sig.astype(np.float32), g * (1 - pan), g * pan)
        if e == 5:
            f2 = f * 2
            s2 = (np.sin(2 * np.pi * f2 * t) * np.exp(-t / 0.1)).astype(np.float32)
            put(pluck, t0 + s * BEAT / 4, s2, 0.05 * pan, 0.05 * (1 - pan))

    # drums
    if e in (2, 4, 5):
        drop = b == 27
        for beat in range(4):
            tb = t0 + beat * BEAT
            if drop and beat >= 2:
                continue
            if beat in (0, 2) or (e >= 4 and beat == 3 and b % 2 == 1 and False):
                t = tt(0.5)
                ph = 2 * np.pi * np.cumsum(46 + 120 * np.exp(-t / 0.028)) / SR
                k = np.sin(ph) * np.exp(-t / 0.17) + 0.25 * noise(len(t)) * np.exp(-t / 0.004)
                put(drums, tb, (k * 0.85).astype(np.float32))
                kick_times.append(tb)
            if e >= 4 and beat == 2:
                t = tt(0.4)
                ph = 2 * np.pi * np.cumsum(46 + 120 * np.exp(-t / 0.028)) / SR
                put(drums, tb + BEAT * 0.75, (np.sin(ph) * np.exp(-t / 0.12) * 0.5).astype(np.float32))
                kick_times.append(tb + BEAT * 0.75)
            if beat in (1, 3):
                t = tt(0.35)
                env = sum(np.where(t >= o, np.exp(-(t - o) / 0.006), 0) for o in (0, 0.011, 0.021)) * 0.5 + np.exp(-t / 0.09)
                cl = filt(noise(len(t)), 'bandpass', [900, 4200]) * env
                g = 0.2 if e == 2 else 0.42
                put(drums, tb, cl * g, 0.9, 1.0)
                put(send, tb, cl * g * 0.5)
        nh = 16 if e >= 4 else 8
        if b >= 6:
            for h in range(nh):
                th = t0 + h * BAR / nh
                if drop and h >= nh // 2:
                    continue
                openh = (nh == 16 and h % 4 == 2) or (nh == 8 and h % 2 == 1 and e == 2 and b >= 8)
                t = tt(0.16 if openh else 0.05)
                hh = filt(noise(len(t)), 'highpass', 7500) * np.exp(-t / (0.05 if openh else 0.014))
                vel = (0.16 if h % 2 == 0 else 0.09) * (1.25 if e == 5 else 1) * (1.2 if openh else 1)
                put(drums, th, hh * vel, 0.7, 1.0)


# ---------------------------------------------------------------- sound design
def whoosh(t_peak, direction=1, gain=0.5, rise=0.42, fall=0.3, lo=300, hi=7000):
    n = int((rise + fall) * SR)
    x = np.arange(n) / SR
    env = np.where(x < rise, (x / rise) ** 2.4, np.exp(-(x - rise) / (fall * 0.35)))
    sweep = np.clip(x / rise, 0, 1.3)
    bands = [lo, lo * 2.5, lo * 6, hi]
    src = noise(n)
    out = np.zeros(n, np.float32)
    for i, fc in enumerate(bands):
        w = np.exp(-((sweep * (len(bands) - 1) - i) ** 2) / 0.6)
        out += filt(src, 'bandpass', [fc * 0.6, min(fc * 1.6, 20000)]) * w
    pan = np.clip(0.5 + direction * (x / (rise + fall) - 0.5) * 0.9, 0.05, 0.95)
    st = np.stack([out * env * (1 - pan), out * env * pan], 1) * gain
    put(fx, t_peak - rise, st)
    put(send, t_peak - rise, st * 0.35)


def riser(t_end, d=2.4, gain=0.34):
    t = tt(d)
    x = t / d
    nz = filt(noise(len(t)), 'highpass', 1800) * x ** 2.2
    ph = 2 * np.pi * np.cumsum(midi(62) * 2 ** (x * 1.0)) / SR
    tone = np.sin(ph) * x ** 3 * 0.25
    trem = 1 + 0.4 * np.sin(2 * np.pi * (4 + 12 * x) * t) * x
    sig = ((nz * 0.8 + tone) * trem * gain).astype(np.float32)
    put(fx, t_end - d, sig)
    put(send, t_end - d, sig * 0.4)


def impact(t0, gain=0.9):
    t = tt(2.2)
    ph = 2 * np.pi * np.cumsum(34 + 60 * np.exp(-t / 0.09)) / SR
    sub = np.sin(ph) * np.exp(-t / 0.7)
    body = filt(noise(len(t)), 'lowpass', 900) * np.exp(-t / 0.22) * 0.6
    air = filt(noise(len(t)), 'highpass', 5000) * np.exp(-t / 0.5) * 0.12
    put(fx, t0, ((sub + body + air) * gain).astype(np.float32))
    put(send, t0, ((body + air) * gain * 0.9).astype(np.float32))


def tick(t0):
    t = tt(0.09)
    s = np.sin(2 * np.pi * 2100 * t) * np.exp(-t / 0.006) * 0.5 + np.sin(2 * np.pi * 420 * t) * np.exp(-t / 0.02) * 0.6
    put(fx, t0, (s * 0.3).astype(np.float32), 1.0, 0.85)
    put(send, t0, (s * 0.12).astype(np.float32))


def bell(t0, m, gain=0.16):
    t = tt(1.6)
    f = midi(m)
    s = (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t / 0.15) + 0.25 * np.sin(4 * np.pi * f * t)) * np.exp(-t / 0.45)
    put(fx, t0, (s * gain).astype(np.float32), 0.8, 1.0)
    put(send, t0, (s * gain * 0.8).astype(np.float32))


# air bed: the wind tunnel itself
t_all = np.arange(N, dtype=np.float32) / SR
wind = filt(noise(N), 'bandpass', [180, 1400])
wind *= (0.035 + 0.02 * np.sin(2 * np.pi * 0.11 * t_all) + 0.012 * np.sin(2 * np.pi * 0.047 * t_all + 1))
intro_boost = 1 + 1.6 * np.clip(1 - t_all / (3 * BAR), 0, 1)
fx[:, 0] += wind * intro_boost
fx[:, 1] += np.roll(wind, 2311) * intro_boost

for i, f in enumerate(SCENES):
    whoosh(fr(f) + 0.02, direction=1 if i % 2 == 0 else -1, gain=0.55)
for f in ROOM_CUTS:
    whoosh(fr(f) + 0.02, direction=-1, gain=0.42, rise=0.24, fall=0.2)
for i, f in enumerate(LOOK_WIPES + TOWER_WIPES):
    whoosh(fr(f) + 0.2, direction=1, gain=0.3, rise=0.3, fall=0.25, lo=900, hi=9000)
    bell(fr(f), [84, 81, 88, 86, 79][i])
for f in CLICKS:
    tick(fr(f))
# word-by-word air for the opening lines and soft swells
for f, g in ((150, 0.2), (290, 0.2)):
    whoosh(fr(f), direction=1, gain=g, rise=0.6, fall=0.5, lo=200, hi=3000)
riser(fr(432))
impact(fr(432))
riser(fr(864), d=2.4, gain=0.3)
impact(fr(864), gain=0.6)
riser(fr(OUTRO), d=2.4, gain=0.36)
# trailer outro: a hit under every card, a rush of air under every burst of picture
for i, h in enumerate(CARD_HITS):
    impact(fr(h), gain=0.8 if i == 0 else 0.62)
    bell(fr(h), [65, 67, 69, 72][i], 0.12)
for b_ in BURSTS:
    whoosh(fr(b_) + 0.05, direction=1, gain=0.34, rise=0.1, fall=0.3, lo=700, hi=9000)
impact(fr(WORDMARK), gain=0.95)
bell(fr(WORDMARK), 74, 0.16)
riser(fr(LOGO), d=1.2, gain=0.3)
tick(fr(BY))
impact(fr(LOGO), gain=1.0)
for m_, g_, o_ in ((77, 0.22, 0), (84, 0.14, BEAT * 2), (81, 0.16, BAR), (89, 0.1, BAR + BEAT * 2)):
    bell(fr(LOGO) + o_, m_, g_)
# the last chord lands with the logo, half a bar before the grid would bring it
for m_ in CH['F']['pad'] + [CH['F']['bass'] + 12, CH['F']['bass']]:
    put(pad, fr(LOGO) - 0.05, pad_note(midi(m_), BAR * 0.5 + 0.9, 8), 0.5, 0.5)

# ---------------------------------------------------------------- mix
# ping-pong delay on the arpeggio (dotted eighth)
d = int(BEAT * 0.75 * SR)
wet = np.zeros_like(pluck)
g = 0.42
src = pluck.copy()
for k in range(1, 5):
    sh = np.zeros_like(src)
    sh[d * k:] = src[:-d * k]
    if k % 2:
        sh = sh[:, ::-1]
    wet += sh * g ** k
pluck_all = pluck + wet

# sidechain: pad and bass duck under each kick
sc = np.ones(N, np.float32)
for kt in kick_times:
    i = int(kt * SR)
    n = min(int(0.42 * SR), N - i)
    x = np.arange(n) / SR
    sc[i:i + n] = np.minimum(sc[i:i + n], 1 - 0.55 * np.exp(-x / 0.13))
pad *= sc[:, None]
bass *= sc[:, None]

pad = filt(pad, 'highpass', 140)
bass = filt(bass, 'lowpass', 900)
send += pluck_all * 0.55 + pad * 0.35

# reverb: decaying-noise impulse response
tr = tt(2.8)
ir = np.stack([noise(len(tr)), noise(len(tr))], 1) * np.exp(-tr / 0.55)[:, None]
ir = filt(ir, 'lowpass', 6500)
ir = filt(ir, 'highpass', 250)
ir /= np.sqrt((ir ** 2).sum(0)).max()
rev = np.stack([fftconvolve(send[:, c], ir[:, c])[:N] for c in (0, 1)], 1).astype(np.float32)

mix = pad * 0.5 + bass * 0.55 + pluck_all * 0.9 + drums * 0.8 + fx * 0.9 + rev * 0.2
mix = filt(mix, 'highpass', 28)
mix = np.tanh(mix * 0.55) / 0.55
fade = np.ones(N, np.float32)
fo = int(2.6 * SR)
fade[-fo:] = np.linspace(1, 0, fo) ** 1.6
fade[:int(0.3 * SR)] = np.linspace(0, 1, int(0.3 * SR))
mix *= fade[:, None]
mix *= 0.84 / np.abs(mix).max()
import os
os.makedirs('public/audio', exist_ok=True)
wavfile.write('public/audio/score.wav', SR, (mix * 32767).astype(np.int16))
print('written', N / SR, 's')
