"""Oficina antigua: piso de duela, escritorio, caja fuerte, librero, ventana. Variantes: dia, noche."""
import random
from blender_kit import *


def build(variant="dia"):
    rnd = random.Random(3)
    night = variant == "noche"
    world((0.3, 0.5, 0.9), (0.8, 0.85, 0.95), 1.0 if not night else 0.05, ambient=0.15 if not night else 0.02)

    floor = mat("duela", (0.55, 0.32, 0.17), "planks", 0.45, color2=(0.35, 0.18, 0.09), scale=1.2)
    wall = mat("pared", (0.55, 0.7, 0.62), "concrete", 0.9, color2=(0.45, 0.6, 0.53), axis="y")
    wall2 = mat("pared2", (0.55, 0.7, 0.62), "concrete", 0.9, color2=(0.45, 0.6, 0.53), axis="x")
    wains = mat("lambrin", (0.4, 0.22, 0.12), "planks", 0.5, axis="y", scale=1.5)
    wains2 = mat("lambrin2", (0.4, 0.22, 0.12), "planks", 0.5, axis="x", scale=1.5)
    trim = mat("moldura", (0.95, 0.92, 0.85), "plain", 0.5)
    plane("piso", (14, 12), (0, 0, 0), floor)
    plane("techo", (14, 12), (0, 0, 3.6), mat("techo", (0.9, 0.88, 0.82)), rot=(180, 0, 0))
    box("muro_fondo", (14, 0.2, 3.6), (0, 4.0, 1.8), wall, bevel=0)
    box("muro_izq", (0.2, 12, 3.6), (-5.0, 0, 1.8), wall2, bevel=0)
    box("muro_der", (0.2, 12, 3.6), (5.0, 0, 1.8), wall2, bevel=0)
    box("lambrin_f", (14, 0.08, 1.0), (0, 3.88, 0.5), wains, bevel=0.01)
    box("lambrin_i", (0.08, 12, 1.0), (-4.88, 0, 0.5), wains2, bevel=0.01)
    box("rodapie_f", (14, 0.12, 0.08), (0, 3.84, 1.02), trim)
    # ventana en muro izquierdo con haz de luz
    box("ventana_marco", (0.25, 1.8, 1.8), (-4.9, 1.0, 1.9), trim, bevel=0.03)
    box("ventana_cielo", (0.1, 1.5, 1.5), (-4.82, 1.0, 1.9),
        mat("cielo_v", (0.6, 0.8, 1.0) if not night else (0.1, 0.15, 0.35), "emit", emission=3 if not night else 0.6), bevel=0)
    box("ventana_cruz1", (0.12, 0.08, 1.5), (-4.76, 1.0, 1.9), trim, bevel=0.01)
    box("ventana_cruz2", (0.12, 1.5, 0.08), (-4.76, 1.0, 1.9), trim, bevel=0.01)
    if not night:
        area_light("sol_ventana", (-6.5, 1.0, 3.2), (0.5, 0.5, 0.0), 1800, 1.4, (1.0, 0.88, 0.7))
    # lámpara de techo
    cyl("cable", 0.01, 0.8, (0.5, 1.2, 3.2), mat("negro", (0.05, 0.05, 0.05)))
    cyl("pantalla", 0.35, 0.3, (0.5, 1.2, 2.7), mat("pantalla", (0.15, 0.35, 0.25), "metal", 0.4), r2=0.12, bevel=0.0)
    sphere("bombilla", 0.09, (0.5, 1.2, 2.55), mat("bombilla", (1, 0.85, 0.6), "emit", emission=20))
    point_light("luz_techo", (0.5, 1.2, 2.45), 260 if not night else 380, (1.0, 0.78, 0.5), 0.15)
    area_light("relleno", (2.0, -6.0, 2.5), (0, 2, 1.2), 250 if not night else 60, 4.0, (0.85, 0.9, 1.0))

    # escritorio
    desk = mat("escritorio", (0.45, 0.24, 0.12), "wood", 0.35, color2=(0.3, 0.14, 0.06), scale=1.5)
    box("esc_tapa", (2.4, 1.1, 0.08), (0.5, 2.6, 0.78), desk, bevel=0.03)
    box("esc_cajon_i", (0.6, 1.0, 0.72), (-0.4, 2.6, 0.38), desk, bevel=0.02)
    box("esc_cajon_d", (0.6, 1.0, 0.72), (1.4, 2.6, 0.38), desk, bevel=0.02)
    brass = mat("laton", (1, 0.78, 0.4), "metal", 0.3)
    for i, z in enumerate((0.2, 0.45)):
        box(f"jalador{i}", (0.15, 0.04, 0.04), (-0.4, 2.07, z), brass, bevel=0.01)
        box(f"jaladord{i}", (0.15, 0.04, 0.04), (1.4, 2.07, z), brass, bevel=0.01)
    # cosas sobre el escritorio
    lampm = mat("lampara_verde", (0.1, 0.45, 0.25), "plain", 0.25)
    cyl("lamp_base", 0.12, 0.03, (1.3, 2.8, 0.84), brass)
    cyl("lamp_vara", 0.015, 0.35, (1.3, 2.8, 1.0), brass)
    cyl("lamp_pantalla", 0.08, 0.35, (1.3, 2.75, 1.2), lampm, rot=(0, 90, 0), r2=0.06)
    point_light("luz_lampara", (1.3, 2.72, 1.1), 25, (1.0, 0.8, 0.5), 0.05)
    paper = mat("papel", (0.95, 0.93, 0.86), "plain", 0.8)
    for i in range(4):
        box(f"papel{i}", (0.3, 0.4, 0.004), (0.2 + rnd.uniform(-0.2, 0.2), 2.55 + rnd.uniform(-0.1, 0.1), 0.825 + i * 0.004),
            paper, rot=(0, 0, rnd.uniform(-20, 20)), bevel=0)
    box("libro_esc", (0.35, 0.25, 0.07), (-0.35, 2.75, 0.86), mat("libro_r", (0.6, 0.12, 0.1), "plain", 0.6), rot=(0, 0, 15))
    cyl("tintero", 0.05, 0.08, (0.85, 2.85, 0.86), mat("vidrio_osc", (0.1, 0.1, 0.2), "glass"))
    # monedas de oro sobre el escritorio (para insertos)
    gold = mat("oro", (1, 0.75, 0.3), "gold")
    for i in range(9):
        cyl(f"moneda{i}", 0.05, 0.01, (0.75 + rnd.uniform(-0.15, 0.15), 2.45 + rnd.uniform(-0.12, 0.12), 0.83 + (i // 3) * 0.011),
            gold, rot=(rnd.uniform(-5, 5), rnd.uniform(-5, 5), 0), bevel=0.003)
    # silla
    chair = mat("silla", (0.35, 0.12, 0.08), "fabric", 0.8)
    box("silla_asiento", (0.6, 0.55, 0.1), (0.5, 3.5, 0.5), chair, bevel=0.04)
    box("silla_resp", (0.6, 0.1, 0.8), (0.5, 3.78, 0.95), chair, bevel=0.04)

    # caja fuerte
    safe = mat("caja_fuerte", (0.2, 0.25, 0.3), "metal", 0.45)
    box("cf", (1.0, 0.9, 1.3), (3.6, 3.2, 0.65), safe, bevel=0.06)
    box("cf_puerta", (0.8, 0.05, 1.1), (3.6, 2.74, 0.65), mat("cf_p", (0.25, 0.3, 0.36), "metal", 0.4), bevel=0.03)
    cyl("cf_dial", 0.12, 0.05, (3.6, 2.7, 0.85), mat("dial", (0.85, 0.85, 0.88), "metal", 0.25), rot=(90, 0, 0))
    box("cf_manija", (0.05, 0.05, 0.3), (3.85, 2.68, 0.55), brass, bevel=0.01)
    text3d("cf_txt", "1899", (3.6, 2.7, 1.12), 0.12, gold)

    # librero
    shelf = mat("librero", (0.38, 0.2, 0.1), "wood", 0.5)
    box("lib_cuerpo", (0.45, 2.2, 2.6), (-4.65, -1.8, 1.3), shelf, bevel=0.02)
    cols = [(0.6, 0.1, 0.1), (0.1, 0.3, 0.6), (0.15, 0.45, 0.2), (0.7, 0.55, 0.15), (0.35, 0.15, 0.4)]
    for lv in range(4):
        z = 0.25 + lv * 0.62
        box(f"lib_rep{lv}", (0.5, 2.1, 0.04), (-4.6, -1.8, z), shelf, bevel=0.005)
        y = -2.75
        while y < -0.9:
            th = rnd.uniform(0.05, 0.1)
            hh = rnd.uniform(0.3, 0.45)
            box(f"libro{lv}_{y:.2f}", (0.3, th, hh), (-4.55, y, z + hh / 2 + 0.02),
                mat(f"lib{rnd.randint(0, 4)}", cols[rnd.randint(0, 4)], "plain", 0.6), bevel=0.01)
            y += th + 0.01
    # cuadros
    box("cuadro", (1.2, 0.06, 0.9), (-1.8, 3.88, 2.2), mat("marco_oro", (0.9, 0.65, 0.25), "metal", 0.4), bevel=0.02)
    box("cuadro_lienzo", (1.0, 0.06, 0.7), (-1.8, 3.86, 2.2), mat("lienzo", (0.3, 0.5, 0.45), "noise", 0.9,
        color2=(0.8, 0.6, 0.3), scale=0.5, axis="y"), bevel=0)
    box("reloj", (0.5, 0.06, 0.5), (2.2, 3.88, 2.4), mat("reloj", (0.95, 0.93, 0.85)), bevel=0.2)
    # tapete
    box("tapete", (3.4, 2.4, 0.01), (0.3, 0.4, 0.005), mat("tapete", (0.55, 0.12, 0.12), "stripes", 0.9,
        color2=(0.75, 0.5, 0.2), scale=0.6), bevel=0)
    # planta
    cyl("maceta", 0.22, 0.45, (-3.8, 3.3, 0.23), mat("barro", (0.7, 0.35, 0.22), "plain", 0.8))
    leaf = mat("hojas", (0.2, 0.5, 0.2), "noise", 0.7, color2=(0.08, 0.3, 0.1))
    for i in range(5):
        sphere(f"hoja{i}", 0.25, (-3.8 + rnd.uniform(-0.2, 0.2), 3.3 + rnd.uniform(-0.2, 0.2), 0.75 + i * 0.15), leaf,
               scale=(1, 1, 1.3))
    # primer plano: perchero
    fgc = fg_collection()
    cyl("perchero", 0.04, 2.0, (-2.2, -3.2, 1.0), shelf, collection=fgc)
    sphere("sombrero_perchero", 0.22, (-2.2, -3.2, 2.0), mat("fieltro", (0.2, 0.18, 0.16), "fabric"), scale=(1, 1, 0.6), collection=fgc)

    return {
        "escritorio": (0.5, 1.6, 0.0), "tras_escritorio": (0.5, 3.4, 0.0), "centro": (0.0, 0.5, 0.0),
        "izq": (-2.0, 0.6, 0.0), "der": (2.0, 0.6, 0.0), "caja_fuerte": (2.8, 2.3, 0.0),
        "puerta": (4.0, -1.0, 0.0), "ventana": (-3.6, 1.0, 0.0), "librero": (-3.6, -1.6, 0.0),
    }


DESK = ("esc_", "jalador", "lamp_", "papel", "libro_esc", "tintero", "moneda")

SHOTS = {
    "general":    ((2.8, -5.0, 1.9), (-0.2, 2.0, 1.1), 22, (0.3, 1.5, 1), 5.6, False),
    # el 7º elemento: prefijos de objetos que van DELANTE de los personajes (capa _fg)
    "medio":      ((0.5, -2.6, 1.35), (0.5, 2.6, 1.25), 30, (0.5, 1.6, 1), 2.8, False, DESK),
    "escritorio": ((0.6, 1.2, 1.55), (0.6, 2.6, 0.82), 38, (0.75, 2.45, 0.83), 2.0, False),
    "cenital":    ((0.6, 2.45, 2.4), (0.6, 2.5, 0.8), 32, (0.6, 2.5, 0.83), 4.0, False),
    "caja":       ((1.9, -1.0, 1.0), (3.4, 2.8, 0.9), 30, (3.0, 2.4, 0.8), 2.8, False),
    "contrapicado": ((-0.6, -1.0, 0.3), (0.3, 2.0, 1.6), 20, (0, 0.6, 1), 4.0, False, DESK),
    "perchero":   ((-2.9, -5.2, 1.5), (0.0, 1.5, 1.2), 26, (0, 0.6, 1), 4.0, True),
}
