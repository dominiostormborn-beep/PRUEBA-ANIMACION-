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

# =================================================================== fotos reales ("evidencia")
from PIL import Image, ImageFilter, ImageEnhance  # noqa: E402

FOTOS = os.path.join(HERE, "fotos")
_CRED = {}
_cp = os.path.join(FOTOS, "creditos.txt")
if os.path.exists(_cp):
    # formato flexible: "<archivo>: <autor · licencia>" (una foto por línea)
    for line in open(_cp, encoding="utf-8"):
        if ":" in line:
            k, _, val = line.partition(":")
            _CRED[k.strip().lower()] = val.strip()
_FOTO_CACHE = {}


def foto_img(name, polaroid=False, inset=0.9):
    """Compone la foto a 1080x1920: fondo desenfocado de la misma foto + foto al frente (más contraste).
    Las fotos muy pequeñas se muestran como impresión con marco (no se estiran a pantalla completa)."""
    key = (name, polaroid, inset)
    if key in _FOTO_CACHE:
        return _FOTO_CACHE[key]
    im = Image.open(os.path.join(FOTOS, name)).convert("RGB")
    im = ImageEnhance.Contrast(im).enhance(1.15)
    w, h = im.size
    # fondo: cubrir 9:16 y desenfocar
    sc = max(1080 / w, 1920 / h)
    bg = im.resize((int(w * sc) + 2, int(h * sc) + 2), Image.BICUBIC)
    bg = bg.crop(((bg.width - 1080) // 2, (bg.height - 1920) // 2, (bg.width - 1080) // 2 + 1080,
                  (bg.height - 1920) // 2 + 1920)).filter(ImageFilter.GaussianBlur(38))
    bg = ImageEnhance.Brightness(bg).enhance(0.55)
    fw = int(1080 * inset)
    fh = int(h * fw / w)
    fg = im.resize((fw, fh), Image.LANCZOS)
    if w < 400:
        fg = fg.filter(ImageFilter.UnsharpMask(radius=3, percent=60, threshold=2))
    canvas = bg.copy()
    if polaroid:
        b = 26
        frame = Image.new("RGB", (fw + 2 * b, fh + 2 * b + 70), (236, 232, 222))
        frame.paste(fg, (b, b))
        x0, y0 = (1080 - frame.width) // 2, max(130, int(1920 * 0.31) - frame.height // 2)
        shadow = Image.new("RGBA", (frame.width + 60, frame.height + 60), (0, 0, 0, 0))
        sh = Image.new("RGBA", frame.size, (0, 0, 0, 170))
        shadow.paste(sh, (30, 30))
        shadow = shadow.filter(ImageFilter.GaussianBlur(18))
        canvas.paste(shadow, (x0 - 14, y0 - 6), shadow)
        canvas.paste(frame, (x0, y0))
    else:
        canvas.paste(fg, ((1080 - fw) // 2, int(1920 * 0.40) - fh // 2))
    arr = np.asarray(canvas.convert("RGBA"))
    img = skia.Image.fromarray(np.ascontiguousarray(arr))
    _FOTO_CACHE[key] = img
    return img


def foto_shot(t0, name, cam, polaroid=False, inset=0.9, ambient=None):
    s = v.shot(t0, 0xFF000000, cam, transition="cut", grade=dict(sat=0.95, contrast=1.08), ambient=ambient,
               fx=dict(grain=0.09, vignette=0.55, snow=0.0))
    img = foto_img(name, polaroid, inset)
    s.draw(0, 6, lambda c, tl, u: c.drawImage(img, 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear)),
           space="world_back")
    s.text(0.0, 6, "FOTO REAL", x=0.06, y=0.045, size=38, color=BLANCO, stroke=None, font=FONT_ANTON, align="left",
           box=0xB0000000, anim="none", sfx=None, fade_in=0, space="top")
    cred = _CRED.get(name.lower())
    if cred:
        s.text(0.0, 6, cred, x=0.06, y=0.775, size=26, color=0xFFDADFE8, stroke=None, font=FONT_ANTON, align="left",
               box=0x90000000, anim="none", sfx=None, fade_in=0, maxw=0.74, space="top")
    s.sfx(0.0, "whoosh", 0.2)
    return s


def se_dibuja(s, name, polaroid=False, inset=0.9, dur=0.75):
    """Transición: la foto real 'se dibuja' en estilo 2D — un trazo luminoso barre la foto y deja la ilustración."""
    img = foto_img(name, polaroid, inset)

    def fn(c, tl, u):
        k = min(1.0, tl / dur)
        k = k * k * (3 - 2 * k)
        if k >= 1:
            return
        # la foto queda sólo del lado aún no dibujado de una diagonal que avanza
        pos = -600 + k * 3200
        clip = skia.Path()
        clip.moveTo(pos, -100); clip.lineTo(1400, -100); clip.lineTo(1400, 2100); clip.lineTo(pos - 1100, 2100)
        clip.close()
        c.save()
        c.clipPath(clip, doAntiAlias=True)
        c.drawImage(img, 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear))
        c.restore()
        # trazo de lápiz/luz en el borde
        p = IL.S(0xFFFFE9B8, 10, 0.9)
        IL.blur(p, 6)
        c.drawLine(pos, -100, pos - 1100, 2100, p)
        c.drawLine(pos, -100, pos - 1100, 2100, IL.S(0xFFFFFFFF, 3, 0.95))
        r = np.random.default_rng(int(tl * 30))
        for _ in range(26):
            q = r.random()
            x, y = pos - 1100 * q + r.normal(0, 14), -100 + 2200 * q
            c.drawLine(x, y, x + r.normal(0, 40), y + r.normal(0, 40), IL.S(0xFF2A2018, 2, 0.6))
    s.draw(0, dur, fn, space="screen")
    s.sfx(0.0, "whoosh", 0.35)
    s.sfx(0.05, "sparkle", 0.25)


# =================================================================== fondos ilustrados de día / anochecer / dorado
def cielo_dia(c, tl):
    IL.sky(c, 0xFF2D63B8, 0xFF79A8E0, 0xFFD9E6F2, y1=1300, mid_pos=0.6)


def volcan(c, tl, par=0.0, pal="dia", base=1250, peak_x=430, peak_y=420):
    """El Llullaillaco: cono volcánico aislado con casquete nevado, puna ocre al frente (composición de la foto)."""
    if pal == "dia":
        far, far2, cone_t, cone_b, snow, snow_s = 0xFF8EA3C2, 0xFF6F86AA, 0xFF7C6A6A, 0xFF4A3B3A, 0xFFF4F7FC, 0xFFB7C7E4
        puna_t, puna_b, rim = 0xFFC98A52, 0xFF7A4A28, None
    elif pal == "anochecer":
        far, far2, cone_t, cone_b, snow, snow_s = 0xFF6B5A8E, 0xFF4E4272, 0xFF4E3A55, 0xFF2A1E30, 0xFFF7C2B4, 0xFFB98AA8
        puna_t, puna_b, rim = 0xFF8A4E3E, 0xFF3A2026, 0xFFFFC8A8
    else:  # noche
        far, far2, cone_t, cone_b, snow, snow_s = 0xFF2A3D66, 0xFF1A2846, 0xFF2A2436, 0xFF0E0A12, 0xFFCCD9F2, 0xFF6E86B8
        puna_t, puna_b, rim = 0xFF1E1A24, 0xFF0A080C, 0xFF9DB6E8
    c.save(); c.translate(-par * 0.2, 0)
    p = IL.ridge(51, -400, 1600, base - 60, 160, n=8)
    IL.mountain(c, p, base + 300, far, far2, snow=base - 160, snow_col=IL.mix(snow, far, 0.3), shade=0.2, seed=3)
    c.restore()
    c.save(); c.translate(-par * 0.5, 0)
    # cono principal
    pts = []
    for i in range(121):
        x = -300 + i * 16
        d = (x - peak_x) / 620.0
        y = peak_y + (base - peak_y) * min(1.0, abs(d) ** 1.25) + 18 * math.sin(x * 0.05) * min(1, abs(d))
        pts.append((x, y))
    IL.mountain(c, pts, base + 400, cone_t, cone_b, snow=peak_y + 330, snow_col=snow, snow_shade=snow_s,
                rim=rim, shade=0.42, seed=7)
    c.restore()
    c.save(); c.translate(-par, 0)
    p = IL.ridge(61, -400, 1700, base + 230, 140, n=8, rough=0.4)
    IL.mountain(c, p, 2300, puna_t, puna_b, shade=0.25, seed=9)
    # caminos de la puna
    c.drawLine(-200, base + 520, 1300, base + 330, IL.S(IL.mix(puna_t, 0xFFFFFFFF, 0.35), 3, 0.5))
    c.restore()


def mapa(c, tl, k=0.0):
    """Vista cenital estilo satélite (ilustrada): relieve con curvas de nivel hacia la cumbre."""
    c.drawRect(skia.Rect.MakeLTRB(-600, -600, 1680, 2520), IL.lin(0, 0, 1080, 1920, [0xFF8C6A4A, 0xFF5E4430, 0xFF3A2A20]))
    r = np.random.default_rng(3)
    cx, cy = 540, 860
    for i in range(34, 0, -1):
        rr = i * 34
        pth = skia.Path()
        for j in range(73):
            a = j / 72 * 6.2832
            wob = 1 + 0.12 * math.sin(a * 3 + i * 0.4) + 0.07 * math.sin(a * 7 - i)
            x, y = cx + math.cos(a) * rr * wob, cy + math.sin(a) * rr * wob * 0.9
            (pth.moveTo if j == 0 else pth.lineTo)(x, y)
        pth.close()
        col = IL.mix(0xFF3E2C22, 0xFFB08A62, i / 34) if i > 7 else IL.mix(0xFFF4F7FC, 0xFFC9D4E8, i / 7)
        c.drawPath(pth, IL.P(col, 0.55 if i > 7 else 0.95))
        c.drawPath(pth, IL.S(0xFF1E140E if i > 7 else 0xFF8FA4C8, 1.5, 0.35))
    for k2 in range(40):        # quebradas
        a = r.uniform(0, 6.28)
        x, y = cx + math.cos(a) * 300, cy + math.sin(a) * 270
        pth = skia.Path(); pth.moveTo(x, y)
        for _ in range(8):
            a += r.uniform(-0.3, 0.3)
            x, y = x + math.cos(a) * 60, y + math.sin(a) * 54
            pth.lineTo(x, y)
        c.drawPath(pth, IL.S(0xFF2A1C14, 2.5, 0.35))
    # retícula de objetivo sobre la cumbre
    pr = IL.S(0xFFFFD36B, 4, 0.9)
    rr = 120 - 40 * k
    c.drawCircle(cx, cy, rr, pr)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        c.drawLine(cx + dx * rr * 0.6, cy + dy * rr * 0.6, cx + dx * rr * 1.5, cy + dy * rr * 1.5, pr)
    f = skia.Font(IL_typeface(), 34)
    c.drawString("24°43′S  68°32′O", cx + rr + 20, cy - rr - 10, f, IL.P(0xFFFFE9B8))


def IL_typeface():
    from video import typeface
    return typeface("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf")


def regla_altura(c, tl, x=950, y0=380, y1=1300, k=1.0):
    """Regla de altitud con la marca de la cumbre."""
    c.drawLine(x, y1, x, y1 - (y1 - y0) * k, IL.S(0xFFFFFFFF, 4, 0.8))
    f = skia.Font(IL_typeface(), 26)
    for i, m in enumerate(range(0, 7001, 1000)):
        y = y1 - (y1 - y0) * m / 6739
        if y < y1 - (y1 - y0) * k:
            break
        c.drawLine(x - 16, y, x, y, IL.S(0xFFFFFFFF, 3, 0.8))
        c.drawString(f"{m}", x - 100, y + 9, f, IL.P(0xFFE6ECF6, 0.85))


def cielo_dorado(c, tl):
    IL.sky(c, 0xFF2A1640, 0xFFB0522E, 0xFFF4B65A, y1=1400, mid_pos=0.55)
    g = IL.rad(760, 900, 600, [0x88FFD27A, 0x00FFD27A])
    c.drawCircle(760, 900, 600, g)


def montes_dorados(c, tl, par=0.0):
    c.save(); c.translate(-par * 0.25, 0)
    p = IL.ridge(71, -400, 1600, 1040, 260, peaks=[(0.55, 1.3, 0.2)])
    IL.mountain(c, p, 1600, 0xFF8A4A3A, 0xFF4A2228, snow=870, snow_col=0xFFFFD8B0, snow_shade=0xFFD9906A, shade=0.3,
                seed=4, rim=0xFFFFD8A0)
    c.restore()
    IL.fog(c, 1080, 90, 0xFFF0A060, 0.35)


def camino_inca(c, tl, par=0.0):
    """Ladera con el Qhapaq Ñan en zigzag; devuelve la lista de puntos del camino (en coordenadas del lienzo)."""
    c.save(); c.translate(-par, 0)
    p = IL.ridge(81, -400, 1700, 900, 420, n=8, rough=0.45, peaks=[(0.62, 1.5, 0.5)])
    IL.mountain(c, p, 2400, 0xFF5A3426, 0xFF1E1014, shade=0.4, seed=6, rim=0xFFFFC080)
    path = [(-200, 1900), (300, 1700), (90, 1500), (520, 1330), (260, 1160), (640, 1010), (450, 880), (700, 760)]
    pth = skia.Path(); pth.moveTo(*path[0])
    for q in path[1:]:
        pth.lineTo(*q)
    c.drawPath(pth, IL.S(0xFFC28A5A, 16, 0.55))
    c.drawPath(pth, IL.S(0xFFE8B880, 4, 0.5))
    c.restore()
    return path


def _along(path, u):
    L = [math.dist(path[i], path[i + 1]) for i in range(len(path) - 1)]
    d = u * sum(L)
    for i, l in enumerate(L):
        if d <= l:
            k = d / l
            return path[i][0] + (path[i + 1][0] - path[i][0]) * k, path[i][1] + (path[i + 1][1] - path[i][1]) * k
        d -= l
    return path[-1]


def caminante(c, x, y, s, tl, seed, antorcha=True, llama=False):
    """Silueta de peregrino inca (o llama) con antorcha; sin rasgos."""
    col = 0xFF1A0C0A
    ph = tl * 6 + seed
    c.save(); c.translate(x, y); c.scale(s / 100, s / 100)
    if llama:
        body = skia.Path()
        body.addRoundRect(skia.Rect.MakeXYWH(-40, -62, 70, 32), 14, 14)
        c.drawPath(body, IL.P(col))
        c.drawLine(22, -50, 30, -98, IL.S(col, 12))
        c.drawOval(skia.Rect.MakeXYWH(22, -112, 26, 16), IL.P(col))
        c.drawLine(30, -110, 28, -124, IL.S(col, 4)); c.drawLine(38, -110, 40, -123, IL.S(col, 4))
        for k, lx in enumerate((-30, -18, 12, 24)):
            sw = math.sin(ph + k * 1.6) * 6
            c.drawLine(lx, -34, lx + sw, 0, IL.S(col, 6))
    else:
        # manto en forma de campana, cabeza, piernas
        cape = skia.Path()
        cape.moveTo(-20, -86); cape.cubicTo(-30, -60, -34, -36, -30, -28); cape.lineTo(30, -28)
        cape.cubicTo(34, -36, 30, -60, 20, -86); cape.close()
        c.drawPath(cape, IL.P(col))
        c.drawCircle(0, -98, 13, IL.P(col))
        for k, lx in enumerate((-10, 10)):
            sw = math.sin(ph + k * 3.14) * 9
            c.drawLine(lx, -30, lx + sw, 0, IL.S(col, 7))
        if antorcha:
            hx, hy = 26, -70
            c.drawLine(18, -52, hx + 8, hy - 18, IL.S(0xFF3A2414, 6))
            fl = 1 + 0.18 * math.sin(tl * 23 + seed * 3) + 0.1 * math.sin(tl * 41 + seed)
            g = IL.P(0xFFFFB347, 0.55)
            IL.blur(g, 22)
            c.drawCircle(hx + 8, hy - 30, 46 * fl, g)
            fp = skia.Path()
            fp.moveTo(hx + 8, hy - 20); fp.cubicTo(hx - 6, hy - 34, hx + 2, hy - 50 * fl, hx + 10, hy - 58 * fl)
            fp.cubicTo(hx + 14, hy - 46, hx + 22, hy - 34, hx + 8, hy - 20); fp.close()
            c.drawPath(fp, IL.P(0xFFFFD25A))
            c.drawCircle(hx + 9, hy - 30, 5, IL.P(0xFFFFF5D0))
    c.restore()


def figurilla(c, x, y, s, metal="oro", t=0.0, llama=False, seed=0):
    """Ofrenda en miniatura (estatuilla de oro/plata o llamita de concha roja), estilizada."""
    if metal == "oro":
        a, b, d = 0xFFFFE08A, 0xFFE5A92C, 0xFF8A5A12
    elif metal == "plata":
        a, b, d = 0xFFF4F6FA, 0xFFB9C2CF, 0xFF5E6672
    else:
        a, b, d = 0xFFF08A70, 0xFFC0392B, 0xFF6E1A12
    c.save(); c.translate(x, y); c.scale(s / 100, s / 100)
    sh = IL.P(0xFF000000, 0.45)
    IL.blur(sh, 8)
    c.drawOval(skia.Rect.MakeXYWH(-40, -8, 80, 16), sh)
    if llama:
        pth = skia.Path()
        pth.addRoundRect(skia.Rect.MakeXYWH(-38, -56, 62, 28), 12, 12)
        pth.addRoundRect(skia.Rect.MakeXYWH(12, -96, 14, 50), 6, 6)
        pth.addOval(skia.Rect.MakeXYWH(10, -108, 26, 16))
        for lx in (-32, -20, 6, 16):
            pth.addRect(skia.Rect.MakeXYWH(lx, -30, 8, 30))
        c.drawPath(pth, IL.lin(-40, -110, 40, 0, [a, b, d]))
        c.drawPath(pth, IL.S(0xFF1A0F0C, 3, 0.8))
    else:
        pth = skia.Path()
        pth.addOval(skia.Rect.MakeXYWH(-14, -112, 28, 30))                       # cabeza
        pth.addRoundRect(skia.Rect.MakeXYWH(-20, -86, 40, 78), 10, 10)           # cuerpo
        pth.addRect(skia.Rect.MakeXYWH(-18, -10, 12, 10)); pth.addRect(skia.Rect.MakeXYWH(6, -10, 12, 10))
        c.drawPath(pth, IL.lin(-30, -120, 30, 0, [a, b, d]))
        c.drawPath(pth, IL.S(0xFF1A0F0C, 3, 0.8))
        # tocado de plumas y manto textil en miniatura
        for k in range(-2, 3):
            c.drawLine(k * 4, -112, k * 10, -140, IL.S(0xFFF3EEDC if k % 2 else 0xFFE04A2C, 5))
        c.drawRect(skia.Rect.MakeXYWH(-22, -76, 44, 34), IL.P(0xFF9E1C16))
        for k in range(3):
            c.drawRect(skia.Rect.MakeXYWH(-22, -72 + k * 11, 44, 4), IL.P(0xFFE5A92C))
    # destello metálico
    tw = 0.5 + 0.5 * math.sin(t * 3 + seed)
    st = IL.S(0xFFFFFFFF, 3, 0.8 * tw)
    c.drawLine(-14, -96, -2, -96, st); c.drawLine(-8, -102, -8, -90, st)
    c.restore()


# ------------------------------------------------------------------ reparto (2D, estilo Gomitas)
v.cast("reinhard", color=0xFFE9C9A8, hat="gorro:C0392B", body_color=0xFF2B2F3A, garment="parka:D9541E",
       legs_color=0xFF2B2F3A, beard="#8A6A4A")                       # único personaje con barba
v.cast("ceruti", color=0xFFE8C4A2, hat="gorro:2E6DA4", hair="largo:#4A2E1E", body_color=0xFF2B2F3A,
       garment="parka:2E86C1", legs_color=0xFF2B2F3A)               # mujer: sin vello facial
# retratos ilustrados de los niños VIVOS (sólo escena 4, "RECREACIÓN ARTÍSTICA"): sin vello facial, expresión serena
v.cast("doncella", color=0xFFC98E62, hat="tocado", hair="largo:#141016", body_color=0xFF5A1C18, garment="acsu:8E2A22",
       legs_color=0xFF5A1C18, height=0.82)
v.cast("nino", color=0xFFC98E62, hat="plumas", body_color=0xFF6A3A1E, garment="uncu:B3241C", legs_color=0xFF6A3A1E,
       height=0.62)
v.cast("nina", color=0xFFC98E62, hat="cinta", hair="largo:#141016", body_color=0xFF5E3A1A, garment="acsu:B0742A",
       legs_color=0xFF5E3A1A, height=0.58)
SERENO = dict(lid=0.12, mouth="smile", brow=0.1, look_x=0.0)


def texto(s, t0, t1, txt, y, size=96, colors=None, anim="slam", sfx="thud", col=BLANCO):
    return s.text(t0, t1, txt, x=CX, y=y, size=size, color=col, stroke=0xFF000000, anim=anim, font=FONT_ANTON,
                  colors=colors, maxw=0.8, stroke_w=0.2, sfx=sfx, fade_in=0.0, fade_out=0.12, space="top")


# =================================================================== 2. VOLCÁN LLULLAILLACO
t_arg = v.at("Argentina")
t_casi = v.at("casi 7000")
t_uno = v.at("uno de los sitios")
t_mas = v.at("más altos")
t_arq = v.at("Los arqueólogos")

# foto real lejana -> Ken Burns hacia la cumbre nevada (arriba a la izquierda de la foto)
s = foto_shot(T_VOLCAN, "puna_vista_lejana.jpg", Cam(zoom=(1.0, 1.32), center=((0.5, 0.5), (0.39, 0.43)),
                                                    ease="linear"), ambient="viento_alto")
s.sfx(0.0, "tambor", 0.5)
# foto real del volcán (impresión pequeña)
s = foto_shot(t_arg, "volcan_puna.jpg", Cam(zoom=(1.0, 1.12), center=((0.5, 0.5), (0.5, 0.46)), ease="linear"),
              polaroid=True, inset=0.62, ambient="viento_alto")
# la foto 'se dibuja' en la versión ilustrada del mismo volcán
s = v.shot(t_casi, 0xFF2D63B8, Cam(zoom=(1.0, 1.1), center=((0.5, 0.45), (0.45, 0.4)), ease="linear"),
           grade=dict(sat=1.0, contrast=1.08), ambient="viento_alto", fx=dict(v.default_fx, snow=0.15))
s.draw(0, 3, lambda c, tl, u: (cielo_dia(c, tl), volcan(c, tl, tl * 40, "dia")), space="world_back")
se_dibuja(s, "volcan_puna.jpg", polaroid=True, inset=0.62)
s.draw(0.3, 3, lambda c, tl, u: regla_altura(c, tl, k=min(1, (tl - 0.3) / 0.8)), space="world")
texto(s, 0.35, 5, "6,739 m · ARGENTINA", 0.13, size=104, colors={"6,739": DORADO, "m": DORADO})
# vista tipo satélite (ilustrada) con zoom hacia la cumbre
s = v.shot(t_uno, 0xFF5E4430, Cam(zoom=(1.0, 1.9), center=((0.5, 0.45), (0.5, 0.448)), ease="in"),
           grade=dict(sat=0.95, contrast=1.1), ambient="viento_alto", fx=dict(v.default_fx, snow=0.0))
s.draw(0, 3, lambda c, tl, u: mapa(c, tl, min(1, tl / 1.2)), space="world_back")
texto(s, 0.0, 5, "6,739 m · ARGENTINA", 0.13, size=104, colors={"6,739": DORADO, "m": DORADO}, anim="none", sfx=None)
s.sfx(0.0, "whoosh", 0.3)
# "más altos del planeta": cumbre ilustrada al anochecer con la regla de altitud
s = v.shot(t_mas, 0xFF0B1638, Cam(zoom=(1.08, 1.0), center=((0.5, 0.42), (0.5, 0.46)), ease="linear"),
           grade=dict(sat=1.0, contrast=1.1), ambient="viento_alto", fx=dict(v.default_fx, snow=0.3))
s.draw(0, 3, lambda c, tl, u: (IL.sky(c, 0xFF0B1638, 0xFF4A3A6E, 0xFFE38A5E, y1=1300, mid_pos=0.55),
                               IL.stars(c, tl, n=260, bright=0.6, milky=False), volcan(c, tl, tl * 50, "anochecer"),
                               regla_altura(c, tl)), space="world_back")
texto(s, 0.0, 5, "6,739 m · ARGENTINA", 0.13, size=104, colors={"6,739": DORADO, "m": DORADO}, anim="none", sfx=None)

# =================================================================== 3. LOS ARQUEÓLOGOS
t_y_const = v.at("y Constanza")
t_hall = v.at("los hallaron")
t_una = v.at("una joven")
s = foto_shot(t_arq, "expedicion.jpg", Cam(zoom=(1.0, 1.14), center=((0.5, 0.5), (0.52, 0.45)), ease="linear"),
              polaroid=True, inset=0.6, ambient="viento_alto")
s.sfx(0.3, "viento_alto", 0.0)


def cumbre_exploradores(c, tl, par=0.0):
    cielo_noche(c, tl, par, moon_xy=(860, 300))
    cordillera_noche(c, tl, par, base=1180)
    IL.fog(c, 1200, 120, 0xFF223458, 0.5)
    c.save(); c.translate(-par, 0)
    p = IL.ridge(91, -400, 1700, 1330, 140, n=8, rough=0.4)
    IL.mountain(c, p, 2400, 0xFF2A2430, 0xFF0A080C, snow=1260, snow_col=0xFFDCE6F8, snow_shade=0xFF7D90BE,
                rim=0xFF9DB6E8, shade=0.4, seed=8)
    c.restore()


def linternas(s, chars, t1=6):
    """Haz de linterna frontal desde la frente de cada personaje (x, y normalizados, tamaño, dirección)."""
    def fn(c, tl, u):
        for (x, y, size, ang, H_) in chars:
            hx = x * 1080 + 18 * size
            hy = y * 1920 - size * (400 * H_ + 88) - 40 * size
            IL.headlamp(c, hx, hy, ang + 6 * math.sin(tl * 2.3 + x * 9), 520 * size + 200, tl, a=0.45)
    s.draw(0, t1, fn, space="world")


s = v.shot(t_y_const, 0xFF01030B, Cam(zoom=(1.0, 1.1), center=((0.5, 0.5), (0.47, 0.5)), ease="linear",
           shake=[(0, 3, 2)]), grade=NOCHE, ambient="viento_alto", fx=dict(v.default_fx, snow=0.7, wind=2.4))
s.draw(0, 4, lambda c, tl, u: cumbre_exploradores(c, tl, tl * 30), space="world_back")
se_dibuja(s, "expedicion.jpg", polaroid=True, inset=0.6)
r_ = s.actor("reinhard", x=0.28, y=0.87, facing=1, size=0.56)
r_.do(0, 3, "pose", name="linterna", extra=dict(look_x=0.8, look_y=0.3, fear=0.0, brow=0.2, mouth="flat"))
c_ = s.actor("ceruti", x=0.64, y=0.88, facing=-1, size=0.54)
c_.do(0, 3, "pose", name="point", extra=dict(rs=60, re=-20, look_x=0.7, look_y=0.3, mouth="flat"))
linternas(s, [(0.28, 0.87, 0.56, 25, 1.0), (0.64, 0.88, 0.54, 155, 1.0)])
texto(s, 0.3, 5, "MARZO 1999", 0.14, size=124, colors={"1999": DORADO})
# "los hallaron casi intactos": se asoman al pozo con sus linternas
s = v.shot(t_hall, 0xFF07080C, Cam(zoom=(1.0, 1.1), center=((0.5, 0.48), (0.5, 0.46)), ease="linear"),
           grade=NOCHE, ambient="viento_alto", fx=dict(v.default_fx, snow=0.5, wind=2.0))


def borde_pozo(c, tl, u=None):
    cielo_noche(c, tl, 0, horizon=700, bright=0.8)
    c.drawRect(skia.Rect.MakeLTRB(-300, 820, 1380, 2300), IL.lin(0, 820, 0, 1900, [0xFF2A2430, 0xFF0A080C]))
    r = np.random.default_rng(9)
    # boca del pozo (vista en perspectiva) con piedras alrededor
    hole = skia.Path(); hole.addOval(skia.Rect.MakeXYWH(170, 1180, 760, 250))
    c.drawPath(hole, IL.P(0xFF020204))
    c.save(); c.clipPath(hole, doAntiAlias=True)
    c.drawOval(skia.Rect.MakeXYWH(330, 1250, 420, 140), IL.rad(540, 1320, 260, [0x55FFE6B0, 0x00FFE6B0]))
    c.restore()
    for k in range(26):
        a = k / 26 * 6.283
        IL.stone(c, 550 + math.cos(a) * 400, 1305 + math.sin(a) * 140, r.uniform(48, 70), r.uniform(28, 40),
                 seed=k + 200, col=0xFF3E352D, dark=0xFF120E0B, hi=0xFF6E5E4E)
    IL.frost(c, (-100, 820, 1280, 900), tl, n=260, seed=31, a=0.7)
    c.drawRect(skia.Rect.MakeLTRB(-300, 800, 1380, 900), IL.lin(0, 800, 0, 900, [0x00DCE6F8, 0x88DCE6F8, 0x00DCE6F8]))


s.draw(0, 4, borde_pozo, space="world_back")
r_ = s.actor("reinhard", x=0.22, y=0.72, facing=1, size=0.5)
r_.do(0, 3, "pose", name="linterna", extra=dict(look_x=0.9, look_y=0.8, lean=14, mouth="o", mouth_open=0.3))
c_ = s.actor("ceruti", x=0.78, y=0.73, facing=-1, size=0.48)
c_.do(0, 3, "pose", name="linterna", extra=dict(look_x=0.9, look_y=0.8, lean=14, mouth="o", mouth_open=0.3))
linternas(s, [(0.22, 0.72, 0.5, 48, 1.0), (0.78, 0.73, 0.48, 132, 1.0)])
texto(s, 0.0, 5, "MARZO 1999", 0.14, size=124, colors={"1999": DORADO}, anim="none", sfx=None)
s.sfx(0.2, "hielo", 0.6)

# =================================================================== 4. TARJETAS DE ARCHIVO (retratos vivos)
t_donc = v.at("la Doncella")
t_nino = v.at("un niño pequeño")
t_nina = v.at("y una niña")
t_rayo = v.at("rayo golpeó")
t_poreso = v.at("Por eso")
t_noacc = v.at("no fue un accidente")


def tarjeta(c, tl, titulo_txt, sub, fondo="dia", n=1):
    """Ficha de archivo: papel envejecido, área de ilustración, títulos y sello."""
    c.drawRect(skia.Rect.MakeLTRB(-400, -400, 1480, 2320), IL.lin(0, 0, 0, 1920, [0xFF1A1410, 0xFF0A0806]))
    c.save(); c.translate(0, 120); c.translate(475, 900); c.rotate(-1.5 + 0.4 * n); c.translate(-475, -900)
    sh = IL.P(0xFF000000, 0.6); IL.blur(sh, 30)
    c.drawRect(skia.Rect.MakeXYWH(105, 205, 760, 1330), sh)
    c.drawRect(skia.Rect.MakeXYWH(90, 180, 760, 1330), IL.lin(0, 180, 0, 1510, [0xFFE8DDC4, 0xFFD4C4A2]))
    c.drawRect(skia.Rect.MakeXYWH(90, 180, 760, 1330), IL.S(0xFF8A7656, 4))
    # área de la ilustración
    ax, ay, aw, ah = 130, 330, 680, 960
    c.save(); c.clipRect(skia.Rect.MakeXYWH(ax, ay, aw, ah))
    IL.sky(c, 0xFF2D63B8, 0xFF9BB8DE, 0xFFF0D8B0, y0=ay, y1=ay + ah, x0=ax, x1=ax + aw, mid_pos=0.65)
    p = IL.ridge(100 + n, ax - 50, ax + aw + 50, ay + 640, 200, n=7, peaks=[(0.5, 1.2, 0.25)])
    IL.mountain(c, p, ay + ah, 0xFF7C6A6A, 0xFF4A3B3A, snow=ay + 520, snow_col=0xFFF4F7FC, snow_shade=0xFFB7C7E4,
                seed=n)
    c.drawRect(skia.Rect.MakeXYWH(ax, ay + 780, aw, 200), IL.lin(0, ay + 780, 0, ay + ah, [0xFFC98A52, 0xFF7A4A28]))
    c.restore()
    c.drawRect(skia.Rect.MakeXYWH(ax, ay, aw, ah), IL.S(0xFF3A2E20, 5))
    ft = skia.Font(IL_typeface(), 30)
    c.drawString(f"EXP. LLULLAILLACO 1999 · Nº {n}", 130, 255, ft, IL.P(0xFF4A3C28))
    c.drawString(sub, 130, 300, skia.Font(IL_typeface(), 24), IL.P(0xFF6A5A40))
    # sello
    c.save(); c.translate(700, 1380); c.rotate(-14)
    c.drawCircle(0, 0, 62, IL.S(0xFF9E2A22, 5, 0.7))
    c.drawString("ARCHIVO", -52, 8, skia.Font(IL_typeface(), 22), IL.P(0xFF9E2A22, 0.7))
    c.restore()
    c.restore()


def tarjeta_shot(t0, name, titulo_txt, n, cam, sub="RECREACIÓN ARTÍSTICA · NIÑOS VIVOS"):
    s = v.shot(t0, 0xFF0A0806, cam, grade=dict(sat=1.0, contrast=1.08, warm=0.04),
               fx=dict(v.default_fx, snow=0.12, wind=0.5))
    s.draw(0, 4, lambda c, tl, u: tarjeta(c, tl, titulo_txt, sub, n=n), space="world_back")
    ch = s.actor(name, x=0.435, y={"doncella": 0.64, "nino": 0.62, "nina": 0.618}[name], facing=0,
                 size={"doncella": 1.3, "nino": 1.5, "nina": 1.55}[name])
    ch.do(0, 4, "pose", name="neutral", extra=SERENO)
    s.text(0.0, 6, "RECREACIÓN ARTÍSTICA", x=0.06, y=0.045, size=38, color=BLANCO, stroke=None, font=FONT_ANTON,
           align="left", box=0xB0000000, anim="none", sfx=None, fade_in=0, space="top")
    texto(s, 0.05, 6, titulo_txt, 0.115, size=96, colors={"DONCELLA": DORADO, "NIÑO": DORADO, "RAYO": ROJO,
                                                          "~13": DORADO})
    s.sfx(0.0, "whoosh", 0.3)
    return s


tarjeta_shot(t_una, "doncella", "LA DONCELLA · ~13 AÑOS", 1,
             Cam(zoom=(1.0, 1.08), center=((0.5, 0.5), (0.48, 0.46)), ease="linear"))
tarjeta_shot(t_una + (t_donc - t_una) / 2, "doncella", "LA DONCELLA · ~13 AÑOS", 1,
             Cam(zoom=(1.12, 1.04), center=((0.5, 0.56), (0.5, 0.52)), ease="linear"))
s = tarjeta_shot(t_donc, "doncella", "LA DONCELLA · ~13 AÑOS", 1,
                 Cam(zoom=(1.18, 1.26), center=((0.45, 0.4), (0.44, 0.38)), ease="linear"))
tarjeta_shot(t_nino, "nino", "EL NIÑO", 2, Cam(zoom=(1.0, 1.09), center=((0.5, 0.48), (0.47, 0.46)), ease="linear"))
tarjeta_shot(t_nina, "nina", "LA NIÑA DEL RAYO", 3, Cam(zoom=(1.0, 1.08), center=((0.5, 0.5), (0.5, 0.46)),
                                                         ease="linear"))
# "un rayo": relámpago blanco a pantalla completa + trueno -> cumbre en tormenta
s = v.shot(t_rayo, 0xFF05070E, Cam(zoom=(1.0, 1.1), center=((0.5, 0.45), (0.5, 0.43)), ease="out",
           shake=[(0, 0.6, 14)]), transition="flash", grade=dict(NOCHE, contrast=1.25), ambient="viento_alto",
           fx=dict(v.default_fx, snow=0.5, wind=1.6))


def rayo_path(seed, x0, y0, y1):
    r = np.random.default_rng(seed)
    pts = [(x0, y0)]
    x, y = x0, y0
    while y < y1:
        y += r.uniform(40, 90)
        x += r.uniform(-60, 60)
        pts.append((x, y))
    return pts, r


def tormenta(c, tl, u=None):
    IL.sky(c, 0xFF05070E, 0xFF141A2E, 0xFF283252, y1=1300)
    # nubes de tormenta
    r = np.random.default_rng(4)
    for k in range(18):
        p = IL.P(0xFF1C2238 if k % 2 else 0xFF2A3150, 0.9)
        IL.blur(p, 30)
        c.drawOval(skia.Rect.MakeXYWH(r.uniform(-300, 1100) + tl * 20, r.uniform(-100, 520), r.uniform(300, 620),
                                      r.uniform(120, 260)), p)
    flash = tl < 0.42 or 0.95 < tl < 1.05 or 1.6 < tl < 1.66
    volcan(c, tl, 0, "noche", base=1300, peak_x=540, peak_y=760)
    if flash:
        pts, r2 = rayo_path(int(tl * 3) + 2, 520 + r.uniform(-80, 80), -50, 780)
        pth = skia.Path(); pth.moveTo(*pts[0])
        for q in pts[1:]:
            pth.lineTo(*q)
        g = IL.S(0xFFBFD6FF, 26, 0.6); IL.blur(g, 18)
        c.drawPath(pth, g)
        c.drawPath(pth, IL.S(0xFFFFFFFF, 6, 1.0))
        c.drawRect(skia.Rect.MakeLTRB(-400, -400, 1480, 2320), IL.P(0xFFE8F0FF, 0.25))


s.draw(0, 3, tormenta, space="world_back")
s.draw(0, 0.1, lambda c, tl, u: c.drawRect(skia.Rect.MakeWH(1080, 1920), IL.P(0xFFFFFFFF, 1.0)), space="top")
s.sfx(0.0, "trueno", 1.3)
s.sfx(0.0, "subboom", 0.6)
# "Por eso la llaman la Niña del Rayo": su ficha otra vez, con un destello eléctrico
s = tarjeta_shot(t_poreso, "nina", "LA NIÑA DEL RAYO", 3, Cam(zoom=(1.15, 1.25), center=((0.45, 0.42), (0.44, 0.4)),
                                                              ease="linear"))
s.draw(0, 3, lambda c, tl, u: c.drawRect(skia.Rect.MakeWH(1080, 1920), IL.P(0xFFDDE8FF, 0.35 * max(0, 1 - tl * 4))),
       space="screen")
s.sfx(0.0, "thunder_low", 0.7)

# =================================================================== 5. CAPACOCHA (flashback dorado)
t_ofrec = v.at("fueron ofrecidos")
t_capa = v.at("en la Capacocha")
t_cerem = v.at("ceremonias más sagradas")
t_cab = v.at("y su propio cabello")
ORO_FX = dict(grain=0.1, vignette=0.6, snow=0.0)

# "no fue un accidente": la cumbre helada se tiñe de dorado (comienza el recuerdo)
s = v.shot(t_noacc, 0xFF2A1640, Cam(zoom=(1.1, 1.0), center=((0.5, 0.46), (0.5, 0.48)), ease="linear"),
           transition="fade", grade=ORO, fx=dict(ORO_FX, snow=0.2, wind=0.6))
s.draw(0, 3, lambda c, tl, u: (cielo_dorado(c, tl), montes_dorados(c, tl, tl * 30)), space="world_back")
s.sfx(0.0, "tambor_eco", 0.7)
s.sfx(0.0, "whoosh_rev", 0.3)


def procesion(c, tl, par=0.0, zoom_figs=1.0):
    cielo_dorado(c, tl)
    montes_dorados(c, tl, par * 0.4)
    path = camino_inca(c, tl, par)
    c.save(); c.translate(-par, 0)
    n = 11
    for i in range(n):
        u = (0.06 + i * 0.075 + tl * 0.035) % 1.0
        x, y = _along(path, u)
        sz = (140 - 90 * u) * zoom_figs
        caminante(c, x, y, sz, tl, i, antorcha=(i % 3 != 2), llama=(i % 4 == 3))
    c.restore()


s = v.shot(t_ofrec, 0xFF2A1640, Cam(zoom=(1.0, 1.12), center=((0.5, 0.55), (0.52, 0.5)), ease="linear"),
           grade=ORO, fx=ORO_FX)
s.draw(0, 3, lambda c, tl, u: procesion(c, tl, tl * 25), space="world_back")
s.sfx(0.0, "tambor", 0.6)
s = v.shot(t_capa, 0xFF2A1640, Cam(zoom=(1.35, 1.5), center=((0.45, 0.6), (0.5, 0.55)), ease="linear"),
           grade=ORO, fx=ORO_FX)
s.draw(0, 3, lambda c, tl, u: procesion(c, tl + 1.5, (tl + 1.5) * 25), space="world_back")
texto(s, 0.0, 2.2, "CAPACOCHA", 0.17, size=170, colors={"CAPACOCHA": DORADO}, sfx="tambor_eco")


def ofrendas(c, tl, u=None):
    c.drawRect(skia.Rect.MakeLTRB(-400, -400, 1480, 2320), IL.lin(0, 0, 0, 1920, [0xFF1E0E08, 0xFF0A0504]))
    IL.textile(c, 520, 1020, 980, 620, tl, rot=-4, folds=4, seed=9)
    g = IL.rad(540, 920, 700, [0x77FFC870, 0x00FFC870])
    c.drawCircle(540, 920, 700, g)
    for x, y, s_, m, ll, sd in ((300, 1000, 230, "oro", False, 1), (520, 960, 260, "plata", False, 2),
                                (740, 1010, 220, "oro", False, 3), (420, 1140, 170, "concha", True, 4),
                                (660, 1150, 160, "plata", True, 5)):
        figurilla(c, x, y, s_, m, tl, ll, sd)
    r = np.random.default_rng(2)
    for k in range(30):
        tw = 0.5 + 0.5 * math.sin(tl * 4 + k)
        c.drawCircle(r.uniform(150, 950), r.uniform(650, 1250), 2 + 3 * tw, IL.P(0xFFFFE9A8, 0.6 * tw))


s = v.shot(t_cerem, 0xFF1E0E08, Cam(zoom=(1.3, 1.15), center=((0.5, 0.52), (0.5, 0.54)), ease="linear"),
           grade=ORO, fx=ORO_FX)
s.draw(0, 3, ofrendas, space="world_back")
texto(s, 0.0, 3, "CAPACOCHA", 0.17, size=170, colors={"CAPACOCHA": DORADO}, anim="none", sfx=None)
s.sfx(0.0, "sparkle", 0.4)
s.sfx(0.6, "tambor", 0.5)

# =================================================================== 6. EL CABELLO: LÍNEA DE TIEMPO
t_crece = v.at("Crece un centímetro")
t_guard = v.at("y guardó")
t_dconsum = v.at("La Doncella consumía")
t_coca = v.at("hoja de coca")
t_ult = v.at("en sus últimas")
t_chicha = v.at("chicha")
t_inv = v.at("Los investigadores")
MESES = ["MAR", "ABR", "MAY", "JUN", "JUL", "AGO", "SEP", "OCT", "NOV", "DIC", "ENE", "FEB"]
TL_X0, TL_X1, TL_Y = 120, 1980, 900          # línea de tiempo (más ancha que la pantalla: la cámara la recorre)


def trenza(c, tl, k_line=0.0, x0=TL_X0, x1=TL_X1, y=TL_Y):
    """Trenza estilizada horizontal; k_line (0..1) la convierte en una línea de tiempo luminosa."""
    n = 26
    seg = (x1 - x0) / n
    for i in range(n):
        x = x0 + i * seg
        a = 1 - k_line
        for side in (-1, 1):
            if (i % 2 == 0) == (side < 0):
                pth = skia.Path()
                pth.addOval(skia.Rect.MakeXYWH(x - seg * 0.25, y - 52 + side * 24, seg * 1.5, 76))
                c.save(); c.rotate(0)
                c.drawPath(pth, IL.P(0xFF1C1418, a))
                c.drawPath(pth, IL.S(0xFF4A3A44, 3, a))
                c.drawLine(x + seg * 0.1, y - 26 + side * 24, x + seg * 0.9, y - 18 + side * 24,
                           IL.S(0xFF6A5A68, 3, 0.6 * a))
                c.restore()
    if k_line > 0:
        L = x0 + (x1 - x0) * min(1, k_line * 1.3)
        g = IL.S(0xFFFFD36B, 30, 0.35 * k_line); IL.blur(g, 18)
        c.drawLine(x0, y, L, y, g)
        c.drawLine(x0, y, L, y, IL.S(0xFFFFE9B8, 8, k_line))


def linea_tiempo(c, tl, k_line=1.0, coca=0.0, chicha=0.0, labels=True):
    c.drawRect(skia.Rect.MakeLTRB(-600, -400, 2600, 2320), IL.lin(0, 0, 0, 1920, [0xFF0B1024, 0xFF04060E]))
    IL.stars(c, tl, n=300, bright=0.45, milky=False, rect=(-600, -400, 3200, 2600))
    trenza(c, tl, k_line)
    if labels and k_line > 0.5:
        f = skia.Font(IL_typeface(), 30)
        seg = (TL_X1 - TL_X0) / 12
        for i, m in enumerate(MESES):
            x = TL_X0 + seg * (i + 0.5)
            c.drawLine(x, TL_Y - 22, x, TL_Y + 22, IL.S(0xFFFFE9B8, 4, 0.9))
            c.drawString(m, x - 28, TL_Y + 70, f, IL.P(0xFFE6ECF6, 0.85))
            # coca: hojas que se intensifican hacia el final
            kk = max(0.0, min(1.0, coca * 1.6 - (11 - i) / 12 * 1.2))
            nleaf = int(1 + 4 * i / 11)
            for j in range(nleaf):
                if kk <= 0:
                    break
                ly = TL_Y - 90 - j * 54
                hoja(c, x, ly, 26 + 10 * i / 11, kk, j)
        # chicha en las últimas semanas: vasija dorada brillante al final
        if chicha > 0:
            x = TL_X0 + seg * 11.4
            aribalo(c, x + 40, TL_Y - 260, 1.1, chicha, tl)


def hoja(c, x, y, s, a, j):
    pth = skia.Path()
    pth.moveTo(x, y + s); pth.cubicTo(x - s * 0.8, y + s * 0.3, x - s * 0.6, y - s * 0.6, x, y - s)
    pth.cubicTo(x + s * 0.6, y - s * 0.6, x + s * 0.8, y + s * 0.3, x, y + s); pth.close()
    g = IL.P(0xFF7BE07B, 0.35 * a); IL.blur(g, 10)
    c.drawCircle(x, y, s * 1.3, g)
    c.drawPath(pth, IL.P(0xFF2E8B3E, a))
    c.drawLine(x, y + s, x, y - s * 0.8, IL.S(0xFF9BE89B, 2, a))


def aribalo(c, x, y, s, a, tl):
    """Vasija de chicha (aríbalo inca estilizado) con brillo."""
    c.save(); c.translate(x, y); c.scale(s, s)
    g = IL.P(0xFFFFC870, 0.45 * a); IL.blur(g, 40)
    c.drawCircle(0, 30, 150, g)
    body = skia.Path()
    body.moveTo(-26, -96); body.lineTo(26, -96); body.lineTo(22, -60)
    body.cubicTo(110, -40, 100, 90, 0, 140); body.cubicTo(-100, 90, -110, -40, -22, -60); body.close()
    c.drawPath(body, IL.lin(-90, -96, 90, 140, [(int(255 * a) << 24) | 0xE8A060, (int(255 * a) << 24) | 0x8A4A22]))
    c.save(); c.clipPath(body, doAntiAlias=True)
    for k in range(4):
        yy = -20 + k * 30
        for i in range(-4, 5):
            c.drawRect(skia.Rect.MakeXYWH(i * 22 - 8, yy, 14, 12), IL.P(0xFF1A0F0C if (i + k) % 2 else 0xFFE9D9B5, a))
    c.restore()
    c.drawPath(body, IL.S(0xFF1A0F0C, 5, a))
    c.restore()


s = v.shot(t_cab, 0xFF0B1024, Cam(zoom=(1.0, 1.12), center=((0.5, 0.47), (0.53, 0.47)), ease="linear"),
           grade=dict(sat=1.0, contrast=1.1), fx=dict(v.default_fx, snow=0.1, wind=0.4))
s.draw(0, 3, lambda c, tl, u: linea_tiempo(c, tl, k_line=0.0, labels=False), space="world_back")
s.sfx(0.0, "whoosh", 0.3)
s = v.shot(t_crece, 0xFF0B1024, Cam(zoom=(1.0, 1.05), center=((0.5, 0.47), (0.82, 0.47)), ease="inout"),
           grade=dict(sat=1.0, contrast=1.1), fx=dict(v.default_fx, snow=0.1, wind=0.4))
s.draw(0, 3, lambda c, tl, u: linea_tiempo(c, tl, k_line=min(1, tl / 1.4)), space="world_back")
s.draw(0, 3, lambda c, tl, u: c.drawString("1 cm ≈ 1 MES", 250, 700, skia.Font(IL_typeface(), 46),
                                           IL.P(0xFFFFE9B8, min(1, tl * 2))), space="world")
s.sfx(0.1, "riser", 0.4)
s = v.shot(t_guard, 0xFF0B1024, Cam(zoom=(0.62, 0.66), center=((0.98, 0.47), (1.0, 0.47)), ease="linear"),
           grade=dict(sat=1.0, contrast=1.1), fx=dict(v.default_fx, snow=0.1, wind=0.4))
s.draw(0, 3, lambda c, tl, u: linea_tiempo(c, tl), space="world_back")
texto(s, 0.0, 6, "SU CABELLO GUARDÓ", 0.14, size=108, colors={"CABELLO": DORADO})
texto(s, 0.1, 6, "SU ÚLTIMO AÑO", 0.215, size=108, colors={"AÑO": DORADO}, sfx=None)
# coca: se intensifica hacia el final
s = v.shot(t_dconsum, 0xFF0B1024, Cam(zoom=(1.1, 1.2), center=((0.7, 0.42), (1.2, 0.42)), ease="linear"),
           grade=dict(sat=1.05, contrast=1.1), fx=dict(v.default_fx, snow=0.1, wind=0.4))
s.draw(0, 3, lambda c, tl, u: linea_tiempo(c, tl, coca=min(1, tl / 2.2)), space="world_back")
texto(s, 0.0, 6, "SU CABELLO GUARDÓ", 0.14, size=108, colors={"CABELLO": DORADO}, anim="none", sfx=None)
texto(s, 0.0, 6, "SU ÚLTIMO AÑO", 0.215, size=108, colors={"AÑO": DORADO}, anim="none", sfx=None)
s.sfx(0.2, "sparkle", 0.3)
s = v.shot(t_coca, 0xFF0B1024, Cam(zoom=(1.3, 1.42), center=((1.35, 0.4), (1.5, 0.38)), ease="linear"),
           grade=dict(sat=1.05, contrast=1.1), fx=dict(v.default_fx, snow=0.1, wind=0.4))
s.draw(0, 3, lambda c, tl, u: linea_tiempo(c, tl, coca=1.0), space="world_back")
texto(s, 0.0, 6, "SU CABELLO GUARDÓ", 0.14, size=108, colors={"CABELLO": DORADO}, anim="none", sfx=None)
texto(s, 0.0, 6, "SU ÚLTIMO AÑO", 0.215, size=108, colors={"AÑO": DORADO}, anim="none", sfx=None)
# chicha en las últimas semanas: la vasija se enciende al final de la línea
s = v.shot(t_chicha, 0xFF0B1024, Cam(zoom=(1.4, 1.6), center=((1.62, 0.36), (1.66, 0.34)), ease="linear"),
           grade=dict(sat=1.05, contrast=1.12, warm=0.06), fx=dict(v.default_fx, snow=0.1, wind=0.4))
s.draw(0, 3, lambda c, tl, u: linea_tiempo(c, tl, coca=1.0, chicha=min(1, 0.2 + tl / 0.8)), space="world_back")
s.sfx(0.0, "tambor", 0.5)

# =================================================================== 7. LA CUMBRE DE NOCHE (casi en silencio)
t_calm = v.at("los calmaban")
t_prob = v.at("Probablemente")
t_nunca = v.at("y nunca despertaron")
t_para_incas = v.at("Para los incas")


def cumbre_quieta(c, tl, par=0.0):
    cielo_noche(c, tl, par, moon_xy=None, bright=1.1)
    cordillera_noche(c, tl, par, base=1250, snow_glow=0.9)
    cumbre_noche(c, tl, par, ground=1420)


s = v.shot(t_inv, 0xFF01030B, Cam(zoom=(1.0, 1.08), center=((0.5, 0.5), (0.5, 0.46)), ease="linear"),
           transition="fade", grade=NOCHE, fx=dict(v.default_fx, snow=0.25, wind=0.3))
s.draw(0, 3, lambda c, tl, u: cumbre_quieta(c, tl, tl * 20), space="world_back")


def huellas(c, tl, cover):
    c.drawRect(skia.Rect.MakeLTRB(-400, -400, 1480, 2320), IL.lin(0, 0, 0, 1920, [0xFF9FB2D6, 0xFF52668E]))
    r = np.random.default_rng(6)
    for k in range(900):
        c.drawCircle(r.uniform(-300, 1380), r.uniform(-300, 2220), r.uniform(1, 4), IL.P(0xFFFFFFFF, 0.35))
    # pequeñas huellas que se pierden hacia arriba
    for i in range(9):
        x = 520 + (60 if i % 2 else -60) + i * 18
        y = 1500 - i * 150
        sc = 1 - i * 0.06
        a = max(0.0, 1 - cover * (1.4 - i * 0.05))
        pth = skia.Path(); pth.addOval(skia.Rect.MakeXYWH(x - 22 * sc, y - 46 * sc, 44 * sc, 92 * sc))
        c.drawPath(pth, IL.P(0xFF3A4E78, 0.75 * a))
        c.drawPath(pth, IL.S(0xFF263656, 3, 0.6 * a))
    IL.frost(c, (-200, 0, 1480, 1920), tl, n=500, seed=40, a=0.6 + 0.3 * cover)


s = v.shot(t_calm, 0xFF52668E, Cam(zoom=(1.2, 1.3), center=((0.52, 0.55), (0.5, 0.5)), ease="linear"),
           grade=dict(NOCHE, bright=0.0), fx=dict(v.default_fx, snow=0.5, wind=0.25, vignette=0.7))
s.draw(0, 3, lambda c, tl, u: huellas(c, tl, min(1, tl / 1.6)), space="world_back")


def ofrenda_nieve(c, tl, cover):
    c.drawRect(skia.Rect.MakeLTRB(-400, -400, 1480, 2320), IL.lin(0, 0, 0, 1920, [0xFF8FA4CC, 0xFF3E5078]))
    IL.textile(c, 540, 800, 520, 300, tl, rot=6, folds=2, seed=11)
    figurilla(c, 540, 780, 210, "oro", tl, False, 7)
    # nieve que va cubriendo
    for k in range(int(260 * cover)):
        r = np.random.default_rng(k + 99)
        x, y = r.uniform(240, 840), r.uniform(620, 970)
        c.drawCircle(x, y, r.uniform(6, 18), IL.P(0xFFEEF4FF, 0.85))
    c.drawRect(skia.Rect.MakeLTRB(-400, -400, 1480, 2320), IL.P(0xFFDCE6F8, 0.25 * cover))


s = v.shot(t_prob, 0xFF3E5078, Cam(zoom=(1.15, 1.32), center=((0.5, 0.5), (0.5, 0.5)), ease="linear"),
           grade=NOCHE, fx=dict(v.default_fx, snow=0.55, wind=0.2, vignette=0.72))
s.draw(0, 3, lambda c, tl, u: ofrenda_nieve(c, tl, min(1, 0.2 + tl / 2.4)), space="world_back")
s = v.shot(t_nunca, 0xFF01030B, Cam(zoom=(1.0, 1.15), center=((0.5, 0.35), (0.5, 0.3)), ease="linear"),
           grade=NOCHE, fx=dict(v.default_fx, snow=0.35, wind=0.15))
s.draw(0, 3, lambda c, tl, u: cumbre_quieta(c, tl + 2, 30 + tl * 10), space="world_back")
s.sfx(0.0, "tambor_eco", 0.35)

# =================================================================== 8. SE UNÍAN A LOS DIOSES
t_unian = v.at("se unían")
t_protegian = v.at("y protegían")
t_desde = v.at("desde las montañas")
t_hoy = v.at("Hoy descansan")
LUCES = [(470, 1260, 1.0), (520, 1262, 0.85), (565, 1264, 0.8)]


def luces(c, tl, k, par=0.0):
    """Tres pequeñas luces que suben desde la cumbre y se vuelven estrellas."""
    for i, (x0, y0, s_) in enumerate(LUCES):
        u = max(0.0, min(1.0, k - i * 0.08))
        x = x0 + (i - 1) * 260 * u + math.sin(tl * 2 + i * 2) * 30 * u - par
        y = y0 - 1000 * (u ** 0.8)
        r = 10 + 8 * s_ * (1 - u) + 4 * math.sin(tl * 5 + i)
        g = IL.P(0xFFFFE9A8, 0.55); IL.blur(g, 26)
        c.drawCircle(x, y, r * 4, g)
        c.drawCircle(x, y, r, IL.P(0xFFFFF8E0))
        if u > 0.85:          # destello de estrella
            L = 30 + 20 * math.sin(tl * 6 + i)
            st = IL.S(0xFFFFFFFF, 3, 0.9)
            c.drawLine(x - L, y, x + L, y, st); c.drawLine(x, y - L, x, y + L, st)


def cumbre_luces(c, tl, k, par=0.0):
    cielo_noche(c, tl, par, bright=1.0)
    cordillera_noche(c, tl, par, base=1250)
    cumbre_noche(c, tl, par, ground=1420)
    luces(c, tl, k, par)


s = v.shot(t_para_incas, 0xFF01030B, Cam(zoom=(1.0, 1.06), center=((0.5, 0.55), (0.5, 0.5)), ease="linear"),
           grade=NOCHE, fx=dict(v.default_fx, snow=0.2, wind=0.3))
s.draw(0, 3, lambda c, tl, u: cumbre_luces(c, tl, min(1, tl / 2.6) * 0.45), space="world_back")
s.sfx(0.2, "sparkle", 0.5)
s = v.shot(t_unian, 0xFF01030B, Cam(zoom=(1.05, 1.0), center=((0.5, 0.45), (0.5, 0.38)), ease="linear"),
           grade=NOCHE, fx=dict(v.default_fx, snow=0.2, wind=0.3))
s.draw(0, 3, lambda c, tl, u: cumbre_luces(c, tl, 0.45 + min(1, tl / 1.4) * 0.55), space="world_back")
s.sfx(0.0, "tambor_eco", 0.45)
s.sfx(0.4, "sparkle", 0.4)


def pueblo(c, tl, par=0.0):
    cielo_noche(c, tl, par * 0.5, bright=0.9)
    # las tres estrellas nuevas, brillando sobre la cumbre
    for i, (x, y) in enumerate(((330, 300), (560, 250), (800, 330))):
        g = IL.P(0xFFFFE9A8, 0.5); IL.blur(g, 22)
        c.drawCircle(x - par * 0.1, y, 40, g)
        c.drawCircle(x - par * 0.1, y, 8, IL.P(0xFFFFF8E0))
    volcan(c, tl, par, "noche", base=1150, peak_x=560, peak_y=520)
    # pueblo andino al pie: casitas de adobe con techo de paja y ventanas cálidas, terrazas
    c.save(); c.translate(-par * 1.4, 0)
    c.drawRect(skia.Rect.MakeLTRB(-400, 1250, 1700, 2300), IL.lin(0, 1250, 0, 1900, [0xFF2A2230, 0xFF0C080E]))
    for k in range(5):
        c.drawLine(-400, 1290 + k * 60, 1700, 1270 + k * 64, IL.S(0xFF3A3040, 6, 0.6))
    r = np.random.default_rng(14)
    for k in range(13):
        x = -150 + k * 115 + r.uniform(-20, 20)
        y = 1300 + r.uniform(0, 220)
        w, h = r.uniform(80, 120), r.uniform(50, 70)
        c.drawRect(skia.Rect.MakeXYWH(x, y - h, w, h), IL.P(0xFF5A4038))
        roof = skia.Path(); roof.moveTo(x - 12, y - h); roof.lineTo(x + w / 2, y - h - 46); roof.lineTo(x + w + 12, y - h)
        roof.close()
        c.drawPath(roof, IL.P(0xFF8A6A3A))
        c.drawPath(roof, IL.S(0xFF2A1C10, 3))
        if k % 2 == 0:
            fl = 0.8 + 0.2 * math.sin(tl * 7 + k)
            gw = IL.P(0xFFFFB347, 0.5 * fl); IL.blur(gw, 12)
            c.drawRect(skia.Rect.MakeXYWH(x + w * 0.35 - 6, y - h * 0.65 - 6, 30, 32), gw)
            c.drawRect(skia.Rect.MakeXYWH(x + w * 0.35, y - h * 0.65, 18, 20), IL.P(0xFFFFC870, fl))
    c.restore()


s = v.shot(t_protegian, 0xFF01030B, Cam(zoom=(1.0, 1.1), center=((0.5, 0.5), (0.48, 0.48)), ease="linear"),
           grade=NOCHE, ambient="viento_alto", fx=dict(v.default_fx, snow=0.25, wind=0.6))
s.draw(0, 3, lambda c, tl, u: pueblo(c, tl, tl * 30), space="world_back")
s = v.shot(t_desde, 0xFF01030B, Cam(zoom=(1.15, 1.05), center=((0.5, 0.36), (0.5, 0.42)), ease="linear"),
           grade=NOCHE, ambient="viento_alto", fx=dict(v.default_fx, snow=0.25, wind=0.6))
s.draw(0, 3, lambda c, tl, u: pueblo(c, tl + 1.3, (tl + 1.3) * 30), space="world_back")

# =================================================================== 9. MUSEO (MAAM · SALTA)
t_salta = v.at("de Salta")
t_caps = v.at("en cápsulas")
t_frio = v.at("el frío de la cumbre")
t_que = v.at("¿Qué otros")
s = foto_shot(t_hoy, "salta_noche.jpg", Cam(zoom=(1.0, 1.15), center=((0.5, 0.5), (0.54, 0.45)), ease="linear"),
              inset=1.0)


def fachada_museo(c, tl, u=None):
    IL.sky(c, 0xFF02040C, 0xFF0A1430, 0xFF1A2448, y1=1400)
    IL.stars(c, tl, n=200, bright=0.4, milky=False)
    # fachada de arcos iluminada (misma composición que la foto)
    c.drawRect(skia.Rect.MakeLTRB(-300, 420, 1380, 1400), IL.lin(0, 420, 0, 1400, [0xFFF2E6C8, 0xFFB8A27A]))
    for row, (y, hh) in enumerate(((470, 300), (840, 420))):
        for i in range(-1, 9):
            x = 30 + i * 150
            arch = skia.Path()
            arch.moveTo(x, y + hh); arch.lineTo(x, y + 60); arch.quadTo(x + 55, y - 10, x + 110, y + 60)
            arch.lineTo(x + 110, y + hh); arch.close()
            c.drawPath(arch, IL.P(0xFF2A1E18 if row == 0 else 0xFF5A3E24))
            c.drawPath(arch, IL.S(0xFF7A6448, 5))
            if row == 1:
                c.drawPath(arch, IL.rad(x + 55, y + 200, 180, [0x66FFD890, 0x00FFD890]))
    c.drawRect(skia.Rect.MakeLTRB(-300, 780, 1380, 810), IL.P(0xFF6A7A9A))
    c.drawRect(skia.Rect.MakeLTRB(-300, 1260, 1380, 1900), IL.lin(0, 1260, 0, 1900, [0xFF3A3028, 0xFF120E0C]))
    for x in (160, 760):           # faroles
        c.drawLine(x, 1260, x, 1060, IL.S(0xFF1A1A1E, 8))
        g = IL.P(0xFFFFE6A8, 0.6); IL.blur(g, 20)
        c.drawCircle(x, 1050, 40, g); c.drawCircle(x, 1050, 14, IL.P(0xFFFFF4D8))


s = v.shot(t_salta, 0xFF02040C, Cam(zoom=(1.0, 1.08), center=((0.5, 0.45), (0.47, 0.45)), ease="linear"),
           grade=dict(sat=0.9, contrast=1.1, warm=-0.05), fx=dict(v.default_fx, snow=0.0))
s.draw(0, 3, fachada_museo, space="world_back")
se_dibuja(s, "salta_noche.jpg", inset=1.0)
texto(s, 0.35, 5, "MAAM · SALTA", 0.14, size=124, colors={"MAAM": DORADO})


def sala_museo(c, tl, near=0.0):
    c.drawRect(skia.Rect.MakeLTRB(-400, -400, 1480, 2320), IL.lin(0, 0, 0, 1920, [0xFF02040A, 0xFF060A14, 0xFF02030A]))
    # piso con reflejo
    c.drawRect(skia.Rect.MakeLTRB(-400, 1180, 1480, 2320), IL.lin(0, 1180, 0, 1900, [0xFF0C1424, 0xFF02040A]))
    for k in range(6):
        c.drawLine(-400, 1180 + k * k * 22, 1480, 1180 + k * k * 22, IL.S(0xFF1A2438, 2, 0.5))
    # vitrina-cápsula iluminada en azul, vista de lejos; el interior NO se muestra (vidrio esmerilado)
    cx, cy, w, h = 540, 960, 300 + 80 * near, 360 + 90 * near
    g = IL.P(0xFF3A8CFF, 0.35); IL.blur(g, 80)
    c.drawOval(skia.Rect.MakeXYWH(cx - w, cy - h * 0.8, 2 * w, 1.8 * h), g)
    c.drawRect(skia.Rect.MakeXYWH(cx - w / 2 - 20, cy + h / 2, w + 40, 120), IL.P(0xFF0E1626))
    c.drawRect(skia.Rect.MakeXYWH(cx - w / 2 - 20, cy + h / 2, w + 40, 120), IL.S(0xFF2A3A56, 3))
    glass = skia.Rect.MakeXYWH(cx - w / 2, cy - h / 2, w, h)
    c.drawRoundRect(glass, 18, 18, IL.lin(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2,
                                          [0xEE9FD0FF, 0xEE3A7EE0, 0xEE7AB8FF]))
    # escarcha en el vidrio (no deja ver el interior)
    IL.frost(c, (cx - w / 2, cy - h / 2, w, h), tl, n=220, seed=51, a=0.8)
    c.drawRoundRect(glass, 18, 18, IL.S(0xFFE6F4FF, 4, 0.8))
    c.drawLine(cx - w / 2 + 30, cy - h / 2 + 20, cx - w / 2 + 70, cy + h / 2 - 20, IL.S(0xFFFFFFFF, 6, 0.35))
    # reflejo en el piso y cordón separador
    c.drawRect(skia.Rect.MakeXYWH(cx - w / 2, cy + h / 2 + 130, w, 200),
               IL.lin(0, cy + h / 2 + 130, 0, cy + h / 2 + 330, [0x553A7EE0, 0x003A7EE0]))
    for x in (cx - w - 60, cx + w + 60):
        c.drawLine(x, 1300, x, 1160, IL.S(0xFF8A7A5A, 8))
    pth = skia.Path(); pth.moveTo(cx - w - 60, 1180); pth.quadTo(cx, 1240, cx + w + 60, 1180)
    c.drawPath(pth, IL.S(0xFF8E2A22, 8))


s = v.shot(t_caps, 0xFF02040A, Cam(zoom=(1.0, 1.08), center=((0.5, 0.5), (0.5, 0.49)), ease="linear"),
           grade=dict(sat=0.95, contrast=1.15, warm=-0.12), ambient="hum", fx=dict(v.default_fx, snow=0.0, grain=0.09))
s.draw(0, 3, lambda c, tl, u: sala_museo(c, tl), space="world_back")
texto(s, 0.0, 5, "MAAM · SALTA", 0.14, size=124, colors={"MAAM": DORADO}, anim="none", sfx=None)
s.sfx(0.0, "hum", 0.3)
s = v.shot(t_frio, 0xFF02040A, Cam(zoom=(1.1, 1.22), center=((0.5, 0.5), (0.5, 0.5)), ease="linear"),
           grade=dict(sat=0.95, contrast=1.15, warm=-0.14), ambient="hum", fx=dict(v.default_fx, snow=0.15, wind=0.1))
s.draw(0, 3, lambda c, tl, u: sala_museo(c, tl + 1, near=0.3), space="world_back")
texto(s, 0.0, 5, "MAAM · SALTA", 0.14, size=124, colors={"MAAM": DORADO}, anim="none", sfx=None)

# =================================================================== 10. CIERRE: ¿QUÉ MÁS OCULTA EL HIELO?
t_podrian = v.at("podrían ocultarse")
t_bajo = v.at("bajo el hielo")
T_FIN = v.duration
s = foto_shot(t_que, "volcan_atardecer.jpg", Cam(zoom=(1.0, 1.1), center=((0.5, 0.5), (0.52, 0.46)), ease="linear"),
              polaroid=True, inset=0.62)


def cumbres_anochecer(c, tl, par=0.0):
    IL.sky(c, 0xFF0B1638, 0xFF4A3A6E, 0xFFE38A5E, y1=1300, mid_pos=0.5)
    IL.stars(c, tl, n=240, bright=0.5, milky=False)
    for i, (seed, base, amp, col_t, col_b, snow, f) in enumerate((
            (12, 980, 340, 0xFF6B5A8E, 0xFF4E4272, 0xFFF7C2B4, 0.2),
            (13, 1150, 380, 0xFF4E3A55, 0xFF2A1E30, 0xFFF4B8AA, 0.5),
            (14, 1350, 300, 0xFF2E2238, 0xFF120C18, 0xFFE8A898, 1.0))):
        c.save(); c.translate(-par * f, 0)
        p = IL.ridge(seed, -600, 2400, base, amp, peaks=[(0.3, 1.0, 0.12), (0.6, 1.2, 0.1)])
        IL.mountain(c, p, base + 900, col_t, col_b, snow=base - amp * 0.35, snow_col=snow, snow_shade=0xFFB98AA8,
                    rim=0xFFFFC8A8, shade=0.4, seed=seed)
        c.restore()
        IL.fog(c, base + 40, 70, 0xFF6A4A6E, 0.3)


s = v.shot(t_podrian, 0xFF0B1638, Cam(zoom=(1.0, 1.06), center=((0.5, 0.48), (0.5, 0.46)), ease="linear"),
           grade=dict(sat=1.0, contrast=1.1), ambient="viento_alto", fx=dict(v.default_fx, snow=0.3, wind=1.2))
s.draw(0, 3, lambda c, tl, u: cumbres_anochecer(c, tl, tl * 380), space="world_back")
se_dibuja(s, "volcan_atardecer.jpg", polaroid=True, inset=0.62)


def grieta(c, tl, k):
    c.drawRect(skia.Rect.MakeLTRB(-400, -400, 1480, 2320), IL.lin(0, 0, 0, 1920, [0xFFB8C8E6, 0xFF5A6E98]))
    r = np.random.default_rng(3)
    for j in range(700):
        c.drawCircle(r.uniform(-300, 1380), r.uniform(-300, 2220), r.uniform(1, 4), IL.P(0xFFFFFFFF, 0.3))
    pts_l, pts_r = [], []
    for i in range(21):
        y = 300 + i * 65
        w = 60 + 70 * math.sin(i / 20 * math.pi)
        x = 540 + 40 * math.sin(i * 0.9)
        pts_l.append((x - w / 2 + r.uniform(-12, 12), y))
        pts_r.append((x + w / 2 + r.uniform(-12, 12), y))
    pth = skia.Path(); pth.moveTo(*pts_l[0])
    for q in pts_l[1:]:
        pth.lineTo(*q)
    for q in reversed(pts_r):
        pth.lineTo(*q)
    pth.close()
    c.drawPath(pth, IL.lin(0, 300, 0, 1600, [0xFF0E1E3A, 0xFF030612]))
    # brillo dorado tenue desde lo profundo de la grieta
    a = 0.25 + 0.5 * k + 0.1 * math.sin(tl * 3)
    c.save(); c.clipPath(pth, doAntiAlias=True)
    g = IL.rad(545, 980, 260, [(int(255 * a) << 24) | 0xFFC85A, 0x00FFC85A])
    c.drawCircle(545, 980, 260, g)
    c.restore()
    g2 = IL.P(0xFFFFC85A, 0.25 * a); IL.blur(g2, 60)
    c.drawOval(skia.Rect.MakeXYWH(420, 760, 250, 440), g2)
    c.drawPath(pth, IL.S(0xFFEAF4FF, 4, 0.8))
    IL.frost(c, (-200, 0, 1480, 1920), tl, n=300, seed=61, a=0.6)


s = v.shot(t_bajo, 0xFF5A6E98, Cam(zoom=(1.0, 2.2), center=((0.5, 0.5), (0.505, 0.51)), ease="in"),
           grade=dict(sat=0.95, contrast=1.15, warm=-0.08), ambient="viento_alto",
           fx=dict(v.default_fx, snow=0.35, wind=0.9))
s.draw(0, 3, lambda c, tl, u: grieta(c, tl, min(1, tl / 1.0)), space="world_back")
texto(s, 0.0, 3, "¿QUÉ MÁS OCULTA", 0.14, size=118, sfx="thud")
texto(s, 0.08, 3, "EL HIELO?", 0.225, size=150, colors={"HIELO?": HIELO}, sfx=None)
s.sfx(0.0, "hielo", 0.7)
T_NEGRO = min(T_FIN - 1.1, t_bajo + 1.05)
# golpe de sonido y corte a negro
s = v.shot(T_NEGRO, 0xFF000000, Cam(), grade={}, fx=dict(grain=0.06, vignette=0.0, snow=0.0))
texto(s, 0.0, 5, "¿QUÉ MÁS OCULTA", 0.42, size=118, anim="none", sfx=None)
texto(s, 0.0, 5, "EL HIELO?", 0.505, size=150, colors={"HIELO?": HIELO}, anim="none", sfx=None)
s.sfx(0.0, "subboom", 1.3)
s.sfx(0.0, "tambor_eco", 0.8)

# =================================================================== música (se agacha bajo la voz)
v.music(0.0, T_DORM, "andes", 0.9)
v.music(T_VOLCAN, t_noacc, "andes", 0.9)
v.music(t_noacc, t_cab, "andes_ceremonia", 1.0)
v.music(t_cab, t_inv, "andes", 0.9)
v.music(t_inv, t_para_incas, "andes_suave", 0.45)        # casi en silencio
v.music(t_para_incas, T_NEGRO, "andes", 0.9)

if __name__ == "__main__":
    if "--still" in sys.argv:
        t = float(sys.argv[sys.argv.index("--still") + 1])
        print(v.still(t, os.path.join(HERE, f"still_{t:.2f}.png")))
    elif "--hook" in sys.argv:
        print(v.render("hook_prueba.mp4", preview_sec=T_HOOK_END + 0.4))
    elif "--srt" in sys.argv:
        print(v.write_srt("final.srt"))
    elif "--shots" in sys.argv:
        v._finalize()
        for s in v.shots:
            print(f"{s.start:6.2f}-{s.end:6.2f} ({s.end - s.start:4.2f})  {s.bg if isinstance(s.bg, str) else ''}")
    else:
        v.render("final.mp4")
        print(v.write_srt("final.srt"))
