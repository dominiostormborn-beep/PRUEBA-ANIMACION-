"""
Renderiza los planos de fondo de un escenario.

  python3 render_bg.py <escenario> [--variant dia] [--shots a,b] [--out DIR] [--preview] [--samples N]
  python3 render_bg.py calle --variant noche --shots general,medio --out ../projects/demo/bg

Archivos: DIR/<escenario>_<variante>_<plano>.png/.json (y _fg.png si el plano lo usa)
"""
import argparse
import importlib
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "scenes"))

import blender_kit as K  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("scene")
    ap.add_argument("--variant", default="dia")
    ap.add_argument("--shots", default="")
    ap.add_argument("--out", default=os.path.join(HERE, "..", "out", "bg"))
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--samples", type=int, default=48)
    ap.add_argument("--kw", default="", help="parámetros extra para build(), ej: sign=BANCO")
    ap.add_argument("--marks-only", action="store_true", help="sólo recalcula las marcas (.json), sin render")
    a = ap.parse_args()

    mod = importlib.import_module(a.scene)
    kw = dict(x.split("=", 1) for x in a.kw.split(";") if x)
    shots = [s for s in a.shots.split(",") if s] or list(mod.SHOTS)
    for shot in shots:
        t0 = time.time()
        K.reset()
        K._MATS.clear()
        K.setup_render(samples=a.samples, preview=a.preview)
        marks = mod.build(a.variant, **kw)
        spec = mod.SHOTS[shot]
        loc, tgt, lens, dof, fstop, use_fg = spec[:6]
        fg_objects = spec[6] if len(spec) > 6 else ()
        cam = K.camera(loc, tgt, lens, dof, fstop)
        path = os.path.join(a.out, f"{a.scene}_{a.variant}_{shot}")
        if a.marks_only:
            import json
            import bpy
            bpy.context.view_layer.update()
            info = json.load(open(path + ".json"))
            for k, p in marks.items():
                x, y, z = K.project(cam, p)
                x2, y2, _ = K.project(cam, (p[0], p[1], p[2] + 1.7))
                info["marks"][k] = {"x": x, "y": y, "h": abs(y - y2), "depth": z}
            json.dump(info, open(path + ".json", "w"), indent=1)
            continue
        K.render_shot(path, cam, marks, fg=use_fg, fg_objects=fg_objects)
        print(f"[render_bg] {path}.png  {time.time() - t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
