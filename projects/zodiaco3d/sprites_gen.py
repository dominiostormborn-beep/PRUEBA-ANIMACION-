"""Personajes 2D del Zodiaco 3D (billboards). Genera projects/zodiaco3d/sprites/<nombre>/NNNN.png + meta.json.

  python3 projects/zodiaco3d/sprites_gen.py [nombre ...]

- Personajes con cara (policía, periodista, testigos, dibujante, aficionados): engine/character.py vía engine3d/sprites.py.
- Víctimas reales: siempre de espaldas, sin rostro.
- El Zodiaco: siempre silueta o encapuchado (capucha de verdugo de copa cuadrada con el círculo cruzado blanco en el pecho).
Los cuadros se numeran con el índice global del video (round(t*fps)); sin luz de contorno pintada: la pone la escena 3D.
"""
import json
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "engine"))
import numpy as np  # noqa: E402
import skia  # noqa: E402
import illus as IL  # noqa: E402
from escena25d import halo  # noqa: E402

FPS = 30
CW, CH, FOOT = 640, 1152, 1110
OUT = os.path.join(HERE, "sprites")
SPEC = os.path.join(HERE, "sprites_spec")
PIEL = [0xFFF0C8A8, 0xFFE2B08A, 0xFFC8905E, 0xFFA8704A]

# ------------------------------------------------------------------ personajes del motor 2D (con cara o silueta)
SIL = dict(silhouette=True, eyes="ninguno", rim=0)
CHARS = {
    "policia": (33.3, 3.4, dict(color=PIEL[1], hat="gorra:4A3A26", hair="corto_h:#3A2A1A", body_color=0xFFB89A68,
                                legs_color=0xFF4A3A28, neckwear="corbata:negro", seed=21),
                [[33.3, 34.9, "pose", {"name": "hold", "extra": {"look_x": 0.3, "look_y": 0.7}}],
                 [34.9, 36.7, "pose", {"name": "hold", "extra": {"look_x": -0.7, "look_y": 0.1}}]], -1),
    "joven_herido": (34.8, 1.9, dict(color=PIEL[0], hair="corto_h:#2A1A10", body_color=0xFF6A8AB0, legs_color=0xFF3A3A48,
                                     espalda=True, seed=31),
                     [[34.8, 36.7, "talk", {"gesture": 0.8}]], 1),
    "periodista_a": (18.2, 5.7, dict(color=PIEL[0], hair="corto_h:#5A3E28", glasses="redondas", body_color=0xFFE8E2D2,
                                     neckwear="corbata:negro", legs_color=0xFF2E2E36, seed=11),
                     [[18.2, 20.36, "pose", {"name": "hold", "extra": {"look_x": 0.5, "look_y": 0.6}}],
                      [20.36, 23.9, "pose", {"name": "hold", "extra": {"look_x": 0.2, "look_y": 0.8, "brow": 0.5}}]], 1),
    "periodista_b": (44.0, 4.8, dict(color=PIEL[0], hair="corto_h:#5A3E28", glasses="redondas", body_color=0xFFE8E2D2,
                                     neckwear="corbata:negro", legs_color=0xFF2E2E36, seed=11),
                     [[44.0, 45.62, "pose", {"name": "hold", "extra": {"look_x": 0.4, "look_y": 0.6}}],
                      [45.62, 48.8, "pose", {"name": "surprise", "fade": 0.2, "extra": {"look_x": 0.3, "look_y": 0.8}}]], 1),
    "teen1": (48.6, 1.8, dict(color=PIEL[0], hair="largo:#5A3A20", body_color=0xFF8A5AB0, legs_color=0xFF2E3A5A, seed=41),
              [[48.6, 50.4, "pose", {"name": "surprise", "extra": {"look_x": 0.8, "look_y": 0.4}}]], 1),
    "teen2": (48.6, 1.8, dict(color=PIEL[2], hair="corto_h:#1E140C", body_color=0xFF4A7A5A, legs_color=0xFF2E2E36, seed=42),
              [[48.6, 50.4, "pose", {"name": "point", "extra": {"look_x": 0.9, "look_y": 0.4, "mouth": "o"}}]], 1),
    "teen3": (48.6, 1.8, dict(color=PIEL[1], hair="corto_h:#C89A5A", body_color=0xFFB86A3A, legs_color=0xFF3A3A48,
                              glasses="redondas", seed=43),
              [[48.6, 50.4, "pose", {"name": "asomarse", "extra": {"look_x": 0.9, "look_y": 0.4}}]], 1),
    "dibujante": (50.2, 1.8, dict(color=PIEL[1], hair="corto_h:#8A8680", glasses="redondas", body_color=0xFFE8E4D8,
                                  neckwear="corbata:negro", legs_color=0xFF3A3A40, seed=51),
                  [[50.2, 52.0, "pose", {"name": "hold", "extra": {"look_x": 0.6, "look_y": 0.7}}]], 1),
    "aficionado1": (61.8, 2.2, dict(color=PIEL[0], hair="corto_h:#6A4A2A", glasses="redondas", body_color=0xFF3A5A8A,
                                    legs_color=0xFF2A2A30, seed=61),
                    [[61.8, 64.0, "pose", {"name": "point", "extra": {"look_x": 0.9, "look_y": 0.1}}]], 1),
    "aficionado2": (61.8, 2.2, dict(color=PIEL[2], hair="corto_h:#1A1410", body_color=0xFF5A5A62, legs_color=0xFF2A2A30,
                                    seed=62),
                    [[61.8, 64.0, "pose", {"name": "surprise", "extra": {"look_x": 0.9, "look_y": 0.2}}]], 1),
    "zod_taxi": (38.0, 2.2, dict(SIL, garment="abrigo:101218", hat="fedora:0A0B10", espalda=True, seed=9),
                 [[38.0, 40.2, "walk", {}]], 1),
    "zod_niebla": (51.8, 2.2, dict(SIL, garment="abrigo:101218", hat="fedora:0A0B10", espalda=True, seed=9),
                   [[51.8, 54.0, "walk", {}]], 1),
    "zod_espalda": (68.4, 1.6, dict(SIL, garment="abrigo:101218", hair="corto_h:#000000", espalda=True, seed=9),
                    [[68.4, 70.0, "pose", {"name": "neutral"}]], 1),
}


