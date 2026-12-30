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



# ------------------------------------------------------------------ documental / agua / metal
def subboom():
    """Golpe grave de impacto (sub-boom) para abrir el video."""
    t = _t(2.2)
    f = 62 * np.exp(-t * 1.3) + 26
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(len(t), 0.004, 1.6, 3)
    y += 0.35 * _lp_fast(_noise(2.2), 180) * _env(len(t), 0.002, 0.5, 4)
    return _norm(np.tanh(y * 1.6), 0.97)


def glitch(d=0.35):
    """Ráfaga digital: ruido recortado + tonos de bits."""
    n = int(SR * d)
    y = np.zeros(n)
    i = 0
    r = np.random.default_rng(9)
    while i < n:
        L = int(SR * r.uniform(0.008, 0.04))
        kind = r.integers(0, 3)
        seg = np.arange(min(L, n - i)) / SR
        if kind == 0:
            y[i:i + len(seg)] = np.sign(np.sin(2 * np.pi * r.uniform(200, 2400) * seg)) * 0.6
        elif kind == 1:
            y[i:i + len(seg)] = np.round(r.standard_normal(len(seg)) * 2) / 2
        i += L
    return _norm(_hp_fast(y, 120) * _env(n, 0.001, d * 0.9, 1.5), 0.75)


def hum(d=6.0):
    """Zumbido eléctrico de fluorescente (60 Hz + armónicos, con chisporroteo)."""
    t = _t(d)
    y = sum(np.sin(2 * np.pi * 60 * k * t) / k for k in (1, 2, 3, 5)) * 0.5
    y += 0.15 * _bp(_noise(d), 3000, 8000) * (np.random.default_rng(4).random(len(t)) > 0.995)
    return _norm(y, 0.5)


def metal(f=180):
    """Golpe metálico (tanque / tapa)."""
    t = _t(2.0)
    y = sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (2 + k)) / k for k in (1, 2.41, 3.73, 5.2, 6.9))
    y += 0.6 * _bp(_noise(2.0), 800, 6000) * _env(len(t), 0.001, 0.08, 5)
    return _norm(y * _env(len(t), 0.001, 1.6, 3), 0.9)


def metal_scrape(d=1.2):
    t = _t(d)
    f = 520 + 140 * np.sin(2 * np.pi * 1.3 * t)
    y = _bp(_noise(d), 700, 4000) * (0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(f) / SR))
    return _norm(y * np.sin(np.pi * t / d) ** 0.5, 0.6)


def elevator_ding():
    a = ding(1046)[: int(SR * 1.2)]
    b = ding(830)[: int(SR * 1.4)]
    out = np.zeros(int(SR * 1.8))
    out[: len(a)] += a
    out[int(SR * 0.35): int(SR * 0.35) + len(b)] += b
    return _norm(out, 0.6)


def water(d=3.0):
    """Chorro de agua (grifo / regadera)."""
    y = _bp(_noise(d), 500, 6000)
    t = _t(d)
    y *= 0.8 + 0.2 * np.sin(2 * np.pi * 7 * t) * np.sin(2 * np.pi * 0.5 * t)
    for i in range(int(d * 10)):
        p = pop(_rng.uniform(1500, 3500))[: int(SR * 0.03)] * 0.2
        o = int(SR * _rng.uniform(0, d - 0.05))
        y[o: o + len(p)] += p
    return _norm(y * np.minimum(1, t / 0.1) * np.minimum(1, (d - t) / 0.2), 0.55)


def water_slow(d=3.5):
    """Agua en cámara lenta: grave y espesa."""
    y = _lp_fast(_noise(d), 700)
    t = _t(d)
    y *= 0.7 + 0.3 * np.sin(2 * np.pi * 2.1 * t)
    y += 0.3 * np.sin(2 * np.pi * 55 * t) * np.sin(2 * np.pi * 0.8 * t)
    return _norm(y * np.minimum(1, t / 0.3) * np.minimum(1, (d - t) / 0.4), 0.6)


def drop(f=900):
    """Gota sola (más grave = cámara lenta)."""
    t = _t(0.35)
    freq = f * (1 + 1.2 * np.exp(-t * 40))
    y = np.sin(2 * np.pi * np.cumsum(freq) / SR) * _env(len(t), 0.001, 0.12, 5)
    return _norm(y, 0.7)


def neon(d=2.0):
    """Neón que chisporrotea."""
    t = _t(d)
    on = (np.random.default_rng(6).random(int(d * 30)) > 0.25).repeat(int(SR / 30) + 1)[: len(t)]
    y = (np.sin(2 * np.pi * 120 * t) * 0.5 + _bp(_noise(d), 2000, 7000) * 0.3) * on
    return _norm(y, 0.5)


def thunder_low(d=3.0):
    return _norm(_lp_fast(_noise(d), 90) * _env(int(SR * d), 0.3, 2.5, 2), 0.8)


def rain(d=6.0):
    y = _bp(_noise(d), 1200, 9000) * 0.5 + _lp_fast(_noise(d), 400) * 0.3
    return _norm(y, 0.45)


def piano(d=16.0, bpm=52):
    """Piano melancólico (síntesis aditiva): Am - F - C - E, notas lentas."""
    t_all = np.zeros(int(SR * (d + 12)))
    chords = [(57, 60, 64), (53, 57, 60), (48, 55, 60), (52, 56, 59)]
    mel = [76, 74, 72, 71, 72, 69, 71, 68]
    beat = 60 / bpm
    def note(m, dur, amp):
        f = 440 * 2 ** ((m - 69) / 12)
        tt = _t(dur)
        y = sum(np.sin(2 * np.pi * f * k * tt) * np.exp(-tt * (1.5 + k * 0.9)) / k ** 1.4 for k in range(1, 7))
        return y * _env(len(tt), 0.004, dur, 2.5) * amp
    pos = 0.0
    i = 0
    while pos < d - 0.5:
        ch = chords[i % len(chords)]
        for k, m in enumerate(ch):
            n = note(m - 12 if k == 0 else m, beat * 4, 0.3)
            o = int(SR * (pos + k * 0.04))
            t_all[o: o + len(n)] += n[: len(t_all) - o]
        for j in range(2):
            n = note(mel[(2 * i + j) % len(mel)], beat * 2.2, 0.35)
            o = int(SR * (pos + j * beat * 2))
            t_all[o: o + len(n)] += n[: len(t_all) - o]
        pos += beat * 4
        i += 1
    t_all = t_all[: int(SR * d)]
    t_all *= np.minimum(1, (len(t_all) - np.arange(len(t_all))) / (SR * 1.0))
    return _norm(t_all, 0.6)


# ------------------------------------------------------------------ Andes: viento, quena, tambor, hielo, trueno
def reverb(x, decay=2.2, wet=0.35, seed=3, pre=0.02):
    """Reverb/eco simple por convolución con ruido de decaimiento exponencial."""
    n = int(SR * decay)
    r = np.random.default_rng(seed)
    ir = r.standard_normal(n) * np.exp(-np.arange(n) / (SR * decay / 6.5))
    ir = _lp_fast(ir, 3500)
    ir[: int(SR * pre)] = 0
    ir /= np.sqrt(np.sum(ir ** 2)) + 1e-9
    L = len(x) + n
    y = np.fft.irfft(np.fft.rfft(x, L) * np.fft.rfft(ir, L), L)
    dry = np.zeros(L)
    dry[: len(x)] = x
    y = y / (np.max(np.abs(y)) + 1e-9) * np.max(np.abs(x))
    return dry * (1 - wet) + y * wet


def viento_alto(d=10.0):
    """Viento de alta montaña: soplo grave con ráfagas + silbido resonante que sube y baja."""
    t = _t(d)
    base = _lp_fast(_noise(d), 500)
    gust = 0.55 + 0.45 * np.sin(2 * np.pi * 0.13 * t + 1) * np.sin(2 * np.pi * 0.05 * t + 2)
    f = 700 + 350 * np.sin(2 * np.pi * 0.09 * t) + 160 * np.sin(2 * np.pi * 0.31 * t)
    whistle = _sweep_filter(_noise(d), 600, 1100) * 0.4
    hiss = _bp(_noise(d), 2500, 6000) * 0.12
    y = base * gust + whistle * gust ** 2 + hiss * gust
    y *= np.minimum(1, np.minimum(t / 0.8, (d - t) / 0.8))
    return _norm(y, 0.55)


def _quena_note(f, dur, amp=1.0):
    tt = _t(dur)
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.2 * tt) * np.clip((tt - 0.25) / 0.4, 0, 1)
    ph = 2 * np.pi * f * np.cumsum(vib) / SR
    y = np.sin(ph) + 0.18 * np.sin(2 * ph) + 0.07 * np.sin(3 * ph)
    breath = _bp(_rng.standard_normal(len(tt)), f * 0.8, f * 3.5) * 0.12
    env = np.clip(tt / 0.09, 0, 1) * np.clip((dur - tt) / 0.35, 0, 1)
    return (y + breath) * env * amp


def quena(d=12.0, notes=None, start=0.6):
    """Frase de quena (pentatónica menor de La), lejana y con eco."""
    A = 440 * 2 ** (-12 / 12)          # La3 -> quena en registro medio (La4 = 440)
    scale = {"A": 0, "C": 3, "D": 5, "E": 7, "G": 10, "a": 12, "c": 15, "d": 17, "e": 19}
    notes = notes or [("E", 1.2), ("G", 0.6), ("a", 1.6), ("G", 0.5), ("E", 0.5), ("D", 1.8),
                      ("C", 0.6), ("D", 0.6), ("E", 2.4)]
    out = np.zeros(int(SR * (d + 3)))
    pos = start
    for nm, du in notes:
        f = A * 2 * 2 ** (scale[nm] / 12)
        n = _quena_note(f, du + 0.15, 0.5)
        o = int(SR * pos)
        out[o: o + len(n)] += n[: len(out) - o]
        pos += du
    out = reverb(out, 3.0, 0.55)[: int(SR * d)]
    return _norm(out, 0.5)


def tambor(f0=95):
    """Golpe de tambor ceremonial (bombo andino): membrana grave + chasquido, con eco."""
    t = _t(1.6)
    f = f0 * (0.62 + 0.38 * np.exp(-t * 18))
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(len(t), 0.002, 0.9, 3)
    y += 0.25 * _bp(_noise(1.6), 150, 1200) * _env(len(t), 0.001, 0.06, 5)
    return _norm(reverb(y, 2.0, 0.3), 0.9)


def tambor_eco():
    return _norm(reverb(tambor(80), 3.5, 0.6, pre=0.12), 0.9)


def andes(d=24.0, drum=True, quena_on=True, bpm=48, seed=0):
    """Cama musical: ambiente andino oscuro (viento + bordón grave + quena lejana + tambor lento)."""
    t = _t(d)
    pad = sum(np.sin(2 * np.pi * f * t + 0.6 * np.sin(2 * np.pi * 0.05 * (i + 1) * t)) * a
              for i, (f, a) in enumerate(((55.0, 1.0), (82.4, 0.6), (110.0, 0.35), (164.8, 0.12))))
    pad *= 0.55 + 0.45 * np.sin(2 * np.pi * 0.04 * t - 1.2)
    y = 0.5 * pad + 0.9 * viento_alto(d)
    if quena_on:
        q = quena(d * 0.5, start=1.5)
        q2 = quena(d * 0.5, notes=[("D", 1.4), ("E", 0.7), ("G", 1.8), ("E", 0.6), ("D", 0.6), ("C", 2.0),
                                     ("A", 2.6)], start=1.0)
        lane = np.concatenate([q, q2])[: len(t)]
        y[: len(lane)] += _lp_fast(lane, 2600) * 0.55
    if drum:
        beat = 60 / bpm * 2
        k = 0
        pos = 0.4
        while pos < d - 1.7:
            h = tambor(95 if k % 4 else 75) * (1.0 if k % 4 == 0 else 0.6)
            o = int(SR * pos)
            y[o: o + len(h)] += h[: len(y) - o] * 0.55
            pos += beat
            k += 1
    y *= np.minimum(1, np.minimum(t / 1.0, (d - t) / 1.0))
    return _norm(y, 0.6)


