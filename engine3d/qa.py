"""Control de calidad de las reglas del estilo 3D del canal (docs/ESTILO_3D.md) sobre los cuadros renderizados.

uso: python3 engine3d/qa.py <dir_cuadros> [--every 10] [--fps 30]

Revisa:
  0. Ningún cuadro plano (cámara dentro de un objeto): desviación de luminancia >= 0.025 (revisa TODOS).
  1. Cuadro 0 iluminado (nada de fades desde negro): luminancia media >= 0.10 y no más oscuro que el cuadro 3.
  3. Encuadre: en tomas con personaje (qa.json de render.js, charShot=true) el personaje ocupa >= 35 % de la altura.
  4. Tercio inferior: ni negro ni vacío (luminancia media y % de píxeles casi negros).
  5. Paleta: hay fuentes de luz cálidas visibles (píxeles brillantes anaranjados/ámbar).
Sale con código 1 si alguna regla FALLA.
"""
import json
import os
import sys

import numpy as np
from PIL import Image

args = sys.argv[1:]
src = args[0]
every = int(args[args.index("--every") + 1]) if "--every" in args else 10
fps = float(args[args.index("--fps") + 1]) if "--fps" in args else 30.0

frames = sorted(f for f in os.listdir(src) if f.endswith(".png") and f[:4].isdigit())
idx = [int(f[:4]) for f in frames]
qa = {}
if os.path.exists(os.path.join(src, "qa.json")):
    qa = {int(k): v for k, v in json.load(open(os.path.join(src, "qa.json"))).items()}


def load(i):
    im = Image.open(os.path.join(src, f"{i:04d}.png")).convert("RGB")
    im = im.resize((im.width // 4, im.height // 4))
    return np.asarray(im, dtype=np.float32) / 255.0


def luma(a):
    return a[..., 0] * 0.2126 + a[..., 1] * 0.7152 + a[..., 2] * 0.0722


fails, warns = [], []
# 1. cuadro 0
if 0 in idx:
    l0 = float(luma(load(0)).mean())
    l3 = float(luma(load(3)).mean()) if 3 in idx else l0
    print(f"[1] cuadro 0: luminancia {l0:.3f} (cuadro 3: {l3:.3f})")
    if l0 < 0.10 or l0 < 0.8 * l3:
        fails.append(f"cuadro 0 oscuro/fundido (lum {l0:.3f})")

# 0. cuadros planos (cámara metida en un objeto): se revisan todos, a resolución muy baja
flat = []
for i in idx:
    im = Image.open(os.path.join(src, f"{i:04d}.png")).convert("L").resize((54, 96))
    if float(np.asarray(im, dtype=np.float32).std() / 255.0) < 0.025:
        flat.append(i)
runs = []
for i in flat:                                   # agrupa en rangos consecutivos
    if runs and i == runs[-1][1] + 1:
        runs[-1][1] = i
    else:
        runs.append([i, i])
for a, b in runs:
    fails.append(f"{a:04d}-{b:04d} ({a / fps:.2f}-{b / fps:.2f}s): cuadros planos: ¿cámara dentro de un objeto?")

# muestreo
sample = [i for i in idx if i % every == 0] or idx
warm_hits = 0
for i in sample:
    a = load(i)
    L = luma(a)
    H = L.shape[0]
    low = L[int(H * 2 / 3):]
    m, dark = float(low.mean()), float((low < 0.045).mean())
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    warm = float(((L > 0.55) & (r > g * 1.05) & (g > b * 1.15)).mean())
    warm_hits += warm > 0.002
    msg = f"[{i:04d} {i / fps:5.2f}s] tercio inf: lum {m:.3f}, negro {dark * 100:4.1f}%  cálidas {warm * 100:4.2f}%"
    q = qa.get(i)
    if q:
        msg += f"  toma {q.get('shot')}  personaje {q.get('charH', 0) * 100:4.1f}%" + (" (toma con personaje)" if q.get("charShot") else "")
        if q.get("charShot") and q.get("charH", 0) < 0.35:
            fails.append(f"{i:04d}: personaje ocupa {q['charH'] * 100:.0f}% (< 35%)")
        elif q.get("charShot") and q.get("charH", 0) < 0.40:
            warns.append(f"{i:04d}: personaje {q['charH'] * 100:.0f}% (justo; ideal >= 40%)")
    print(msg)
    if dark > 0.55 or m < 0.06:
        fails.append(f"{i:04d}: tercio inferior negro/vacío (lum {m:.3f}, negro {dark * 100:.0f}%)")
    elif dark > 0.35 or m < 0.09:
        warns.append(f"{i:04d}: tercio inferior oscuro (lum {m:.3f}, negro {dark * 100:.0f}%)")
if warm_hits < len(sample) * 0.6:
    warns.append(f"sólo {warm_hits}/{len(sample)} cuadros con fuentes de luz cálidas visibles")

print()
for w in warns:
    print("AVISO:", w)
for f in fails:
    print("FALLA:", f)
print("OK: todas las reglas se cumplen" if not fails else f"{len(fails)} fallas")
sys.exit(1 if fails else 0)