def gen_char(name):
    t0, dur, cast, actions, facing = CHARS[name]
    os.makedirs(SPEC, exist_ok=True)
    spec = dict(name=name, facing=facing, scale=1.0, cast=cast, actions=actions)
    p = os.path.join(SPEC, name + ".json")
    json.dump(spec, open(p, "w"), indent=1)
    subprocess.run([sys.executable, os.path.join(ROOT, "engine3d", "sprites.py"), os.path.join(OUT, name), "--spec", p,
                    "--fps", str(FPS), "--t0", str(t0), "--dur", str(dur)], check=True)


# ------------------------------------------------------------------ figuras dibujadas a mano
def simbolo(c, x, y, r, col, w):
    p = IL.S(col, w, 1.0)
    c.drawCircle(x, y, r, p)
    c.drawLine(x, y - r * 1.25, x, y + r * 1.25, p)
    c.drawLine(x - r * 1.25, y, x + r * 1.25, y, p)


def encapuchado(c, tl):
    """Capucha negra de verdugo de copa cuadrada, rendijas para los ojos y peto con el círculo cruzado blanco."""
    c.save(); c.translate(CW / 2, FOOT + math.sin(tl * 1.4) * 2); c.scale(1.0, 1.0)
    dark, dark2 = 0xFF0B0C11, 0xFF1A1C24
    body = skia.Path()
    for sx in (-1, 1):
        body.addRoundRect(skia.Rect.MakeXYWH(sx * 58 - 46, -440, 92, 440), 30, 30)
    torso = skia.Path(); torso.moveTo(-150, -800); torso.cubicTo(-170, -650, -150, -520, -125, -400)
    torso.lineTo(125, -400); torso.cubicTo(150, -520, 170, -650, 150, -800); torso.close()
    body.addPath(torso)
    for sx in (-1, 1):
        sw = math.sin(tl * 1.1 + sx) * 6
        arm = skia.Path(); arm.moveTo(sx * 140, -790); arm.cubicTo(sx * 200, -700, sx * 205 + sw, -560, sx * 190 + sw, -440)
        arm.lineTo(sx * 150 + sw, -440); arm.cubicTo(sx * 160, -560, sx * 150, -680, sx * 110, -770); arm.close()
        body.addPath(arm)
        body.addCircle(sx * 172 + sw, -428, 30)
    hood = skia.Path()
    hood.moveTo(-88, -1060); hood.lineTo(88, -1060); hood.lineTo(96, -860)
    hood.cubicTo(140, -840, 165, -800, 160, -760); hood.lineTo(150, -600); hood.quadTo(0, -560, -150, -600)
    hood.lineTo(-160, -760); hood.cubicTo(-165, -800, -140, -840, -96, -860); hood.close()
    c.drawPath(body, IL.P(dark))
    c.drawPath(hood, IL.lin(-90, 0, 90, 0, [dark2, dark, dark2]))
    c.drawPath(hood, IL.S(0xFF000000, 5))
    c.drawLine(-80, -1050, 80, -1050, IL.S(0xFF34384A, 4, 0.8))
    for sx in (-1, 1):
        c.drawLine(sx * 86, -1056, sx * 92, -880, IL.S(0xFF34384A, 3, 0.6))
        sl = skia.Path(); sl.moveTo(sx * 18, -960); sl.lineTo(sx * 70, -964); sl.lineTo(sx * 66, -944)
        sl.lineTo(sx * 20, -942); sl.close()
        c.drawPath(sl, IL.P(0xFF000000)); c.drawPath(sl, IL.S(0xFF3A3E4A, 2, 0.6))
    simbolo(c, 0, -690, 62, 0xFFF4F2EA, 11)
    c.restore()