def hielo(d=1.2):
    """Crujido de hielo: chasquidos agudos encadenados + quejido resonante + golpe sordo."""
    n = int(SR * d)
    y = np.zeros(n)
    r = np.random.default_rng(12)
    pos = 0
    for k in range(r.integers(7, 12)):
        pos += int(SR * r.uniform(0.01, 0.09))
        if pos >= n - 2000:
            break
        L = int(SR * r.uniform(0.004, 0.02))
        c = _hp_fast(r.standard_normal(L), 1800) * np.exp(-np.arange(L) / (L / 4)) * r.uniform(0.4, 1)
        y[pos: pos + L] += c
    tt = _t(d)
    groan = np.sin(2 * np.pi * (180 + 90 * np.sin(2 * np.pi * 2.3 * tt)) * tt) * _env(n, 0.05, d * 0.6, 3) * 0.25
    y += _bp(groan + 0.3 * _noise(d), 120, 900) * 0.6
    y += 0.5 * thud(55)[:n] if len(thud(55)) >= n else 0
    return _norm(reverb(y, 1.2, 0.25), 0.85)


def trueno(d=4.0):
    """Trueno cercano: chasquido brillante + retumbo grave largo."""
    n = int(SR * d)
    crack = _hp_fast(_noise(d), 900) * _env(n, 0.001, 0.25, 6)
    rumble = _lp_fast(_noise(d), 160) * _env(n, 0.05, d * 0.8, 2.2)
    roll = _lp_fast(_noise(d), 500) * _env(n, 0.15, d * 0.5, 3) * (0.6 + 0.4 * np.sin(2 * np.pi * 3.1 * _t(d)))
    y = 1.1 * crack + 1.6 * rumble + 0.8 * roll
    return _norm(np.tanh(y * 1.5), 0.97)



# ------------------------------------------------------------------ Isdal: thriller de espías (todo seco y frío)
def grava(n=6, gap=0.42):
    """Pasos sobre grava: cada pisada es un racimo de granitos."""
    out = np.zeros(int(SR * (n * gap + 0.4)))
    for i in range(n):
        o = int(SR * (i * gap + _rng.uniform(0, 0.03)))
        for k in range(28):
            g = _bp(_noise(0.02), 1800, 7000) * _env(int(SR * 0.02), 0.0005, 0.008, 5) * _rng.uniform(0.2, 1)
            q = o + int(SR * _rng.uniform(0, 0.16))
            out[q: q + len(g)] += g[: max(0, len(out) - q)]
        th = _lp_fast(_noise(0.1), 300) * _env(int(SR * 0.1), 0.002, 0.05, 5) * 2.5
        out[o: o + len(th)] += th[: len(out) - o]
    return _norm(out, 0.7)


def fuego(d=6.0):
    """Crujido de fuego: rumor grave + chasquidos aleatorios."""
    base = _bp(_noise(d), 80, 900) * 0.5
    y = base * (0.7 + 0.3 * np.sin(np.linspace(0, d * 2.1, len(base))))
    t = 0.0
    while t < d - 0.05:
        c = _bp(_noise(0.015), 2000, 9000) * _env(int(SR * 0.015), 0.0003, 0.006, 5) * _rng.uniform(0.3, 1.6)
        o = int(SR * t)
        y[o: o + len(c)] += c[: len(y) - o]
        t += _rng.exponential(0.07)
    return _norm(y, 0.6)


def fosforo():
    """Fósforo que se enciende: raspón + soplo de llama."""
    a = _bp(_noise(0.18), 1500, 8000) * _env(int(SR * 0.18), 0.005, 0.12, 3)
    b = _bp(_noise(0.9), 200, 2500) * _env(int(SR * 0.9), 0.05, 0.6, 3) * 0.7
    out = np.zeros(int(SR * 1.1))
    out[: len(a)] += a
    o = int(SR * 0.12)
    out[o: o + len(b)] += b
    return _norm(out, 0.8)


def tren_lejano(d=5.0):
    """Tren lejano: traqueteo rítmico apagado + silbato distante."""
    t = _t(d)
    y = _lp_fast(_noise(d), 260) * 0.6
    for k in np.arange(0.1, d, 0.36):
        for dk in (0, 0.11):
            c = _lp_fast(_noise(0.06), 700) * _env(int(SR * 0.06), 0.001, 0.03, 5) * 1.6
            o = int(SR * (k + dk))
            y[o: o + len(c)] += c[: len(y) - o]
    w0 = int(SR * 0.8)
    wl = int(SR * 1.6)
    tw = np.arange(wl) / SR
    wh = (np.sin(2 * np.pi * 520 * tw) + 0.6 * np.sin(2 * np.pi * 655 * tw)) * np.sin(np.pi * tw / 1.6) ** 2 * 0.25
    y[w0: w0 + wl] += _lp_fast(wh, 1500)
    return _norm(y * np.sin(np.pi * t / d) ** 0.6, 0.6)


def cierre_maleta():
    """Cierre de maleta: dos broches metálicos + tapa."""
    out = np.zeros(int(SR * 1.0))
    for o_s in (0.0, 0.22):
        c = np.zeros(int(SR * 0.12))
        m_ = metal(1400)[: len(c)] * 0.6
        c[: len(m_)] += m_
        k_ = click()[: len(c)]
        c[: len(k_)] += k_
        o = int(SR * o_s)
        out[o: o + len(c)] += c
    th = thud(90)[: int(SR * 0.4)] * 0.7
    o = int(SR * 0.5)
    out[o: o + len(th)] += th[: len(out) - o]
    return _norm(out, 0.8)


def maquina_escribir(d=1.4):
    """Máquina de escribir: golpes secos de tipo + timbre del carro al final."""
    out = np.zeros(int(SR * (d + 0.5)))
    t = 0.0
    while t < d - 0.05:
        k = _bp(_noise(0.04), 700, 5000) * _env(int(SR * 0.04), 0.0003, 0.015, 5) * _rng.uniform(0.6, 1)
        k2 = _lp_fast(_noise(0.03), 400) * _env(int(SR * 0.03), 0.0005, 0.012, 5) * 1.5
        o = int(SR * t)
        out[o: o + len(k)] += k
        out[o: o + len(k2)] += k2
        t += _rng.uniform(0.08, 0.16)
    b = ding(2600)[: int(SR * 0.45)] * 0.35
    o = int(SR * d)
    out[o: o + len(b)] += b[: len(out) - o]
    return _norm(out, 0.8)


def campana_hotel():
    """Timbre de mostrador de hotel (parciales metálicos inarmónicos)."""
    t = _t(1.6)
    y = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * dcy) for f, a, dcy in
            ((2350, 1.0, 2.2), (5100, 0.5, 4.0), (6900, 0.3, 6.0), (1180, 0.2, 3.0)))
    y[: int(SR * 0.004)] += _noise(0.004) * 0.6
    return _norm(y, 0.7)


def pala():
    """Pala que entra en tierra y tira la palada."""
    out = np.zeros(int(SR * 1.3))
    a = _bp(_noise(0.25), 300, 3500) * _env(int(SR * 0.25), 0.01, 0.15, 3)
    sc = metal(520)[: int(SR * 0.08)] * 0.3
    out[: len(a)] += a
    out[: len(sc)] += sc
    b = _lp_fast(_noise(0.6), 900) * _env(int(SR * 0.6), 0.04, 0.4, 3)
    o = int(SR * 0.55)
    out[o: o + len(b)] += b
    return _norm(out, 0.8)


def sello():
    """Sello de goma golpeando un expediente."""
    a = thud(110)[: int(SR * 0.3)]
    b = _bp(_noise(0.05), 600, 4000) * _env(int(SR * 0.05), 0.001, 0.02, 5) * 0.6
    a[: len(b)] += b
    return _norm(a, 0.9)


def papel():
    y = _bp(_noise(0.5), 1500, 8000) * np.abs(np.sin(np.linspace(0, 9, int(SR * 0.5)))) * _env(int(SR * 0.5), 0.05, 0.3, 2)
    return _norm(y, 0.6)


def pastillas():
    out = np.zeros(int(SR * 0.9))
    for i in range(14):
        c = pop(_rng.uniform(2500, 5000))[: int(SR * 0.04)] * _rng.uniform(0.3, 1)
        o = int(SR * (i * 0.04 + _rng.uniform(0, 0.25)))
        out[o: o + len(c)] += c[: len(out) - o]
    return _norm(out, 0.7)


def golpe_grave():
    """Impacto grave para momentos clave."""
    a = subboom()
    b = thud(55)
    n = max(len(a), len(b))
    y = np.zeros(n)
    y[: len(a)] += a
    y[: len(b)] += b * 0.8
    return _norm(y, 0.95)


def tension_fria(d=10.0):
    """Cama de tensión fría (no es música: sólo un aire grave y sostenido)."""
    t = _t(d)
    y = _lp_fast(_noise(d), 160) * 0.8 + 0.15 * np.sin(2 * np.pi * 55 * t) * (0.6 + 0.4 * np.sin(t * 0.7))
    return _norm(y, 0.5)


def rasgar(d=0.7):
    """Lona que se rasga: ráfagas de ruido medio-agudo con textura de fibras."""
    n = int(SR * d)
    t = np.arange(n) / SR
    x = _bp(_noise(d), 900, 5000)
    grit = (_rng.random(n) < 0.012).astype(float)
    grit = np.convolve(grit, np.hanning(60), "same")
    env = np.clip(t / 0.04, 0, 1) * np.exp(-1.8 * t / d) * (0.6 + 0.4 * np.sin(t * 60) ** 2)
    return _norm((x * 0.7 + grit * x * 4) * env, 0.9)


def perros(n=3, gap=0.55):
    """Ladridos de perros a lo lejos (pasa-bajas + reverberación)."""
    d = n * gap + 1.2
    y = np.zeros(int(SR * d))
    for k in range(n):
        dd = 0.16
        t = _t(dd)
        f = 420 + 60 * _rng.random()
        f_t = f * (1 + 0.35 * np.exp(-t / 0.03))
        ph = 2 * np.pi * np.cumsum(f_t) / SR
        bark = (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sin(3.1 * ph)) * _env(len(t), 0.01, 0.12, 3.0)
        bark += _bp(_noise(dd), 600, 2500) * _env(len(t), 0.005, 0.08) * 0.5
        i = int(SR * (k * gap + _rng.uniform(0, 0.12)))
        y[i:i + len(bark)] += bark
    y = _lp_fast(y, 1300)
    return _norm(reverb(y, decay=1.6, wet=0.55), 0.8)


def geiger(d=1.4, rate=14.0):
    """Clics graves de contador Geiger (irregulares, poisson)."""
    n = int(SR * d)
    y = np.zeros(n)
    tt = 0.0
    while True:
        tt += _rng.exponential(1.0 / rate)
        if tt >= d - 0.02:
            break
        i = int(tt * SR)
        cl = _hp_fast(_noise(0.012), 400) * _env(int(SR * 0.012), 0.0005, 0.004)
        y[i:i + len(cl)] += cl * _rng.uniform(0.6, 1.0)
    return _norm(_lp_fast(y, 3500), 0.85)


