#!/usr/bin/env python3
"""Musica + efectos de sonido sintetizados, guiados por post.json['audio'].

post.json['audio'] = {
  cues:      [{f, kind, gain, ...}]   kind: whoosh(dur,f0,f1) punch(pitch,tail) boom(dur) scrape(dur)
                                         gong teleport rockcrash charge(dur) zap(dur) twinkle
                                         step(pitch) wind(dur) crack block thud heartbeat(dur) riser(dur)
  bpm:       tempo de la musica
  music_env: [[f0, f1, v0, v1]]       volumen de la musica (rampas)
  lowpass:   [[f0, f1]]               musica filtrada (camara lenta)
}

Uso: python3 sfx.py frames/post.json salida.wav
"""
import json, sys
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile

SR = 44100
FPS = 30
post = json.load(open(sys.argv[1]))
out = sys.argv[2]
AU = post['audio']
NF = len(post['frames'])
DUR = NF / FPS
N = int(DUR * SR)
rng = np.random.default_rng(2)


def ts(f):
    return f / FPS


def lp(x, fc, order=2):
    return sosfilt(butter(order, min(fc, SR / 2 - 100), 'low', fs=SR, output='sos'), x)


def hp(x, fc, order=2):
    return sosfilt(butter(order, fc, 'high', fs=SR, output='sos'), x)


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, min(hi, SR / 2 - 100)], 'band', fs=SR, output='sos'), x)


def env(n, a, d, curve=4.0):
    t = np.arange(n) / SR
    return np.minimum(t / max(a, 1e-4), 1.0) * np.exp(-np.maximum(t - a, 0) * curve / max(d, 1e-4))


def place(buf, x, t0, gain=1.0):
    i = int(t0 * SR)
    if i >= len(buf):
        return
    if i < 0:
        x = x[-i:]
        i = 0
    n = min(len(x), len(buf) - i)
    buf[i:i + n] += x[:n] * gain


def sine_sweep(f0, f1, dur, curve=1.0):
    n = int(dur * SR)
    t = np.linspace(0, 1, n)
    fr = f0 + (f1 - f0) * t ** curve
    return np.sin(2 * np.pi * np.cumsum(fr) / SR)


def noise(dur):
    return rng.standard_normal(int(dur * SR))


# ---------------- instrumentos ----------------
def kick(gain=1.0):
    d = 0.45
    x = sine_sweep(170, 42, d, 0.25) * env(int(d * SR), 0.002, d, 5)
    click = hp(noise(0.012), 2000) * np.linspace(1, 0, int(0.012 * SR)) * 0.3
    x[:len(click)] += click
    return np.tanh(x * 1.7) * gain


def snare(gain=1.0):
    d = 0.25
    n = int(d * SR)
    x = bp(noise(d), 1500, 8000) * env(n, 0.001, d, 9) * 0.8
    x += sine_sweep(240, 180, d) * env(n, 0.001, d, 14) * 0.5
    return x * gain


def clap(gain=1.0):
    d = 0.22
    n = int(d * SR)
    e = np.zeros(n)
    for k, o in enumerate((0, 0.011, 0.022)):
        i = int(o * SR)
        e[i:] += env(n - i, 0.001, 0.06 if k < 2 else d, 6)
    return bp(noise(d), 900, 5000) * e * 0.7 * gain


def hat(gain=1.0, d=0.05):
    n = int(d * SR)
    return hp(noise(d), 7000) * env(n, 0.0005, d, 8) * 0.35 * gain