def sentado_espalda(c, pelo, ropa, largo):
    """Joven sentado visto de espaldas (víctima real: sin rostro)."""
    INK = 0xFF1C1830
    c.save(); c.translate(CW / 2, FOOT); c.scale(2.0, 2.0)
    t = skia.Path(); t.moveTo(-130, 0); t.cubicTo(-140, -120, -120, -230, -70, -260); t.lineTo(70, -260)
    t.cubicTo(120, -230, 140, -120, 130, 0); t.close()
    c.drawPath(t, IL.lin(-130, 0, 130, 0, [IL.mix(ropa, 0xFFFFFFFF, 0.15), IL.mix(ropa, 0xFF000000, 0.35)]))
    c.drawPath(t, IL.S(INK, 5))
    c.drawRect(skia.Rect.MakeXYWH(-24, -290, 48, 40), IL.P(0xFFD8B090)); c.drawRect(skia.Rect.MakeXYWH(-24, -290, 48, 40), IL.S(INK, 4))
    h = skia.Path(); h.addOval(skia.Rect.MakeXYWH(-80, -440, 160, 180))
    if largo:
        h.addRoundRect(skia.Rect.MakeXYWH(-86, -400, 172, 230), 60, 60)
    c.drawPath(h, IL.lin(0, -440, 0, -170, [IL.mix(pelo, 0xFFFFFFFF, 0.15), pelo]))
    c.drawPath(h, IL.S(INK, 5))
    c.restore()


BUSTO_Y, BUSTO_S = 200, 0.42                         # cabeza (coordenadas locales) -> lienzo; muelle.html usa los mismos valores