def rugido(d=2.2):
    """Rugido grave de criatura: tono gutural con vibrato, ruido áspero y cola de reverb."""
    t = _t(d)
    f = 70 + 40 * np.sin(np.pi * np.clip(t / d, 0, 1)) + 8 * np.sin(t * 37)
    ph = 2 * np.pi * np.cumsum(f) / SR
    tone = np.sign(np.sin(ph)) * 0.35 + np.sin(2 * ph) * 0.4 + np.sin(3 * ph) * 0.25
    rough = _bp(_noise(d), 120, 1400) * (0.6 + 0.4 * np.sin(t * 90))
    env = np.clip(t / 0.18, 0, 1) * np.clip((d - t) / 0.7, 0, 1)
    y = (_lp_fast(tone, 900) * 0.8 + rough * 0.7) * env
    return _norm(reverb(y, decay=2.4, wet=0.4), 0.9)


def linterna_off():
    """Clic de linterna que se apaga + zumbido que se corta."""
    a = click()
    t = _t(0.25)
    b = np.sin(2 * np.pi * 120 * t) * np.exp(-t / 0.05) * 0.3
    y = np.zeros(max(len(a), len(b)))
    y[: len(a)] += a
    y[: len(b)] += b
    return _norm(y, 0.8)


def _tambor_med(f0=140):
    """Golpe de tamboril medieval (piel tensa, seco)."""
    t = _t(0.5)
    f = f0 * (0.7 + 0.3 * np.exp(-t * 30))
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(len(t), 0.001, 0.22, 4)
    y += 0.45 * _bp(_noise(0.5), 300, 3000) * _env(len(t), 0.001, 0.04, 5)
    return y


def tambores(d=4.0, bpm0=110, bpm1=110, seed=0):
    """Ritmo de tamboril medieval (SFX). bpm0 -> bpm1: se acelera."""
    r = np.random.default_rng(seed)
    out = np.zeros(int(SR * (d + 0.6)))
    tt = 0.0
    k = 0
    while tt < d:
        bpm = bpm0 + (bpm1 - bpm0) * tt / d
        h = _tambor_med(140 if k % 4 else 105) * (1.0 if k % 2 == 0 else 0.6) * r.uniform(0.85, 1.0)
        o = int(SR * tt)
        out[o:o + len(h)] += h[:len(out) - o]
        tt += 60.0 / bpm / 2
        k += 1
    return _norm(reverb(out[:int(SR * d)], 1.2, 0.2), 0.8)


def flauta(d=4.0, rapido=1.0, seed=0):
    """Flauta/pífano medieval: notas cortas en modo dórico (SFX, no música de fondo)."""
    r = np.random.default_rng(seed)
    D = 587.33
    modo = [0, 2, 3, 5, 7, 9, 10, 12]
    out = np.zeros(int(SR * (d + 0.5)))
    pos = 0.0
    while pos < d:
        du = r.choice([0.18, 0.18, 0.36]) / rapido
        f = D * 2 ** (modo[r.integers(0, len(modo))] / 12)
        n = _quena_note(f, du + 0.05, 0.4)
        o = int(SR * pos)
        out[o:o + len(n)] += n[:len(out) - o]
        pos += du
    return _norm(reverb(out[:int(SR * d)], 1.0, 0.2), 0.6)


def gaita(d=3.0):
    """Bordón de gaita (zumbido nasal) — SFX breve."""
    t = _t(d)
    ph = 2 * np.pi * 146.8 * t
    y = np.sign(np.sin(ph)) * 0.3 + np.sin(2 * ph) * 0.3 + np.sin(3 * ph) * 0.2
    y = _bp(y, 150, 2500) * np.clip(t / 0.2, 0, 1) * np.clip((d - t) / 0.3, 0, 1)
    return _norm(y, 0.5)


def multitud(d=8.0):
    """Murmullo de multitud lejana (voces sin palabras)."""
    y = _bp(_noise(d), 250, 1600) * 0.5
    t = _t(d)
    for k in range(10):
        f = _rng.uniform(140, 320)
        mod = 0.5 + 0.5 * np.sin(2 * np.pi * _rng.uniform(1.5, 4) * t + k)
        y += np.sin(2 * np.pi * f * t + 3 * np.sin(2 * np.pi * 5 * t)) * mod * 0.08
    y = _lp_fast(y, 1500) * (0.8 + 0.2 * np.sin(t * 0.7))
    return _norm(reverb(y, 1.5, 0.3)[:int(SR * d)], 0.4)


def respiracion(n=4, gap=0.42):
    """Respiración agitada (jadeos)."""
    d = n * gap + 0.4
    y = np.zeros(int(SR * d))
    for k in range(n):
        dd = gap * 0.8
        x = _bp(_noise(dd), 500 if k % 2 else 900, 3000 if k % 2 else 4500)
        tt = _t(dd)
        x *= np.sin(np.pi * np.clip(tt / dd, 0, 1)) ** 2 * (0.7 if k % 2 else 1.0)
        o = int(SR * k * gap)
        y[o:o + len(x)] += x
    return _norm(y, 0.7)


def ropa(d=0.5):
    """Ropa que se agita (tela gruesa)."""
    x = _bp(_noise(d), 300, 2500)
    t = _t(d)
    x *= (0.5 + 0.5 * np.abs(np.sin(t * 22))) * np.sin(np.pi * t / d)
    return _norm(x, 0.7)


def campana_iglesia(f=196.0):
    """Campana de iglesia grave con armónicos inarmónicos y cola larga."""
    t = _t(4.0)
    y = np.zeros_like(t)
    for m, a, dec in ((0.5, 0.5, 3.5), (1.0, 1.0, 2.5), (1.19, 0.5, 2.0), (1.5, 0.4, 1.6), (2.0, 0.3, 1.2), (2.74, 0.2, 0.8)):
        y += a * np.sin(2 * np.pi * f * m * t) * np.exp(-t / dec)
    y *= np.clip(t / 0.004, 0, 1)
    return _norm(reverb(y, 3.0, 0.35), 0.8)


def carreta(d=3.0):
    """Ruedas de carreta de madera sobre camino de piedra: golpecitos y crujidos."""
    y = _lp_fast(_noise(d), 400) * 0.3
    tt = 0.0
    while tt < d - 0.1:
        h = thud(_rng.uniform(70, 110)) * 0.25
        o = int(SR * tt)
        y[o:o + len(h)] += h[:len(y) - o]
        tt += _rng.uniform(0.12, 0.3)
    cr = creak(1.4) * 0.3
    y[:len(cr)] += cr[:len(y)]
    return _norm(y, 0.7)


def _loudness(x, win=0.4):
    """Nivel de un sonido: RMS máximo en ventanas de 400 ms (loudness de corto plazo)."""
    n = int(SR * win)
    if len(x) <= n:
        return float(np.sqrt(np.mean(x ** 2)) + 1e-9)
    m = len(x) // n
    r = np.sqrt(np.mean(x[: m * n].reshape(m, n) ** 2, axis=1))
    return float(np.max(r) + 1e-9)

def campana_templo(f=98.0):
    """Campana budista (bonshō): golpe de tronco de madera, tono grave y cola larguísima con batido."""
    t = _t(6.0)
    y = np.zeros_like(t)
    for m, a, dec in ((1.0, 1.0, 4.5), (1.006, 0.6, 4.5), (2.03, 0.45, 2.5), (2.9, 0.3, 1.6), (4.1, 0.18, 0.9)):
        y += a * np.sin(2 * np.pi * f * m * t) * np.exp(-t / dec)
    y *= np.clip(t / 0.01, 0, 1)
    h = thud(60) * 0.5
    y[:len(h)] += h[:len(y)]
    return _norm(reverb(y, 3.5, 0.3), 0.8)


def incienso(d=4.0):
    """Siseo suavísimo de varita de incienso / brasa."""
    t = _t(d)
    y = _bp(_noise(d), 3000, 9000) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.3 * t)) * np.sin(np.pi * t / d)
    return _norm(y, 0.25)


def tijeras():
    """Dos cortes de tijera metálica."""
    out = np.zeros(int(SR * 0.7))
    for o in (0.0, 0.32):
        n = int(SR * 0.09)
        tt = np.arange(n) / SR
        k = _bp(_noise(0.09), 2500, 9000) * np.exp(-tt / 0.02)
        k += 0.4 * np.sin(2 * np.pi * 3100 * tt) * np.exp(-tt / 0.015)
        i = int(SR * o)
        out[i:i + n] += k
    return _norm(out, 0.6)


def susurro_nina(d=1.8):
    """Susurro muy tenue, agudo, como de niña (sin palabras)."""
    n = _noise(d)
    y = _bp(n, 3800, 9500)
    t = _t(d)
    syll = (0.5 + 0.5 * np.sin(2 * np.pi * 4.2 * t + 2 * np.sin(2 * np.pi * 0.7 * t))) ** 4
    return _norm(reverb(y * syll * np.sin(np.pi * t / d), 1.5, 0.3), 0.4)


def vela_apagar():
    """Soplo corto que apaga una vela."""
    d = 0.45
    t = _t(d)
    y = _lp_fast(_noise(d), 900) * np.exp(-t / 0.12) * np.clip(t / 0.02, 0, 1)
    return _norm(y, 0.5)



def grillos(d=8.0):
    """Grillos de noche en el campo (ambiente)."""
    t = _t(d)
    r = np.random.default_rng(5)
    out = np.zeros_like(t)
    for k in range(5):
        f = r.uniform(3800, 5200)
        rate = r.uniform(2.2, 3.4)
        ph = r.uniform(0, 1)
        gate = ((t * rate + ph) % 1.0 < 0.22).astype(float)
        trem = 0.5 + 0.5 * np.sin(2 * np.pi * r.uniform(28, 40) * t)
        out += np.sin(2 * np.pi * f * t) * gate * trem * r.uniform(0.4, 1.0)
    out = _lp_fast(out, 7000) + 0.15 * _bp(_noise(d), 150, 900)
    return _norm(out, 0.5)


def motor(d=3.0):
    """Motor V8 de los 60 al ralentí y acelerando un poco."""
    t = _t(d)
    f = 38 + 10 * np.clip(t / d, 0, 1) ** 2
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = sum(np.sin(ph * h) / h for h in (1, 2, 3, 4, 6))
    y *= 0.7 + 0.3 * np.sin(ph * 0.5) ** 2
    y += 0.3 * _lp_fast(_noise(d), 400)
    return _norm(_lp_fast(y, 900) * np.minimum(1, t / 0.3) * np.minimum(1, (d - t) / 0.4), 0.7)


def telefono(d=2.2):
    """Timbre de teléfono antiguo de campanilla."""
    t = _t(d)
    gate = ((t % 1.1) < 0.7).astype(float)
    y = (np.sin(2 * np.pi * 1750 * t) + 0.6 * np.sin(2 * np.pi * 2200 * t)) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 20 * t)))
    return _norm(_lp_fast(y * gate, 5000), 0.55)


def pluma(d=1.4):
    """Pluma escribiendo sobre papel."""
    t = _t(d)
    stroke = (0.5 + 0.5 * np.sin(2 * np.pi * 3.1 * t + 1.5 * np.sin(2 * np.pi * 1.3 * t))) ** 2
    y = _bp(_noise(d), 2500, 8000) * stroke
    return _norm(y * np.minimum(1, (d - t) / 0.2), 0.45)


def destello_lejano():
    """Estallido muy lejano y apagado (sin primer plano)."""
    d = 1.2
    t = _t(d)
    y = _lp_fast(_noise(d), 600) * np.exp(-t / 0.08)
    return _norm(reverb(y, 1.6, 0.5), 0.5)


