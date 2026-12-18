"""Eco y reverberación largos en «¡Ay, mis hijos!» -> narracion_eco.wav (la mezcla del video usa esta pista).
narracion_final.mp3 queda limpia (es la entregable). Las palabras (subtítulos) son las mismas."""
import json
import os
import shutil
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
import sfx as SFX  # noqa: E402

SR = SFX.SR
v = SFX.load_audio(os.path.join(HERE, "narracion_final.mp3"))
words = json.load(open(os.path.join(HERE, "narracion_final.words.json")))["words"]
a = next(w for w in words if w["w"].lower().startswith("¡ay"))["start"] - 0.06
b = next(w for w in words if w["w"].lower().startswith("hijos!"))["end"] + 0.12
nxt = next(w for w in words if w["start"] > b)["start"]
i0, i1 = int(a * SR), int(b * SR)
seg = v[i0:i1].copy()
ramp = np.minimum(1, np.minimum(np.arange(len(seg)), len(seg) - np.arange(len(seg))) / (SR * 0.02))
seg *= ramp
L = len(seg) + int(SR * 4.0)
wet = np.zeros(L)
for k, dl in enumerate([0.27, 0.54, 0.81, 1.08, 1.35, 1.62]):           # ecos que se van apagando
    o = int(SR * dl)
    wet[o:o + len(seg)] += SFX._lp_fast(seg, 3400 - k * 450) * 0.62 ** (k + 1)
rv = SFX.reverb(np.concatenate([seg, np.zeros(L - len(seg))]), decay=3.6, wet=1.0, pre=0.03)[:L]
wet += rv * 0.55
# la cola baja bajo la siguiente frase
t = np.arange(L) / SR + a
duck = np.where(t < nxt - 0.1, 1.0, np.clip(1 - (t - (nxt - 0.1)) / 0.9, 0.15, 1.0) * np.where(t > nxt + 1.6, np.clip(1 - (t - nxt - 1.6) / 0.8, 0, 1), 1))
wet *= duck
out = v.copy()
n = min(L, len(out) - i0)
out[i0:i0 + n] += wet[:n] * 0.7
out = out / max(1.0, np.max(np.abs(out)) / 0.98)
full = int(round(SFX.duration(os.path.join(HERE, "narracion_final.mp3")) * SR))     # misma duración que la mp3
out = np.concatenate([out, np.zeros(max(0, full - len(out)))])
SFX.write_wav(os.path.join(HERE, "narracion_eco.wav"), out)
shutil.copy(os.path.join(HERE, "narracion_final.words.json"), os.path.join(HERE, "narracion_eco.words.json"))
print(f"eco en {a:.2f}-{b:.2f} s (siguiente palabra {nxt:.2f}) -> narracion_eco.wav  {len(out) / SR:.2f} s")
