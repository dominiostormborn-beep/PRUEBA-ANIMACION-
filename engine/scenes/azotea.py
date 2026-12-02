"""Azotea de noche: tanques de agua metálicos bajo la luna, ciudad al fondo, escalera de acceso.
Variante "abierta": la tapa del tanque principal está levantada (hueco negro)."""
import math
import random
from blender_kit import *

TX, TY = -2.2, 4.5          # tanque principal
TOP = 3.4                   # altura de la tapa


def tank(name, x, y, metal_m, leg_m):
    cyl(f"{name}_cuerpo", 0.85, 2.4, (x, y, 2.2), metal_m, segs=48, bevel=0.02)
    cyl(f"{name}_techo", 0.88, 0.08, (x, y, TOP + 0.02), metal_m, segs=48, r2=0.75, bevel=0.01)
    for k in range(3):
        cyl(f"{name}_aro{k}", 0.87, 0.05, (x, y, 1.3 + k * 0.9), leg_m, segs=48, bevel=0)
    for dx, dy in ((-0.55, -0.55), (0.55, -0.55), (-0.55, 0.55), (0.55, 0.55)):
        box(f"{name}_pata{dx}{dy}", (0.1, 0.1, 1.0), (x + dx, y + dy, 0.5), leg_m, bevel=0.01)
    box(f"{name}_base", (1.5, 1.5, 0.08), (x, y, 1.0), leg_m, bevel=0.01)


