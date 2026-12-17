#!/usr/bin/env python3
"""Musica + efectos de sonido sintetizados (sin samples externos).

Uso: python3 audio.py frames/post.json salida.wav
"""
import json, sys
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile

SR = 44100
FPS = 30
post = json.load(open(sys.argv[1]))
out = sys.argv[2]
FR = post['frames']
NF = len(FR)
DUR = NF / FPS
N = int(DUR * SR)
rng = np.random.default_rng(1)


def fo(s):
    for fr in FR:
        if fr['s'] >= s - 1e-6:
            return fr['f']
    return NF - 1


def ts(f):
    return f / FPS


def lp(x, fc, order=2):
    return sosfilt(butter(order, min(fc, SR / 2 - 100), 'low', fs=SR, output='sos'), x)


def hp(x, fc, order=2):
    return sosfilt(butter(order, fc, 'high', fs=SR, output='sos'), x)


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], 'band', fs=SR, output='sos'), x)


def env(n, a, d, curve=4.0):
    t = np.arange(n) / SR
    e = np.minimum(t / max(a, 1e-4), 1.0) * np.exp(-np.maximum(t - a, 0) * curve / max(d, 1e-4))
    return e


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
    ph = 2 * np.pi * np.cumsum(fr) / SR
    return np.sin(ph)


def noise(dur):
    return rng.standard_normal(int(dur * SR))


# ---------------- instrumentos ----------------
def kick(gain=1.0):
    d = 0.45
    x = sine_sweep(160, 42, d, 0.25) * env(int(d * SR), 0.002, d, 5)
    click = hp(noise(0.012), 2000) * np.linspace(1, 0, int(0.012 * SR)) * 0.3
    x[:len(click)] += click
    return np.tanh(x * 1.6) * gain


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
    x = np.tanh(2.2 * x) * env(n, 0.003, dur, 2.5)
    return lp(x, 900) * gain


def pluck(freq, dur, gain=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = 2 * ((t * freq) % 1.0) - 1
    x += 0.5 * (2 * ((t * freq * 1.005) % 1.0) - 1)
    x = lp(x, 2500) * env(n, 0.003, dur, 6)
    return x * gain


# ---------------- musica (150 bpm, La menor) ----------------
BPM = 150
beat = 60 / BPM
step = beat / 4
mus = np.zeros(N)
A1 = 55.0
bass_notes = [A1, A1, A1 * 2 ** (3 / 12), A1 * 2 ** (-2 / 12)]
lead_scale = [440, 523.25, 587.33, 659.25, 783.99, 880]
n_steps = int(DUR / step) + 1
lead_pat = [0, -1, 2, -1, 3, -1, 2, 4, 0, -1, 2, -1, 5, 4, 3, 2]
for i in range(n_steps):
    t = i * step
    bar = i // 16
    p = i % 16
    if p in (0, 6, 10) or (bar % 2 == 1 and p == 14):
        place(mus, kick(), t, 0.9)
        place(mus, bass808(bass_notes[bar % 4], step * (4 if p == 0 else 3)), t, 0.55)
    if p in (4, 12):
        place(mus, clap(), t, 0.6)
        place(mus, snare(), t, 0.35)
    if p % 2 == 0:
        place(mus, hat(), t, 0.5 if p % 4 else 0.7)
    elif bar % 2 == 1 and p in (13, 15):
        place(mus, hat(d=0.03), t, 0.4)
        place(mus, hat(d=0.03), t + step / 2, 0.3)
    li = lead_pat[p]
    if li >= 0 and bar >= 1:
        place(mus, pluck(lead_scale[li] / 2, step * 1.8), t, 0.12)

# envolvente de la musica: baja en camara lenta, silencio en el congelado del super golpe
menv = np.ones(N)
def set_env(f0, f1, v0, v1):
    i0, i1 = int(ts(f0) * SR), int(ts(f1) * SR)
    menv[i0:i1] = np.linspace(v0, v1, i1 - i0)

ev = post['events']
fC1, fC2, fC3, fCR, fHAT = ev['f_C1'], ev['f_C2'], ev['f_C3'], ev['f_CRASH'], ev['f_HAT']
set_env(fo(73) , fo(80), 0.35, 0.35)
set_env(fo(80), fo(82), 0.35, 1.0)
set_env(fo(104), fo(138), 0.8, 0.5)
set_env(fo(138), fC3, 0.5, 0.0)
set_env(fC3, fo(151), 0.0, 0.0)
set_env(fo(151), fo(151) + 6, 0.0, 1.0)
mus_slow = lp(mus, 700)
slow = np.zeros(N)
slow[int(ts(fo(73)) * SR):int(ts(fo(80)) * SR)] = 1
slow = lp(slow, 20)
mus = (mus * (1 - slow) + mus_slow * slow) * menv

# ---------------- efectos ----------------
sfx = np.zeros(N)


def whoosh(dur, f0, f1, gain=1.0):
    n = int(dur * SR)
    x = noise(dur)
    out = np.zeros(n)
    seg = 512
    for k in range(0, n, seg):
        fc = f0 + (f1 - f0) * (k / n)
        out[k:k + seg] = bp(x[max(0, k - 2048):k + seg], fc * 0.6, fc * 1.4)[-min(seg, n - k):]
    e = np.sin(np.pi * np.linspace(0, 1, n)) ** 2
    return out * e * gain * 3


def punch(gain=1.0, pitch=1.0, tail=0.3):
    d = 0.35 + tail
    n = int(d * SR)
    body = sine_sweep(140 * pitch, 45 * pitch, d, 0.3) * env(n, 0.001, 0.25 + tail, 4)
    crack = bp(noise(d), 800 * pitch, 6000) * env(n, 0.0005, 0.05, 6)
    x = np.tanh(2.5 * (body * 1.2 + crack * 1.1))
    return x * gain


def boom(gain=1.0, dur=2.4):
    n = int(dur * SR)
    sub = sine_sweep(90, 28, dur, 0.4) * env(n, 0.002, dur, 2.2)
    crack = bp(noise(dur), 300, 7000) * env(n, 0.0005, 0.12, 4)
    rumble = lp(noise(dur), 220) * env(n, 0.01, dur, 1.6) * 2.5
    x = np.tanh(2.0 * (sub * 1.4 + crack * 1.2 + rumble))
    # reverb sencilla (eco multiple)
    y = x.copy()
    for k, g in ((0.09, 0.5), (0.17, 0.35), (0.29, 0.25), (0.43, 0.15)):
        i = int(k * SR)
        y[i:] += x[:-i] * g
    return y * gain


def scrape(dur, gain=1.0):
    n = int(dur * SR)
    x = bp(noise(dur), 300, 2500) * (0.6 + 0.4 * np.sin(np.linspace(0, 60, n)) ** 2)
    return x * np.linspace(1, 0, n) ** 1.5 * gain


def wood_crash(gain=1.0):
    d = 1.2
    x = np.zeros(int(d * SR))
    for k in range(14):
        t0 = rng.uniform(0, 0.4) ** 1.5
        dd = rng.uniform(0.04, 0.15)
        n = int(dd * SR)
        f = rng.uniform(300, 1500)
        c = bp(noise(dd), f * 0.7, f * 1.6) * env(n, 0.0005, dd, 7)
        c += np.sin(2 * np.pi * f * 0.5 * np.arange(n) / SR) * env(n, 0.0005, dd, 10) * 0.4
        place(x, c, t0, rng.uniform(0.4, 1.0))
    place(x, punch(0.6, 0.8), 0.0)
    return x * gain


def charge(dur, gain=1.0):
    n = int(dur * SR)
    t = np.linspace(0, 1, n)
    tone = sine_sweep(110, 440, dur, 1.6) + 0.5 * sine_sweep(165, 660, dur, 1.6)
    tone = np.tanh(tone * 2) * (0.2 + 0.8 * t ** 2)
    rumble = lp(noise(dur), 150) * (0.5 + t) * 3
    crackle = hp(noise(dur), 3000) * (rng.random(n) > 0.9985) * 6
    crackle = lp(crackle, 8000)
    x = tone * 0.35 + rumble * 0.5 + crackle * t
    return x * gain


def chirp(gain=1.0):
    d = 0.09
    return sine_sweep(2400, 3600, d, 0.5) * env(int(d * SR), 0.005, d, 5) * gain


def pop(gain=1.0):
    d = 0.12
    return sine_sweep(500, 900, d, 0.3) * env(int(d * SR), 0.001, d, 8) * gain


def gong(gain=1.0):
    d = 1.4
    n = int(d * SR)
    t = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f * t) * a for f, a in ((196, 1), (293, 0.6), (392, 0.5), (587, 0.25)))
    return np.tanh(x * env(n, 0.002, d, 3) * 1.5) * gain