def olas(d=8.0):
    """Agua de la bahía chocando suave contra los pilotes de un muelle."""
    t = _t(d)
    y = _lp_fast(_noise(d), 700) * (0.45 + 0.55 * np.sin(2 * np.pi * 0.23 * t) ** 4)
    for i in range(int(d * 1.2)):
        o = int(SR * _rng.uniform(0, d - 0.6)); n = int(SR * 0.5)
        y[o:o + n] += _lp_fast(_noise(0.5), 1200)[:n] * np.exp(-np.arange(n) / (SR * 0.12)) * 0.6
    return _norm(y * np.minimum(1, t / 0.5) * np.minimum(1, (d - t) / 0.5), 0.6)


def bocina_niebla(d=2.6):
    """Sirena de niebla muy lejana en la bahía (grave, con eco)."""
    t = _t(d)
    ph = 2 * np.pi * 132 * t
    y = (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph)) * np.minimum(1, t / 0.25) * np.clip((d - 0.6 - t) / 0.5, 0, 1)
    return _norm(reverb(_lp_fast(y, 500), 3.0, 0.6), 0.6)



def cascos(d=3.0, bpm=150):
    """Cascos de caballo al trote sobre adoquines (clip-clop) con ruedas de madera."""
    t = _t(d); y = np.zeros_like(t)
    step = 60.0 / bpm
    k = 0
    while k * step < d - 0.1:
        for off, f in ((0.0, 1900), (0.11, 1500)):
            o = max(0, int(SR * (k * step + off + _rng.uniform(-0.01, 0.01))))
            n = int(SR * 0.06)
            if o + n < len(y):
                y[o:o + n] += _bp(_noise(0.06), f * 0.6, f * 1.6)[:n] * np.exp(-np.arange(n) / (SR * 0.012))
        k += 1
    y += 0.15 * _lp_fast(_noise(d), 300)
    return _norm(reverb(y, 1.2, 0.3), 0.6)


def silbato(d=1.6):
    """Silbato de policía victoriano a lo lejos (trino agudo con eco)."""
    t = _t(d)
    f = 2350 + 120 * np.sign(np.sin(2 * np.pi * 26 * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(ph) * (0.7 + 0.3 * np.sin(2 * np.pi * 26 * t)) + 0.15 * _bp(_noise(d), 1800, 3200)
    y *= np.minimum(1, t / 0.05) * np.clip((d - t) / 0.2, 0, 1)
    return _norm(reverb(_lp_fast(y, 3500), 2.4, 0.55), 0.5)


def sirena(d=2.4):
    """Sirena de patrulla (ulular ascendente/descendente) a media distancia."""
    t = _t(d)
    f = 720 + 520 * (0.5 - 0.5 * np.cos(2 * np.pi * t / 1.1))
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.15 * np.sin(3 * ph)
    y *= np.minimum(1, t / 0.15) * np.clip((d - t) / 0.3, 0, 1)
    return _norm(reverb(_lp_fast(y, 3000), 1.6, 0.4), 0.5)


def porcelana():
    """Taza de porcelana que se apoya en su plato (tintineo corto)."""
    t = _t(0.7)
    y = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * dcy) for f, a, dcy in ((3150, 1.0, 14), (4720, 0.6, 18), (6400, 0.35, 24), (1900, 0.3, 10)))
    y[: int(SR * 0.003)] += _noise(0.003) * 0.8
    y2 = np.zeros_like(y); k = int(SR * 0.07); y2[k:] = y[:-k] * 0.35
    return _norm(y + y2, 0.6)


def campana_ring():
    """Campana de ring de lucha libre: tres golpes metálicos con eco de arena."""
    one = campana_hotel()
    d = 2.4; out = np.zeros(int(SR * d))
    for k in range(3):
        o = int(SR * k * 0.28); n = min(len(one), len(out) - o); out[o:o + n] += one[:n] * (1 - k * 0.15)
    return _norm(reverb(out, 2.0, 0.45), 0.7)


def timbre():
    """Timbre eléctrico de departamento (zumbido corto de dos tonos)."""
    t = _t(0.9)
    f = np.where(t < 0.42, 880, 700)
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sign(np.sin(ph)) * 0.4 + np.sin(ph) * 0.6
    y *= np.clip(t / 0.01, 0, 1) * np.clip((0.88 - t) / 0.05, 0, 1) * (1 - 0.6 * (np.abs(t - 0.42) < 0.03))
    return _norm(_lp_fast(y, 2600), 0.45)


def mazo():
    """Mazo de juez sobre la base de madera (golpe seco con cuerpo grave)."""
    t = _t(0.9)
    y = np.sin(2 * np.pi * 180 * t) * np.exp(-t * 22) + 0.6 * np.sin(2 * np.pi * 420 * t) * np.exp(-t * 35)
    y[: int(SR * 0.006)] += _noise(0.006) * 1.2
    return _norm(reverb(y, 1.2, 0.35), 0.85)


def trafico(d=6.0):
    """Tráfico de avenida de la CDMX: rumor de motores, cláxones lejanos."""
    t = _t(d)
    y = _lp_fast(_noise(d), 380) * 1.2 + 0.25 * _bp(_noise(d), 600, 1400)
    for k in range(3):
        c = 1.2 + k * 1.7; m = np.exp(-((t - c) / 0.12) ** 2)
        y += 0.18 * m * np.sign(np.sin(2 * np.pi * (410 + k * 60) * t))
    return _norm(reverb(y, 1.5, 0.3), 0.5)


def arena_publico(d=6.0):
    """Murmullo de público en una arena techada."""
    return multitud(d) if 'd' in multitud.__code__.co_varnames else multitud()



def carcajada(n=9, f0=118.0):
    """Carcajada grave y siniestra («ja-ja-ja») sintetizada: pulsos glotales filtrados por formantes de «a» + reverberación."""
    syl, gap = 0.15, 0.075
    d = n * (syl + gap) + 0.6
    y = np.zeros(int(SR * d))
    for k in range(n):
        dur = syl * (1.25 if k == 0 else 1.0)
        tt = np.arange(int(SR * dur)) / SR
        f = f0 * (1.12 - 0.22 * k / n) * (1 + 0.04 * np.sin(2 * np.pi * 5.5 * tt)) * (1.06 - 0.1 * tt / dur)
        ph = np.cumsum(f) / SR
        src = 2 * (ph % 1.0) - 1.0                                   # diente de sierra = pulsos glotales
        src += 0.35 * _bp(_rng.standard_normal(len(tt)), 400, 3000)    # aire
        v = 1.0 * _bp(src, 600, 950) + 0.7 * _bp(src, 1000, 1350) + 0.3 * _bp(src, 2300, 2800) + 0.5 * _lp_fast(src, 300)
        env = np.minimum(1, tt / 0.018) * np.exp(-tt / (dur * 0.55))
        h = _bp(_rng.standard_normal(len(tt)), 800, 4000) * np.exp(-tt / 0.02) * 0.5   # la «j» aspirada
        o = int(SR * (k * (syl + gap) + 0.01 + _rng.uniform(-0.01, 0.01)))
        y[o:o + len(tt)] += (v * env + h) * (1.0 - 0.35 * k / n)
    return _norm(reverb(y, 1.8, 0.4), 0.8)


def galope(d=3.0, bpm=96):
    """Galope de caballo sobre tierra (tres golpes por tranco), grave y con eco."""
    t = _t(d); y = np.zeros_like(t)
    stride = 60.0 / bpm * 2
    k = 0
    while k * stride < d:
        for off, a in ((0.0, 1.0), (0.09, 0.8), (0.19, 0.9)):
            o = max(0, int(SR * (k * stride + off + _rng.uniform(-0.008, 0.008))))
            n = int(SR * 0.09)
            if o + n < len(y):
                y[o:o + n] += a * (_lp_fast(_noise(0.09), 420)[:n] * 2.0 + _bp(_noise(0.09), 700, 1800)[:n] * 0.4) * np.exp(-np.arange(n) / (SR * 0.02))
        k += 1
    return _norm(reverb(y, 1.4, 0.35), 0.7)

LIB = dict(carcajada=carcajada, galope=galope, sirena=sirena, porcelana=porcelana, campana_ring=campana_ring, timbre=timbre, mazo=mazo, trafico=trafico, arena_publico=arena_publico, cascos=cascos, silbato=silbato, olas=olas, bocina_niebla=bocina_niebla, grillos=grillos, motor=motor, telefono=telefono, pluma=pluma, destello_lejano=destello_lejano,
           heartbeat=heartbeat, creak=creak, stinger=stinger, whisper=whisper, drone=drone, knock=knock,
           static=static,
whoosh=whoosh, swish=swish, pop=pop, boing=boing, thud=thud, impact=impact, ding=ding,
           cash=cash, coins=coins, click=click, step=step, footsteps=footsteps, rumble=rumble,
           explosion=explosion, sparkle=sparkle, riser=riser, scratch=scratch, typing=typing,
           bell=bell, tick=tick, wind=wind, room=room, city=city, drip=drip, tension=tension,
           whoosh_rev=lambda: whoosh(0.5, 2500, 300, rev=True),
           subboom=subboom, glitch=glitch, hum=hum, metal=metal, metal_scrape=metal_scrape,
           elevator_ding=elevator_ding, water=water, water_slow=water_slow, drop=drop,
           drop_slow=lambda: drop(380), riser_largo=lambda: riser(2.4), neon=neon, thunder_low=thunder_low, rain=rain, piano=piano,
           viento_alto=viento_alto, quena=quena, tambor=tambor, tambor_eco=tambor_eco, hielo=hielo, trueno=trueno,
           andes=andes, andes_suave=lambda: andes(24.0, drum=False, quena_on=False),
           andes_ceremonia=lambda: andes(24.0, bpm=66, seed=1),
           grava=grava, grava_corta=lambda: grava(3, 0.4), fuego=fuego, fosforo=fosforo, tren_lejano=tren_lejano,
           cierre_maleta=cierre_maleta, maquina_escribir=maquina_escribir, campana_hotel=campana_hotel, pala=pala,
           sello=sello, papel=papel, pastillas=pastillas, golpe_grave=golpe_grave, tension_fria=tension_fria,
           rasgar=rasgar, perros=perros, geiger=geiger, rugido=rugido, linterna_off=linterna_off,
           tambores=tambores, tambores_rapido=lambda: tambores(3.0, 120, 260, 1), flauta=flauta,
           flauta_rapida=lambda: flauta(3.0, 2.2, 2), gaita=gaita, multitud=multitud, respiracion=respiracion,
           ropa=ropa, campana_iglesia=campana_iglesia, carreta=carreta,
           campana_templo=campana_templo, incienso=incienso, tijeras=tijeras, susurro_nina=susurro_nina,
           vela_apagar=vela_apagar)
AMBIENT = {"olas", "grillos", "wind", "room", "city", "drip", "tension", "drone", "hum", "rain", "piano", "viento_alto", "andes",
           "andes_suave", "andes_ceremonia",
           "fuego", "tension_fria", "tren_lejano", "multitud", "incienso", "trafico", "arena_publico"}
_cache = {}


# ------------------------------------------------------------------ La Llorona: río, carrizos, llanto y grito con eco
def rio(d=8.0):
    """Río tranquilo: corriente (ruido filtrado con oleaje lento) + burbujeo de pequeñas gotas sobre piedras."""
    t = _t(d)
    r = np.random.default_rng(11)
    flow = _bp(_noise(d), 250, 1600) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.23 * t) * np.sin(2 * np.pi * 0.61 * t + 1))
    flow += 0.5 * _bp(_noise(d), 1600, 5200) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.37 * t + 2))
    bub = np.zeros_like(t)
    for _ in range(int(d * 14)):
        o = int(r.uniform(0, d - 0.1) * SR); f = r.uniform(500, 1500); n = int(0.05 * SR); tt = np.arange(n) / SR
        bub[o:o + n] += np.sin(2 * np.pi * f * (1 + 2.2 * tt / 0.05) * tt) * np.exp(-tt / 0.012) * r.uniform(0.2, 0.6)
    y = flow * 0.6 + _lp_fast(bub, 3500) * 0.5
    fade = np.minimum(1, np.minimum(t / 0.2, (d - t) / 0.2))
    return _norm(y * fade, 0.5)


