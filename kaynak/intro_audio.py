# Intro ses tasarımı: tamamen sentez (numpy). Zamanlama intro_timeline.js ile aynıdır.
# Kullanım: python3 intro_audio.py <cikti.wav>
import json
import os
import sys
import wave

import numpy as np

SR = 48000
TL = json.loads(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'intro_timeline.js')).read().split('=', 1)[1].strip().rstrip(';'))
DUR = TL['duration']
N = int(SR * DUR)
T0 = TL['impact']
rng = np.random.default_rng(1905)

dry = np.zeros((2, N))
send = np.zeros((2, N))          # reverb gönderimi


# ------------------------------------------------------------------ yardımcılar
def tt(d):
    return np.arange(int(d * SR)) / SR


def noise(d):
    return rng.standard_normal(int(d * SR))


def filt(x, lo=None, hi=None, order=2):
    """FFT tabanlı Butterworth benzeri filtre (lo: yüksek geçiren köşe, hi: alçak geçiren köşe)."""
    n = len(x)
    X = np.fft.rfft(x, n=2 * n)
    f = np.fft.rfftfreq(2 * n, 1 / SR)
    Hm = np.ones_like(f)
    if hi:
        Hm /= np.sqrt(1 + (f / hi) ** (2 * order))
    if lo:
        Hm /= np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** (2 * order))
    return np.fft.irfft(X * Hm)[:n]


def env(d, tau, attack=0.002):
    t = tt(d)
    a = np.minimum(1, t / attack) if attack > 0 else 1
    return a * np.exp(-t / tau)


def sat(x, drive):
    return np.tanh(x * drive) / np.tanh(drive)


def sine_f(f):          # f: anlık frekans dizisi
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def bandsweep(x, fc, bw_oct=1.0, block=2048):
    """Zamanla değişen bant geçiren (blok FFT, örtüşmeli). fc: her örnek için merkez frekans."""
    hop = block // 2
    win = np.hanning(block)
    out = np.zeros(len(x) + block)
    xp = np.concatenate([x, np.zeros(block)])
    f = np.fft.rfftfreq(block, 1 / SR)
    for s in range(0, len(x), hop):
        c = fc[min(s + hop, len(fc) - 1)]
        Hm = np.exp(-0.5 * (np.log2(np.maximum(f, 1) / c) / (bw_oct / 2)) ** 2)
        out[s:s + block] += np.fft.irfft(np.fft.rfft(xp[s:s + block] * win) * Hm) * 1.0
    return out[:len(x)]


def place(sig, t0, gain=1.0, pan=0.0, rev=0.0):
    """Mono ya da stereo sinyali t0 anına yerleştir. pan: -1 sol .. +1 sağ (sabit ya da dizi)."""
    i0 = int(round(t0 * SR))
    if sig.ndim == 1:
        p = (np.asarray(pan) + 1) * np.pi / 4
        st = np.vstack([sig * np.cos(p), sig * np.sin(p)]) * np.sqrt(2)
    else:
        st = sig
    st = st * gain
    a, b = max(0, i0), min(N, i0 + st.shape[1])
    if b <= a:
        return
    seg = st[:, a - i0:b - i0]
    dry[:, a:b] += seg
    if rev:
        send[:, a:b] += seg * rev


# ------------------------------------------------------------------ sesler
def gunshot():
    d = .7
    t = tt(d)
    click = filt(noise(d), lo=2500) * env(d, .0015, .0002)
    crack = filt(noise(d), lo=1200, hi=9000) * env(d, .011, .0004)
    body = filt(noise(d), lo=110, hi=1500) * env(d, .045, .001)
    thump = sine_f(48 + 120 * np.exp(-t / .018)) * env(d, .065, .0008)
    tail = np.roll(filt(noise(d), lo=200, hi=2600) * env(d, .2, .004), int(.008 * SR)) * .28
    mech = np.zeros_like(t)
    for off, a in ((.055, 1), (.092, .7)):
        c = filt(noise(.03), lo=2800, hi=7500) * env(.03, .005, .0003) * a
        i = int(off * SR)
        mech[i:i + len(c)] += c
    x = .9 * click + 1.0 * crack + 1.25 * body + 1.15 * thump + tail + .14 * mech
    x = sat(x * 1.1, 3.2)
    return x / np.abs(x).max()


