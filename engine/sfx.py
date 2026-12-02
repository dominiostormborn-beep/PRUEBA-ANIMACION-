"""
Efectos de sonido sintetizados (libres de derechos) + mezclador.

  python3 sfx.py --demo   -> genera out/sfx/*.wav para escucharlos
"""
import math
import os
import subprocess
import numpy as np

SR = 48000
_rng = np.random.default_rng(1)


def _t(d):
    return np.arange(int(SR * d)) / SR


def _env(n, a=0.005, r=0.2, curve=4.0):
    t = np.arange(n) / SR
    att = np.clip(t / max(a, 1e-4), 0, 1)
    dec = np.exp(-curve * np.maximum(0, t - a) / max(r, 1e-4))
    return att * dec


def _noise(d):
    return _rng.standard_normal(int(SR * d))


def _lowpass(x, cutoff):
    """Filtro pasa-bajas de un polo; cutoff puede ser array (barrido)."""
    cutoff = np.broadcast_to(np.asarray(cutoff, dtype=float), x.shape)
    a = np.exp(-2 * np.pi * cutoff / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc = (1 - a[i]) * x[i] + a[i] * acc
        y[i] = acc
    return y


def _lp_fast(x, cutoff):
    """Pasa-bajas FFT (corte fijo)."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (f / cutoff) ** 4)
    return np.fft.irfft(X, len(x))


def _hp_fast(x, cutoff):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (cutoff / np.maximum(f, 1)) ** 4)
    return np.fft.irfft(X, len(x))


def _bp(x, lo, hi):
    return _hp_fast(_lp_fast(x, hi), lo)


def _norm(x, peak=0.9):
    m = np.max(np.abs(x)) + 1e-9
    return x / m * peak


def _sweep_filter(x, f0, f1):
    """Barrido de pasa-banda por bloques (rápido)."""
    out = np.zeros_like(x)
    B = 1024
    n = len(x)
    win = np.hanning(2 * B)
    for i in range(0, n, B):
        seg = x[max(0, i - B // 2): i + B + B // 2]
        if len(seg) < 16:
            continue
        fc = f0 + (f1 - f0) * (i / n)
        y = _bp(seg, fc * 0.5, fc * 1.6)
        w = np.hanning(len(y))
        s = max(0, i - B // 2)
        out[s:s + len(y)] += y * w
    return out


# ------------------------------------------------------------------ efectos
def whoosh(d=0.45, f0=300, f1=2500, rev=False):
    n = _noise(d)
    y = _sweep_filter(n, f0, f1)
    t = np.linspace(0, 1, len(y))
    env = np.sin(np.pi * t ** (0.6 if not rev else 1.6)) ** 2
    return _norm(y * env, 0.8)


def swish(d=0.22):
    return whoosh(d, 900, 5000)


def pop(f=600):
    t = _t(0.12)
    freq = f * (1 + 2.5 * np.exp(-t * 60))
    ph = 2 * np.pi * np.cumsum(freq) / SR
    return _norm(np.sin(ph) * _env(len(t), 0.002, 0.05, 5), 0.9)


def boing():
    t = _t(0.7)
    f = 180 + 120 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 4) + 80 * np.exp(-t * 3)
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(ph) + 0.3 * np.sin(2 * ph)
    return _norm(y * _env(len(t), 0.005, 0.5, 3), 0.85)


def thud(f=70):
    t = _t(0.45)
    freq = f * (1 + 1.5 * np.exp(-t * 30))
    y = np.sin(2 * np.pi * np.cumsum(freq) / SR) * _env(len(t), 0.002, 0.3, 5)
    y += _lp_fast(_noise(0.45), 400) * _env(len(t), 0.001, 0.06, 5) * 0.6
    return _norm(y, 0.95)


def impact():
    y = thud(55)
    n = _lp_fast(_noise(0.8), 2500) * _env(int(SR * 0.8), 0.001, 0.35, 5)
    y = np.pad(y, (0, len(n) - len(y))) + 0.5 * n
    return _norm(y, 0.95)


def ding(f=1320):
    t = _t(1.4)
    y = (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 3)
         + 0.25 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 6))
    return _norm(y * _env(len(t), 0.002, 1.0, 4), 0.7)


def cash():
    a = ding(2093)[: int(SR * 0.9)]
    b = ding(2637)[: int(SR * 0.9)]
    out = np.zeros(int(SR * 1.1))
    out[: len(a)] += a
    s = int(SR * 0.08)
    out[s: s + len(b)] += b
    clk = _bp(_noise(0.05), 2000, 6000) * _env(int(SR * 0.05), 0.001, 0.02)
    out[: len(clk)] += clk * 0.8
    return _norm(out, 0.75)


def coins(n=8):
    out = np.zeros(int(SR * 1.0))
    for i in range(n):
        f = _rng.uniform(2500, 5200)
        d = ding(f)[: int(SR * 0.3)] * _rng.uniform(0.3, 1)
        s = int(SR * (i * 0.07 + _rng.uniform(0, 0.03)))
        out[s: s + len(d)] += d[: len(out) - s]
    return _norm(out, 0.7)


def click():
    y = _bp(_noise(0.03), 1500, 7000) * _env(int(SR * 0.03), 0.0005, 0.01, 5)
    return _norm(y, 0.8)


def step():
    y = _lp_fast(_noise(0.12), 900) * _env(int(SR * 0.12), 0.002, 0.05, 5)
    return _norm(y, 0.6)


def footsteps(n=4, gap=0.32):
    out = np.zeros(int(SR * (n * gap + 0.2)))
    for i in range(n):
        s = step() * (0.7 + 0.3 * (i % 2))
        o = int(SR * i * gap)
        out[o: o + len(s)] += s
    return out


def rumble(d=2.0):
    y = _lp_fast(_noise(d), 120)
    t = np.linspace(0, 1, len(y))
    return _norm(y * np.sin(np.pi * t) ** 0.5, 0.9)


def explosion():
    d = 2.2
    n = _noise(d)
    lo = _lp_fast(n, 300) * _env(len(n), 0.003, 1.2, 4)
    hi = _lp_fast(n, 3000) * _env(len(n), 0.001, 0.3, 5)
    y = 1.2 * lo + 0.5 * hi
    y[: int(SR * 0.6)] += thud(45)[: int(SR * 0.45)].tolist() + [0] * (int(SR * 0.6) - int(SR * 0.45))
    return _norm(np.tanh(y * 2), 0.95)


def sparkle():
    out = np.zeros(int(SR * 0.9))
    for i in range(7):
        d = ding(_rng.uniform(3000, 6500))[: int(SR * 0.35)] * (1 - i / 9)
        o = int(SR * i * 0.06)
        out[o: o + len(d)] += d[: len(out) - o]
    return _norm(out, 0.5)


def riser(d=1.5):
    t = _t(d)
    f = 200 * (2 ** (3 * t / d))
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.4 + _sweep_filter(_noise(d), 400, 6000)
    return _norm(y * (t / d) ** 2, 0.8)


def scratch():
    t = _t(0.5)
    f = 400 + 900 * np.sin(2 * np.pi * 4 * t)
    y = _bp(_noise(0.5), 300, 3000) * (0.6 + 0.4 * np.sin(2 * np.pi * np.cumsum(f) / SR))
    return _norm(y * _env(len(t), 0.01, 0.4, 3), 0.8)


def typing(d=1.2):
    out = np.zeros(int(SR * d))
    t = 0.0
    while t < d - 0.05:
        c = click() * _rng.uniform(0.4, 0.9)
        o = int(SR * t)
        out[o: o + len(c)] += c[: len(out) - o]
        t += _rng.uniform(0.06, 0.14)
    return out


def bell():
    return ding(880)


def tick():
    return pop(1800)[: int(SR * 0.05)] * 0.6


def wind(d=6.0):
    n = _noise(d)
    y = _sweep_filter(n, 250, 400)
    lfo = 0.6 + 0.4 * np.sin(np.linspace(0, d * 1.3, len(y)))
    return _norm(y * lfo, 0.5)


def room(d=6.0):
    return _norm(_lp_fast(_noise(d), 300), 0.25)


def city(d=6.0):
    y = _lp_fast(_noise(d), 600) * 0.6
    for i in range(int(d / 1.5)):
        h = whoosh(1.6, 200, 600) * 0.3
        o = int(SR * (i * 1.5 + _rng.uniform(0, 0.4)))
        y[o: o + len(h)] += h[: len(y) - o]
    return _norm(y, 0.4)


def drip(d=6.0):
    y = _lp_fast(_noise(d), 200) * 0.3
    for i in range(int(d)):
        p = pop(_rng.uniform(900, 1600)) * 0.4
        o = int(SR * (i + _rng.uniform(0, 0.8)))
        y[o: o + len(p)] += p[: len(y) - o]
    return _norm(y, 0.4)


def tension(d=4.0):
    t = _t(d)
    y = sum(np.sin(2 * np.pi * f * t) for f in (55, 58.3, 110.5)) / 3
    y *= 0.5 + 0.5 * np.sin(2 * np.pi * 0.25 * t)
    return _norm(y * np.minimum(1, t / 0.8), 0.5)


# ------------------------------------------------------------------ terror
def heartbeat(n=4, bpm=72):
    gap = 60 / bpm
    out = np.zeros(int(SR * (n * gap + 0.4)))
    for i in range(n):
        for k, (off, amp) in enumerate(((0, 1.0), (0.18, 0.7))):
            b = thud(48)[: int(SR * 0.3)] * amp
            o = int(SR * (i * gap + off))
            out[o: o + len(b)] += b
    return _norm(_lp_fast(out, 180), 0.95)


def creak(d=1.4):
    t = _t(d)
    f = 140 + 60 * np.sin(2 * np.pi * 0.7 * t) + 30 * _lp_fast(_noise(d), 3)
    saw = 2 * ((np.cumsum(f) / SR) % 1) - 1
    y = _bp(saw * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 11 * t))), 300, 2500)
    return _norm(y * np.sin(np.pi * t / d) ** 0.6, 0.7)


def stinger():
    t = _t(2.5)
    y = sum(np.sin(2 * np.pi * f * t) for f in (311, 329.6, 466, 493.9, 155.6))
    y += 0.6 * _bp(_noise(2.5), 2000, 9000)
    y *= _env(len(t), 0.003, 1.6, 3)
    imp = impact()
    y[: len(imp)] += imp * 0.8
    return _norm(np.tanh(y * 1.5), 0.95)


def whisper(d=2.0):
    n = _noise(d)
    y = _bp(n, 2500, 7000)
    t = _t(d)
    syll = (0.5 + 0.5 * np.sin(2 * np.pi * 5.5 * t + 3 * np.sin(2 * np.pi * 0.9 * t))) ** 3
    return _norm(y * syll * np.sin(np.pi * t / d), 0.5)


def drone(d=8.0):
    t = _t(d)
    y = sum(np.sin(2 * np.pi * f * t + np.sin(2 * np.pi * 0.07 * t * (i + 1)) * 2) for i, f in enumerate((41.2, 43.65, 61.7, 82.4)))
    y += 0.25 * _lp_fast(_noise(d), 250)
    return _norm(y * (0.7 + 0.3 * np.sin(2 * np.pi * 0.11 * t)), 0.55)


def knock():
    out = np.zeros(int(SR * 1.1))
    for i in range(3):
        k = thud(120)[: int(SR * 0.2)].copy()
        c = click()
        k[: len(c)] += 0.3 * c[: len(k)]
        o = int(SR * i * 0.28)
        out[o: o + len(k)] += k
    return _norm(out, 0.9)


def static(d=0.6):
    y = _noise(d) * (0.5 + 0.5 * (np.random.default_rng(2).random(int(SR * d)) > 0.7))
    return _norm(_hp_fast(y, 800), 0.5)


LIB = dict(heartbeat=heartbeat, creak=creak, stinger=stinger, whisper=whisper, drone=drone, knock=knock,
           static=static,
whoosh=whoosh, swish=swish, pop=pop, boing=boing, thud=thud, impact=impact, ding=ding,
           cash=cash, coins=coins, click=click, step=step, footsteps=footsteps, rumble=rumble,
           explosion=explosion, sparkle=sparkle, riser=riser, scratch=scratch, typing=typing,
           bell=bell, tick=tick, wind=wind, room=room, city=city, drip=drip, tension=tension,
           whoosh_rev=lambda: whoosh(0.5, 2500, 300, rev=True))
AMBIENT = {"wind", "room", "city", "drip", "tension", "drone"}
_cache = {}


def get(name):
    if name not in _cache:
        _cache[name] = np.asarray(LIB[name](), dtype=np.float64)
    return _cache[name]


# ------------------------------------------------------------------ audio I/O y mezcla
def load_audio(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64)


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True, check=True).stdout
    return float(out.strip())


def envelope(voice, fps=30):
    """Amplitud de la voz por cuadro (para lip-sync), normalizada 0..1."""
    hop = SR // fps
    n = len(voice) // hop
    rms = np.sqrt(np.mean(voice[: n * hop].reshape(n, hop) ** 2, axis=1))
    ref = np.percentile(rms[rms > 1e-4], 95) if np.any(rms > 1e-4) else 1
    return np.clip(rms / ref, 0, 1)


def mix(voice, events, total_dur, ambient=None, sfx_gain=0.35, amb_gain=0.08):
    """events: lista de (tiempo, nombre, volumen). ambient: lista de (t0, t1, nombre)."""
    n = int(SR * total_dur)
    out = np.zeros(n)
    out[: min(n, len(voice))] += voice[:n]
    for (t, name, vol) in events:
        s = get(name) * vol * sfx_gain
        o = int(SR * max(0, t))
        if o >= n:
            continue
        out[o: o + len(s)] += s[: n - o]
    for (t0, t1, name) in ambient or []:
        bed = get(name)
        o0, o1 = int(SR * t0), min(n, int(SR * t1))
        L = o1 - o0
        if L <= 0:
            continue
        reps = np.tile(bed, L // len(bed) + 1)[:L]
        fade = np.minimum(1, np.minimum(np.arange(L), L - np.arange(L)) / (SR * 0.3))
        out[o0:o1] += reps * fade * amb_gain
    peak = np.max(np.abs(out))
    if peak > 0.98:
        out = np.tanh(out / peak * 1.2) * 0.95
    return out


def write_wav(path, y):
    pcm = (np.clip(y, -1, 1) * 32767).astype("<i2").tobytes()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-", path],
                   input=pcm, check=True)


if __name__ == "__main__":
    import sys
    if "--demo" in sys.argv:
        d = os.path.join(os.path.dirname(__file__), "..", "out", "sfx")
        os.makedirs(d, exist_ok=True)
        for k in LIB:
            write_wav(os.path.join(d, k + ".wav"), get(k))
            print("ok", k)