def bass808(freq, dur, gain=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    fr = freq * (1 + 0.6 * np.exp(-t * 30))
    x = np.sin(2 * np.pi * np.cumsum(fr) / SR)
    return lp(np.tanh(2.2 * x) * env(n, 0.003, dur, 2.5), 900) * gain


def lead(freq, dur, gain=1.0):
    """sierra doble desafinada con filtro: lead tipo anime/trap."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = 2 * ((t * freq) % 1.0) - 1
    x += 0.6 * (2 * ((t * freq * 1.007) % 1.0) - 1)
    x += 0.3 * np.sin(2 * np.pi * freq * 2 * t)
    return lp(x, 3200) * env(n, 0.004, dur, 5) * gain


# ---------------- musica (Re menor) ----------------
BPM = AU.get('bpm', 160)
step = 60 / BPM / 4
mus = np.zeros(N)
D1 = 36.71 * 1.5   # ~55 Hz (La) -> progresion i-VI-VII-v en Re menor
roots = [73.42 / 2, 58.27 / 2, 65.41 / 2, 55.0 / 2]
scale = [293.66, 349.23, 392.0, 440.0, 523.25, 587.33, 698.46]
pat = [0, -1, 3, -1, 4, 3, -1, 2, 0, -1, 3, -1, 5, 4, 3, 1]
for i in range(int(DUR / step) + 1):
    t = i * step
    bar, p = i // 16, i % 16
    if p in (0, 7, 10) or (bar % 2 == 1 and p == 14):
        place(mus, kick(), t, 0.9)
        place(mus, bass808(roots[bar % 4] * 2, step * (4 if p == 0 else 3)), t, 0.55)
    if p in (4, 12):
        place(mus, clap(), t, 0.6)
        place(mus, snare(), t, 0.35)
    if p % 2 == 0:
        place(mus, hat(), t, 0.5 if p % 4 else 0.7)
    elif bar % 2 == 1 and p in (11, 13, 15):
        place(mus, hat(d=0.03), t, 0.4)
        place(mus, hat(d=0.03), t + step / 2, 0.3)
    li = pat[p]
    if li >= 0 and bar >= 1:
        note = scale[(li + (2 if bar % 4 == 3 else 0)) % len(scale)]
        place(mus, lead(note / 2, step * 1.6), t, 0.09)

menv = np.ones(N)
for f0, f1, v0, v1 in AU.get('music_env', []):
    i0, i1 = int(ts(f0) * SR), min(N, int(ts(f1) * SR))
    if i1 > i0:
        menv[i0:i1] = np.linspace(v0, v1, i1 - i0)
# despues de la ultima rampa la musica sigue con el ultimo valor
slow = np.zeros(N)
for f0, f1 in AU.get('lowpass', []):
    slow[int(ts(f0) * SR):int(ts(f1) * SR)] = 1
slow = lp(slow, 20)
mus = (mus * (1 - slow) + lp(mus, 700) * slow) * menv


# ---------------- efectos ----------------
def whoosh(dur, f0, f1):
    n = int(dur * SR)
    x = noise(dur + 0.05)
    o = np.zeros(n)
    seg = 512
    for k in range(0, n, seg):
        fc = f0 + (f1 - f0) * (k / n)
        y = bp(x[max(0, k - 2048):k + seg], fc * 0.6, fc * 1.4)
        m = min(seg, n - k)
        o[k:k + m] = y[-m:] if len(y) >= m else 0
    return o * np.sin(np.pi * np.linspace(0, 1, n)) ** 2 * 3


def punch(pitch=1.0, tail=0.3):
    d = 0.35 + tail
    n = int(d * SR)
    body = sine_sweep(140 * pitch, 45 * pitch, d, 0.3) * env(n, 0.001, 0.25 + tail, 4)
    crack = bp(noise(d), 800 * pitch, 6000) * env(n, 0.0005, 0.05, 6)
    return np.tanh(2.5 * (body * 1.2 + crack * 1.1))


def reverb(x, taps=((0.09, 0.5), (0.17, 0.35), (0.29, 0.25), (0.43, 0.15))):
    y = np.concatenate([x, np.zeros(int(0.5 * SR))])
    for k, g in taps:
        i = int(k * SR)
        y[i:i + len(x)] += x * g
    return y


def boom(dur=2.4):
    n = int(dur * SR)
    sub = sine_sweep(90, 28, dur, 0.4) * env(n, 0.002, dur, 2.2)
    crack = bp(noise(dur), 300, 7000) * env(n, 0.0005, 0.12, 4)
    rumble = lp(noise(dur), 220) * env(n, 0.01, dur, 1.6) * 2.5
    return reverb(np.tanh(2.0 * (sub * 1.4 + crack * 1.2 + rumble)))


def scrape(dur):
    n = int(dur * SR)
    x = bp(noise(dur), 300, 2500) * (0.6 + 0.4 * np.sin(np.linspace(0, 60, n)) ** 2)
    return x * np.linspace(1, 0, n) ** 1.5


def gong():
    d = 1.4
    n = int(d * SR)
    t = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f * t) * a for f, a in ((196, 1), (293, 0.6), (392, 0.5), (587, 0.25)))
    return np.tanh(x * env(n, 0.002, d, 3) * 1.5)


def teleport():
    """'fsst' de desaparicion: barrido agudo + ruido filtrado muy corto."""
    d = 0.22
    n = int(d * SR)
    x = sine_sweep(1800, 5200, d, 0.6) * env(n, 0.002, d, 6) * 0.5
    x += bp(noise(d), 3000, 12000) * env(n, 0.001, d, 9) * 0.8
    return x


def rockcrash():
    d = 1.6
    x = np.zeros(int(d * SR))
    x[:int(0.9 * SR)] += lp(noise(0.9), 400) * env(int(0.9 * SR), 0.002, 0.9, 3) * 2.0
    for k in range(22):
        t0 = rng.uniform(0, 0.7) ** 1.6
        dd = rng.uniform(0.03, 0.12)
        nn = int(dd * SR)
        fc = rng.uniform(250, 1400)
        c = bp(noise(dd), fc * 0.6, fc * 1.8) * env(nn, 0.0005, dd, 8)
        place(x, c, t0, rng.uniform(0.4, 1.0))
    place(x, punch(0.6, 0.3), 0.0, 0.8)
    return np.tanh(x * 1.4)


def charge(dur):
    n = int(dur * SR)
    t = np.linspace(0, 1, n)
    tone = sine_sweep(110, 440, dur, 1.6) + 0.5 * sine_sweep(165, 660, dur, 1.6)
    tone = np.tanh(tone * 2) * (0.2 + 0.8 * t ** 2)
    rumble = lp(noise(dur), 150) * (0.5 + t) * 3
    crackle = lp(hp(noise(dur), 3000) * (rng.random(n) > 0.9985) * 6, 8000)
    return tone * 0.35 + rumble * 0.5 + crackle * t


def zap(dur):
    """chisporroteo electrico de los rayos del aura."""
    n = int(dur * SR)
    x = np.zeros(n)
    t = 0.0
    while t < dur - 0.05:
        dd = rng.uniform(0.02, 0.07)
        nn = int(dd * SR)
        buzz = np.sign(np.sin(2 * np.pi * rng.uniform(60, 140) * np.arange(nn) / SR))
        c = (bp(noise(dd), 2000, 9000) * 0.8 + buzz * 0.25) * env(nn, 0.001, dd, 5)
        place(x, c, t, rng.uniform(0.4, 1.0))
        t += rng.uniform(0.05, 0.2)
    return x


def twinkle():
    d = 0.6
    n = int(d * SR)
    t = np.arange(n) / SR
    x = (np.sin(2 * np.pi * 2637 * t) + 0.6 * np.sin(2 * np.pi * 3951 * t)) * env(n, 0.002, d, 5)
    x += np.sin(2 * np.pi * 5274 * t) * env(n, 0.001, 0.15, 5) * 0.4
    return reverb(x * 0.6, ((0.11, 0.4), (0.23, 0.25)))


def step(pitch=1.0):
    """paso sobre tierra: golpe grave corto + arenilla."""
    d = 0.16
    n = int(d * SR)
    body = sine_sweep(110 * pitch, 60 * pitch, d, 0.4) * env(n, 0.001, 0.06, 5)
    grit = bp(noise(d), 1500 * pitch, 7000) * env(n, 0.001, 0.08, 6) * 0.35
    return np.tanh(2 * (body + grit))


def wind(dur):
    """viento: ruido filtrado con rafagas lentas."""
    n = int(dur * SR)
    x = noise(dur)
    t = np.linspace(0, dur, n)
    g = 0.55 + 0.45 * np.sin(2 * np.pi * 0.23 * t + 1.0) * np.sin(2 * np.pi * 0.11 * t)
    low = lp(x, 500) * 1.6
    hi = bp(x, 900, 2600) * (0.25 + 0.5 * np.clip(g - 0.5, 0, 1))
    e = np.minimum(1, t / 0.6) * np.minimum(1, (dur - t) / 0.6)
    return (low + hi) * g * e


def crack():
    """nudillos / cuello tronando: 3 clics secos."""
    d = 0.18
    x = np.zeros(int(d * SR))
    for k, t0 in enumerate((0.0, 0.035, 0.07)):
        dd = 0.012
        c = bp(noise(dd), 2000, 9000) * env(int(dd * SR), 0.0002, dd, 8)
        place(x, c, t0 + rng.uniform(-0.005, 0.005), 1.0 - 0.2 * k)
    return x * 1.6


def block():
    """golpe bloqueado: mas apagado que un punch."""
    d = 0.25
    n = int(d * SR)
    body = sine_sweep(180, 90, d, 0.5) * env(n, 0.001, 0.08, 5)
    slap = bp(noise(d), 600, 3000) * env(n, 0.0005, 0.04, 6) * 0.8
    return np.tanh(2.2 * (body + slap))


def thud():
    d = 0.6
    n = int(d * SR)
    body = sine_sweep(80, 35, d, 0.5) * env(n, 0.002, 0.35, 4)
    dirt = bp(noise(d), 300, 3000) * env(n, 0.001, 0.2, 5) * 0.5
    return np.tanh(2.5 * (body * 1.3 + dirt))


def heartbeat(dur):
    x = np.zeros(int(dur * SR) + SR)
    t = 0.0
    while t < dur:
        for o, g in ((0.0, 1.0), (0.17, 0.7)):
            d = 0.18
            n = int(d * SR)
            place(x, lp(sine_sweep(70, 45, d, 0.5) * env(n, 0.002, 0.1, 4), 300), t + o, g)
        t += 0.55
    return np.tanh(x * 2.5)


def riser(dur):
    n = int(dur * SR)
    t = np.linspace(0, 1, n)
    tone = sine_sweep(120, 900, dur, 2.0) * 0.4 + sine_sweep(180, 1350, dur, 2.0) * 0.2
    nz = hp(noise(dur), 2000) * t ** 2 * 0.5
    return (tone + nz) * t ** 1.5


sfx = np.zeros(N)
for c in AU['cues']:
    k = c['kind']
    g = c.get('gain', 1.0)
    t0 = ts(c['f'])
    if k == 'whoosh':
        x = whoosh(c.get('dur', 0.3), c.get('f0', 500), c.get('f1', 3000))
    elif k == 'punch':
        x = punch(c.get('pitch', 1.0), c.get('tail', 0.2))
    elif k == 'boom':
        x = boom(c.get('dur', 2.0))
    elif k == 'scrape':
        x = scrape(c.get('dur', 0.3))
    elif k == 'gong':
        x = gong()
    elif k == 'teleport':
        x = teleport()
    elif k == 'rockcrash':
        x = rockcrash()
    elif k == 'charge':
        x = charge(max(0.2, c.get('dur', 1.0)))
    elif k == 'zap':
        x = zap(max(0.2, c.get('dur', 1.0)))
    elif k == 'twinkle':
        x = twinkle()
    elif k == 'step':
        x = step(c.get('pitch', 1.0))
    elif k == 'wind':
        x = wind(max(0.5, c.get('dur', 2.0)))
    elif k == 'crack':
        x = crack()
    elif k == 'block':
        x = block()
    elif k == 'thud':
        x = thud()
    elif k == 'heartbeat':
        x = heartbeat(max(0.3, c.get('dur', 1.0)))
    elif k == 'riser':
        x = riser(max(0.3, c.get('dur', 1.0)))
    else:
        print('cue desconocido', k)
        continue
    place(sfx, x, t0, g)

mix = mus * 0.5 + sfx * 0.55
mix = hp(mix, 25)
pk = np.max(np.abs(mix))
mix = np.tanh(mix / pk * 2.8) * 0.93
fade = np.ones(N)
fade[-int(0.3 * SR):] = np.linspace(1, 0, int(0.3 * SR))
mix *= fade
st = np.stack([mix, mix], axis=1)
st[:, 0] += 0.02 * np.roll(mix, 300)
st[:, 1] -= 0.02 * np.roll(mix, 300)
wavfile.write(out, SR, (np.clip(st, -1, 1) * 32767).astype(np.int16))
print('audio ok', out, DUR, 's')