def build(variant="noche"):
    rnd = random.Random(8)
    world((0.02, 0.035, 0.09), (0.04, 0.05, 0.1), 1.0, ambient=0.04)
    sphere("luna", 4.0, (34, 78, 30), mat("luna", (0.85, 0.9, 1.0), "emit", emission=7))
    sun("luz_luna", (62, 0, 205), 1.1, (0.55, 0.65, 1.0), 1.0)
    concreto = mat("techo_azotea", (0.2, 0.2, 0.21), "concrete", 0.9, color2=(0.12, 0.12, 0.13))
    plane("piso", (40, 40), (0, 4, 0), concreto)
    for nm, sz, lc in (("pretil_f", (40, 0.3, 1.0), (0, 18, 0.5)), ("pretil_i", (0.3, 40, 1.0), (-14, 4, 0.5)),
                       ("pretil_d", (0.3, 40, 1.0), (14, 4, 0.5)), ("pretil_a", (40, 0.3, 1.0), (0, -10, 0.5))):
        box(nm, sz, lc, mat("pretil", (0.25, 0.24, 0.23), "concrete", 0.9), bevel=0.02)
    # ciudad al fondo
    edif = mat("edif_lejos", (0.03, 0.035, 0.05), "plain", 0.9)
    ventanas = mat("ventanitas", (0.9, 0.75, 0.45), "emit", emission=4)
    ventanas2 = mat("ventanitas2", (0.5, 0.7, 1.0), "emit", emission=3)
    for i in range(46):
        ang = rnd.uniform(-1.4, 1.4)
        d = rnd.uniform(70, 140)
        x, y = math.sin(ang) * d, math.cos(ang) * d + 10
        h = rnd.uniform(8, 60)
        w = rnd.uniform(6, 14)
        box(f"edif{i}", (w, w, h), (x, y, h / 2 - 15), edif, bevel=0)
        for k in range(rnd.randrange(2, 7)):
            box(f"luz{i}_{k}", (0.8, 0.2, 0.6), (x + rnd.uniform(-w / 3, w / 3), y - w / 2 - 0.1,
                rnd.uniform(-10, h - 16)), ventanas if rnd.random() < 0.7 else ventanas2, bevel=0)
    # tanques
    metal_m = mat("galvanizado", (0.42, 0.44, 0.46), "metal", 0.55)
    leg_m = mat("acero_osc", (0.15, 0.15, 0.16), "metal", 0.6)
    tank("tanque0", TX, TY, metal_m, leg_m)
    tank("tanque1", TX + 2.4, TY + 0.6, metal_m, leg_m)
    tank("tanque2", TX - 0.4, TY + 3.0, metal_m, leg_m)
    tank("tanque3", TX + 2.8, TY + 3.4, metal_m, leg_m)
    # escalera del tanque principal
    for k, dx in enumerate((-0.22, 0.22)):
        box(f"esc_riel{k}", (0.04, 0.04, 2.6), (TX + dx, TY - 0.9, 2.2), leg_m, bevel=0)
    for k in range(9):
        cyl(f"esc_pelda{k}", 0.015, 0.44, (TX, TY - 0.9, 1.1 + k * 0.28), leg_m, rot=(0, 90, 0), bevel=0)
    # tapa (escotilla) en el techo del tanque, del lado de la escalera
    negro = mat("negro_total", (0.002, 0.002, 0.003), "plain", 0.9)
    hy = TY - 0.62
    box("hueco", (0.46, 0.46, 0.02), (TX, hy + 0.23, TOP + 0.05), negro, bevel=0)
    lid = box("tapa", (0.5, 0.5, 0.04), (0, 0, 0), mat("tapa_m", (0.38, 0.4, 0.42), "metal", 0.5), bevel=0.01)
    if variant == "abierta":
        ang = math.radians(105)
        hinge_y = hy + 0.48
        lid.rotation_euler = (-ang, 0, 0)
        lid.location = (TX, hinge_y - 0.25 * math.cos(ang), TOP + 0.08 + 0.25 * math.sin(ang))
        # reflejo de luna en el agua oscura dentro
        box("agua_tanque", (0.42, 0.42, 0.005), (TX, hy + 0.23, TOP - 0.25), mat("agua_tq", (0.03, 0.04, 0.03), "liquid"), bevel=0)
    else:
        lid.location = (TX, hy + 0.23, TOP + 0.08)
        box("jaladera", (0.16, 0.03, 0.03), (TX, hy + 0.02, TOP + 0.12), leg_m, bevel=0.005)
    # caseta de escalera
    box("caseta", (3, 3, 2.8), (7, 0, 1.4), mat("caseta", (0.24, 0.22, 0.2), "concrete", 0.9), bevel=0.02)
    box("caseta_puerta", (0.9, 0.06, 2.0), (7, -1.52, 1.0), mat("puerta_met", (0.2, 0.25, 0.24), "metal", 0.6), bevel=0.01)
    point_light("foco_caseta", (7, -1.8, 2.5), 25, (0.7, 0.9, 0.75), 0.05)

    # --- escalera interior (separada en x = 30): sube hacia +y hasta la puerta de la azotea
    sx = 30.0
    pared = mat("pared_esc", (0.3, 0.32, 0.28), "concrete", 0.9, axis="x")
    for k in range(12):
        box(f"escalon{k}", (1.2, 0.3, 0.18 * (k + 1)), (sx, k * 0.3, 0.09 * (k + 1)), mat("escalon", (0.25, 0.25, 0.24), "concrete", 0.9), bevel=0.01)
    box("esc_pared_i", (0.1, 8, 6), (sx - 0.65, 2, 3), pared, bevel=0)
    box("esc_pared_d", (0.1, 8, 6), (sx + 0.65, 2, 3), pared, bevel=0)
    box("esc_techo", (1.4, 8, 0.1), (sx, 2, 4.4), pared, bevel=0)
    box("esc_rellano", (1.2, 1.5, 2.16), (sx, 4.2, 1.08), mat("escalon", (0.25, 0.25, 0.24), "concrete", 0.9), bevel=0)
    box("esc_fondo", (1.4, 0.1, 6), (sx, 5.0, 3), pared, bevel=0)
    box("esc_puerta", (0.9, 0.06, 2.0), (sx, 4.93, 3.16), mat("puerta_met", (0.2, 0.25, 0.24), "metal", 0.6), bevel=0.01)
    box("esc_rendija", (0.9, 0.03, 0.03), (sx, 4.92, 2.17), mat("luz_luna_r", (0.6, 0.75, 1.0), "emit", emission=14), bevel=0)
    box("esc_rendija2", (0.03, 0.03, 2.0), (sx + 0.46, 4.92, 3.16), mat("luz_luna_r", (0.6, 0.75, 1.0), "emit", emission=14), bevel=0)
    text3d("esc_letrero", "AZOTEA", (sx, 4.89, 4.0), 0.16, mat("letrero_az", (0.85, 0.2, 0.15), "emit", emission=3))
    point_light("foco_esc", (sx, 1.0, 3.6), 45, (0.75, 0.95, 0.75), 0.05)
    area_light("luz_rendija_esc", (sx, 4.7, 2.3), (sx, 0, 0.5), 8, 0.6, (0.6, 0.75, 1.0))
    return {
        "tapa_jaladera": (TX, hy + 0.02, TOP + 0.12),
        "tapa_borde": (TX, hy + 0.46, TOP + 0.6),
        "hueco": (TX, hy + 0.23, TOP + 0.05),
        "hueco_e": (TX + 0.1, hy + 0.23, TOP + 0.05),
        "escalon_bajo": (sx, 0.0, 0.18),
        "escalon_medio": (sx, 1.5, 0.9),
        "escalon_alto": (sx, 3.3, 2.16),
        "tanque": (TX, TY - 1.4, 0.0),
    }


SHOTS = {
    "escalera": ((30.0, -1.6, 1.3), (30.0, 3.5, 2.7), 24, (30.0, 4.5, 3.0), 5.6, False),
    "tanques":  ((-7.5, -4.0, 0.9), (-0.5, 6.5, 3.6), 20, (-2.2, 4.5, 2.5), 5.6, False),
    "general":  ((11.0, -8.5, 5.0), (-1.5, 7.0, 1.0), 18, None, 8.0, False),
    "tapa":     ((-2.75, 2.85, 4.15), (-2.2, 4.1, 3.42), 32, (-2.2, 4.1, 3.45), 5.6, False),
}
