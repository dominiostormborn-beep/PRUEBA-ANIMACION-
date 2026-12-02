"""Baño de hotel viejo (terror): tina con regadera, lavabo con grifo, vaso de agua turbia, fluorescente verdoso.

El agua que CAE se dibuja en 2D (engine/water.py) sobre las marcas: regadera, grifo, desague, vaso.
"""
from blender_kit import *

TURBIA = (0.06, 0.07, 0.035)


def build(variant="noche"):
    world((0.01, 0.012, 0.01), (0.02, 0.022, 0.02), 0.2, ambient=0.025)
    azulejo = mat("azulejo_b", (0.55, 0.62, 0.5), "tiles", 0.3, color2=(0.46, 0.52, 0.42), scale=2.2, axis="y")
    azulejo2 = mat("azulejo_b2", (0.55, 0.62, 0.5), "tiles", 0.3, color2=(0.46, 0.52, 0.42), scale=2.2, axis="x")
    piso = mat("piso_b", (0.3, 0.3, 0.28), "tiles", 0.45, color2=(0.08, 0.08, 0.08), scale=5)
    esmalte = mat("esmalte", (0.62, 0.64, 0.58), "noise", 0.25, color2=(0.45, 0.46, 0.38), scale=1.5)
    cromo = mat("cromo", (0.7, 0.72, 0.72), "metal", 0.18)
    agua = mat("agua_turbia", TURBIA, "liquid")

    plane("piso", (2.6, 2.9), (0, -0.15, 0), piso)
    box("techo", (2.6, 2.9, 0.05), (0, -0.15, 2.52), mat("techo_b", (0.4, 0.42, 0.38)), bevel=0)
    box("muro_fondo", (2.6, 0.1, 2.5), (0, 1.25, 1.25), azulejo, bevel=0)
    box("muro_izq", (0.1, 2.9, 2.5), (-1.25, -0.15, 1.25), azulejo2, bevel=0)
    box("muro_der", (0.1, 2.9, 2.5), (1.25, -0.15, 1.25), azulejo2, bevel=0)
    box("muro_frente", (2.6, 0.1, 2.5), (0, -1.6, 1.25), azulejo, bevel=0)

    # --- tina con regadera (fondo izquierdo)
    box("tina_ext", (1.1, 0.72, 0.55), (-0.66, 0.84, 0.275), esmalte, bevel=0.06)
    box("tina_hueco", (0.96, 0.58, 0.1), (-0.66, 0.84, 0.52), mat("tina_int", (0.25, 0.26, 0.2), "noise", 0.3), bevel=0.03)
    box("tina_agua", (0.94, 0.56, 0.01), (-0.66, 0.84, 0.5), agua, bevel=0)
    cyl("regadera_brazo", 0.016, 0.3, (-0.66, 1.06, 2.02), cromo, rot=(70, 0, 0), bevel=0)
    cyl("regadera_cabeza", 0.075, 0.07, (-0.66, 0.92, 1.95), cromo, rot=(-25, 0, 0), r2=0.03, bevel=0.005)
    cyl("llave_tina", 0.02, 0.12, (-0.66, 1.15, 0.95), cromo, rot=(90, 0, 0))
    cyl("barra_cortina", 0.012, 1.15, (-0.66, 0.48, 2.1), cromo, rot=(0, 90, 0))
    cortina = mat("cortina_b", (0.55, 0.52, 0.4), "fabric", 0.8, color2=(0.35, 0.33, 0.25))
    for i in range(5):
        box(f"cortina{i}", (0.12, 0.03, 1.55), (-0.25 - i * 0.1, 0.48 + (0.03 if i % 2 else -0.01), 1.32), cortina, bevel=0.01)

    # --- lavabo (muro derecho) con grifo y espejo
    cyl("pedestal", 0.1, 0.78, (0.98, 0.35, 0.39), esmalte, r2=0.07)
    box("lavabo", (0.4, 0.55, 0.16), (1.0, 0.35, 0.83), esmalte, bevel=0.05)
    box("lavabo_hueco", (0.3, 0.42, 0.04), (0.98, 0.35, 0.9), mat("lav_int", (0.3, 0.3, 0.25), "noise", 0.3), bevel=0.02)
    box("lavabo_agua", (0.29, 0.4, 0.005), (0.98, 0.35, 0.885), agua, bevel=0)
    cyl("desague", 0.025, 0.004, (0.98, 0.35, 0.884), cromo, segs=16, bevel=0)
    cyl("grifo_base", 0.025, 0.12, (1.15, 0.35, 0.97), cromo)
    cyl("grifo_tubo", 0.018, 0.17, (1.075, 0.35, 1.03), cromo, rot=(0, 90, 0), bevel=0.004)
    cyl("grifo_boca", 0.02, 0.04, (0.995, 0.35, 1.015), cromo, bevel=0.003)
    for k, dy in enumerate((-0.12, 0.12)):
        cyl(f"manija{k}", 0.02, 0.06, (1.15, 0.35 + dy, 0.94), cromo)
        box(f"manija_cruz{k}", (0.07, 0.015, 0.015), (1.15, 0.35 + dy, 0.975), cromo, bevel=0.003)
    box("espejo_marco", (0.03, 0.6, 0.75), (1.2, 0.35, 1.55), cromo, bevel=0.01)
    box("espejo", (0.02, 0.54, 0.69), (1.19, 0.35, 1.55), mat("espejo", (0.1, 0.11, 0.1), "metal", 0.08), bevel=0)
    # vaso con agua turbia + cepillo
    vidrio = mat("vidrio", (0.85, 0.9, 0.85), "glass")
    cyl("vaso", 0.036, 0.12, (1.0, 0.06, 0.97), vidrio, segs=32, bevel=0.002)
    cyl("vaso_agua", 0.031, 0.075, (1.0, 0.06, 0.95), agua, segs=32, bevel=0)
    cyl("cepillo", 0.006, 0.18, (0.995, 0.66, 1.0), mat("cepillo", (0.2, 0.4, 0.45), "plain", 0.4), rot=(18, 0, 0), bevel=0)
    cyl("taza_cepillo", 0.03, 0.09, (1.0, 0.64, 0.955), mat("taza_c", (0.4, 0.42, 0.36), "plain", 0.3))
    # --- luz: fluorescente verdosa + frío de relleno
    box("fluorescente", (0.7, 0.06, 0.04), (0.1, 0.0, 2.48), mat("tubo_b", (0.8, 1.0, 0.75), "emit", emission=4), bevel=0)
    area_light("luz_tubo", (0.1, 0.0, 2.4), (0.1, 0.2, 0), 32, 0.7, (0.78, 1.0, 0.72))
    area_light("relleno_azul", (-0.3, -1.4, 1.8), (0.3, 0.6, 0.9), 10, 1.5, (0.45, 0.55, 0.95))
    return {
        # marcas "_e": 10 cm al lado (escala real en px/m para el agua 2D)
        "regadera_e": (-0.56, 0.9, 1.9), "grifo_e": (0.995, 0.45, 0.993), "desague_e": (0.98, 0.45, 0.886),
        "vaso_e": (1.0, 0.16, 0.99),
        "regadera": (-0.66, 0.9, 1.9),
        "grifo": (0.995, 0.35, 0.993),       # boca del grifo
        "desague": (0.98, 0.35, 0.886),
        "vaso": (1.0, 0.06, 0.99),          # superficie del agua del vaso
        "tina": (-0.66, 0.84, 0.5),
    }


SHOTS = {
    "ducha":   ((-0.85, 0.3, 1.15), (-0.66, 0.95, 1.75), 24, (-0.66, 0.92, 1.9), 4.0, False),
    "lavabo":  ((0.35, 0.05, 1.45), (1.0, 0.38, 0.92), 30, (1.0, 0.35, 0.95), 4.0, False),
    "vaso":    ((0.72, -0.2, 1.08), (1.0, 0.06, 0.98), 55, (1.0, 0.06, 0.98), 2.0, False),
    "grifo":   ((0.76, 0.22, 1.04), (0.995, 0.35, 0.97), 50, (0.995, 0.35, 1.01), 6.0, False),
    "desague": ((0.96, 0.33, 1.45), (0.98, 0.35, 0.88), 32, (0.98, 0.35, 0.89), 5.6, False),
}
