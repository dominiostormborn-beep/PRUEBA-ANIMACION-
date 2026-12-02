"""Habitación de hotel vacía, fría: cama individual, buró con frascos de medicamento, ventana de noche (lluvia en 2D),
maleta. Luz de luna azul por la ventana."""
import random
from blender_kit import *


def build(variant="noche"):
    rnd = random.Random(21)
    world((0.01, 0.015, 0.03), (0.02, 0.025, 0.04), 0.3, ambient=0.03)
    papel = mat("tapiz_h", (0.32, 0.36, 0.38), "stripes", 0.9, color2=(0.27, 0.3, 0.32), scale=1.4, axis="y")
    papel2 = mat("tapiz_h2", (0.32, 0.36, 0.38), "stripes", 0.9, color2=(0.27, 0.3, 0.32), scale=1.4, axis="x")
    alfombra = mat("alfombra_h", (0.18, 0.2, 0.22), "fabric", 0.95, color2=(0.12, 0.13, 0.15))
    plane("piso", (6, 7), (0, 0.5, 0), alfombra)
    box("techo", (6, 7, 0.05), (0, 0.5, 2.72), mat("techo_h", (0.4, 0.42, 0.44)), bevel=0)
    # muro del fondo con hueco de ventana x [0.0, 1.2], z [0.8, 2.2]
    box("fondo_i", (2.1, 0.12, 2.7), (-1.05, 2.56, 1.35), papel, bevel=0)
    box("fondo_d", (1.9, 0.12, 2.7), (2.15, 2.56, 1.35), papel, bevel=0)
    box("fondo_ab", (1.2, 0.12, 0.8), (0.6, 2.56, 0.4), papel, bevel=0)
    box("fondo_ar", (1.2, 0.12, 0.5), (0.6, 2.56, 2.45), papel, bevel=0)
    box("muro_i", (0.12, 7, 2.7), (-2.1, 0.5, 1.35), papel2, bevel=0)
    box("muro_d", (0.12, 7, 2.7), (3.1, 0.5, 1.35), papel2, bevel=0)
    marco = mat("marco_v", (0.55, 0.55, 0.52), "plain", 0.5)
    for nm, sz, lc in (("mv_a", (1.3, 0.14, 0.06), (0.6, 2.5, 2.2)), ("mv_b", (1.3, 0.14, 0.06), (0.6, 2.5, 0.8)),
                       ("mv_c", (0.06, 0.14, 1.46), (0.0, 2.5, 1.5)), ("mv_d", (0.06, 0.14, 1.46), (1.2, 2.5, 1.5)),
                       ("mv_e", (0.04, 0.1, 1.4), (0.6, 2.5, 1.5))):
        box(nm, sz, lc, marco, bevel=0.005)
    box("vidrio", (1.2, 0.01, 1.4), (0.6, 2.52, 1.5), mat("vidrio_h", (0.7, 0.8, 0.9), "glass"), bevel=0)
    # afuera: noche y luces de ciudad (desenfocadas por DOF)
    plane("cielo", (40, 30), (0.6, 22, 5), mat("cielo_h", (0.04, 0.07, 0.16), "emit", emission=0.25), rot=(90, 0, 0))
    luces = [mat("luz_c1", (1.0, 0.75, 0.4), "emit", emission=6), mat("luz_c2", (0.5, 0.7, 1.0), "emit", emission=5),
             mat("luz_c3", (1.0, 0.2, 0.15), "emit", emission=6)]
    for i in range(60):
        box(f"ciudad{i}", (0.25, 0.1, 0.18), (rnd.uniform(-6, 8), rnd.uniform(8, 18), rnd.uniform(-2, 4)),
            luces[0 if rnd.random() < 0.6 else (1 if rnd.random() < 0.7 else 2)], bevel=0)
    lv = area_light("luna_ventana", (0.6, 2.38, 2.1), (-0.6, 0.4, 0.3), 220, 1.0, (0.5, 0.62, 1.0))
    lv.visible_glossy = False          # que no se refleje como panel blanco en el vidrio
    lv.visible_transmission = False
    area_light("relleno_h", (2.5, -2.5, 2.4), (0, 1.5, 0.6), 35, 2.0, (0.45, 0.55, 0.9))
    spot_light("luz_buro", (0.2, 2.3, 1.4), (-0.6, 2.2, 0.6), 60, 40, (0.55, 0.65, 1.0), 0.6, 0.2)
    # cama individual (muro izquierdo)
    madera = mat("madera_h", (0.22, 0.14, 0.09), "wood", 0.5, color2=(0.13, 0.08, 0.05), scale=1.5)
    box("cama_base", (1.0, 2.0, 0.32), (-1.5, 1.35, 0.22), madera, bevel=0.02)
    box("cabecera", (1.05, 0.08, 1.0), (-1.5, 2.42, 0.6), madera, bevel=0.02)
    box("colchon", (0.95, 1.95, 0.2), (-1.5, 1.35, 0.48), mat("sabana_h", (0.6, 0.62, 0.66), "fabric", 0.9), bevel=0.05)
    sphere("almohada", 0.28, (-1.5, 2.15, 0.64), mat("almohada_h", (0.7, 0.72, 0.75), "fabric", 0.9), scale=(1.4, 0.75, 0.4))
    box("cobija", (1.05, 1.1, 0.1), (-1.48, 0.85, 0.6), mat("cobija_h", (0.25, 0.28, 0.4), "fabric", 0.95), rot=(0, 0, 4), bevel=0.05)
    # buró con frascos de medicamento
    box("buro", (0.45, 0.4, 0.55), (-0.6, 2.2, 0.275), madera, bevel=0.02)
    ambar = mat("ambar", (0.85, 0.42, 0.08), "glass")
    tapa = mat("tapa_frasco", (0.9, 0.9, 0.88), "plain", 0.4)
    for k, (dx, dy) in enumerate(((-0.12, -0.05), (-0.03, 0.06), (0.07, -0.04))):
        cyl(f"frasco{k}", 0.028, 0.09, (-0.6 + dx, 2.2 + dy, 0.6), ambar, segs=24, bevel=0.003)
        cyl(f"frasco_tapa{k}", 0.031, 0.025, (-0.6 + dx, 2.2 + dy, 0.657), tapa, segs=24, bevel=0.003)
        box(f"etiqueta{k}", (0.03, 0.002, 0.045), (-0.6 + dx, 2.2 + dy - 0.028, 0.6), mat("etiqueta", (0.85, 0.85, 0.8)), bevel=0)
    f = cyl("frasco_caido", 0.028, 0.09, (-0.48, 2.12, 0.583), ambar, rot=(90, 0, 35), segs=24, bevel=0.003)
    pastilla = mat("pastilla", (0.92, 0.92, 0.9), "plain", 0.4)
    for k in range(9):
        sphere(f"pastilla{k}", 0.009, (-0.44 + rnd.uniform(-0.06, 0.08), 2.05 + rnd.uniform(-0.06, 0.04), 0.556), pastilla,
               scale=(1.6, 1, 0.6), subdiv=2)
    cyl("vaso_h", 0.03, 0.1, (-0.74, 2.28, 0.6), mat("vidrio2", (0.85, 0.9, 0.9), "glass"), segs=24, bevel=0.002)
    cyl("lampara_b", 0.05, 0.2, (-0.7, 2.32, 0.65), mat("lampara_hb", (0.5, 0.45, 0.4)))
    cyl("lampara_p", 0.12, 0.16, (-0.7, 2.32, 0.83), mat("pantalla_h", (0.45, 0.42, 0.35), "fabric"), r2=0.08, bevel=0)
    # maleta abierta y silla
    box("maleta", (0.7, 0.45, 0.22), (1.9, 0.6, 0.11), mat("maleta", (0.12, 0.13, 0.2), "fabric", 0.7), rot=(0, 0, -12), bevel=0.03)
    box("maleta_tapa", (0.7, 0.05, 0.45), (1.95, 0.85, 0.34), mat("maleta", (0.12, 0.13, 0.2), "fabric", 0.7), rot=(-20, 0, -12), bevel=0.02)
    box("ropa_m", (0.55, 0.32, 0.06), (1.9, 0.6, 0.23), mat("ropa_roja", (0.45, 0.08, 0.1), "fabric"), rot=(0, 0, -12), bevel=0.02)
    box("silla_h", (0.45, 0.45, 0.05), (2.2, 1.9, 0.46), madera, bevel=0.01)
    box("silla_resp", (0.45, 0.05, 0.5), (2.2, 2.12, 0.72), madera, bevel=0.01)
    for k, (dx, dy) in enumerate(((-0.2, -0.2), (0.2, -0.2), (-0.2, 0.2), (0.2, 0.2))):
        box(f"silla_p{k}", (0.04, 0.04, 0.45), (2.2 + dx, 1.9 + dy, 0.22), madera, bevel=0)
    return {
        "ventana_pie": (0.55, 1.75, 0.0),
        "vidrio_a": (0.02, 2.5, 2.18), "vidrio_b": (1.18, 2.5, 0.82),
        "frascos": (-0.6, 2.2, 0.6), "frascos_e": (-0.5, 2.2, 0.6),
        "centro": (0.4, 0.6, 0.0),
    }


SHOTS = {
    "general":  ((2.6, -2.4, 1.65), (-0.5, 2.0, 0.8), 20, (-0.6, 2.0, 0.8), 5.6, False),
    "frascos":  ((-0.22, 1.62, 0.82), (-0.58, 2.18, 0.63), 45, (-0.58, 2.18, 0.63), 2.0, False),
    "ventana":  ((0.35, -0.6, 1.35), (0.6, 2.5, 1.45), 30, (0.6, 1.75, 1.2), 4.0, False),
}
