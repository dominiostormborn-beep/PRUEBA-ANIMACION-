"""Fachada de hotel viejo de noche con letrero de neón vertical (variante "apagado": neón sin luz, para parpadeo)."""
import random
from blender_kit import *


def build(variant="noche"):
    rnd = random.Random(3)
    world((0.015, 0.02, 0.05), (0.03, 0.035, 0.06), 0.6, ambient=0.03)
    neon_on = variant != "apagado"
    asfalto = mat("asfalto", (0.06, 0.06, 0.065), "asphalt", 0.75)
    plane("calle", (80, 80), (0, -10, 0), asfalto)
    box("banqueta", (40, 4, 0.16), (0, 1.0, 0.08), mat("banqueta", (0.22, 0.22, 0.22), "concrete", 0.8), bevel=0.02)
    muro = mat("fachada", (0.33, 0.29, 0.25), "concrete", 0.85, color2=(0.2, 0.18, 0.16), axis="y")
    box("edificio", (24, 10, 46), (0, 8.0, 23), muro, bevel=0)
    box("edificio_lado", (10, 24, 40), (-17, 14, 20), mat("vecino", (0.16, 0.16, 0.18), "concrete", 0.9, axis="x"), bevel=0)
    vidrio = mat("ventana_osc", (0.02, 0.025, 0.03), "plain", 0.15)
    luz_v = [mat("ventana_luz", (0.85, 0.7, 0.4), "emit", emission=1.6),
             mat("ventana_verde", (0.45, 0.75, 0.5), "emit", emission=1.0),
             mat("ventana_azul", (0.35, 0.45, 0.85), "emit", emission=1.2)]
    repisa = mat("repisa", (0.42, 0.38, 0.33), "concrete", 0.8)
    for fl in range(1, 15):
        z = 3.4 + fl * 2.9
        for col in range(12):
            x = -10.4 + col * 1.9
            lit = rnd.random()
            m = luz_v[rnd.randrange(3)] if lit < 0.13 else vidrio
            box(f"v{fl}_{col}", (1.0, 0.1, 1.5), (x, 2.97, z), m, bevel=0)
            box(f"r{fl}_{col}", (1.25, 0.25, 0.1), (x, 2.92, z - 0.82), repisa, bevel=0.01)
    # planta baja: entrada con marquesina
    box("entrada", (5, 0.1, 3.2), (0, 2.96, 1.75), mat("entrada", (0.06, 0.05, 0.04), "plain", 0.3), bevel=0)
    box("marquesina", (8, 2.2, 0.5), (0, 1.9, 3.9), mat("marquesina", (0.12, 0.1, 0.1), "plain", 0.4), bevel=0.03)
    neon = mat("neon_rojo", (1.0, 0.1, 0.08), "emit", emission=22 if neon_on else 0.0)
    neon_off = mat("neon_off", (0.25, 0.06, 0.06), "plain", 0.4)
    text3d("marquesina_txt", "HOTEL CECIL", (0, 0.78, 3.9), 0.42, neon if neon_on else neon_off, extrude=0.02)
    # letrero vertical sobre la esquina
    sx = -8.6
    box("letrero", (1.3, 0.45, 11.0), (sx, 2.2, 21.0), mat("letrero_caja", (0.08, 0.07, 0.07), "metal", 0.5), bevel=0.05)
    box("letrero_borde", (1.42, 0.38, 11.12), (sx, 2.22, 21.0), neon if neon_on else neon_off, bevel=0.05)
    for i, ch in enumerate("HOTEL"):
        text3d(f"l_hotel{i}", ch, (sx, 1.95, 25.4 - i * 1.15), 0.95, neon if neon_on else neon_off, extrude=0.04)
    box("letrero_sep", (0.9, 0.06, 0.06), (sx, 1.95, 19.6), neon if neon_on else neon_off, bevel=0)
    for i, ch in enumerate("CECIL"):
        text3d(f"l_cecil{i}", ch, (sx, 1.95, 18.6 - i * 1.15), 0.95, neon if neon_on else neon_off, extrude=0.04)
    if neon_on:
        point_light("glow_letrero", (sx, 0.6, 21), 700, (1.0, 0.12, 0.1), 1.5)
        point_light("glow_marq", (0, -0.5, 3.6), 250, (1.0, 0.15, 0.1), 1.0)
    # farol frío
    cyl("farol_poste", 0.08, 6.0, (5, -1.2, 3.0), mat("poste", (0.1, 0.1, 0.1), "metal", 0.5))
    box("farol_lampara", (0.6, 0.3, 0.12), (4.6, -1.2, 6.0), mat("farol_l", (0.7, 0.85, 1.0), "emit", emission=8), bevel=0.02)
    spot_light("farol_luz", (4.6, -1.2, 5.9), (4.0, 0.5, 0), 1800, 70, (0.6, 0.75, 1.0), 0.6, 0.3)
    area_light("luna_fachada", (-15, -30, 40), (0, 3, 20), 4000, 20, (0.45, 0.55, 0.95))
    return {"letrero": (sx, 2.0, 21.0), "entrada": (0, 0.5, 0.16)}


SHOTS = {
    "fachada": ((-1.5, -13.0, 1.5), (-3.5, 3.0, 17.0), 18, None, 8.0, False),
    "letrero": ((-4.5, -5.0, 15.5), (-8.6, 2.2, 21.0), 38, (-8.6, 2.2, 21.0), 4.0, False),
}