def busto(c, tl, k):
    """El Zodiaco de cuerpo entero, de espaldas y en sombra total (sin sombrero, como el retrato de 1969);
    k 0..1 gira la cabeza: asoma el perfil y la patilla de los lentes (el destello es una luz 3D del set)."""
    giro, lentes = 0.55 * k, max(0.0, (k - 0.35) / 0.65)
    c.save(); c.translate(CW / 2, BUSTO_Y); c.scale(BUSTO_S, BUSTO_S)
    ink = IL.P(0xFF07080C)
    body = skia.Path()                               # abrigo largo, con cintura, hasta las pantorrillas
    body.moveTo(-262, 1900); body.cubicTo(-250, 1400, -195, 1100, -200, 900); body.cubicTo(-205, 650, -250, 420, -240, 330)
    body.cubicTo(-235, 250, -200, 225, -120, 215); body.lineTo(-70, 150); body.lineTo(70, 150); body.lineTo(120, 215)
    body.cubicTo(200, 225, 235, 250, 240, 330); body.cubicTo(250, 420, 205, 650, 200, 900); body.cubicTo(195, 1100, 250, 1400, 262, 1900); body.close()
    for sx in (-1, 1):                               # brazos caídos, separados del torso a la altura de la cintura
        arm = skia.Path()
        arm.moveTo(sx * 150, 225); arm.cubicTo(sx * 300, 235, sx * 318, 330, sx * 312, 480); arm.lineTo(sx * 300, 1130)
        arm.cubicTo(sx * 298, 1185, sx * 232, 1190, sx * 228, 1130); arm.lineTo(sx * 222, 520); arm.close()
        c.drawPath(arm, ink)
    head = skia.Path(); head.addOval(skia.Rect.MakeXYWH(-115 + giro * 20, -150, 230, 300))
    ear = skia.Path(); ear.addOval(skia.Rect.MakeXYWH(-130 + giro * 30, -30, 40, 80))
    for pth in (body, head, ear):
        c.drawPath(pth, ink)
    for sx in (-1, 1):                               # piernas y zapatos
        c.drawRect(skia.Rect.MakeXYWH(sx * 95 - 38, 1880, 76, 260), ink)
        c.drawOval(skia.Rect.MakeXYWH(sx * 95 - 70, 2110, 140, 60), ink)
    if giro > 0:                                     # el perfil asoma por el borde derecho, siempre en sombra
        nose = skia.Path(); nx = 115 + giro * 20
        nose.moveTo(nx - 30, -40); nose.cubicTo(nx + 8 + 40 * giro, 0, nx + 10 + 40 * giro, 30, nx - 20, 50); nose.close()
        c.drawPath(nose, ink)
    if lentes > 0:
        gx = 112 + giro * 22
        c.drawLine(gx - 8, -22, gx - 80, -18, IL.S(0xFF8A7A5A, 4, 0.5 * lentes))
    c.restore()


FIGS = {
    "encapuchado": (23.6, 8.4, lambda c, t: encapuchado(c, t)),
    "joven_m": (0.0, 1 / FPS, lambda c, t: sentado_espalda(c, 0xFF3A2414, 0xFF8A6A9A, True)),
    "joven_h": (0.0, 1 / FPS, lambda c, t: sentado_espalda(c, 0xFF1E140C, 0xFF5A7A9A, False)),
    "picnic_m": (0.0, 1 / FPS, lambda c, t: sentado_espalda(c, 0xFF6A4A2A, 0xFFD89A5A, True)),
    "picnic_h": (0.0, 1 / FPS, lambda c, t: sentado_espalda(c, 0xFF2A1A10, 0xFF4A6A4A, False)),
    "zod_busto": (69.9, 1.65, lambda c, t: busto(c, t, max(0.0, min(1.0, (t - 70.35) / 0.7)))),
}


def gen_fig(name):
    t0, dur, fn = FIGS[name]
    d = os.path.join(OUT, name); os.makedirs(d, exist_ok=True)
    i0, n = int(round(t0 * FPS)), max(1, int(round(dur * FPS)))
    top = 0
    for i in range(i0, i0 + n):
        s = skia.Surface(CW, CH); c = s.getCanvas(); c.clear(0)
        fn(c, i / FPS)
        img = s.makeImageSnapshot()
        if i == i0:
            ys = np.where(img.toarray()[:, :, 3] > 10)[0]
            top = int(ys.min()) if len(ys) else 0
        img.save(os.path.join(d, f"{i:04d}.png"), skia.kPNG)
    json.dump(dict(w=CW, h=CH, foot=FOOT, top=top, n=n, i0=i0, fps=FPS), open(os.path.join(d, "meta.json"), "w"))
    print(d, n, "sprites; altura px", FOOT - top)


if __name__ == "__main__":
    names = sys.argv[1:] or list(CHARS) + list(FIGS)
    for nm in names:
        (gen_char if nm in CHARS else gen_fig)(nm)
