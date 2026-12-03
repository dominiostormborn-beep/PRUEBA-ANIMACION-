"""
"Los Niños del Llullaillaco" (Horror2D). Narración: narracion.mp3 (75.0 s) + 1 s de cola.
Tono: misterio histórico, solemne y respetuoso. Ilustración 2D vectorial (engine/illus.py).

  python3 projects/llullaillaco/storyboard.py --hook        -> hook_prueba.mp4 (primeros ~9 s)
  python3 projects/llullaillaco/storyboard.py               -> final.mp4 + final.srt
  python3 projects/llullaillaco/storyboard.py --still 3.0   -> cuadro de prueba

Reglas de respeto: los niños sólo como siluetas sin rasgos / en sombra (o retrato ilustrado VIVO en la escena 4);
nunca momias, nunca fotos de los restos, nada de violencia. Personajes femeninos y niños sin vello facial.
Zonas seguras: nada importante en el 20% inferior ni en el 15% derecho.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
import numpy as np  # noqa: E402
import skia  # noqa: E402
from video import Video, Cam, FONT_ANTON  # noqa: E402
import illus as IL  # noqa: E402

DORADO = 0xFFF0B53A
ROJO = 0xFFD8342C
BLANCO = 0xFFF4F6FA
HIELO = 0xFFAFD8FF
CX = 0.44                  # centro horizontal de textos (deja libre el 15% derecho)

v = Video(HERE, audio="narracion.mp3", lang="es", tail=1.0,
          sub_style=dict(font=FONT_ANTON, size=84, y=0.60, x=CX, maxw=0.72, upper=True, stroke=0.24,
                         color=BLANCO, max_words=3, max_chars=20,
                         keywords={"dormidos": DORADO, "rayo": ROJO, "capacocha": DORADO, "cabello": DORADO,
                                   "hielo": HIELO},
                         phrases=[("500 años", DORADO), ("nunca despertaron", ROJO)]))
v.default_fx = dict(grain=0.07, vignette=0.62, snow=0.35, wind=1.0)

FRIO = dict(sat=0.9, contrast=1.12, warm=-0.12, bright=-0.02)
NOCHE = dict(sat=0.85, contrast=1.15, warm=-0.14, bright=-0.05)
ORO = dict(sat=1.05, contrast=1.12, warm=0.16, bright=0.0)


def titulo(s, t0, t1, txt, y, size=118, colors=None, anim="slam", sfx=None, fade_in=0.0, fade_out=0.12):
    return s.text(t0, t1, txt, x=CX, y=y, size=size, color=BLANCO, stroke=0xFF000000, anim=anim, font=FONT_ANTON,
                  colors=colors, maxw=0.8, stroke_w=0.2, sfx=sfx, fade_in=fade_in, fade_out=fade_out, space="top")


# ------------------------------------------------------------------ fondos ilustrados
def cielo_noche(c, tl, par=0.0, horizon=1250, moon_xy=None, bright=1.0):
    IL.sky(c, 0xFF01030B, 0xFF06102A, 0xFF1A2D5C, y1=horizon + 200, mid_pos=0.55)
    c.save()
    c.translate(-par * 0.15, 0)
    IL.stars(c, tl, bright=bright)
    if moon_xy:
        IL.moon(c, *moon_xy, 46)
    c.restore()


def cordillera_noche(c, tl, par=0.0, base=1300, snow_glow=1.0):
    """Tres capas de cordillera con parallax (par = desplazamiento en px de la capa cercana)."""
    c.save(); c.translate(-par * 0.25, 0)
    p = IL.ridge(11, -400, 1500, base - 40, 300, peaks=[(0.62, 1.4, 0.18)])
    IL.mountain(c, p, base + 400, 0xFF2A3D66, 0xFF0E1830, snow=base - 210, snow_col=mix_k(0xFFC9D8F2, snow_glow),
                snow_shade=0xFF6E86B8, shade=0.3, seed=1)
    c.restore()
    IL.fog(c, base + 40, 90, 0xFF1C2C50, 0.45)
    c.save(); c.translate(-par * 0.55, 0)
    p = IL.ridge(23, -400, 1600, base + 120, 330, peaks=[(0.25, 1.2, 0.2), (0.8, 0.8, 0.15)])
    IL.mountain(c, p, base + 700, 0xFF1A2846, 0xFF070C1A, snow=base - 80, snow_col=mix_k(0xFFB4C6E8, snow_glow),
                snow_shade=0xFF5A72A6, shade=0.4, seed=2)
    c.restore()


def mix_k(col, k):
    return IL.mix(0xFF000000 | (col & 0xFFFFFF), col, k) if k < 1 else col


def cumbre_noche(c, tl, par=0.0, ground=1480):
    """Cresta de la cumbre en primer plano (roca volcánica oscura con nieve)."""
    c.save(); c.translate(-par, 0)
    p = IL.ridge(37, -400, 1700, ground, 260, n=8, rough=0.45, peaks=[(0.45, 1.6, 0.35)])
    IL.mountain(c, p, 2400, 0xFF2A2430, 0xFF0A080C, snow=ground - 150, snow_col=0xFFDCE6F8, snow_shade=0xFF7D90BE,
                rim=0xFF9DB6E8, shade=0.5, seed=5)
    c.restore()
    return p


def pared_pozo(c, tl, frost_k=1.0, floor=1060):
    """Interior del pozo ceremonial: muro de piedras apiladas con hielo, piso de grava helada."""
    c.drawRect(skia.Rect.MakeLTRB(-300, -300, 1380, 2220), IL.lin(0, 0, 0, 1920, [0xFF0C0E14, 0xFF07080C]))
    r = np.random.default_rng(42)
    for row in range(8):
        y = floor - 60 - row * 140
        x = -250 + (row % 2) * 90
        while x < 1350:
            w = r.uniform(120, 190)
            IL.stone(c, x + w / 2, y, w / 2, r.uniform(58, 76), seed=abs(int(x * 7)) + row, col=0xFF3E352D,
                     dark=0xFF120E0B, hi=0xFF6E5E4E)
            if r.random() < 0.3 * frost_k:
                pth = IL.P(0xFFBFE2FF, 0.18)
                c.drawOval(skia.Rect.MakeXYWH(x + w * 0.2, y - 40, w * 0.6, 34), pth)
            x += w + r.uniform(-6, 10)
    c.drawRect(skia.Rect.MakeLTRB(-300, floor - 20, 1380, 2220), IL.lin(0, floor, 0, 2000, [0xFF2B2622, 0xFF0E0C0A]))
    for k in range(260):
        gx, gy = r.uniform(-300, 1380), r.uniform(floor, 2100)
        c.drawCircle(gx, gy, r.uniform(2, 7), IL.P(0xFF5A5048 if k % 3 else 0xFF8C9CB4, 0.5))
    IL.frost(c, (-200, 0, 1480, floor + 200), tl, n=int(320 * frost_k), seed=3, a=0.7)


def luz_luna_pozo(c, tl, a=0.25):
    """Rayo de luna que entra desde arriba."""
    pth = skia.Path()
    pth.moveTo(250, -300); pth.lineTo(760, -300); pth.lineTo(980, 1700); pth.lineTo(90, 1700); pth.close()
    p = IL.lin(0, -300, 0, 1700, [(int(255 * a) << 24) | 0x9DB8F0, 0x009DB8F0])
    IL.blur(p, 30)
    c.drawPath(pth, p)


# =================================================================== 1. HOOK
T_CIMA = v.at("en la cima")
T_ENC = v.at("encontraron")
T_LLEV = v.at("llevaban")
T_PAR = v.at("y parecían")
T_DORM = v.at("dormidos")
T_VOLCAN = v.at("Volcán Llullaillaco")

# Frame 0: hielo en la oscuridad, la linterna frontal lo recorre. Texto desde el cuadro 0.
s = v.shot(0.0, 0xFF02050C, Cam(zoom=(1.12, 1.2), center=((0.5, 0.5), (0.52, 0.48)), ease="linear"),
           grade=FRIO, ambient="viento_alto",
           fx=dict(v.default_fx, dark=0.86, linterna=lambda tl: (0.3 + 0.22 * tl, 0.5 - 0.04 * tl, 0.62),
                   linterna_temblor=9))
s.draw(0, 3, lambda c, tl, u: (IL.ice_wall(c, tl), IL.frost(c, (-100, 0, 1300, 1900), tl, n=380, seed=8)),
       space="world_back")
titulo(s, 0.0, T_CIMA, "500 AÑOS", 0.12, size=150, colors={"500": DORADO, "AÑOS": DORADO}, anim="none")
titulo(s, 0.0, T_CIMA, "EN EL HIELO", 0.205, size=118, colors={"HIELO": HIELO}, anim="none")
s.sfx(0.0, "subboom", 0.8)
s.sfx(0.05, "hielo", 0.9)

# "en la cima de un volcán": cumbre de noche, cielo muy estrellado, dos linternas frontales arriba
s = v.shot(T_CIMA, 0xFF01030B, Cam(zoom=(1.0, 1.08), center=((0.5, 0.5), (0.5, 0.47)), ease="linear"),
           transition="cut", grade=NOCHE, ambient="viento_alto", fx=dict(v.default_fx, snow=0.45))


def cima(c, tl, u):
    par = tl * 60
    cielo_noche(c, tl, par, moon_xy=(820, 330))
    cordillera_noche(c, tl, par)
    p = cumbre_noche(c, tl, par)
    # exploradores diminutos en la cresta con sus linternas
    c.save(); c.translate(-par, 0)
    top = min(p, key=lambda q: q[1])
    for k, dx in enumerate((-70, 40)):
        x = top[0] + dx
        y = min(q[1] for q in p if abs(q[0] - x) < 12) + 2
        c.drawRect(skia.Rect.MakeXYWH(x - 7, y - 46, 14, 40), IL.P(0xFF06050A))
        c.drawCircle(x, y - 54, 9, IL.P(0xFF06050A))
        c.drawLine(x - 4, y - 8, x - 7, y, IL.S(0xFF06050A, 5))
        c.drawLine(x + 4, y - 8, x + 7, y, IL.S(0xFF06050A, 5))
        IL.headlamp(c, x + 5, y - 56, 120 + 20 * math.sin(tl * 1.7 + k * 2) - k * 50, 420, tl, a=0.4)
    c.restore()


s.draw(0, 3, cima, space="world_back")
titulo(s, 0.0, T_ENC - T_CIMA, "500 AÑOS", 0.12, size=150, colors={"500": DORADO, "AÑOS": DORADO}, anim="none")
titulo(s, 0.0, T_ENC - T_CIMA, "EN EL HIELO", 0.205, size=118, colors={"HIELO": HIELO}, anim="none")


# "encontraron a tres niños": la linterna revela un textil inca cubierto de escarcha en el fondo del pozo
def piso_textil(c, tl, frost_k=1.0, ice=0.0):
    c.drawRect(skia.Rect.MakeLTRB(-300, -300, 1380, 2220), IL.lin(0, 0, 0, 1920, [0xFF2A2520, 0xFF14110E]))
    r = np.random.default_rng(5)
    for k in range(500):
        c.drawCircle(r.uniform(-300, 1380), r.uniform(-300, 2220), r.uniform(3, 10),
                     IL.P(0xFF4A4038 if k % 3 else 0xFF6B6258, 0.6))
    for k, (x, y, rw, rh) in enumerate(((-60, 300, 190, 150), (1120, 420, 200, 170), (-40, 1640, 210, 160),
                                        (1100, 1500, 190, 150), (560, -80, 220, 140))):
        IL.stone(c, x, y, rw, rh, seed=k + 50, col=0xFF3E352D, dark=0xFF120E0B, hi=0xFF6E5E4E)
    IL.textile(c, 520, 930, 780, 560, tl, rot=-8)
    IL.textile(c, 640, 1250, 620, 300, tl, rot=6, folds=2, seed=5)
    # hielo translúcido sobre parte del textil
    if ice > 0:
        pth = skia.Path()
        pth.moveTo(160, 640); pth.lineTo(760, 560); pth.lineTo(900, 980); pth.lineTo(560, 1180); pth.lineTo(140, 1040)
        pth.close()
        c.drawPath(pth, IL.lin(140, 560, 900, 1180, [(int(150 * ice) << 24) | 0xCFE9FF, (int(60 * ice) << 24) | 0x5D8FC4,
                                                     (int(130 * ice) << 24) | 0xE6F4FF]))
        c.drawPath(pth, IL.S(0xFFE6F4FF, 3, 0.5 * ice))
        for k in range(5):
            c.drawLine(200 + k * 120, 700 + k * 30, 260 + k * 130, 1100 - k * 40, IL.S(0xFFFFFFFF, 2, 0.25 * ice))
    IL.frost(c, (-100, 0, 1280, 1900), tl, n=int(700 * frost_k), seed=21, a=0.85)


s = v.shot(T_ENC, 0xFF14110E, Cam(zoom=(1.05, 1.18), center=((0.5, 0.52), (0.48, 0.5)), ease="linear", rot=(-2, 1)),
           transition="cut", grade=FRIO, ambient="viento_alto",
           fx=dict(v.default_fx, dark=0.93, linterna=lambda tl: (0.72 - 0.25 * min(1, tl / 1.2), 0.46, 0.36 + 0.06 * tl),
                   linterna_temblor=7))
s.draw(0, 3, lambda c, tl, u: piso_textil(c, tl, frost_k=0.8, ice=0.7), space="world_back")
titulo(s, 0.0, T_LLEV - T_ENC, "500 AÑOS", 0.12, size=150, colors={"500": DORADO, "AÑOS": DORADO}, anim="none")
titulo(s, 0.0, T_LLEV - T_ENC, "EN EL HIELO", 0.205, size=118, colors={"HIELO": HIELO}, anim="none")
s.sfx(0.0, "whoosh", 0.25)

# "llevaban 500 años ahí": primer plano del tejido; la escarcha crece y el hielo cruje
s = v.shot(T_LLEV, 0xFF14110E, Cam(zoom=(1.45, 1.7), center=((0.44, 0.47), (0.46, 0.49)), ease="linear"),
           transition="cut", grade=FRIO, ambient="viento_alto",
           fx=dict(v.default_fx, dark=0.9, linterna=lambda tl: (0.5, 0.48, 0.5), linterna_temblor=5))
s.draw(0, 3, lambda c, tl, u: piso_textil(c, tl, frost_k=1.0 + 0.6 * tl, ice=1.0), space="world_back")
titulo(s, 0.0, T_PAR - T_LLEV, "500 AÑOS", 0.12, size=150, colors={"500": DORADO, "AÑOS": DORADO}, anim="none")
titulo(s, 0.0, T_PAR - T_LLEV, "EN EL HIELO", 0.205, size=118, colors={"HIELO": HIELO}, anim="none")
s.sfx(0.3, "hielo", 1.0)

# "y parecían dormidos": tres pequeñas siluetas acurrucadas en sombra, sin rasgos; nieve cayendo.
# Golpe grave y el viento se corta de golpe en "dormidos".
def dormidos(c, tl, u):
    pared_pozo(c, tl)
    luz_luna_pozo(c, tl, 0.2)
    # tres siluetas: la Doncella (mayor), el Niño y la Niña del Rayo — sólo sombra, sin rasgos.
    # Un halo frío detrás de cada una las separa del muro.
    for x, sz, sd in ((300, 430, 1), (560, 330, 2), (790, 300, 3)):
        g = IL.rad(x, 1060 - sz * 0.5, sz * 0.9, [0x553C5E96, 0x00000000])
        c.drawCircle(x, 1060 - sz * 0.5, sz * 0.9, g)
    for x, sz, sd in ((300, 430, 1), (560, 330, 2), (790, 300, 3)):
        IL.curled(c, x, 1068, sz, tl, seed=sd, rim_a=0.75)
    # nieve acumulándose suavemente al pie
    c.drawRect(skia.Rect.MakeLTRB(-300, 1050, 1380, 1100), IL.lin(0, 1050, 0, 1100, [0x00DCE8FF, 0x66DCE8FF]))


# "y parecían": con viento
s = v.shot(T_PAR, 0xFF07080C, Cam(zoom=(1.0, 1.04), center=((0.5, 0.56), (0.5, 0.565)), ease="linear"),
           transition="cut", grade=dict(NOCHE, bright=-0.04), ambient="viento_alto",
           fx=dict(v.default_fx, snow=0.75, wind=0.9, vignette=0.75))
s.draw(0, 3, dormidos, space="world_back")
# "dormidos": golpe grave; el viento se corta de golpe (sin ambiente, nieve casi quieta)
s = v.shot(T_DORM, 0xFF07080C, Cam(zoom=(1.05, 1.12), center=((0.5, 0.565), (0.5, 0.58)), ease="out"),
           transition="cut", grade=dict(NOCHE, bright=-0.05),
           fx=dict(v.default_fx, snow=0.6, wind=0.12, vignette=0.78))
s.draw(0, 3, lambda c, tl, u: dormidos(c, tl + (T_DORM - T_PAR), u), space="world_back")
titulo(s, 0.0, T_VOLCAN - T_DORM, "…Y PARECÍAN", 0.14, size=110, anim="slam")
titulo(s, 0.08, T_VOLCAN - T_DORM, "DORMIDOS", 0.225, size=150, colors={"DORMIDOS": DORADO}, anim="slam")
s.sfx(0.0, "subboom", 1.2)
s.sfx(0.0, "tambor_eco", 0.5)

T_HOOK_END = T_VOLCAN

# =================================================================== música
v.music(0.0, T_DORM, "andes", 0.9)

if __name__ == "__main__":
    if "--still" in sys.argv:
        t = float(sys.argv[sys.argv.index("--still") + 1])
        print(v.still(t, os.path.join(HERE, f"still_{t:.2f}.png")))
    elif "--hook" in sys.argv:
        print(v.render("hook_prueba.mp4", preview_sec=T_HOOK_END + 0.4))
    elif "--srt" in sys.argv:
        print(v.write_srt("final.srt"))
    else:
        v.render("final.mp4")
        print(v.write_srt("final.srt"))
