"""PASO 1 — acortar la narración del Zodiaco (objetivo 1:15–1:20).

uso: python3 projects/zodiaco3d/audio.py <entrada.mp3>
  b) las dos frases ya vienen eliminadas en el audio nuevo (verificado con la transcripción)
  c) silencios > 0.35 s -> 0.25 s (se conservan 0.125 s a cada lado; corte con fundido cruzado de 20 ms)
  d) si dura > 80 s: atempo (máx 1.08), sin cambiar el tono
  e) narracion_final.mp3 empezando en 0.0
"""
import os
import subprocess
import sys

import numpy as np

SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
src = sys.argv[1]


def load(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def save(p, y, extra=()):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", *extra, p],
                   input=y.astype(np.float32).tobytes(), check=True)


def silences(y, thr_db=-42.0, min_len=0.35, win=0.01):
    n = int(SR * win)
    m = len(y) // n
    rms = np.sqrt((y[: m * n].reshape(m, n) ** 2).mean(1) + 1e-12)
    db = 20 * np.log10(rms)
    quiet = db < thr_db
    out, i = [], 0
    while i < m:
        if quiet[i]:
            j = i
            while j < m and quiet[j]:
                j += 1
            out.append((i * n, j * n))
            i = j
        else:
            i += 1
    return [(a, b) for a, b in out if (b - a) / SR > min_len]


y = load(src)
d0 = len(y) / SR
print(f"entrada: {d0:.2f} s")

# inicio en 0.0: quitar silencio inicial (si lo hay)
sil = silences(y, min_len=0.0)
if sil and sil[0][0] == 0:
    y = y[sil[0][1] - int(0.01 * SR):] if sil[0][1] > int(0.02 * SR) else y

# c) silencios largos -> 0.25 s
keep = int(0.125 * SR)
xf = int(0.020 * SR)
fade_in = np.sqrt(np.linspace(0, 1, xf))
fade_out = np.sqrt(np.linspace(1, 0, xf))
segs, pos = [], 0
removed = 0
cuts = 0
for a, b in silences(y):
    if b >= len(y) - int(0.05 * SR):            # silencio final: se deja en 0.30 s
        continue
    ca, cb = a + keep, b - keep
    if cb - ca <= xf:
        continue
    segs.append(y[pos: ca + xf].copy())
    pos = cb
    removed += cb - ca
    cuts += 1
segs.append(y[pos:].copy())
out = segs[0]
for s in segs[1:]:
    head, tail = out[:-xf], out[-xf:]
    out = np.concatenate([head, tail * fade_out + s[:xf] * fade_in, s[xf:]])
# silencio final: máximo 0.30 s
tail_sil = silences(out, min_len=0.0)
if tail_sil and tail_sil[-1][1] >= len(out) - SR // 100:
    out = out[: min(len(out), tail_sil[-1][0] + int(0.30 * SR))]
d1 = len(out) / SR
print(f"c) silencios: {cuts} recortados ({removed / SR:.2f} s quitados) -> {d1:.2f} s")

# d) atempo si > 80 s
tempo = 1.0
if d1 > 80.0:
    tempo = min(1.08, d1 / 79.5)
tmp = os.path.join(HERE, ".tmp_c.wav")
save(tmp, out)
final = os.path.join(HERE, "narracion_final.mp3")
af = ["-af", f"atempo={tempo:.4f}"] if tempo > 1.0 else []
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, *af, "-ar", "44100", "-b:a", "192k", final], check=True)
os.remove(tmp)
d2 = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", final],
                          capture_output=True, text=True).stdout)
print(f"d) atempo {tempo:.4f} -> {d2:.2f} s" if tempo > 1.0 else f"d) sin atempo (ya <= 80 s) -> {d2:.2f} s")
print(f"e) {final}: {d2:.2f} s ({int(d2 // 60)}:{d2 % 60:05.2f})")
