"""
Sprites 2D de los personajes para usarlos como billboards dentro de la escena 3D (three.js).

Genera una secuencia PNG con transparencia: un cuadro por fotograma del video, con el personaje dibujado por el
mismo motor 2D de siempre (engine/character.py), pies apoyados en el borde inferior y centrado en X.

  python3 engine3d/sprites.py salida_dir --fps 30 --dur 10 --spec spec.json [--t0 26.0]

--t0: tiempo global del primer cuadro (los tiempos de "actions" son globales y los PNG se numeran con el
índice global round(t*fps), igual que los cuadros 3D), para escenas que empiezan a mitad del video.

spec.json: {"cast": {...kwargs de Character...}, "facing": 1, "scale": 1.0,
            "actions": [[t0, t1, "walk", {}], [t0, t1, "pose", {"name": "surprise"}], ...]}
"walk" se hace en el sitio (el desplazamiento real lo hace la escena 3D).
Escribe además meta.json con el tamaño del lienzo y la altura del personaje en píxeles (para escalarlo a metros).
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "engine"))
import numpy as np  # noqa: E402
import skia  # noqa: E402
from character import Character  # noqa: E402

CW, CH = 640, 1152           # lienzo del sprite
FOOT = 1110                  # línea de los pies


def build(spec):
    kw = dict(spec.get("cast", {}))
    seed = kw.pop("seed", 0)
    ch = Character(spec.get("name", "pj"), x=CW / 2, y=FOOT, scale=spec.get("scale", 1.0),
                   facing=spec.get("facing", 1), seed=seed, **kw)
    for (t0, t1, kind, params) in spec.get("actions", []):
        p = dict(params)
        if kind in ("walk", "run"):
            p.setdefault("from", CW / 2)
            p.setdefault("to", CW / 2 + 0.01 * (1 if spec.get("facing", 1) >= 0 else -1))
        ch.do(t0, t1, kind, **p)
    return ch


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--spec", required=True)
    ap.add_argument("--fps", type=float, default=30)
    ap.add_argument("--dur", type=float, default=10)
    ap.add_argument("--t0", type=float, default=0.0)
    a = ap.parse_args()
    spec = json.load(open(a.spec))
    os.makedirs(a.out, exist_ok=True)
    ch = build(spec)
    n = int(round(a.fps * a.dur))
    i0 = int(round(a.fps * a.t0))
    top = FOOT
    for i in range(i0, i0 + n):
        t = i / a.fps
        surf = skia.Surface(CW, CH)
        c = surf.getCanvas()
        c.clear(0x00000000)
        ch.draw(c, t)
        img = surf.makeImageSnapshot()
        if i == i0:
            arr = img.toarray()
            ys = np.where(arr[:, :, 3] > 10)[0]
            top = int(ys.min()) if len(ys) else 0
        img.save(os.path.join(a.out, f"{i:04d}.png"), skia.kPNG)
    json.dump(dict(w=CW, h=CH, foot=FOOT, top=top, n=n, i0=i0, fps=a.fps), open(os.path.join(a.out, "meta.json"), "w"))
    print(a.out, n, "sprites; altura px", FOOT - top)


if __name__ == "__main__":
    main()