def viento_carrizos(d=8.0):
    """Viento suave entre carrizos: soplo grave + susurro agudo de hojas que sube y baja."""
    t = _t(d)
    g = 0.5 + 0.5 * np.sin(2 * np.pi * 0.18 * t) * np.sin(2 * np.pi * 0.07 * t + 0.5)
    y = _lp_fast(_noise(d), 500) * (0.5 + 0.5 * g) + 0.45 * _bp(_noise(d), 2500, 7000) * g ** 2
    fade = np.minimum(1, np.minimum(t / 0.2, (d - t) / 0.2))
    return _norm(y * fade, 0.5)


def rio_noche(d=8.0):
    """Ambiente del río de noche: corriente + grillos + viento en los carrizos."""
    y = rio(d) * 0.8 + grillos(d)[: int(SR * d)] * 0.55 + viento_carrizos(d) * 0.6
    return _norm(y, 0.6)


def rio_tarde(d=8.0):
    """Ambiente del río al atardecer: corriente + viento suave (sin grillos)."""
    return _norm(rio(d) + viento_carrizos(d) * 0.5, 0.6)


def _voz(f, dur, formants, breath=0.25, seed=0):
    """Voz sintética sin palabras: pulsos glotales (f puede ser array) filtrados por formantes."""
    n = int(SR * dur)
    r = np.random.default_rng(seed)
    f = np.broadcast_to(np.asarray(f, dtype=float), (n,))
    ph = np.cumsum(f) / SR
    src = (2 * (ph % 1.0) - 1.0) + breath * _bp(r.standard_normal(n), 500, 5000)
    v = sum(a * _bp(src, lo, hi) for (lo, hi, a) in formants)
    return v


def llanto(d=3.4, lejos=True):
    """Lamento de mujer («aaay...»), largo y quebrado: tono agudo que cae con vibrato y sollozos; lejano = filtrado + reverb."""
    t = _t(d)
    f = 520 * (1 + 0.18 * np.exp(-((t - 0.35) / 0.25) ** 2)) * (1 - 0.32 * np.clip(t / d, 0, 1)) * (1 + 0.035 * np.sin(2 * np.pi * 5.6 * t))
    v = _voz(f, d, [(700, 1100, 1.0), (1100, 1500, 0.6), (2600, 3200, 0.25)], 0.35, 3)
    sob = 1 - 0.55 * (np.sin(2 * np.pi * 2.4 * np.clip(t - 1.6, 0, None)) > 0.6) * (t > 1.6)
    env = np.minimum(1, t / 0.25) * np.minimum(1, (d - t) / 0.9) * sob
    y = v * env
    if lejos:
        y = _lp_fast(y, 2200)
        y = reverb(y, 2.8, 0.55)
    else:
        y = reverb(y, 1.6, 0.3)
    return _norm(y, 0.7)


def grito_eco(d=2.2):
    """Grito agudo de mujer con eco largo (ecos repetidos + reverberación)."""
    t = _t(d)
    f = 760 * (1 + 0.25 * np.minimum(1, t / 0.15)) * (1 - 0.3 * np.clip((t - 0.4) / (d - 0.4), 0, 1)) * (1 + 0.03 * np.sin(2 * np.pi * 7 * t))
    v = _voz(f, d, [(800, 1300, 1.0), (1300, 1800, 0.7), (2800, 3600, 0.4)], 0.6, 5)
    env = np.minimum(1, t / 0.04) * np.minimum(1, (d - t) / 0.7)
    y = v * env
    out = np.zeros(int(SR * (d + 2.6)))
    out[: len(y)] += y
    for k, dl in enumerate([0.32, 0.64, 0.96, 1.28, 1.6]):
        o = int(SR * dl)
        out[o: o + len(y)] += _lp_fast(y, 3000 - k * 400)[: len(out) - o] * 0.55 ** (k + 1)
    return _norm(reverb(out, 3.0, 0.5), 0.8)


LIB.update(rio=rio, viento_carrizos=viento_carrizos, rio_noche=rio_noche, rio_tarde=rio_tarde, llanto=llanto,
           llanto_cerca=lambda: llanto(2.6, lejos=False), grito_eco=grito_eco)
AMBIENT |= {"rio", "viento_carrizos", "rio_noche", "rio_tarde"}


# ------------------------------------------------------------------ La Isla de las Muñecas: canales de Xochimilco
def ranas(d=8.0):
    """Coro de ranas lejanas: croares graves (pulsos rápidos con resonancia) a ritmos distintos."""
    t = _t(d)
    r = np.random.default_rng(21)
    out = np.zeros_like(t)
    for k in range(4):
        f, rate, ph = r.uniform(380, 720), r.uniform(0.35, 0.9), r.uniform(0, 3)
        for c in np.arange(ph, d - 0.4, 1 / rate):
            n = int(SR * r.uniform(0.16, 0.3)); o = int(SR * (c + r.uniform(-0.1, 0.1)))
            if o < 0 or o + n >= len(t):
                continue
            tt = np.arange(n) / SR
            puls = (np.sin(2 * np.pi * r.uniform(28, 42) * tt) > 0).astype(float)
            v = np.sign(np.sin(2 * np.pi * f * tt)) * puls * np.sin(np.pi * tt / tt[-1])
            out[o:o + n] += _bp(v, f * 0.7, f * 3.5) * r.uniform(0.3, 1.0)
    return _norm(reverb(out, 1.6, 0.3)[: len(t)], 0.5)


def canal_noche(d=8.0):
    """Canal de noche: agua quieta + ranas + grillos + viento leve entre ahuejotes."""
    y = rio(d) * 0.45 + ranas(d) * 0.7 + grillos(d)[: int(SR * d)] * 0.45 + viento_carrizos(d) * 0.45
    return _norm(y, 0.6)


def canal_tarde(d=8.0):
    """Canal al atardecer: agua + viento suave + unas pocas ranas."""
    return _norm(rio(d) * 0.7 + viento_carrizos(d) * 0.5 + ranas(d) * 0.25, 0.6)


def canal_gris(d=8.0):
    """Día nublado en el canal: agua + viento frío más marcado entre los árboles."""
    t = _t(d)
    g = 0.5 + 0.5 * np.sin(2 * np.pi * 0.11 * t + 1)
    y = rio(d) * 0.5 + viento_carrizos(d) * 0.8 + _bp(_noise(d), 300, 1200) * 0.25 * g
    return _norm(y, 0.6)


def remo(d=1.2):
    """Remada: el remo entra al agua (chapoteo) y arrastra; un leve golpe de madera."""
    t = _t(d)
    r = np.random.default_rng(31)
    sp = _bp(_noise(d), 500, 4500) * np.exp(-np.maximum(0, t - 0.03) / 0.09) * np.clip(t / 0.01, 0, 1)
    drag = _bp(_noise(d), 250, 1400) * np.sin(np.pi * np.clip((t - 0.08) / 0.8, 0, 1)) * 0.45
    bub = np.zeros_like(t)
    for _ in range(14):
        o = int(r.uniform(0.15, 0.9) * SR); f = r.uniform(600, 1400); n = int(0.04 * SR); tt = np.arange(n) / SR
        bub[o:o + n] += np.sin(2 * np.pi * f * (1 + 2 * tt / 0.04) * tt) * np.exp(-tt / 0.01) * r.uniform(0.1, 0.35)
    knock = np.sin(2 * np.pi * 240 * t) * np.exp(-t / 0.03) * 0.25
    return _norm(sp + drag + bub + knock, 0.6)


def plastico(d=0.7):
    """Crujido de muñeca de plástico viejo: chirridos secos (la cabeza gira sola)."""
    t = _t(d)
    r = np.random.default_rng(41)
    out = np.zeros_like(t)
    for c in np.sort(r.uniform(0, d - 0.08, 22)):
        n = int(SR * r.uniform(0.008, 0.02)); o = int(SR * c); tt = np.arange(n) / SR
        f = r.uniform(1400, 3200)
        out[o:o + n] += np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.006) * r.uniform(0.4, 1.0)
    out += _bp(_noise(d), 900, 3000) * 0.18 * np.sin(np.pi * t / d)
    return _norm(out, 0.6)


def risa_eco(d=1.6):
    """Risa infantil lejana «ji ji ji» con eco (sin palabras)."""
    out = np.zeros(int(SR * (d + 2.2)))
    for k in range(5):
        dd = 0.13; t = _t(dd)
        f = 640 * (1.12 - 0.04 * k) * (1 + 0.15 * np.exp(-t / 0.04))
        v = _voz(f, dd, [(900, 1500, 1.0), (2400, 3400, 0.5)], 0.5, 7 + k) * np.sin(np.pi * t / dd) ** 0.6
        o = int(SR * (0.05 + k * 0.17))
        out[o:o + len(v)] += v * (1 - 0.08 * k)
    dry = out.copy()
    for k, dl in enumerate([0.28, 0.56, 0.84]):
        o = int(SR * dl)
        out[o:] += _lp_fast(dry, 2600 - 500 * k)[: len(out) - o] * 0.5 ** (k + 1)
    return _norm(reverb(_lp_fast(out, 3800), 2.4, 0.5), 0.6)


def pasitos(n=5, gap=0.26):
    """Pisadas pequeñas y ligeras sobre la tierra (de niña descalza)."""
    out = np.zeros(int(SR * (n * gap + 0.2)))
    r = np.random.default_rng(51)
    for i in range(n):
        d = 0.07
        y = _bp(_noise(d), 250, 2200) * _env(int(SR * d), 0.002, 0.03, 5) * (0.6 + 0.4 * r.random())
        o = int(SR * (i * gap + r.uniform(-0.02, 0.02)))
        out[max(0, o): max(0, o) + len(y)] += y
    return _norm(reverb(out, 0.8, 0.2), 0.5)


def susurros(d=2.4):
    """Varios susurros superpuestos, sin palabras, que se mueven alrededor."""
    t = _t(d)
    r = np.random.default_rng(61)
    out = np.zeros_like(t)
    for k in range(4):
        y = _bp(_noise(d), r.uniform(1800, 3000), r.uniform(6000, 9000))
        syll = (0.5 + 0.5 * np.sin(2 * np.pi * r.uniform(3.2, 5.0) * t + 2 * np.sin(2 * np.pi * r.uniform(0.4, 0.9) * t))) ** 4
        out += y * syll * np.sin(np.pi * np.clip((t - k * 0.15) / (d - k * 0.15), 0, 1)) * r.uniform(0.5, 1.0)
    return _norm(reverb(out, 1.8, 0.35), 0.45)