def tink():          # headshot "tink" – metalik, kısa
    d = .25
    t = tt(d)
    x = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / dc) for f, a, dc in
            ((3150, 1, .085), (4710, .6, .06), (6280, .35, .04), (8420, .2, .03)))
    x = x * np.minimum(1, t / .0006)
    return x / np.abs(x).max()


def casing():
    d = .3
    out = np.zeros(int(d * SR))
    for off, a in ((0, 1), (.075, .55), (.13, .3)):
        t = tt(.05)
        p = sum(np.sin(2 * np.pi * f * t) * np.exp(-t / .02) for f in (5200, 7450, 9800)) * a
        i = int(off * SR)
        out[i:i + len(p)] += p
    return out / np.abs(out).max()


def whoosh(d, f0=500, f1=2600):
    n = int(d * SR)
    t = tt(d)
    fc = f0 * (f1 / f0) ** np.sin(np.pi * t / d)
    x = bandsweep(rng.standard_normal(n), fc, 1.3)
    x *= np.sin(np.pi * t / d) ** 1.6
    return x / np.abs(x).max()


def blip(f, d=.12, tau=.05):
    t = tt(d)
    x = (np.sin(2 * np.pi * f * t) + .35 * np.sin(2 * np.pi * f * 1.5 * t)) * env(d, tau, .002)
    return x / np.abs(x).max()


def uiclick(f=3500):
    x = filt(noise(.02), lo=f * .6, hi=f * 1.8) * env(.02, .003, .0002)
    return x / np.abs(x).max()


# ------------------------------------------------------------------ zaman çizelgesi
# 1) Ortam: derin uğultu + rüzgar (0 → patlama öncesi)
d = T0 + .05
t = tt(d)
fade = np.minimum(1, t / .5) * np.clip((T0 - .08 - t) / .25, 0, 1)
for ch in (0, 1):
    drone = filt(rng.standard_normal(len(t)), hi=170) * 1.8 + .45 * np.sin(2 * np.pi * 43.65 * t + ch) + .22 * np.sin(2 * np.pi * 65.4 * t)
    wind = filt(rng.standard_normal(len(t)), lo=350, hi=1300) * (.5 + .5 * np.sin(2 * np.pi * .35 * t + ch * 2))
    dry[ch, :len(t)] += (drone * .11 + wind * .018) * fade

# 2) HUD açılışı: güç sesi + bip'ler
t = tt(.4)
place(sine_f(55 + 140 * (t / .4) ** 2) * np.minimum(1, t / .02) * np.exp(-t / .25) * .9, 0, .07)
for tb, f in ((.06, 1800), (.14, 2150), (.22, 2400), (.28, 2700), (.40, 3150)):
    place(blip(f, .07, .022), tb, .045, pan=(f - 2400) / 1500, rev=.15)

# 3) Düşman işaretleri, flick'ler, atışlar
gs = gunshot()
prev_yaw = 10
for i, m in enumerate(TL['markers']):
    place(blip(1320, .16, .055), m['appear'], .06, pan=np.clip((m['yaw'] - prev_yaw) / 60, -.8, .8), rev=.3)
    f0, f1 = m['flick']
    dw = (f1 - f0) + .1
    direction = np.sign(m['yaw'] - prev_yaw)
    pan = np.linspace(-.55 * direction, .55 * direction, int(dw * SR))
    place(whoosh(dw, 450, 2800), f0 - .03, .16, pan=pan, rev=.1)
    place(gs, m['shot'], .62, pan=.12, rev=.35)
    place(tink(), m['shot'] + .03, .2, rev=.25)
    place(uiclick(2600), m['shot'] + .04, .05, pan=.6)
    place(casing(), m['shot'] + .32, .045, pan=.55, rev=.2)
    prev_yaw = m['yaw']

