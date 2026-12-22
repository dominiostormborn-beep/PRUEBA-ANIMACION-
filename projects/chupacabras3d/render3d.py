"""Renderiza los cuadros 3D de cada escenario según plan.json (sólo los cuadros de sus tomas).

python3 projects/chupacabras3d/render3d.py [--sets rio,tenoch,casa] [--shots l01,l02] [--t0 0] [--t1 8] [--force]
Los cuadros quedan en projects/chupacabras3d/.r3d/<escenario>/NNNN.png (índice global del video).
"""
import argparse
import json
import math
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
NAME = os.path.basename(HERE)

ap = argparse.ArgumentParser()
ap.add_argument("--sets", default=None)
ap.add_argument("--shots", default=None)
ap.add_argument("--t0", type=float, default=0.0)
ap.add_argument("--t1", type=float, default=1e9)
ap.add_argument("--force", action="store_true")
a = ap.parse_args()

plan = json.load(open(os.path.join(HERE, "plan.json")))
fps = plan["fps"]
want_sets = set(a.sets.split(",")) if a.sets else None
want_shots = set(a.shots.split(",")) if a.shots else None
by_set = {}
for s in plan["shots"]:
    if want_sets and s["set"] not in want_sets:
        continue
    if want_shots and s["id"] not in want_shots:
        continue
    t0, t1 = max(s["t0"], a.t0), min(s["t1"], a.t1)
    if t1 <= t0:
        continue
    f0 = max(0, int(math.floor(t0 * fps)) - 1)
    f1 = int(math.ceil(t1 * fps)) + 1
    by_set.setdefault(s["set"], []).append(f"{f0}-{f1}")

for st, ranges in by_set.items():
    out = os.path.join(HERE, ".r3d", st)
    cmd = ["node", os.path.join(ROOT, "engine3d", "render.js"), f"projects/{NAME}/sets/{st}.html", out,
           "--fps", str(fps), "--dur", str(plan["duration"]), "--ranges", ",".join(ranges)]
    if not a.force:
        cmd.append("--skip-existing")
    print(st, ranges, flush=True)
    subprocess.run(cmd, check=True, cwd=ROOT)