place(sfx, whoosh(0.5, 400, 2500, 0.6), ts(2))
place(sfx, gong(0.45), ts(17))
place(sfx, punch(0.5, 1.3, 0.1), ts(17))
# primer golpe
place(sfx, whoosh(0.3, 500, 3000, 0.7), ts(fo(48)))
place(sfx, punch(1.0, 1.0, 0.25), ts(fC1))
place(sfx, scrape(0.35, 0.5), ts(fC1 + 3))
# patada giratoria (con camara lenta -> mas grave)
place(sfx, whoosh(0.35, 300, 1800, 0.7), ts(fo(66)))
place(sfx, whoosh(0.5, 250, 900, 0.6), ts(fo(71)))
place(sfx, punch(1.1, 0.7, 0.6), ts(fC2))
place(sfx, whoosh(0.6, 1500, 400, 0.4), ts(fC2 + 2))
place(sfx, punch(0.6, 0.6, 0.15), ts(fo(84)))
place(sfx, scrape(0.3, 0.5), ts(fo(84)))
place(sfx, punch(0.3, 1.1, 0.05), ts(fo(103.5)))
# carga de poder
place(sfx, charge(ts(fo(139) - fo(107)), 0.9), ts(fo(107)))
# super golpe
place(sfx, whoosh(0.18, 800, 5000, 1.0), ts(fo(139)))
place(sfx, boom(1.25, 3.0), ts(fC3))
place(sfx, whoosh(1.0, 1200, 200, 0.5), ts(fC3 + 4))
place(sfx, wood_crash(1.0), ts(fCR))
place(sfx, punch(0.5, 0.8, 0.1), ts(fo(154)))
place(sfx, punch(0.3, 0.9, 0.05), ts(fo(157.5)))
for k in range(8):
    place(sfx, chirp(0.12), ts(fo(156)) + 0.22 * k + (0.08 if k % 2 else 0))
place(sfx, pop(0.6), ts(fHAT))
place(sfx, gong(0.35), ts(fCR + 5))

mix = mus * 0.5 + sfx * 0.55
mix = hp(mix, 25)
pk = np.max(np.abs(mix))
mix = np.tanh(mix / pk * 2.8) * 0.93
fade = np.ones(N)
fade[-int(0.25 * SR):] = np.linspace(1, 0, int(0.25 * SR))
mix *= fade
st = np.stack([mix, mix], axis=1)
# un poco de ancho estereo para los hats / chispas
st[:, 0] += 0.02 * np.roll(mix, 300)
st[:, 1] -= 0.02 * np.roll(mix, 300)
wavfile.write(out, SR, (np.clip(st, -1, 1) * 32767).astype(np.int16))
print('audio ok', out, DUR, 's')