# 4) HUD kapanışı: dijital cızırtılar + güç düşüşü
o0, o1 = TL['hudOff']
for k in range(5):
    tb = o0 + k * (o1 - o0) / 5 + rng.random() * .02
    d = .02 + rng.random() * .02
    tq = tt(d)
    sq = np.sign(np.sin(2 * np.pi * (300 + rng.random() * 1200) * tq))
    sq = np.round(sq * 4) / 4 * env(d, d / 2, .0005)
    place(sq, tb, .045, pan=rng.uniform(-.6, .6))
t = tt(.35)
place(sine_f(900 * (80 / 900) ** (t / .35)) * env(.35, .2, .002), o0, .05)

# 5) Riser (patlamaya yükselen gerilim) – patlamadan 12 ms önce kesilir
r0 = TL['riser'][0]
d = T0 - .012 - r0
t = tt(d)
ramp = (t / d) ** 2.2
cut = np.minimum(1, (d - t) / .003)
rs = np.zeros((2, len(t)))
for ch in (0, 1):
    nz = bandsweep(rng.standard_normal(len(t)), 260 * (7000 / 260) ** (t / d), 1.4)
    rs[ch] = nz / np.abs(nz).max() * .32 * ramp
tone = sat(sine_f(70 * (300 / 70) ** (t / d)) + .5 * sine_f(140 * (600 / 140) ** (t / d)), 2) * .14 * ramp
swell = filt(rng.standard_normal(len(t)), hi=3000) * np.exp(-(d - t) / .16)
swell = swell / np.abs(swell).max() * .2
rs += tone + swell
place(rs * cut, r0, 1.0)

# 6) PATLAMA
d = 2.4
t = tt(d)
sub = sine_f(31 + 52 * np.exp(-t / .085)) * env(d, .7, .002)
punch = sine_f(62 + 70 * np.exp(-t / .03)) * env(d, .16, .001)
nz_low = filt(noise(d), hi=380) * env(d, .09, .001)
crack = filt(noise(d), lo=2600) * env(d, .022, .0003)
imp = 1.0 * sub + .55 * punch + .9 * nz_low / np.abs(nz_low).max() + .45 * crack / np.abs(crack).max()
imp = sat(imp, 1.8)
clang = np.zeros((2, len(t)))
for ch in (0, 1):
    for f, a, dc in ((196, 1, 1.8), (311, .8, 1.5), (467, .7, 1.2), (702, .55, 1.0), (1043, .45, .8),
                     (1517, .35, .6), (2210, .25, .45), (3260, .18, .3), (4770, .12, .2)):
        fd = f * (1 + (rng.random() - .5) * .006)
        clang[ch] += a * np.sin(2 * np.pi * fd * t + rng.random() * 6) * np.exp(-t / dc)
clang *= np.minimum(1, t / .002) / np.abs(clang).max()
place(imp, T0, .95, rev=.55)
place(clang, T0 + .004, .2, rev=.7)

# 7) Patlama sonrası koyu pad (A minör tonlarda)
p0, p1 = T0 + .1, TL['outro'][0] + .1
d = p1 - p0
t = tt(d)
padenv = np.minimum(1, t / .6) * np.clip((d - t) / .25, 0, 1)
for ch in (0, 1):
    pad = (np.sin(2 * np.pi * 55 * t) * .5 + np.sin(2 * np.pi * 82.41 * t + ch) * .3 + np.sin(2 * np.pi * 110 * t) * .25
           + np.sin(2 * np.pi * 164.8 * t + ch * 1.7) * .12) * (.8 + .2 * np.sin(2 * np.pi * .7 * t + ch))
    pad += filt(rng.standard_normal(len(t)), hi=240) * .9
    dry[ch, int(p0 * SR):int(p0 * SR) + len(t)] += sat(pad, 1.5) * .042 * padenv