def mariachi_lejos(d=8.0):
    """Mariachi muy lejano (ambiente de Xochimilco): guitarrón, armonía de guitarras y trompetas, filtrado y con reverb."""
    t = _t(d)
    bpm = 104; beat = 60 / bpm
    prog = [(196.0, [392.0, 493.9, 587.3]), (293.7, [370.0, 440.0, 587.3])]   # Sol – Re7 (vals ranchero)
    out = np.zeros_like(t)
    for i, b in enumerate(np.arange(0, d, beat)):
        root, ch = prog[int(b / (beat * 3)) % 2]
        o = int(SR * b); n = int(SR * beat); tt = np.arange(n) / SR
        if o + n > len(t):
            break
        if i % 3 == 0:
            g = np.sin(2 * np.pi * root / 2 * tt) * np.exp(-tt / 0.25)
        else:
            g = sum(np.sign(np.sin(2 * np.pi * f * tt)) for f in ch) * np.exp(-tt / 0.08) * 0.25
        out[o:o + n] += g
    mel = [587.3, 659.3, 587.3, 493.9, 440.0, 493.9, 587.3, 523.3]
    for j, b in enumerate(np.arange(0, d - 0.6, beat * 2)):
        o = int(SR * b); n = int(SR * beat * 1.8); tt = np.arange(n) / SR
        if o + n > len(t):
            break
        f = mel[j % len(mel)] * (1 + 0.006 * np.sin(2 * np.pi * 5.5 * tt))
        tr = sum(np.sign(np.sin(2 * np.pi * f * h * tt)) / h for h in (1, 2, 3)) * np.minimum(1, tt / 0.03) * np.minimum(1, (tt[-1] - tt) / 0.1)
        out[o:o + n] += _bp(tr, 600, 2500) * 0.35
    y = reverb(_lp_fast(out, 1800), 2.6, 0.6)[: len(t)]
    fade = np.minimum(1, np.minimum(t / 0.5, (d - t) / 0.5))
    return _norm(y * fade, 0.5)


LIB.update(ranas=ranas, canal_noche=canal_noche, canal_tarde=canal_tarde, canal_gris=canal_gris, remo=remo, plastico=plastico,
           risa_eco=risa_eco, pasitos=pasitos, susurros=susurros, mariachi_lejos=mariachi_lejos)
AMBIENT |= {"ranas", "canal_noche", "canal_tarde", "canal_gris", "mariachi_lejos"}


# ------------------------------------------------------------------ El Chupacabras (Puerto Rico / Texas / laboratorio)
def coquies(d=8.0):
    """Coquíes de Puerto Rico: el canto 'co-quí' (tono grave y luego un salto agudo), varios a distintas distancias."""
    r = np.random.default_rng(11)
    n = int(SR * d)
    y = np.zeros(n)
    for k in range(7):
        f1, f2 = r.uniform(1050, 1250), r.uniform(1850, 2250)
        amp = r.uniform(0.25, 1.0)
        tt = r.uniform(0, 1.4)
        while tt < d - 0.4:
            a = _t(0.1)
            co = np.sin(2 * np.pi * f1 * a) * _env(len(a), 0.008, 0.06, 2.5)
            b = _t(0.16)
            fq = f2 * (1 + 0.06 * b / 0.16)
            qui = np.sin(2 * np.pi * np.cumsum(fq) / SR) * _env(len(b), 0.01, 0.11, 2.2)
            i = int(tt * SR)
            y[i:i + len(co)] += co * amp
            j = i + int(0.12 * SR)
            y[j:j + len(qui)] += qui[: max(0, n - j)] * amp
            tt += r.uniform(0.9, 2.4)
    y = reverb(_lp_fast(y, 4200), 1.4, 0.4)[:n]
    return _norm(y, 0.5)


def pr_noche(d=8.0):
    """Ambiente rural de Puerto Rico de noche: coquíes + grillos + viento en el cañaveral."""
    y = coquies(d) * 0.8 + grillos(d)[: int(SR * d)] * 0.4 + viento_carrizos(d) * 0.4
    return _norm(y, 0.5)


def pajaros(d=8.0):
    """Pajaritos del amanecer (trinos cortos lejanos)."""
    r = np.random.default_rng(21)
    n = int(SR * d)
    y = np.zeros(n)
    tt = 0.2
    while tt < d - 0.5:
        f0 = r.uniform(2600, 4200)
        k = r.integers(3, 7)
        for q in range(k):
            a = _t(0.06)
            fq = f0 * (1 + 0.25 * np.sin(np.pi * a / 0.06)) * (1 + 0.04 * q)
            ch = np.sin(2 * np.pi * np.cumsum(fq) / SR) * _env(len(a), 0.005, 0.04, 2.0)
            i = int((tt + q * 0.075) * SR)
            if i + len(ch) < n:
                y[i:i + len(ch)] += ch * r.uniform(0.3, 0.8)
        tt += r.uniform(0.5, 1.6)
    return _norm(reverb(y, 1.2, 0.35)[:n], 0.45)


def pr_amanecer(d=8.0):
    """Amanecer en el campo: pajaritos + brisa suave."""
    y = pajaros(d) * 0.8 + viento_carrizos(d) * 0.35
    return _norm(y, 0.5)


def pr_dia(d=8.0):
    """Día tropical: pajaros + brisa + insectos leves."""
    y = pajaros(d) * 0.6 + viento_carrizos(d) * 0.4 + grillos(d)[: int(SR * d)] * 0.12
    return _norm(y, 0.5)


def texas_tarde(d=8.0):
    """Llano seco de Texas al atardecer: viento seco + algún pájaro."""
    y = wind(d)[: int(SR * d)] * 0.7 + pajaros(d) * 0.2
    return _norm(y, 0.5)


def rancho_noche(d=8.0):
    """Rancho de noche: grillos + viento + perros muy lejos."""
    n = int(SR * d)
    y = grillos(d)[:n] * 0.7 + wind(d)[:n] * 0.35
    p = perros(3, 0.6)
    i = int(SR * 2.5)
    y[i:i + len(p)] += p[: max(0, n - i)] * 0.25
    return _norm(y, 0.5)


def lab(d=8.0):
    """Laboratorio: zumbido de equipos + ventilación suave."""
    n = int(SR * d)
    y = hum(d)[:n] * 0.35 + _lp_fast(_noise(d), 500) * 0.25
    return _norm(y, 0.4)


def escopeta():
    """Disparo de escopeta FUERA DE CUADRO con eco de campo abierto (rebotes tardíos)."""
    d = 0.5
    t = _t(d)
    crack = _noise(d) * _env(len(t), 0.0005, 0.05, 3.0)
    body = _lp_fast(_noise(d), 900) * _env(len(t), 0.001, 0.16, 3.0) * 1.4
    boom = np.sin(2 * np.pi * 58 * t * (1 - 0.3 * t)) * _env(len(t), 0.001, 0.22, 3.0) * 1.2
    shot = crack * 0.7 + body + boom
    n = int(SR * 3.2)
    y = np.zeros(n)
    y[: len(shot)] += shot
    for dt, g, lp in [(0.32, 0.32, 1600), (0.71, 0.2, 1100), (1.25, 0.12, 800), (1.9, 0.06, 600)]:
        e = _lp_fast(shot, lp) * g
        i = int(dt * SR)
        y[i:i + len(e)] += e
    y = reverb(y, 2.2, 0.25)[:n]
    return _norm(y, 0.95)


def gruñido(d=1.6):
    """Gruñido bajo de la criatura (más corto y cercano que el rugido)."""
    t = _t(d)
    f = 62 + 14 * np.sin(np.pi * t / d) + 5 * np.sin(t * 29)
    ph = 2 * np.pi * np.cumsum(f) / SR
    tone = np.sin(ph) * 0.5 + np.sin(2 * ph) * 0.35 + np.sign(np.sin(3 * ph)) * 0.12
    rough = _bp(_noise(d), 90, 900) * (0.55 + 0.45 * np.sin(t * 70))
    env = np.clip(t / 0.12, 0, 1) * np.clip((d - t) / 0.5, 0, 1)
    y = (_lp_fast(tone, 700) * 0.8 + rough * 0.6) * env
    return _norm(reverb(y, 1.2, 0.25), 0.9)


def balido(d=0.9):
    """Balido de oveja/cabra lejano (be-e-e con vibrato)."""
    t = _t(d)
    f = 290 + 25 * np.sin(2 * np.pi * 7 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    v = sum(np.sin(k * ph) / k for k in range(1, 7))
    v = _bp(v, 300, 2400) * (0.7 + 0.3 * np.sin(2 * np.pi * 11 * t))
    env = np.clip(t / 0.06, 0, 1) * np.clip((d - t) / 0.3, 0, 1)
    return _norm(reverb(v * env, 1.0, 0.35), 0.7)


def gallo(d=1.7):
    """Canto de gallo lejano (qui-qui-ri-quí)."""
    segs = [(0.13, 620, 680), (0.13, 700, 760), (0.15, 760, 820), (0.85, 880, 700)]
    out = []
    for dd, f0, f1 in segs:
        t = _t(dd)
        f = np.linspace(f0, f1, len(t))
        ph = 2 * np.pi * np.cumsum(f) / SR
        v = sum(np.sin(k * ph) * (0.8 ** k) for k in range(1, 8))
        out.append(_bp(v, 500, 3500) * np.clip(t / 0.02, 0, 1) * np.clip((dd - t) / 0.05, 0, 1))
        out.append(np.zeros(int(SR * 0.02)))
    y = np.concatenate(out)
    return _norm(reverb(_lp_fast(y, 2600), 1.4, 0.45), 0.7)


def pitidos(n=3, gap=0.28):
    """Pitidos de equipo de laboratorio."""
    d = n * gap + 0.3
    y = np.zeros(int(SR * d))
    for k in range(n):
        t = _t(0.09)
        b = np.sin(2 * np.pi * 1760 * t) * _env(len(t), 0.003, 0.08, 1.5)
        i = int(SR * k * gap)
        y[i:i + len(b)] += b
    return _norm(y, 0.6)


def aleteo(d=1.6):
    """Bandada que sale volando de un árbol (aleteos rápidos que se alejan)."""
    n = int(SR * d)
    y = np.zeros(n)
    r = np.random.default_rng(4)
    for k in range(80):
        tt = r.uniform(0, d - 0.1) ** 1.3 / (d ** 0.3)
        a = _bp(_noise(0.03), 300, 3000) * _env(int(SR * 0.03), 0.002, 0.012)
        i = int(tt * SR)
        if i + len(a) < n:
            y[i:i + len(a)] += a * (1 - tt / d) * r.uniform(0.4, 1.0)
    return _norm(reverb(y, 0.8, 0.25)[:n], 0.7)


def latido_criatura(d=0.9):
    """Respiración áspera de la criatura (sale del cañaveral)."""
    t = _t(d)
    env = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2
    y = _bp(_noise(d), 200, 1200) * env
    return _norm(reverb(y, 0.6, 0.2)[: len(t)], 0.6)


LIB.update(coquies=coquies, pr_noche=pr_noche, pajaros=pajaros, pr_amanecer=pr_amanecer, pr_dia=pr_dia, texas_tarde=texas_tarde,
           rancho_noche=rancho_noche, lab=lab, escopeta=escopeta, gruñido=gruñido, balido=balido, gallo=gallo, pitidos=pitidos,
           aleteo=aleteo, latido_criatura=latido_criatura)
AMBIENT |= {"coquies", "pr_noche", "pajaros", "pr_amanecer", "pr_dia", "texas_tarde", "rancho_noche", "lab"}


def huesos(n=2, seed=4):
    """Huesos de caricatura que chocan: golpecitos secos de madera hueca."""
    r = np.random.default_rng(seed)
    y = np.zeros(int(SR * (0.25 + 0.11 * n)))
    for k in range(n):
        t = _t(0.16)
        f = r.uniform(780, 1250)
        c = sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * dcy) for a, m, dcy in ((1, 1, 45), (0.6, 2.31, 70), (0.35, 3.9, 110)))
        c = c + _bp(_noise(0.16), 1500, 5000)[: len(t)] * np.exp(-t * 160) * 0.5
        i = int(SR * (k * 0.11 + r.uniform(0, 0.02)))
        y[i:i + len(c)] += c * r.uniform(0.6, 1.0)
    return _norm(reverb(y, 0.4, 0.15)[: len(y)], 0.7)


