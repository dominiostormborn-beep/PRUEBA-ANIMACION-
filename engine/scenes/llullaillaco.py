"""Cumbre del volcán Llullaillaco de noche (6,739 m): roca volcánica, nieve, plataforma ceremonial inca,
cielo muy estrellado y cordillera al fondo. Aparte (en x = 300): el pozo de piedra con hielo y un textil.

Variantes: "noche" (luna fría), "anochecer" (último sol rosado/dorado en las cumbres).
"""
import math
import random
from blender_kit import *
from blender_kit import _mesh_obj

PX, PY = 300.0, 0.0          # pozo
PD = 1.6                     # profundidad del pozo


def terrain(name, size, n, height, material, loc=(0, 0, 0)):
    bm = bmesh.new()
    verts = []
    for j in range(n + 1):
        row = []
        for i in range(n + 1):
            x = -size / 2 + size * i / n
            y = -size / 2 + size * j / n
            row.append(bm.verts.new((x, y, height(x, y))))
        verts.append(row)
    for j in range(n):
        for i in range(n):
            bm.faces.new((verts[j][i], verts[j][i + 1], verts[j + 1][i + 1], verts[j + 1][i]))
    ob = _mesh_obj(name, bm, material, smooth=True)
    ob.location = loc
    return ob


def _noise2(x, y, seed=0):
    return (math.sin(x * 0.37 + seed) * math.cos(y * 0.29 - seed) + 0.5 * math.sin(x * 0.91 + y * 0.73 + seed * 2)
            + 0.25 * math.sin(x * 2.3 - y * 1.7 + seed * 3))


def peak(name, x, y, h, r, rock_m, snow_m, seed):
    """Cerro lejano: cono rugoso con casquete de nieve."""
    rnd = random.Random(seed)

    def hgt(px, py):
        d = math.hypot(px, py) / r
        base = max(0.0, 1 - d) ** 1.35 * h
        return base + _noise2(px * 0.02, py * 0.02, seed) * h * 0.04 * (1 - min(1, d))
    terrain(name, r * 2.2, 70, hgt, rock_m, (x, y, -60))

    def cap(px, py):
        d = math.hypot(px, py) / r
        base = max(0.0, 1 - d) ** 1.35 * h
        return base + _noise2(px * 0.02, py * 0.02, seed) * h * 0.04 * (1 - min(1, d)) + 0.6 if base > h * 0.62 else -500
    terrain(name + "_nieve", r * 2.2, 70, cap, snow_m, (x, y, -60))
    return rnd