# 8) Plaka: kayma + mekanik "çak"
p0 = TL['plate'][0]
place(whoosh(.28, 1200, 6000), p0 - .02, .06, rev=.2)
t = tt(.25)
clunk = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / dc) for f, a, dc in ((180, 1, .07), (420, .6, .05), (950, .35, .035), (2300, .2, .02)))
clunk += filt(noise(.25), lo=1500, hi=6000) * env(.25, .008, .0003) * 1.5
place(clunk / np.abs(clunk).max(), TL['plate'][1] - .02, .16, rev=.35)
for side in (-.7, .7):
    place(uiclick(1800), TL['plate'][0] + .14, .05, pan=side)

# 9) Kullanıcı adı yazılırken klavye tıkları
h0, h1 = TL['handle']
for k in range(9):
    place(uiclick(2800 + rng.random() * 1500), h0 + (h1 - h0) * k / 9, .045, pan=-.2 + .4 * k / 9)

# 10) Krom üstünde ışık süpürmesi: parıltı
s0, s1 = TL['sweep']
d = s1 - s0
t = tt(d)
sh = filt(noise(d), lo=5500, hi=13000) * np.sin(np.pi * t / d) ** 2
place(sh / np.abs(sh).max(), s0, .05, pan=np.linspace(-.7, .7, len(t)), rev=.4)
for f, off in ((2637, .32), (3951, .36)):
    place(blip(f, .5, .16), s0 + off, .018, rev=.6)

# 11) Kapanış glitch'i + son darbe
e0, e1 = TL['outro']
k = 0
for tb in np.arange(e0, e1, 1 / 30):
    if rng.random() < .35 + .6 * (tb - e0) / (e1 - e0):
        d = 1 / 30 * .8
        tq = tt(d)
        f = 120 + rng.random() * 900
        sq = np.sign(np.sin(2 * np.pi * f * tq)) * .6 + rng.standard_normal(len(tq)) * .4
        sq = np.round(sq * 3) / 3 * np.minimum(1, (d - tq) / .002)
        place(sq, tb, .09 + .08 * (tb - e0) / (e1 - e0), pan=rng.uniform(-.7, .7))
t = tt(e1 - e0)
place(sine_f(110 * (25 / 110) ** (t / (e1 - e0))) * np.minimum(1, t / .01), e0, .08)
d = .7
t = tt(d)
place(sat(sine_f(30 + 40 * np.exp(-t / .05)) * env(d, .22, .002), 1.5), e1 - .01, .55, rev=.5)

# ------------------------------------------------------------------ reverb + master
def reverb_ir(rt60=1.8, length=2.5):
    t = tt(length)
    irs = []
    for ch in (0, 1):
        ir = rng.standard_normal(len(t)) * np.exp(-t * 6.91 / rt60)
        ir = filt(ir, lo=180, hi=5500)
        ir[:int(.012 * SR)] = 0                      # ön gecikme
        irs.append(ir / np.sqrt((ir ** 2).sum()))
    return irs


irs = reverb_ir()
wet = np.zeros_like(dry)
for ch in (0, 1):
    L = N + len(irs[ch])
    nfft = 1 << (L - 1).bit_length()
    wet[ch] = np.fft.irfft(np.fft.rfft(send[ch], nfft) * np.fft.rfft(irs[ch], nfft), nfft)[:N]
mix = dry + wet * .55
for ch in (0, 1):
    mix[ch] = filt(mix[ch], lo=28)
mix[:, -int(.12 * SR):] *= np.linspace(1, 0, int(.12 * SR))
mix /= np.abs(mix).max()
mix = np.tanh(mix * 1.6) / np.tanh(1.6)                 # yumuşak limit
mix *= 10 ** (-1 / 20) / np.abs(mix).max()              # tepe -1 dBFS

out = sys.argv[1] if len(sys.argv) > 1 else 'intro.wav'
with wave.open(out, 'wb') as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((mix.T * 32767).astype('<i2').tobytes())
rms = lambda a, b: 20 * np.log10(np.sqrt((mix[:, int(a * SR):int(b * SR)] ** 2).mean()) + 1e-9)
print(f'{out}: {DUR}s | RMS oyun {rms(.8, 2.0):.1f} dB, patlama {rms(T0, T0 + .6):.1f} dB, logo {rms(3, 4.9):.1f} dB')
