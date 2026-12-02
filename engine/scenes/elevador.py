"""Elevador de hotel viejo + pasillo (terror). Cabina con puerta abierta, botonera, pasillo con azulejo y luz fluorescente.

Planos:
  cctv      -> mismo ángulo que la cámara de seguridad (esquina superior, vista en picada)
  botones   -> botonera de cerca
  pasillo   -> desde dentro de la cabina hacia el pasillo vacío
  vacio     -> desde el pasillo: elevador vacío con las puertas abiertas
"""
from blender_kit import *


def build(variant="noche"):
    world((0.01, 0.015, 0.02), (0.02, 0.025, 0.03), 0.2, ambient=0.03)

    # ---------------- cabina: x [-0.8, 0.8], y [-0.75, 0.75], z [0, 2.4]
    alfombra = mat("alfombra", (0.07, 0.07, 0.08), "fabric", 0.95, color2=(0.04, 0.04, 0.05))
    panel_m = mat("panel_cab", (0.16, 0.15, 0.14), "noise", 0.55, color2=(0.1, 0.1, 0.1), scale=0.6, axis="y")
    panel_m2 = mat("panel_cab2", (0.16, 0.15, 0.14), "noise", 0.55, color2=(0.1, 0.1, 0.1), scale=0.6, axis="x")
    acero = mat("acero", (0.55, 0.56, 0.58), "metal", 0.35)
    laton = mat("laton_e", (0.75, 0.58, 0.22), "metal", 0.4)
    plane("cab_piso", (1.6, 1.5), (0, 0, 0.001), alfombra)
    # franja de latón alrededor del piso (la "V" amarilla del video)
    for nm, sz, lc in (("franja_a", (1.36, 0.035, 0.004), (0, 0.6, 0.003)),
                       ("franja_b", (1.36, 0.035, 0.004), (0, -0.6, 0.003)),
                       ("franja_c", (0.035, 1.2, 0.004), (0.68, 0, 0.003)),
                       ("franja_d", (0.035, 1.2, 0.004), (-0.68, 0, 0.003))):
        box(nm, sz, lc, laton, bevel=0)
    box("cab_techo", (1.6, 1.5, 0.05), (0, 0, 2.42), mat("techo_cab", (0.2, 0.2, 0.2)), bevel=0)
    box("cab_muro_izq", (0.05, 1.5, 2.4), (-0.82, 0, 1.2), panel_m2, bevel=0)
    box("cab_muro_der", (0.05, 1.5, 2.4), (0.82, 0, 1.2), panel_m2, bevel=0)
    box("cab_muro_fondo", (1.6, 0.05, 2.4), (0, -0.77, 1.2), panel_m, bevel=0)
    # pasamanos
    cyl("pasamanos_d", 0.018, 1.3, (0.77, 0, 0.92), acero, rot=(90, 0, 0))
    cyl("pasamanos_f", 0.018, 1.4, (0, -0.72, 0.92), acero, rot=(0, 90, 0))
    # muro frontal (y = 0.75) con hueco de puerta x [-0.75, 0.05], z [0, 2.1]
    box("frente_der", (0.75, 0.06, 2.4), (0.425, 0.77, 1.2), panel_m, bevel=0)
    box("frente_izq", (0.05, 0.06, 2.4), (-0.78, 0.77, 1.2), panel_m, bevel=0)
    box("frente_dintel", (0.8, 0.06, 0.3), (-0.35, 0.77, 2.25), panel_m, bevel=0)
    # marco de acero de la puerta + hojas abiertas (retraídas)
    box("marco_a", (0.05, 0.12, 2.1), (-0.76, 0.78, 1.05), acero, bevel=0.01)
    box("marco_b", (0.05, 0.12, 2.1), (0.06, 0.78, 1.05), acero, bevel=0.01)
    box("marco_c", (0.86, 0.12, 0.05), (-0.35, 0.78, 2.12), acero, bevel=0.01)
    box("umbral", (0.82, 0.14, 0.012), (-0.35, 0.8, 0.006), acero, bevel=0)
    # botonera
    box("botonera", (0.24, 0.02, 0.7), (0.32, 0.735, 1.25), acero, bevel=0.01)
    luz_b = mat("boton_luz", (1.0, 0.75, 0.35), "emit", emission=3)
    boton = mat("boton", (0.8, 0.8, 0.78), "metal", 0.3)
    for r in range(6):
        for col in range(2):
            on = (r, col) in ((1, 0), (3, 1), (4, 0), (2, 1))
            cyl(f"boton{r}{col}", 0.022, 0.012, (0.27 + col * 0.1, 0.722, 1.0 + r * 0.09),
                luz_b if on else boton, rot=(90, 0, 0), segs=16, bevel=0)
    box("indicador", (0.2, 0.02, 0.07), (0.32, 0.735, 1.95), mat("indicador", (0.95, 0.85, 0.4), "emit", emission=2.5), bevel=0.005)
    # luz de la cabina (fluorescente verdosa, tenue)
    box("lampara_cab", (0.9, 0.5, 0.02), (0, 0, 2.39), mat("difusor", (0.75, 0.9, 0.78), "emit", emission=0.9), bevel=0)
    area_light("luz_cab", (0, 0, 2.3), (0, 0, 0), 28, 1.0, (0.75, 0.95, 0.8))

    # ---------------- pasillo: y [0.8, 2.3], x [-7, 4]
    azulejo = mat("azulejo_p", (0.72, 0.76, 0.7), "tiles", 0.35, color2=(0.62, 0.66, 0.6), scale=1.6, axis="y")
    piso_p = mat("piso_p", (0.35, 0.33, 0.3), "tiles", 0.5, color2=(0.22, 0.21, 0.2), scale=1.2)
    plane("pas_piso", (11, 1.5), (-1.5, 1.55, 0), piso_p)
    box("pas_techo", (11, 1.5, 0.05), (-1.5, 1.55, 2.6), mat("pas_techo", (0.5, 0.5, 0.48)), bevel=0)
    box("pas_muro", (11, 0.1, 2.6), (-1.5, 2.35, 1.3), azulejo, bevel=0)
    box("pas_muro_cerca_i", (6.2, 0.06, 2.6), (-3.9, 0.83, 1.3), azulejo, bevel=0)
    box("pas_muro_cerca_d", (3.2, 0.06, 2.6), (2.4, 0.83, 1.3), azulejo, bevel=0)
    box("pas_fondo", (0.1, 1.5, 2.6), (-7.0, 1.55, 1.3), azulejo, bevel=0)
    box("pas_fondo_d", (0.1, 1.5, 2.6), (4.0, 1.55, 1.3), azulejo, bevel=0)
    door = mat("puerta_hab", (0.22, 0.12, 0.08), "wood", 0.55, axis="y")
    for i, x in enumerate((-1.6, -3.9, -6.0, 1.6)):
        box(f"hab_puerta{i}", (0.85, 0.06, 2.05), (x, 2.29, 1.03), door, bevel=0.02)
        box(f"hab_num{i}", (0.16, 0.02, 0.1), (x, 2.25, 1.75), laton, bevel=0.005)
    # letrero de salida rojo al fondo
    box("salida", (0.05, 0.45, 0.16), (-6.92, 1.55, 2.25), mat("salida", (1.0, 0.08, 0.05), "emit", emission=8), bevel=0.01)
    point_light("brillo_salida", (-6.6, 1.55, 2.1), 6, (1.0, 0.1, 0.05), 0.1)
    tubo = mat("tubo", (0.85, 1.0, 0.85), "emit", emission=5)
    for i, x in enumerate((-5.0, -2.4, 0.0, 2.4)):
        box(f"tubo{i}", (1.1, 0.12, 0.03), (x, 1.55, 2.57), tubo, bevel=0)
        area_light(f"luz_pas{i}", (x, 1.55, 2.5), (x, 1.55, 0), 70 if i != 1 else 14, 1.0, (0.8, 1.0, 0.82))

    return {
        "elisa": (-0.05, 0.42, 0.0),        # junto a la puerta (como en el video)
        "esquina": (0.6, 0.5, 0.0),
        "centro": (0.0, 0.0, 0.0),
        "pasillo": (-0.42, 1.45, 0.0),      # afuera, frente a la puerta
        "pasillo_lejos": (-3.0, 1.55, 0.0),
    }


SHOTS = {
    "cctv":    ((-0.72, -0.68, 2.32), (0.05, 0.75, 0.75), 15, None, 8.0, False),
    "botones": ((-0.05, 0.25, 1.3), (0.32, 0.74, 1.3), 38, (0.32, 0.74, 1.3), 2.8, False),
    "pasillo": ((0.0, 0.68, 1.45), (-3.5, 1.65, 1.2), 24, (-3.0, 1.6, 1.2), 5.6, False),
    "vacio":   ((-0.5, 2.15, 1.5), (-0.3, -0.2, 1.0), 22, (-0.3, 0.0, 1.0), 5.6, False),
}