def tictac(n=2, gap=0.5):
    """Reloj de péndulo: tic y tac de madera."""
    y = np.zeros(int(SR * (n * gap + 0.2)))
    for k in range(n):
        t = _t(0.09)
        f = 1900 if k % 2 == 0 else 1450
        c = np.sin(2 * np.pi * f * t) * np.exp(-t * 90) + 0.5 * np.sin(2 * np.pi * 420 * t) * np.exp(-t * 60)
        i = int(SR * k * gap)
        y[i:i + len(c)] += c
    return _norm(y, 0.6)


def mugido(d=1.6):
    """Ganado lejano: mugido grave con eco de sabana."""
    t = _t(d)
    f = 118 + 34 * np.sin(np.pi * np.clip(t / d, 0, 1)) - 14 * t / d
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = sum(np.sin(ph * k) / k ** 1.1 for k in range(1, 9))
    y = _bp(y, 120, 900) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 0.7
    return _norm(reverb(y, 1.6, 0.5)[: len(t)], 0.5)


def llano_noche(d=8.0):
    """Sabana de noche: grillos, ranas y viento bajo."""
    n = int(SR * d)
    return _norm(grillos(d)[:n] * 0.6 + ranas(d)[:n] * 0.4 + wind(d)[:n] * 0.4, 0.5)


def llano_tarde(d=8.0):
    """Sabana al atardecer: viento, garzas y ganado lejano."""
    n = int(SR * d)
    y = wind(d)[:n] * 0.6 + pajaros(d)[:n] * 0.25
    m = mugido()
    i = int(SR * 1.2)
    y[i:i + len(m)] += m[: max(0, n - i)] * 0.35
    return _norm(y, 0.5)


LIB.update(huesos=huesos, tictac=tictac, mugido=mugido, llano_noche=llano_noche, llano_tarde=llano_tarde)
AMBIENT |= {"llano_noche", "llano_tarde"}



NOTAS_SILBIDO = dict(do=1046.5, re=1174.7, mi=1318.5, fa=1396.9, sol=1568.0, la=1760.0, si=1975.5)


def silbido(f=1046.5, d=0.5, lejos=False):
    """Silbido humano de una nota (soplo + vibrato leve) con eco de sabana. lejos=True: apagado y con mucha cola."""
    t = _t(d)
    fr = f * (1 - 0.05 * np.exp(-t * 28)) * (1 + 0.006 * np.sin(2 * np.pi * 5.6 * t) * np.clip(t / 0.18, 0, 1))
    ph = 2 * np.pi * np.cumsum(fr) / SR
    a = np.clip(t / 0.045, 0, 1) * np.clip((d - t) / 0.12, 0, 1)
    y = (np.sin(ph) + 0.06 * np.sin(2 * ph)) * a + _bp(_noise(d), f * 0.85, f * 1.2)[: len(t)] * a * 0.12
    tail = np.zeros(int(SR * (1.5 if lejos else 0.9)))
    y = np.concatenate([y, tail])
    e = y.copy()
    for k, g in ((0.23, 0.32), (0.46, 0.16), (0.69, 0.08)):
        i = int(SR * k)
        e[i:] += y[: len(y) - i] * g
    e = reverb(e, 2.4 if lejos else 1.4, 0.65 if lejos else 0.3)[: len(y)]
    if lejos:
        e = _lp_fast(e, 1900)
    return _norm(e, 0.6)


def silbido_frase(notas=("do", "re", "mi", "fa", "sol"), paso=0.17, lejos=False):
    """El silbido del Silbón: varias notas seguidas que suben."""
    y = np.zeros(int(SR * (paso * len(notas) + 2.2)))
    for k, n in enumerate(notas):
        c = silbido(NOTAS_SILBIDO[n], paso * 1.15, lejos)
        i = int(SR * k * paso)
        y[i:i + len(c)] += c[: len(y) - i]
    return _norm(y, 0.6)


def grito_lejano(d=1.0):
    """Grito de hombre muy lejano (sin palabras), apagado y con eco de sabana."""
    t = _t(d)
    f = 300 * (1 + 0.22 * np.minimum(1, t / 0.12)) * (1 - 0.35 * np.clip((t - 0.35) / (d - 0.35), 0, 1)) * (1 + 0.025 * np.sin(2 * np.pi * 6 * t))
    v = _voz(f, d, [(600, 1050, 1.0), (1050, 1500, 0.6), (2400, 3000, 0.2)], 0.4, 8)[: len(t)] * np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.4)
    out = np.concatenate([v, np.zeros(int(SR * 1.4))])
    return _norm(_lp_fast(reverb(out, 2.2, 0.6), 2200), 0.7)


def latigo_lejos():
    """Latigazo fuera de cuadro, lejano: chasquido corto con eco."""
    t = _t(0.5)
    y = _hp_fast(_noise(0.5), 1200)[: len(t)] * np.exp(-t * 55) + 0.5 * _sweep_filter(_noise(0.5), 500, 3500)[: len(t)] * np.exp(-((t - 0.02) / 0.03) ** 2)
    return _norm(reverb(np.concatenate([y, np.zeros(int(SR * 0.7))]), 1.2, 0.45), 0.6)


LIB.update(grito_lejano=grito_lejano, silbido_cerca=lambda: silbido_frase(("do", "re", "mi", "fa", "sol", "la")), silbido_lejos=lambda: silbido_frase(("do", "re", "mi", "fa"), 0.24, True),
           latigo_lejos=latigo_lejos, **{f"silbido_{n}": (lambda f=f: silbido(f)) for n, f in NOTAS_SILBIDO.items()})


def relincho(d=1.5, f0=520.0, oscuro=True):
    """Relincho de caballo: sube de golpe y cae temblando (trémolo de ~11 Hz) con soplo; oscuro = grave, áspero y con eco."""
    t = _t(d)
    k = np.clip(t / d, 0, 1)
    f = f0 * (0.75 + 0.7 * np.minimum(1, t / 0.12)) * (1 - 0.62 * k ** 0.9)
    f = f * (1 + (0.05 + 0.13 * k) * np.sin(2 * np.pi * (12.5 - 3.5 * k) * t))
    v = _voz(f, d, [(500, 900, 0.8), (1100, 1700, 1.0), (2300, 3300, 0.55)], 0.45, 21)[: len(t)]
    trem = 0.55 + 0.45 * np.sin(2 * np.pi * (12.5 - 3.5 * k) * t + 0.6)
    y = v * (1 - 0.75 * k + 0.75 * k * trem) * np.minimum(1, t / 0.03) * np.minimum(1, (d - t) / 0.25)
    if oscuro:
        g = _voz(f * 0.5, d, [(180, 420, 1.0), (600, 1000, 0.6)], 0.3, 22)[: len(t)] * np.minimum(1, t / 0.03) * np.minimum(1, (d - t) / 0.25)
        y = np.tanh(_norm(y, 1.0) * 1.3 + _norm(g, 1.0) * 1.1)
    y = np.concatenate([y, np.zeros(int(SR * 1.3))])
    e = int(SR * 0.27)
    y[e:] += 0.32 * y[:-e]
    return _norm(reverb(y, 2.0, 0.42), 0.8)


def risa_caballo(n=7):
    """Carcajada de la Siguanaba: «ja-ja-ja» grave mezclada con golpes de relincho y resoplido, con eco de monte."""
    a = carcajada(n, 104.0)
    y = np.zeros(len(a) + int(SR * 0.6))
    y[: len(a)] += a
    for i in range(n):
        d = 0.17
        t = _t(d)
        f = (640 - 34 * i) * (1 - 0.35 * t / d) * (1 + 0.08 * np.sin(2 * np.pi * 24 * t))
        b = _voz(f, d, [(1000, 1600, 1.0), (2200, 3200, 0.6)], 0.6, 30 + i)[: len(t)] * np.minimum(1, t / 0.015) * np.exp(-t / 0.09)
        o = int(SR * (i * 0.225 + 0.015))
        y[o:o + len(b)] += _norm(b, 0.42)
    return _norm(reverb(y, 2.2, 0.38), 0.8)


def noche_monte(d=8.0):
    """Río y monte de Centroamérica de noche: corriente, grillos, ranas y viento en el bambú con cañas que se tocan."""
    n = int(SR * d)
    y = rio(d)[:n] * 0.7 + grillos(d)[:n] * 0.5 + ranas(d)[:n] * 0.45 + viento_carrizos(d)[:n] * 0.6
    r = np.random.default_rng(44)
    for _ in range(5):
        i, tt = int(r.uniform(0.3, d - 0.6) * SR), _t(0.16)
        c = np.sin(2 * np.pi * r.uniform(380, 620) * tt) * np.exp(-tt * 38) * r.uniform(0.05, 0.12)
        y[i:i + len(c)] += c[: max(0, n - i)]
    return _norm(y, 0.55)


def rio_valle(d=8.0):
    """Valle con río al atardecer: corriente, viento alto y pájaros lejanos."""
    n = int(SR * d)
    return _norm(rio(d)[:n] * 0.8 + wind(d)[:n] * 0.45 + pajaros(d)[:n] * 0.25, 0.55)


LIB.update(relincho=relincho, risa_caballo=risa_caballo, noche_monte=noche_monte, rio_valle=rio_valle)
AMBIENT |= {"noche_monte", "rio_valle"}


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


def _db(x):
    return 10 ** (x / 20)


def voice_activity(voice, n, attack=0.06, release=0.45):
    """0..1 por muestra: 1 mientras se habla (suavizado), 0 en las pausas."""
    hop = SR // 100
    m = int(math.ceil(n / hop))
    v = np.zeros(m * hop)
    v[: min(len(voice), m * hop)] = voice[: m * hop]
    rms = np.sqrt(np.mean(v.reshape(m, hop) ** 2, axis=1))
    act = (rms > np.percentile(rms[rms > 1e-5], 60) * 0.25).astype(float) if np.any(rms > 1e-5) else np.zeros(m)
    out = np.zeros(m)
    acc = 0.0
    for i in range(m):
        k = 1 / (attack * 100) if act[i] > acc else 1 / (release * 100)
        acc += (act[i] - acc) * min(1, k)
        out[i] = acc
    return np.repeat(out, hop)[:n]


def mix(voice, events, total_dur, ambient=None, sfx_gain=0.35, amb_gain=0.08, music=None, duck=(-22, -16),
        master=-14, sfx_db=False, amb_db=-30.0, default_db=-28.0, max_db=-18.0):
    """events: lista de (tiempo, nombre, volumen). ambient: lista de (t0, t1, nombre).
    music: lista de (t0, t1, nombre[, vol]) — cama musical que se AGACHA bajo la voz:
    duck=(dB bajo la voz, dB en pausas) relativos al master (-14 LUFS ~ nivel de la voz)."""
    n = int(SR * total_dur)
    out = np.zeros(n)
    out[: min(n, len(voice))] += voice[:n]
    if music:
        act = voice_activity(voice, n)
        vv = voice[: min(n, len(voice))]
        loud = vv[np.abs(vv) > 0.02]
        v_rms = np.sqrt(np.mean(loud ** 2)) if len(loud) else 0.1
        g_lo = v_rms * _db(duck[0] - master)
        g_hi = v_rms * _db(duck[1] - master)
        gain = g_hi + (g_lo - g_hi) * act
        for item in music:
            t0, t1, name = item[:3]
            vol = item[3] if len(item) > 3 else 1.0
            bed = get(name)
            bed = bed / (np.sqrt(np.mean(bed ** 2)) + 1e-9)
            o0, o1 = int(SR * t0), min(n, int(SR * t1))
            L = o1 - o0
            if L <= 0:
                continue
            reps = np.tile(bed, L // len(bed) + 1)[:L]
            fade = np.minimum(1, np.minimum(np.arange(L) / (SR * 0.25), (L - np.arange(L)) / (SR * 0.15)))
            out[o0:o1] += reps * fade * gain[o0:o1] * vol
    vv = voice[: min(n, len(voice))]
    loud = vv[np.abs(vv) > 0.02]
    v_ref = float(np.sqrt(np.mean(loud ** 2))) if len(loud) else 0.1
    for (t, name, vol) in events:
        if sfx_db:
            # vol = nivel en dB relativo al master (la voz queda en ~-14 LUFS); positivo -> nivel por defecto
            lvl = min(max_db, vol if vol <= 0 else default_db)
            src = get(name)
            s = src / _loudness(src) * v_ref * _db(lvl - master)
        else:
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
        g = (v_ref * _db(amb_db - master) / (np.sqrt(np.mean(bed ** 2)) + 1e-9)) if sfx_db else amb_gain
        out[o0:o1] += reps * fade * g
    peak = np.max(np.abs(out))
    if peak > 0.98:
        out = np.tanh(out / peak * 1.2) * 0.95
    return out


def write_wav(path, y):
    pcm = (np.clip(y, -1, 1) * 32767).astype("<i2").tobytes()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-", path],
                   input=pcm, check=True)


