"""Calle de pueblo: fachadas, banqueta, faroles, letreros. Variantes: dia, tarde, noche."""
import random
from blender_kit import *


def build(variant="dia", sign="BANCO"):
    rnd = random.Random(7)
    if variant == "noche":
        world((0.01, 0.02, 0.08), (0.08, 0.07, 0.16), 1.0, ambient=0.25)
        sun("luna", (55, 0, -40), 0.6, (0.6, 0.7, 1.0))
        area_light("luz_letrero", (0.0, 1.5, 6.0), (0.0, 4.2, 4.0), 260, 1.5, (1.0, 0.8, 0.55))
        area_light("relleno_noche", (0.0, -8.0, 4.0), (0.0, 3.0, 2.0), 400, 6.0, (0.45, 0.55, 1.0))
    elif variant == "tarde":
        world((0.3, 0.3, 0.7), (1.0, 0.55, 0.3), 1.0, ambient=0.3)
        sun("sol", (76, 0, -60), 5.0, (1.0, 0.65, 0.38), 2)
    else:
        world((0.12, 0.38, 0.95), (0.62, 0.8, 1.0), 1.0, ambient=0.3)
        sun("sol", (50, 8, -35), 5.5, (1.0, 0.93, 0.8), 1.5)

    asphalt = mat("asfalto", (0.16, 0.16, 0.18), "asphalt", rough=0.85)
    side = mat("banqueta", (0.62, 0.6, 0.57), "tiles", rough=0.8, color2=(0.55, 0.53, 0.5), scale=1.0)
    curb = mat("cordon", (0.7, 0.68, 0.64), "concrete")
    plane("calle", (80, 14), (0, -4, 0), asphalt)
    box("banqueta", (80, 4.5, 0.18), (0, 2.25, 0.09), side, bevel=0.03)
    for i in range(-12, 13):  # líneas de la calle
        box(f"linea{i}", (1.6, 0.14, 0.005), (i * 3.2, -5.5, 0.003), mat("pintura", (0.95, 0.85, 0.3), rough=0.5), bevel=0)

    facades = [((0.75, 0.32, 0.2), "brick"), ((0.95, 0.75, 0.38), "concrete"), ((0.35, 0.62, 0.72), "concrete"),
               ((0.92, 0.5, 0.42), "concrete"), ((0.55, 0.28, 0.2), "brick"), ((0.62, 0.78, 0.48), "concrete")]
    x = -30
    idx = 0
    trim = mat("moldura", (0.95, 0.93, 0.88), "plain", 0.5)
    glass_c = (1.0, 0.55, 0.2) if variant == "noche" else (0.18, 0.3, 0.4)
    win = mat("ventana_noche" if variant == "noche" else "ventana", glass_c, "emit" if variant == "noche" else "plain",
              rough=0.08, emission=0.7 if variant == "noche" else 0)
    door_m = mat("puerta", (0.45, 0.22, 0.12), "planks", 0.5, scale=1.0, axis="y")
    while x < 30:
        w = rnd.choice([5.0, 6.0, 7.0])
        h = rnd.choice([5.5, 7.0, 8.5])
        col, kind = facades[idx % len(facades)]
        m = mat(f"fachada{idx}", col, kind, 0.85, scale=0.5 if kind == "brick" else 1.0, axis="y")
        cx = x + w / 2
        box(f"edif{idx}", (w, 6, h), (cx, 7.5, h / 2), m, bevel=0.02)
        box(f"cornisa{idx}", (w + 0.3, 0.5, 0.35), (cx, 4.4, h - 0.1), trim, bevel=0.04)
        # ventanas
        floors = int((h - 1.5) // 2.6)
        for f in range(1, floors + 1):
            for k in range(int(w // 2.2)):
                wx = x + 1.2 + k * 2.2 + (w - int(w // 2.2) * 2.2) / 2
                wz = 0.6 + f * 2.5
                if wz + 1.0 > h - 0.4:
                    continue
                box(f"marco{idx}_{f}_{k}", (1.3, 0.25, 1.6), (wx, 4.45, wz), trim, bevel=0.03)
                box(f"vidrio{idx}_{f}_{k}", (1.05, 0.25, 1.35), (wx, 4.40, wz), win, bevel=0.0)
        # puerta y escaparate en planta baja
        box(f"puerta{idx}", (1.3, 0.3, 2.4), (cx - w * 0.25, 4.45, 1.2 + 0.18), door_m, bevel=0.03)
        cyl(f"perilla{idx}", 0.05, 0.08, (cx - w * 0.25 + 0.45, 4.27, 1.3), mat("laton", (1, 0.8, 0.4), "metal", 0.3), rot=(90, 0, 0))
        box(f"escap{idx}", (w * 0.4, 0.25, 1.6), (cx + w * 0.2, 4.42, 1.4), win, bevel=0.0)
        box(f"escapm{idx}", (w * 0.4 + 0.2, 0.3, 1.8), (cx + w * 0.2, 4.47, 1.4), trim, bevel=0.03)
        # toldo
        if idx % 2 == 0:
            aw = mat(f"toldo{idx}", rnd.choice([(0.85, 0.2, 0.2), (0.2, 0.5, 0.35), (0.2, 0.35, 0.7)]), "stripes",
                     0.7, color2=(0.95, 0.95, 0.9), scale=1.0)
            box(f"toldo{idx}", (w * 0.5, 1.4, 0.08), (cx + w * 0.2, 3.7, 2.55), aw, rot=(-22, 0, 0), bevel=0.02)
        x += w + 0.15
        idx += 1

    # letrero principal
    box("letrero", (4.6, 0.25, 1.1), (0.0, 4.2, 4.0), mat("letrero", (0.15, 0.22, 0.35), "plain", 0.4), bevel=0.06)
    text3d("letrero_txt", sign, (0.0, 4.05, 4.0), 0.75, mat("dorado", (1, 0.75, 0.3), "gold"))

    # faroles
    poste = mat("poste", (0.12, 0.13, 0.15), "metal", 0.45)
    luz = mat("foco", (1.0, 0.85, 0.55), "emit", emission=8 if variant == "noche" else 1.5)
    for i, lx in enumerate((-9, 5, 19)):
        cyl(f"poste{i}", 0.07, 4.2, (lx, 1.0, 2.1), poste)
        box(f"farol{i}", (0.35, 0.35, 0.5), (lx, 1.0, 4.35), poste, bevel=0.05)
        sphere(f"foco{i}", 0.16, (lx, 1.0, 4.3), luz)
        if variant == "noche":
            point_light(f"luzfarol{i}", (lx, 0.9, 4.0), 250, (1.0, 0.75, 0.45), 0.2)

    # utilería
    crate = mat("caja", (0.72, 0.5, 0.3), "planks", 0.7, scale=1.0)
    box("caja1", (0.8, 0.8, 0.8), (-4.2, 3.4, 0.58), crate, rot=(0, 0, 8), bevel=0.03)
    box("caja2", (0.6, 0.6, 0.6), (-4.0, 3.5, 1.28), crate, rot=(0, 0, -12), bevel=0.03)
    cyl("barril", 0.38, 1.0, (8.5, 3.6, 0.68), mat("barril", (0.5, 0.3, 0.18), "wood", 0.6))
    cyl("bote", 0.3, 0.8, (11.2, 3.4, 0.58), mat("bote", (0.25, 0.45, 0.3), "metal", 0.5))
    # banca
    bench = mat("banca", (0.55, 0.32, 0.2), "wood", 0.6)
    box("banca_a", (2.0, 0.5, 0.08), (13.5, 3.2, 0.62), bench)
    box("banca_b", (2.0, 0.08, 0.5), (13.5, 3.45, 0.95), bench)
    for sx in (-0.85, 0.85):
        box(f"banca_p{sx}", (0.08, 0.5, 0.45), (13.5 + sx, 3.2, 0.4), poste)
    # árboles bajos (macetas)
    leaf = mat("hojas", (0.25, 0.55, 0.22), "noise", 0.8, color2=(0.12, 0.35, 0.12))
    for i, tx in enumerate((-15, 2.5, 16)):
        cyl(f"maceta{i}", 0.35, 0.6, (tx, 3.6, 0.48), mat("barro", (0.7, 0.35, 0.22), "plain", 0.8))
        sphere(f"arbusto{i}", 0.6, (tx, 3.6, 1.2), leaf, scale=(1, 1, 1.2))

    # primer plano: un poste de buzón cercano (capa FG)
    fgc = fg_collection()
    cyl("buzon_poste", 0.06, 1.0, (-2.6, -6.2, 0.5), poste, collection=fgc)
    box("buzon", (0.45, 0.6, 0.45), (-2.6, -6.2, 1.2), mat("buzon", (0.2, 0.35, 0.8), "plain", 0.4), bevel=0.08, collection=fgc)

    return {
        "centro": (0.0, 2.6, 0.18), "izq": (-2.5, 2.4, 0.18), "der": (2.5, 2.4, 0.18),
        "lejos_izq": (-9.0, 2.6, 0.18), "lejos_der": (9.0, 2.6, 0.18),
        "puerta": (-1.5, 3.6, 0.18), "calle": (0.0, -1.5, 0.0), "calle_izq": (-3, -2.5, 0.0),
        "calle_der": (3, -2.5, 0.0), "banca": (13.5, 2.6, 0.18),
    }


SHOTS = {
    # nombre: (cam_loc, target, lens, dof_target, fstop, usar_fg)
    "general":   ((0.0, -8.5, 1.6), (0.0, 3.0, 2.9), 26, (0, 2.5, 1), 8.0, False),
    "lejano":    ((0.0, -14.0, 2.2), (0.0, 3.0, 2.6), 24, (0, 2.5, 1), 8.0, False),
    "medio":     ((0.0, -5.5, 1.5), (0.0, 3.0, 1.6), 30, (0, 2.5, 1), 4.0, False),
    "lateral":   ((-11.0, -3.0, 1.6), (0.0, 3.0, 1.7), 32, (0, 2.5, 1), 4.0, False),
    "picado":    ((2.0, -7.0, 9.0), (0.0, 2.5, 0.0), 26, (0, 2.5, 0), 8.0, False),
    "contrapicado": ((0.5, -2.5, 0.35), (0.0, 3.5, 3.2), 18, (0, 2.6, 1), 5.6, False),
    "letrero":   ((0.0, -1.5, 3.0), (0.0, 4.2, 4.0), 40, (0, 4.1, 4.0), 2.8, False),
    "con_buzon": ((-3.4, -9.5, 1.4), (0.5, 3.0, 1.5), 28, (0, 2.5, 1), 4.0, True),
}