def build(variant="noche"):
    rnd = random.Random(1999)
    noche = variant == "noche"
    if noche:
        world((0.004, 0.008, 0.03), (0.02, 0.035, 0.09), 1.0, ambient=0.05, stars=1.0)
        sun("luna", (58, 0, 150), 0.9, (0.55, 0.68, 1.0), 1.0)
    else:
        world((0.03, 0.06, 0.2), (0.85, 0.45, 0.4), 1.0, ambient=0.12, stars=0.25)
        sun("sol_bajo", (86, 0, 250), 2.4, (1.0, 0.55, 0.35), 2.0)
    roca = mat("roca_volc", (0.24, 0.2, 0.18), "rock", 0.9, color2=(0.1, 0.085, 0.08), scale=0.6)
    roca_ocre = mat("roca_ocre", (0.42, 0.28, 0.16), "rock", 0.9, color2=(0.2, 0.13, 0.08), scale=0.4)
    nieve = mat("nieve", (0.93, 0.96, 1.0), "snow", color2=(0.6, 0.68, 0.85))
    nieve_lejos = mat("nieve_lejos", (0.95, 0.97, 1.0), "snow", color2=(0.75, 0.8, 0.92), scale=0.05)
    roca_lejos = mat("roca_lejos", (0.2, 0.16, 0.15), "noise", 0.9, color2=(0.09, 0.07, 0.07), scale=0.02)

    # --- cumbre: domo rocoso con manchas de nieve
    def summit(x, y):
        r = math.hypot(x, y)
        return 2.0 * math.exp(-(r / 18) ** 2) - 0.012 * r ** 1.5 + _noise2(x, y, 3) * 0.35
    terrain("cumbre", 240, 180, summit, roca)

    def snow_h(x, y):
        z = summit(x, y)
        k = _noise2(x * 0.6, y * 0.6, 9)
        return z + 0.06 if k > 0.45 else z - 3
    terrain("cumbre_nieve", 240, 180, snow_h, nieve)
    # plataforma ceremonial: muros bajos de piedra apilada
    for k in range(120):
        side = k % 4
        u = rnd.uniform(-1, 1)
        if side < 2:
            x, y = u * 4.5, (3.0 if side == 0 else -3.0)
        else:
            x, y = (4.5 if side == 2 else -4.5), u * 3.0
        z = summit(x, y)
        rock(f"muro{k}", rnd.uniform(0.2, 0.34), (x + rnd.uniform(-0.15, 0.15), y + rnd.uniform(-0.15, 0.15),
             z + rnd.uniform(0.1, 0.45)), roca if k % 3 else roca_ocre, seed=k, squash=0.6)
    for k in range(70):
        x, y = rnd.uniform(-30, 30), rnd.uniform(-30, 30)
        rock(f"suelta{k}", rnd.uniform(0.15, 0.9), (x, y, summit(x, y)), roca, seed=100 + k, squash=0.55)
    # cordillera lejana
    for i, (ang, d, h, r) in enumerate(((-0.9, 2600, 520, 1500), (-0.45, 3800, 760, 2100), (0.05, 3200, 610, 1700),
                                        (0.5, 4200, 820, 2300), (0.95, 3000, 560, 1600), (1.4, 3600, 700, 2000),
                                        (-1.35, 3400, 640, 1900), (0.25, 6500, 900, 3000))):
        peak(f"cerro{i}", math.sin(ang) * d, math.cos(ang) * d, h, r, roca_lejos, nieve_lejos, 20 + i)

    # --- pozo (x = 300): muros de piedra con hielo, piso de grava helada, textil con escarcha
    hielo = mat("hielo", (0.75, 0.88, 1.0), "ice", 0.22)
    escarcha = mat("escarcha", (0.9, 0.95, 1.0), "snow", color2=(0.7, 0.8, 0.95), scale=4)
    piso = mat("grava", (0.3, 0.27, 0.25), "sand", 0.95, color2=(0.14, 0.12, 0.11))
    for nm, sz, lc in (("borde_n", (6, 2.4, 0.4), (PX, PY + 1.8, -0.2)), ("borde_s", (6, 2.4, 0.4), (PX, PY - 1.8, -0.2)),
                       ("borde_e", (2.2, 1.2, 0.4), (PX + 1.9, PY, -0.2)), ("borde_o", (2.2, 1.2, 0.4), (PX - 1.9, PY, -0.2))):
        box(nm, sz, lc, roca, bevel=0)
    plane("pozo_piso", (1.8, 1.4), (PX, PY, -PD), piso)
    k = 0
    for wall in range(4):
        for zi, z in enumerate((-1.45, -1.08, -0.72, -0.36, -0.05)):
            n = 6 if wall < 2 else 5
            for i in range(n):
                u = (i + 0.5 * (zi % 2)) / n
                if wall == 0:
                    p = (PX - 0.85 + u * 1.7, PY + 0.66, z)
                elif wall == 1:
                    p = (PX - 0.85 + u * 1.7, PY - 0.66, z)
                elif wall == 2:
                    p = (PX + 0.86, PY - 0.6 + u * 1.2, z)
                else:
                    p = (PX - 0.86, PY - 0.6 + u * 1.2, z)
                rock(f"pz{k}", rnd.uniform(0.17, 0.23), p, roca if k % 4 else roca_ocre, seed=300 + k, squash=0.75)
                if rnd.random() < 0.45:
                    sphere(f"hz{k}", rnd.uniform(0.08, 0.16), (p[0] + rnd.uniform(-0.05, 0.05),
                           p[1] + rnd.uniform(-0.05, 0.05), p[2] + 0.05), hielo if k % 2 else escarcha,
                           scale=(1, 1, 0.45), subdiv=2)
                k += 1
    # textil plegado en una esquina, con hielo encima y escarcha
    textil = mat("textil_inca", (0.55, 0.07, 0.05), "textil", color2=(0.09, 0.05, 0.05))
    box("textil", (0.62, 0.46, 0.05), (PX + 0.38, PY + 0.25, -PD + 0.03), textil, rot=(0, 0, 14), bevel=0.02)
    box("textil2", (0.5, 0.36, 0.04), (PX + 0.42, PY + 0.2, -PD + 0.075), textil, rot=(3, -2, 24), bevel=0.02)
    box("hielo_textil", (0.42, 0.34, 0.05), (PX + 0.28, PY + 0.3, -PD + 0.11), hielo, rot=(0, 4, 10), bevel=0.02)
    for i in range(90):
        sphere(f"esc{i}", rnd.uniform(0.006, 0.016), (PX + 0.38 + rnd.uniform(-0.32, 0.32), PY + 0.25 + rnd.uniform(-0.24, 0.24),
               -PD + 0.1 + rnd.uniform(0, 0.02)), escarcha, scale=(1, 1, 0.5), subdiv=1)
    # luz de linterna desde el borde (cálida) + luna fría
    spot_light("linterna", (PX + 0.5, PY + 1.3, 0.7), (PX + 0.2, PY, -PD), 160, 50, (1.0, 0.9, 0.72), 0.4, 0.05)
    area_light("cielo_pozo", (PX, PY, 2.5), (PX, PY, -PD), 30, 2.0, (0.5, 0.62, 1.0))
    return {
        "cumbre": (0.0, 0.0, summit(0, 0)),
        "explorador_a": (-1.5, -4.2, summit(-1.5, -4.2)), "explorador_b": (1.6, -3.6, summit(1.6, -3.6)),
        "n1": (PX - 0.42, PY - 0.12, -PD), "n2": (PX + 0.02, PY - 0.22, -PD), "n3": (PX + 0.4, PY - 0.05, -PD),
        "n1_e": (PX - 0.32, PY - 0.12, -PD),
        "textil": (PX + 0.38, PY + 0.25, -PD + 0.1), "textil_e": (PX + 0.48, PY + 0.25, -PD + 0.1),
    }


SHOTS = {
    "cumbre":  ((-6.0, -16.0, 1.4), (0.0, 0.0, 4.2), 22, (0.0, 0.0, 1.5), 8.0, False),
    "hielo":   ((PX + 0.45, PY + 0.25, -0.75), (PX - 0.86, PY - 0.25, -1.0), 28, (PX - 0.86, PY - 0.2, -1.0), 4.0, False),
    "textil":  ((PX + 0.3, PY + 0.62, -0.95), (PX + 0.36, PY + 0.24, -PD + 0.06), 40, (PX + 0.36, PY + 0.24, -PD + 0.08), 4.0, False),
    "pozo":    ((PX, PY + 1.25, 0.95), (PX, PY - 0.15, -PD), 22, (PX, PY - 0.1, -PD), 6.0, False),
}