def fiesta_lejos(d=3.4):
    """Música de fiesta de pueblo que se va quedando atrás: cada vez más apagada hasta desaparecer."""
    y = mariachi_lejos(8.0)[: int(SR * d)]
    k = np.linspace(0, 1, len(y))
    y = y * (1 - k) + _lp_fast(y, 500) * k
    return _norm(y * np.minimum(1, k * d / 0.15) * (1 - k) ** 1.3, 0.5)


def pasos_hojas(n=4, gap=0.44, seed=6):
    """Pasos sobre hojas secas: crujidos cortos de hojas en cada pisada."""
    r = np.random.default_rng(seed)
    y = np.zeros(int(SR * (n * gap + 0.4)))
    for k in range(n):
        for _ in range(16):
            dd = r.uniform(0.008, 0.03)
            a = _bp(_noise(dd), 1200, 6500) * _env(int(SR * dd), 0.001, dd * 0.4)
            i = int((k * gap + abs(r.normal(0, 0.055))) * SR)
            y[i:i + len(a)] += a * r.uniform(0.2, 0.9)
        b = _bp(_noise(0.09), 80, 260) * _env(int(SR * 0.09), 0.004, 0.03)
        i = int(k * gap * SR)
        y[i:i + len(b)] += b * 0.8
    return _norm(y, 0.6)


def risa_diablo(n=3):
    """Risa grave y lenta del diablo: «jo-jo-jo» de pecho con un poco de aspereza y eco de cuarto."""
    y = _norm(carcajada(n, 74.0), 1.0)
    t = np.arange(len(y)) / SR
    y = np.tanh(y * 1.6) * (0.85 + 0.15 * np.sin(2 * np.pi * 31 * t))
    return _norm(reverb(_lp_fast(y, 2600), 1.6, 0.3), 0.8)


def ronroneo(d=2.6):
    """Ronroneo de gato: pulsos graves (~25 Hz) que cambian al inhalar y al exhalar."""
    t = _t(d)
    f = 25 + 2.2 * np.sin(2 * np.pi * 0.7 * t)
    ph = np.cumsum(f) / SR
    pul = np.exp(-((ph % 1.0) * 7.0))
    y = _bp(_noise(d), 70, 620) * pul[: len(t)] + 0.5 * np.sin(2 * np.pi * 52 * t) * pul
    resp = 0.62 + 0.38 * np.sin(2 * np.pi * 0.72 * t - 0.6)
    return _norm(y * resp * np.minimum(1, t / 0.12) * np.minimum(1, (d - t) / 0.4), 0.8)


def chimenea(d=3.0):
    """Leña en la chimenea: rumor suave y chasquidos."""
    t = _t(d)
    y = fuego(d)[: len(t)]
    return _norm(y * np.minimum(1, t / 0.15) * np.minimum(1, (d - t) / 0.5), 0.7)


def bosque_noche(d=8.0):
    """Bosque de pinos de noche: grillos y viento suave, sin agua."""
    n = int(SR * d)
    return _norm(grillos(d)[:n] * 0.6 + viento_carrizos(d)[:n] * 0.55 + wind(d)[:n] * 0.3, 0.55)


def cabana_noche(d=8.0):
    """Interior de la cabaña: chimenea baja y grillos lejanos afuera."""
    n = int(SR * d)
    return _norm(fuego(d)[:n] * 0.45 + _lp_fast(grillos(d)[:n], 5200) * 0.22 + _lp_fast(wind(d)[:n], 500) * 0.3, 0.55)


LIB.update(risa_diablo=risa_diablo, ronroneo=ronroneo, chimenea=chimenea, bosque_noche=bosque_noche, cabana_noche=cabana_noche)
LIB.update(fiesta_lejos=fiesta_lejos, pasos_hojas=pasos_hojas, murmullo=lambda: multitud(1.8))


# ------------------------------------------------------------------ El gato y el diablo: pájaro, ráfaga, estornudo, portazo, maullido y berrinche
def canto_pajaro(d=1.1):
    """Pajarito que canta: cinco silbidos cortos y brillantes con trino al final."""
    y = np.zeros(int(SR * d))
    for o, f0, f1, dur, a in ((0.0, 3100, 4200, 0.09, 0.8), (0.14, 4300, 3300, 0.1, 0.9), (0.3, 3200, 4600, 0.08, 0.8), (0.42, 4500, 3600, 0.1, 0.9), (0.58, 3900, 3700, 0.34, 1.0)):
        t = _t(dur); u = t / dur
        f = f0 + (f1 - f0) * u + (260 * np.sin(2 * np.pi * 24 * t) if dur > 0.2 else 0)
        i = int(SR * o); y[i:i + len(t)] += a * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * u) ** 0.7
    return _norm(reverb(y, 0.6, 0.15)[: int(SR * d)], 0.7)


def rafaga(d=1.6):
    """Ráfaga de viento que entra por la ventana: sube rápido, silba y se va."""
    t = _t(d); u = t / d
    e = np.minimum(1, u / 0.18) * np.clip((1 - u) / 0.6, 0, 1)
    y = _bp(_noise(d), 180, 1500) * (0.8 + 0.2 * np.sin(2 * np.pi * 3.1 * t)) + 0.35 * _bp(_noise(d), 900, 1500) * (0.5 + 0.5 * np.sin(2 * np.pi * 1.7 * t))
    return _norm(y * e, 0.8)


def estornudo(d=1.35):
    """Estornudo exagerado y cómico: «a… a… ¡CHÚÚ!» (dos inhalaciones cortas y la explosión)."""
    y = np.zeros(int(SR * d))

    def pon(o, x, a):
        i = int(SR * o); n = min(len(x), len(y) - i); y[i:i + n] += a * x[:n]
    for o, f0, dur, a in ((0.0, 230, 0.15, 0.25), (0.2, 280, 0.17, 0.36)):
        t = _t(dur); u = t / dur; n = len(t)
        pon(o, _norm(_voz(f0 * (1 + 0.35 * u), n / SR, [(650, 1150, 1.0), (1150, 1700, 0.5)], 0.7, 2)[:n], 1) * np.sin(np.pi * u) ** 0.6, a)
    t = _t(0.2); pon(0.42, _norm(_bp(_noise(0.2), 2200, 7000)[: len(t)], 1) * np.exp(-t / 0.055), 0.85)
    t = _t(0.62); n = len(t); f = 330 * np.exp(-t * 1.5) + 70
    pon(0.47, _norm(np.tanh(1.8 * _norm(_voz(f, n / SR, [(280, 620, 1.0), (700, 1100, 0.5)], 0.4, 5)[:n], 1)), 1) * np.minimum(1, t / 0.015) * np.exp(-t / 0.22), 1.0)
    return _norm(reverb(y, 0.9, 0.2)[: int(SR * d)], 0.85)


def portazo():
    """Portazo de madera: golpe seco, tablas que vibran y cola de cuarto."""
    t = _t(0.7)
    f = 62 * (1 + 1.2 * np.exp(-t * 40))
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.11)
    y += 0.8 * _norm(_bp(_noise(0.7), 180, 1700)[: len(t)], 1) * np.exp(-t / 0.035)
    y += 0.25 * _norm(_bp(_noise(0.7), 300, 900)[: len(t)], 1) * np.exp(-t / 0.14) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 27 * t)))
    return _norm(reverb(y, 0.9, 0.22), 0.9)


def maullido(d=0.85):
    """Maullido corto y presumido: «miaaau» con tono que sube y cae y boca que se abre y se cierra."""
    t = _t(d); u = t / d; n = len(t)
    f = 480 + 330 * np.sin(np.pi * np.minimum(1, u * 1.15)) ** 0.8 - 110 * u + 9 * np.sin(2 * np.pi * 6.5 * t)
    i_ = _voz(f, n / SR, [(350, 700, 0.8), (2200, 3000, 0.8)], 0.08, 1)[:n]
    a_ = _voz(f, n / SR, [(800, 1300, 1.0), (1300, 2000, 0.8), (2600, 3400, 0.25)], 0.08, 1)[:n]
    u_ = _voz(f, n / SR, [(350, 900, 1.0)], 0.05, 1)[:n]
    k1 = np.clip((u - 0.12) / 0.2, 0, 1); k2 = np.clip((u - 0.62) / 0.28, 0, 1)
    y = _norm(i_, 1) * (1 - k1) * 0.7 + _norm(a_, 1) * k1 * (1 - k2) + _norm(u_, 1) * k2 * 0.8
    return _norm(reverb(y * np.minimum(1, u / 0.09) * np.clip((1 - u) / 0.25, 0, 1), 0.7, 0.14), 0.75)


def platos_caen(n=5):
    """Platos de barro que se caen y se rompen (lejos y corto)."""
    y = np.zeros(int(SR * 1.3)); r = np.random.default_rng(7)
    for k in range(n):
        t = _t(0.3); x = sum(a * np.sin(2 * np.pi * r.uniform(900, 4200) * t) * np.exp(-t / r.uniform(0.02, 0.07)) for a in (1, 0.8, 0.6, 0.5, 0.4))
        x += 1.6 * _norm(_bp(_noise(0.3), 1500, 7000)[: len(t)], 1) * np.exp(-t / 0.025)
        i = int(SR * (0.05 + k * 0.17 + r.uniform(0, 0.05))); y[i:i + len(x)] += x[: len(y) - i]
    return _norm(reverb(y, 0.6, 0.18), 0.75)


def grito_diablo(d=1.5):
    """Berrinche: grito ronco del diablo que sube, se quiebra y deja eco (cómico, nada gráfico)."""
    t = _t(d); u = t / d; n = len(t)
    f = (150 + 150 * np.minimum(1, u / 0.25) - 70 * np.clip((u - 0.6) / 0.4, 0, 1)) * (1 + 0.05 * np.sin(2 * np.pi * 11 * t))
    y = np.tanh(2.2 * _norm(_voz(f, n / SR, [(600, 1000, 1.0), (1000, 1500, 0.7), (2300, 3000, 0.3)], 0.5, 9)[:n], 1)) * (0.8 + 0.2 * np.sin(2 * np.pi * 37 * t))
    return _norm(reverb(y * np.minimum(1, u / 0.05) * np.clip((1 - u) / 0.35, 0, 1), 2.0, 0.42), 0.85)


LIB.update(canto_pajaro=canto_pajaro, rafaga=rafaga, estornudo=estornudo, portazo=portazo, maullido=maullido, platos_caen=platos_caen, grito_diablo=grito_diablo)


if __name__ == "__main__":
    import sys
    if "--demo" in sys.argv:
        d = os.path.join(os.path.dirname(__file__), "..", "out", "sfx")
        os.makedirs(d, exist_ok=True)
        for k in LIB:
            write_wav(os.path.join(d, k + ".wav"), get(k))
            print("ok", k)
