"""Recámara de noche (terror): cama, armario entreabierto, puerta con luz por debajo, reloj 3:00, ventana con luna."""
import random
from blender_kit import *


def build(variant="noche", hora="3:00"):
    rnd = random.Random(11)
    world((0.02, 0.03, 0.07), (0.04, 0.05, 0.09), 0.3, ambient=0.03)

    floor = mat("duela", (0.32, 0.2, 0.12), "planks", 0.5, color2=(0.2, 0.11, 0.06), scale=1.3)
    wall = mat("papel_tapiz", (0.36, 0.4, 0.45), "stripes", 0.9, color2=(0.3, 0.33, 0.38), scale=1.2, axis="y")
    wall2 = mat("papel_tapiz2", (0.36, 0.4, 0.45), "stripes", 0.9, color2=(0.3, 0.33, 0.38), scale=1.2, axis="x")
    trim = mat("moldura", (0.75, 0.72, 0.66), "plain", 0.5)
    plane("piso", (10, 10), (0, 0, 0), floor)
    plane("techo", (10, 10), (0, 0, 2.8), mat("techo", (0.6, 0.6, 0.62)), rot=(180, 0, 0))
    box("muro_fondo", (10, 0.2, 2.8), (0, 3.1, 1.4), wall, bevel=0)
    box("muro_izq", (0.2, 10, 2.8), (-3.2, 0, 1.4), wall2, bevel=0)
    box("muro_der", (0.2, 10, 2.8), (3.2, 0, 1.4), wall2, bevel=0)
    box("rodapie", (10, 0.06, 0.12), (0, 2.98, 0.06), trim, bevel=0.01)
    box("rodapie_i", (0.06, 10, 0.12), (-3.08, 0, 0.06), trim, bevel=0.01)

    # --- ventana (muro izquierdo) con luz de luna
    box("ventana_marco", (0.22, 1.3, 1.4), (-3.1, -1.2, 1.6), trim, bevel=0.03)
    box("ventana_noche", (0.1, 1.1, 1.2), (-3.04, -1.2, 1.6), mat("noche_v", (0.12, 0.2, 0.45), "emit", emission=1.2), bevel=0)
    sphere("luna", 0.12, (-3.0, -0.95, 1.95), mat("luna", (0.85, 0.9, 1.0), "emit", emission=6))
    box("ventana_cruz1", (0.1, 0.06, 1.2), (-2.99, -1.2, 1.6), trim, bevel=0.01)
    box("ventana_cruz2", (0.1, 1.1, 0.06), (-2.99, -1.2, 1.6), trim, bevel=0.01)
    cortina = mat("cortina", (0.35, 0.12, 0.14), "fabric", 0.9)
    box("cortina_a", (0.12, 0.35, 1.9), (-2.95, -2.05, 1.65), cortina, bevel=0.05)
    box("cortina_b", (0.12, 0.35, 1.9), (-2.95, -0.35, 1.65), cortina, bevel=0.05)
    area_light("luz_luna", (-4.2, -1.2, 2.2), (0.0, 1.8, 0.3), 900, 1.1, (0.55, 0.68, 1.0))
    area_light("relleno_frio", (1.5, -4.5, 2.2), (0, 2, 1), 70, 4.0, (0.45, 0.55, 0.9))

    # --- cama (cabecera contra el muro del fondo)
    wood = mat("madera_osc", (0.25, 0.13, 0.07), "wood", 0.45, color2=(0.15, 0.07, 0.03), scale=1.5)
    bx, by = -0.4, 2.0
    box("cabecera", (1.6, 0.1, 1.15), (bx, 3.0, 0.58), wood, bevel=0.03)
    box("cama_base", (1.55, 2.1, 0.35), (bx, by, 0.25), wood, bevel=0.02)
    box("piecera", (1.6, 0.08, 0.6), (bx, by - 1.05, 0.3), wood, bevel=0.03)
    box("colchon", (1.45, 2.0, 0.22), (bx, by, 0.52), mat("sabana", (0.75, 0.75, 0.78), "fabric", 0.9), bevel=0.06)
    sphere("almohada", 0.32, (bx, 2.72, 0.72), mat("almohada", (0.8, 0.8, 0.84), "fabric", 0.9), scale=(1.8, 0.8, 0.45))
    fgc = fg_collection()
    manta = mat("manta", (0.2, 0.25, 0.42), "fabric", 0.95, color2=(0.12, 0.15, 0.28))
    # cobija (va DELANTE del personaje: le tapa las piernas)
    box("cobija", (1.6, 1.55, 0.14), (bx, 1.6, 0.66), manta, bevel=0.06)
    sphere("cobija_bulto", 0.5, (bx, 1.98, 0.6), manta, scale=(1.35, 0.6, 0.7))

    # --- buró con reloj
    box("buro", (0.55, 0.45, 0.6), (0.85, 2.75, 0.3), wood, bevel=0.02)
    box("buro_cajon", (0.45, 0.02, 0.18), (0.85, 2.52, 0.4), mat("buro_c", (0.3, 0.16, 0.09), "wood", 0.5), bevel=0.01)
    box("reloj", (0.3, 0.14, 0.16), (0.85, 2.72, 0.68), mat("reloj_c", (0.08, 0.08, 0.09), "plain", 0.3), bevel=0.03)
    text3d("reloj_hora", hora, (0.85, 2.645, 0.68), 0.1, mat("digitos", (1.0, 0.1, 0.08), "emit", emission=12), extrude=0.003)
    point_light("brillo_reloj", (0.85, 2.5, 0.7), 1.5, (1.0, 0.15, 0.1), 0.05)
    cyl("lampara_base", 0.08, 0.25, (0.7, 2.85, 0.73), mat("ceramica", (0.6, 0.55, 0.5)))
    cyl("lampara_pantalla", 0.15, 0.2, (0.7, 2.85, 0.95), mat("pantalla", (0.5, 0.45, 0.35), "fabric"), r2=0.1, bevel=0)

    # --- armario (contra el muro izquierdo, mirando hacia la cama) con puerta entreabierta
    import math as _m
    wm = mat("armario", (0.3, 0.17, 0.1), "wood", 0.5, color2=(0.18, 0.09, 0.05), scale=1.2, axis="x")
    ax, ay = -2.75, 1.9          # centro; frente en x = -2.45
    fx = ax + 0.3
    box("arm_lado_a", (0.6, 0.05, 2.1), (ax, ay - 0.6, 1.05), wm, bevel=0.01)
    box("arm_lado_b", (0.6, 0.05, 2.1), (ax, ay + 0.6, 1.05), wm, bevel=0.01)
    box("arm_techo", (0.62, 1.25, 0.08), (ax, ay, 2.12), wm, bevel=0.02)
    box("arm_piso", (0.6, 1.2, 0.06), (ax, ay, 0.05), wm, bevel=0.01)
    box("arm_fondo", (0.04, 1.2, 2.1), (ax - 0.29, ay, 1.05), mat("negro_total", (0.004, 0.004, 0.006)), bevel=0)
    box("arm_puerta_b", (0.04, 0.6, 2.0), (fx + 0.02, ay + 0.3, 1.06), wm, bevel=0.015)
    # puerta entreabierta: bisagra en (fx, ay-0.6), gira hacia fuera (+x)
    pa = box("arm_puerta_a", (0.04, 0.6, 2.0), (0, 0, 1.06), wm, bevel=0.015)
    ang = _m.radians(-30)
    hx, hy = fx + 0.02, ay - 0.6
    pa.location = (hx - 0.3 * _m.sin(ang), hy + 0.3 * _m.cos(ang), 1.06)
    pa.rotation_euler = (0, 0, ang)
    brass = mat("laton", (0.8, 0.6, 0.3), "metal", 0.35)
    sphere("jaladera", 0.03, (fx + 0.06, ay + 0.05, 1.1), brass)
    for i in range(4):
        box(f"ropa{i}", (0.45, 0.08, 0.9), (ax - 0.02, ay - 0.4 + i * 0.25, 1.45),
            mat(f"ropa{i}", [(0.2, 0.2, 0.25), (0.3, 0.1, 0.1), (0.15, 0.2, 0.15), (0.25, 0.22, 0.2)][i], "fabric"), bevel=0.03)
    area_light("luz_armario", (-1.0, 0.2, 2.5), (ax + 0.3, ay, 1.0), 90, 1.5, (0.5, 0.6, 1.0))

    # --- puerta del cuarto (muro derecho del fondo) con luz del pasillo por debajo
    door_m = mat("puerta", (0.42, 0.3, 0.22), "wood", 0.55, scale=1.0)
    dxp = 2.2
    box("marco_puerta", (1.1, 0.12, 2.25), (dxp, 3.0, 1.12), trim, bevel=0.02)
    box("puerta", (0.9, 0.06, 2.05), (dxp, 2.93, 1.06), door_m, bevel=0.02)
    for k in range(2):
        box(f"panel{k}", (0.6, 0.02, 0.7), (dxp, 2.895, 0.6 + k * 0.95), mat("panel", (0.36, 0.25, 0.18), "wood", 0.6), bevel=0.02)
    sphere("perilla", 0.045, (dxp - 0.32, 2.88, 1.0), brass)
    box("luz_pasillo", (0.86, 0.05, 0.03), (dxp, 2.96, 0.017), mat("rendija", (1.0, 0.75, 0.45), "emit", emission=25), bevel=0)
    area_light("luz_rendija", (dxp, 2.8, 0.05), (dxp, 1.5, 0.0), 25, 0.8, (1.0, 0.7, 0.4))

    # --- detalles
    box("tapete", (1.8, 1.2, 0.01), (0.3, 0.3, 0.006), mat("tapete", (0.3, 0.12, 0.12), "stripes", 0.95, color2=(0.18, 0.08, 0.08), scale=0.8), bevel=0)
    box("cuadro", (0.6, 0.04, 0.8), (1.2, 3.0, 1.75), mat("marco", (0.3, 0.22, 0.12), "wood"), bevel=0.02)
    box("cuadro_l", (0.48, 0.04, 0.66), (1.2, 2.985, 1.75), mat("retrato", (0.25, 0.25, 0.22), "noise", 0.9, color2=(0.1, 0.1, 0.1), axis="y"), bevel=0)
    cyl("silla_asiento", 0.25, 0.05, (2.4, 0.6, 0.45), wood)
    for k, (sx, sy) in enumerate(((-0.15, -0.15), (0.15, -0.15), (-0.15, 0.15), (0.15, 0.15))):
        cyl(f"silla_pata{k}", 0.02, 0.45, (2.4 + sx, 0.6 + sy, 0.22), wood, bevel=0)
    box("silla_resp", (0.45, 0.05, 0.55), (2.4, 0.83, 0.75), wood, bevel=0.02)
    box("ropa_silla", (0.5, 0.35, 0.12), (2.4, 0.6, 0.53), mat("sueter", (0.4, 0.38, 0.3), "fabric"), rot=(0, 8, 15), bevel=0.05)
    sphere("pelota", 0.11, (1.6, -0.4, 0.11), mat("pelota", (0.6, 0.15, 0.12), "plain", 0.6))

    return {
        "cama": (bx, 2.4, -0.12),            # Lucas sentado en la cama: cadera al nivel del colchón
        "armario": (-2.72, 1.55, 0.06),      # dentro del armario, detrás de la rendija
        "armario_frente": (-1.9, 1.4, 0.0),
        "puerta": (dxp, 2.4, 0.0),
        "centro": (0.4, 0.6, 0.0),
    }


COBIJA = ("cobija", "colchon", "cama_base", "piecera")
ARMARIO = ("arm_puerta", "arm_lado", "arm_techo", "jaladera")
SHOTS = {
    "general":    ((2.6, -3.6, 1.55), (-0.9, 1.9, 0.9), 20, (-0.4, 2.0, 0.8), 5.6, False, COBIJA + ARMARIO),
    "cama":       ((-0.4, -1.2, 1.35), (-0.4, 2.5, 1.0), 30, (-0.4, 2.3, 1.1), 2.8, False, COBIJA),
    "puerta":     ((1.5, 0.6, 1.0), (2.2, 2.9, 0.75), 30, (2.2, 2.9, 0.8), 2.0, False),
    "reloj":      ((0.85, 1.85, 0.82), (0.85, 2.7, 0.68), 45, (0.85, 2.65, 0.68), 1.4, False),
    "armario":    ((-0.7, 2.75, 1.25), (-2.45, 1.65, 1.1), 30, (-2.45, 1.65, 1.1), 2.2, False, ARMARIO),
    "desde_armario": ((-2.55, 1.62, 1.25), (-0.4, 2.85, 0.95), 22, (-0.4, 2.3, 1.0), 11.0, False, ARMARIO + COBIJA),
}
