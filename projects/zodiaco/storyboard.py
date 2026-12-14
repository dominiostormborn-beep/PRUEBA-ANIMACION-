"""
"El Asesino del Zodiaco" (California, 1968–1969) — Horror2D. Thriller policial oscuro, tenso y elegante. Nada gráfico.
ESTILO NUEVO 2.5D: personajes 2D de siempre sobre escenarios en 4–6 capas con parallax, profundidad de campo,
luz volumétrica, niebla, lluvia y reflejos en el asfalto mojado (engine/escena25d.py).
Audio: narracion_limpia.mp3 (silencios > 0.4 s -> 0.3 s; la voz empieza en 0.0) + 1 s. SIN música.

  python3 projects/zodiaco/storyboard.py --prueba     -> prueba_25d.mp4 (hook + escena del taxi)
  python3 projects/zodiaco/storyboard.py              -> final.mp4 + final.srt + tomas.txt
  python3 projects/zodiaco/storyboard.py --still 3.0  -> cuadro de prueba

Reglas: el Zodiaco siempre en silueta o con el rostro en sombra. Víctimas reales: siluetas o de espaldas, nunca el
ataque, sin sangre ni heridas ni ojos en X; la violencia se sugiere (fuera de cuadro, sonido lejano, corte a negro).
Armas nunca en primer plano. Rojo SOLO en el símbolo del Zodiaco y en el sello de "SE BUSCA" (subtítulos en amarillo).
El retrato real (assets/retrato_zodiaco.png, SFPD 1969, dominio público) sólo en la escena 9 y 1 s en el cierre,
sin alterar el rostro.
Zonas seguras: nada importante en el 20% inferior ni en el 15% derecho.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
import numpy as np  # noqa: E402
import skia  # noqa: E402
from video import Video, Cam, FONT_ANTON, typeface  # noqa: E402
from character import Character  # noqa: E402
import illus as IL  # noqa: E402
from escena25d import (Escena, Capa, mover, haz, halo, niebla, lluvia, reflejo, bokeh, sombra_suelo,  # noqa: E402
                       smooth)

W, H = 1080, 1920
AMARILLO = 0xFFFFD23A
ROJO = 0xFFE0202A               # sólo símbolo del Zodiaco y sello SE BUSCA
BLANCO = 0xFFF6F1E6
AMBAR = 0xFFFFB04A              # farolas de sodio
AZUL_N = 0xFF0E1A30             # noche de California
INK = 0xFF1C1830
CX = 0.44
BIG = skia.Rect.MakeLTRB(-900, -900, W + 900, H + 900)
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

PALABRAS = ["camisa", "nunca", "zodiaco", "código", "códigos", "esclavos", "capucha", "taxi", "carta", "cartas",
            "retrato", "desapareció", "37", "abierto"]
v = Video(HERE, audio="narracion_limpia.mp3", lang="es", tail=1.0,
          sub_style=dict(font=FONT_ANTON, size=150, y=0.5, x=CX, maxw=0.74, upper=True, stroke=0.3,
                         color=BLANCO, max_words=1, max_chars=40,
                         keywords={k: AMARILLO for k in PALABRAS}))
v.mix_opts = dict(sfx_db=True, amb_db=-31.0, default_db=-28.0, max_db=-18.0)
v.default_fx = dict(grain=0.11, vignette=0.7, fog=0.0)          # look de película de los 70

NOCHE = dict(sat=0.86, contrast=1.14, warm=-0.04, bright=-0.02)    # azules profundos + ámbar
INTERIOR = dict(sat=0.88, contrast=1.12, warm=0.08, bright=0.0)    # lámparas incandescentes
DIA = dict(sat=0.9, contrast=1.06, warm=0.04, bright=0.02)


def fx(**kw):
    d = dict(v.default_fx)
    d.update(kw)
    return d


def titulo(s, t0, t1, txt, y, size=112, anim="slam", col=BLANCO, fade_out=0.12, sfx=None):
    return s.text(t0, t1, txt, x=CX, y=y, size=size, color=col, stroke=0xFF000000, anim=anim, font=FONT_ANTON,
                  maxw=0.8, stroke_w=0.22, sfx=sfx, fade_in=0.0, fade_out=fade_out, space="top")


def font(path, size):
    return skia.Font(typeface(path), size)


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


TOMAS = {}


def toma(t0, desc, bg=0xFF0A0E18, grade=None, ambient=None, fx_=None, transition="cut"):
    """Toma 2.5D: la cámara la mueve la Escena (capas con parallax), no el Cam del motor."""
    TOMAS[t0] = desc
    return v.shot(t0, bg, Cam(), transition=transition, grade=grade or NOCHE, ambient=ambient,
                  fx=fx_ if fx_ is not None else fx())


def pj(nombre, x, y, size=1.0, facing=1, **kw):
    """Personaje 2D del reparto para dibujarlo DENTRO de una capa (así recibe el parallax de su plano)."""
    base = dict(v.cast_defs[nombre]); base.update(kw)
    seed = base.pop("seed", 0)
    return Character(nombre, x=x, y=y, scale=size, facing=facing, seed=seed, **base)


# =================================================================== reparto
v.cast("zodiaco", silhouette=True, eyes="ninguno", garment="abrigo:101218", hat="fedora", seed=9)                       # nunca se ve su cara
v.cast("periodista", color=0xFFEAC8A6, hair="corto_h:#5A3E28", glasses="redondas", body_color=0xFFE8E2D4,
       neckwear="corbata:negro", legs_color=0xFF2A2A30, shoe_color=0xFF2A1A12, seed=11)
v.cast("periodista2", color=0xFFF0D2B8, hair="moño:#3A2418", body_color=0xFF6A7A8A, legs_color=0xFF3A3A44,
       seed=12)                                                                  # sin vello facial


# =================================================================== utilería 1969
def guante(c, x, y, s=1.0, ang=0.0, pinza=0.0):
    """Mano con guante de cuero negro (vista de lado), dedos en pinza sujetando algo."""
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    puno = skia.Path(); puno.moveTo(-260, -40); puno.lineTo(-90, -52); puno.lineTo(-80, 46); puno.lineTo(-260, 40); puno.close()
    c.drawPath(puno, IL.lin(0, -50, 0, 50, [0xFF1E2230, 0xFF0A0C12])); c.drawPath(puno, IL.S(0xFF000000, 5))
    palm = skia.Path(); palm.moveTo(-100, -56); palm.cubicTo(-40, -76, 20, -60, 40, -30)
    palm.lineTo(60 - 20 * pinza, -10); palm.cubicTo(70, 20, 30, 56, -20, 58); palm.cubicTo(-70, 60, -100, 40, -100, -56); palm.close()
    c.drawPath(palm, IL.lin(0, -70, 0, 60, [0xFF2A2C34, 0xFF08090C])); c.drawPath(palm, IL.S(0xFF000000, 5))
    for q in range(3):                                    # dedos
        fy = -36 + q * 22
        c.drawRoundRect(skia.Rect.MakeXYWH(20, fy, 70 - 10 * q - 20 * pinza, 20), 10, 10, IL.P(0xFF14161C))
        c.drawRoundRect(skia.Rect.MakeXYWH(20, fy, 70 - 10 * q - 20 * pinza, 20), 10, 10, IL.S(0xFF000000, 4))
    th = skia.Path(); th.moveTo(-10, 40); th.quadTo(40, 50, 70 - 10 * pinza, 30); th.quadTo(40, 64, -20, 58); th.close()
    c.drawPath(th, IL.P(0xFF14161C)); c.drawPath(th, IL.S(0xFF000000, 4))
    c.drawPath(skia.Path().addArc(skia.Rect.MakeXYWH(-90, -60, 120, 40), 200, 100), IL.S(0xFF6A7088, 4, 0.5))   # brillo del cuero
    c.restore()


def tela(c, x, y, w, h, ang=0.0, s=1.0, rasgado=True):
    """Trozo de tela de camisa a rayas (sin manchas), con borde rasgado."""
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    p = skia.Path(); p.moveTo(-w / 2, -h / 2); p.lineTo(w / 2, -h / 2)
    n = 9
    for q in range(n + 1):
        yy = -h / 2 + h * q / n
        p.lineTo(w / 2 + ((q % 2) * 14 - 7 if rasgado else 0), yy)
    for q in range(n + 1):
        xx = w / 2 - w * q / n
        p.lineTo(xx, h / 2 + ((q % 2) * 12 - 6 if rasgado else 0))
    p.close()
    c.drawPath(p, IL.lin(0, -h / 2, 0, h / 2, [0xFFB8BCC4, 0xFF8A909C]))
    c.save(); c.clipPath(p, doAntiAlias=True)
    for q in range(-10, 12):
        c.drawLine(-w / 2 + q * 22, -h, -w / 2 + q * 22 + 40, h, IL.S(0xFF5A6478, 5, 0.7))
    c.restore()
    c.drawPath(p, IL.S(0xFF1A1A22, 4))
    c.restore()


def sobre(c, x, y, w=360, h=220, ang=0.0, abierto=0.0, texto=True, s=1.0):
    """Sobre de papel manila/blanco con la dirección escrita a mano; abierto 0..1 levanta la solapa."""
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    r = skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h)
    c.drawRect(r, IL.lin(0, -h / 2, 0, h / 2, [0xFFF2EAD8, 0xFFD8CCB2]))
    c.drawRect(r, IL.S(0xFF2A2420, 4))
    fl = skia.Path(); fl.moveTo(-w / 2, -h / 2); fl.lineTo(0, -h / 2 + h * 0.5 * (1 - 2 * abierto)); fl.lineTo(w / 2, -h / 2)
    c.drawPath(fl, IL.P(0xFFE2D8C0)); c.drawPath(fl, IL.S(0xFF2A2420, 3))
    if texto:
        for q in range(3):
            pth = skia.Path(); x0 = -w * 0.2; yy = h * 0.05 + q * 26
            pth.moveTo(x0, yy)
            for k in range(14):
                pth.lineTo(x0 + k * w * 0.035, yy + math.sin(k * 2.1 + q) * 5)
            c.drawPath(pth, IL.S(0xFF1A2A5A, 3))
        c.drawRect(skia.Rect.MakeXYWH(w / 2 - 70, -h / 2 + 16, 52, 60), IL.P(0xFF5A7A9A))     # sellos de correo
        c.drawRect(skia.Rect.MakeXYWH(w / 2 - 70, -h / 2 + 16, 52, 60), IL.S(0xFF2A2420, 3))
    c.restore()


def simbolo(c, x, y, r, col=ROJO, w=None, k=1.0, a=1.0):
    """Círculo con una cruz (el símbolo del Zodiaco). k: 0..1 se dibuja progresivamente."""
    w = w or r * 0.16
    p = IL.S(col, w, a)
    c.drawArc(skia.Rect.MakeXYWH(x - r, y - r, 2 * r, 2 * r), -90, 360 * clamp(k / 0.6), False, p)
    kk = clamp((k - 0.6) / 0.2)
    if kk > 0:
        c.drawLine(x, y - r * 1.25, x, y - r * 1.25 + 2.5 * r * kk, p)
    kk = clamp((k - 0.8) / 0.2)
    if kk > 0:
        c.drawLine(x - r * 1.25, y, x - r * 1.25 + 2.5 * r * kk, y, p)


def silueta_busto(c, x, y, s=1.0, tl=0.0, rim=AMBAR, rim_a=0.55, lentes=0.0, giro=0.0, capucha=False):
    """Busto del Zodiaco en sombra total: cabeza, hombros; contorno con luz cálida. lentes 0..1 = brillo de lentes."""
    c.save(); c.translate(x, y + math.sin(tl * 1.6) * 4); c.scale(s, s)
    body = skia.Path()
    body.moveTo(-330, 700); body.cubicTo(-330, 360, -260, 250, -120, 220)
    body.lineTo(-70, 150); body.lineTo(70, 150); body.lineTo(120, 220)
    body.cubicTo(260, 250, 330, 360, 330, 700); body.close()
    head = skia.Path()
    if capucha:
        head.moveTo(-120, 180); head.lineTo(-130, -170); head.lineTo(130, -170); head.lineTo(120, 180); head.close()
    else:
        head.addOval(skia.Rect.MakeXYWH(-115 + giro * 20, -150, 230, 300))
    for pth in (body, head):
        if rim_a > 0:
            g = IL.S(rim, 22, rim_a); IL.blur(g, 12)
            c.drawPath(pth, g)
        c.drawPath(pth, IL.P(0xFF06070C))
    if lentes > 0:
        for sx in (-50, 50):
            gx = sx + giro * 60
            halo(c, gx, -10, 60, 0xFFFFE6B0, 0.55 * lentes)
            c.drawOval(skia.Rect.MakeXYWH(gx - 34, -30, 68, 44), IL.S(0xFFFFE6B0, 4, 0.7 * lentes))
    c.restore()


def lampara(c, x, y, s, tl, encendida=1.0):
    """Lámpara de escritorio de brazo articulado con cono de luz volumétrico."""
    c.save(); c.translate(x, y); c.scale(s, s)
    c.drawOval(skia.Rect.MakeXYWH(-90, -20, 180, 40), IL.lin(0, -20, 0, 20, [0xFF3A4048, 0xFF14161A]))
    c.drawLine(0, -10, 60, -300, IL.S(0xFF2A2E36, 16)); c.drawLine(60, -300, 230, -380, IL.S(0xFF2A2E36, 16))
    hd = skia.Path(); hd.moveTo(200, -420); hd.lineTo(300, -380); hd.lineTo(300, -300); hd.lineTo(180, -330); hd.close()
    c.drawPath(hd, IL.lin(200, -420, 300, -300, [0xFF4A5260, 0xFF1A1E24])); c.drawPath(hd, IL.S(0xFF000000, 5))
    if encendida > 0:
        halo(c, 250, -330, 140, 0xFFFFE0A0, 0.6 * encendida)
        haz(c, 250, -320, 330, 360, 120, 900, 0xFFFFD890, 0.33 * encendida, blur_=30)
    c.restore()


# =================================================================== 1. HOOK
t_victima = 1.72
t_nunca = v.at("nunca")
t_california = v.at("California")


def h_pared(c, tl):
    """Pared del fondo con ventana de persianas; afuera, luces de la ciudad desenfocadas."""
    c.drawRect(BIG, IL.lin(0, 0, 0, H, [0xFF0A1222, 0xFF141A26]))
    win = skia.Rect.MakeXYWH(120, 200, 820, 900)
    c.drawRect(win, IL.lin(0, 200, 0, 1100, [0xFF0A1630, 0xFF1A2A4A]))
    c.save(); c.clipRect(win)
    bokeh(c, tl, n=26, seed=4, area=(120, 500, 940, 1100), r=(18, 46), a=0.5)
    c.restore()
    for q in range(22):                                       # persianas
        yy = 210 + q * 41
        c.drawRect(skia.Rect.MakeXYWH(120, yy, 820, 14), IL.lin(0, yy, 0, yy + 14, [0xFF3A4458, 0xFF1A2030]))
    c.drawRect(win, IL.S(0xFF05070C, 24))
    for q in range(10):                                       # luz de la calle filtrada por la persiana
        yy = 1250 + q * 40
        p = IL.P(AMBAR, 0.06); p.setBlendMode(skia.BlendMode.kScreen)
        c.drawRect(skia.Rect.MakeXYWH(-200, yy, 1500, 16), p)


def h_silueta(c, tl):
    silueta_busto(c, 520, 560, 1.15, tl, rim=AMBAR, rim_a=0.4, lentes=0.1 + 0.08 * math.sin(tl * 2.5))


def h_escritorio(c, tl):
    """Escritorio de madera iluminado por la lámpara; la mano enguantada mete el trozo de tela en el sobre."""
    top = 1180
    c.drawRect(skia.Rect.MakeLTRB(-900, top, W + 900, H + 900), IL.lin(0, top, 0, 1900, [0xFF4A2E1C, 0xFF1A0E08]))
    for q in range(9):
        c.drawLine(-900, top + 40 + q * q * 9, W + 900, top + 44 + q * q * 9, IL.S(0xFF2A180C, 3, 0.6))
    halo(c, 520, 1400, 520, 0xFFFFC870, 0.42)
    lampara(c, 140, 1260, 1.1, tl)
    k = smooth(tl / 1.5)                                     # tela entrando al sobre
    sobre(c, 560, 1420, 420, 250, ang=-4, abierto=1.0)
    c.save(); c.clipRect(skia.Rect.MakeLTRB(-900, -900, W + 900, 1300 + 70 * 0))   # la tela se oculta dentro del sobre
    tela(c, 560, 1240 + 110 * k, 210, 150, ang=-8 + 6 * k)
    c.restore()
    sobre_frente = skia.Path(); sobre_frente.moveTo(350, 1300); sobre_frente.lineTo(770, 1280)
    sobre_frente.lineTo(776, 1530); sobre_frente.lineTo(356, 1550); sobre_frente.close()
    guante(c, 560 + 40 * k, 1180 + 110 * k, 1.05, ang=60, pinza=0.6)
    sombra_suelo(c, 560, 1560, 520, a=0.35)
    c.drawLine(780, 1500, 960, 1460, IL.S(0xFF2A2A34, 12)); c.drawLine(780, 1500, 960, 1460, IL.S(0xFF5A6078, 3, 0.6))   # pluma


def h_frente(c, tl):
    """Primer plano desenfocado: cenicero con humo y taza."""
    c.drawOval(skia.Rect.MakeXYWH(-120, 1640, 380, 120), IL.P(0xFF2A2E36))
    c.drawRoundRect(skia.Rect.MakeXYWH(820, 1500, 220, 300), 30, 30, IL.lin(820, 0, 1040, 0, [0xFF6A5A48, 0xFF2A2018]))
    for q in range(3):
        p = skia.Path(); p.moveTo(60, 1650)
        for i in range(1, 10):
            p.lineTo(60 + math.sin(tl * 1.4 + i * 0.6 + q) * (10 + i * 8), 1650 - i * 70)
        g = IL.S(0xFFB8C0CC, 12, 0.25); IL.blur(g, 8)
        c.drawPath(p, g)


hook1 = Escena([Capa(6.0, h_pared, blur=7), Capa(2.2, h_silueta, blur=2.5), Capa(1.0, h_escritorio),
                Capa(0.5, h_frente, blur=10)], cam=mover(1.72, x=(-50, 40), y=(-20, 30), d=(0.0, 0.2)))

s = toma(0.0, "Hook · una mano con guante negro mete un trozo de tela en un sobre, bajo una lámpara de escritorio; la "
              "silueta del Zodiaco detrás, en sombra (2.5D: pared con persianas, silueta, escritorio, cenicero en "
              "primer plano) — texto LA CAMISA DE SU VÍCTIMA", grade=INTERIOR, fx_=fx(vignette=0.72))
s.draw(0, 3, hook1.draw, space="world_back")
titulo(s, 0.0, t_nunca, "LA CAMISA", 0.1, size=150, anim="none", col=AMARILLO, fade_out=0.0)
titulo(s, 0.0, t_nunca, "DE SU VÍCTIMA", 0.18, size=110, anim="none", fade_out=0.0)
s.sfx(0.0, "papel", -27)
s.sfx(0.0, "room", -31)
s.sfx(0.6, "ropa", -29)


def calle_cielo(c, tl, noche=True):
    IL.sky(c, 0xFF050A18, 0xFF0E1A34, 0xFF2A3450, y1=1100)
    IL.stars(c, tl, n=120, rect=(-300, -300, W + 300, 700), milky=False, bright=0.35)
    for i in range(16):                                        # colinas con luces de la ciudad
        x = -300 + i * 110
        hh = 120 + 90 * math.sin(i * 1.3) + 60 * math.sin(i * 0.5)
        c.drawRect(skia.Rect.MakeXYWH(x, 1000 - hh, 112, hh + 200), IL.P(0xFF0A1020))
        for q in range(4):
            halo(c, x + 20 + q * 24, 1010 - hh * 0.6 + (q % 2) * 30, 9, AMBAR if q % 3 else 0xFFBFD4FF, 0.5)


def victorianas(c, tl, x0=-300, n=6, base=1180, neon=True, seed=0):
    """Fila de casas victorianas de San Francisco con ventanas encendidas y letreros de neón."""
    cols = (0xFF2A3448, 0xFF34303E, 0xFF283A3A, 0xFF3A3040)
    for i in range(n):
        x = x0 + i * 260
        h = 560 + (i * 97 + seed) % 180
        col = cols[(i + seed) % 4]
        c.drawRect(skia.Rect.MakeXYWH(x, base - h, 250, h), IL.lin(x, 0, x + 250, 0, [IL.mix(col, 0xFFFFFFFF, 0.08), IL.mix(col, 0xFF000000, 0.35)]))
        roof = skia.Path(); roof.moveTo(x - 10, base - h); roof.lineTo(x + 125, base - h - 110); roof.lineTo(x + 260, base - h); roof.close()
        c.drawPath(roof, IL.P(IL.mix(col, 0xFF000000, 0.4))); c.drawPath(roof, IL.S(0xFF05070C, 4))
        bay = skia.Path(); bay.moveTo(x + 40, base - h + 80); bay.lineTo(x + 210, base - h + 80); bay.lineTo(x + 230, base - h + 380)
        bay.lineTo(x + 20, base - h + 380); bay.close()
        c.drawPath(bay, IL.P(IL.mix(col, 0xFFFFFFFF, 0.05))); c.drawPath(bay, IL.S(0xFF05070C, 4))
        for wy in range(2):
            for wx in range(3):
                on = ((i * 5 + wx * 3 + wy + seed) % 4) != 0
                r = skia.Rect.MakeXYWH(x + 55 + wx * 52, base - h + 120 + wy * 150, 38, 100)
                c.drawRect(r, IL.P(0xFFFFC870 if on else 0xFF0A0E18, 0.9 if on else 1))
                if on:
                    halo(c, r.centerX(), r.centerY(), 60, AMBAR, 0.18)
                c.drawRect(r, IL.S(0xFF05070C, 3))
        c.drawRect(skia.Rect.MakeXYWH(x, base - h, 250, h), IL.S(0xFF05070C, 4))
        c.drawRect(skia.Rect.MakeXYWH(x, base - 160, 250, 160), IL.P(0xFF000000, 0.35))      # oclusión abajo
        if neon and i % 3 == 1:
            txt = ("HOTEL", "BAR", "CAFE")[(i + seed) % 3]
            f = font(SERIF_B, 54)
            colr = (0xFF6AC8FF, AMBAR, 0xFFB8F0FF)[(i + seed) % 3]
            fl = 0.85 + 0.15 * math.sin(tl * 23 + i) * (1 if (i % 2) else 0)
            g = IL.P(colr, 0.55 * fl); IL.blur(g, 14)
            c.drawString(txt, x + 60, base - 210, f, g)
            c.drawString(txt, x + 60, base - 210, f, IL.P(0xFFFFFFFF, 0.9 * fl))
            halo(c, x + 125, base - 230, 180, colr, 0.25 * fl)


def farola(c, x, y, tl, s=1.0, haz_a=0.3):
    """Farola de sodio con luz ámbar volumétrica hacia el suelo."""
    c.save(); c.translate(x, y); c.scale(s, s)
    c.drawRect(skia.Rect.MakeXYWH(-10, -700, 20, 700), IL.lin(-10, 0, 10, 0, [0xFF3A404C, 0xFF14181E]))
    c.drawLine(0, -700, 120, -740, IL.S(0xFF2A2E36, 14))
    c.drawRoundRect(skia.Rect.MakeXYWH(90, -760, 90, 34), 14, 14, IL.P(0xFF2A2E36))
    halo(c, 135, -728, 160, AMBAR, 0.6)
    halo(c, 135, -728, 50, 0xFFFFF0C0, 0.9)
    haz(c, 135, -720, 135, 0, 60, 560, AMBAR, haz_a, blur_=34)
    c.restore()


def asfalto(c, tl, y0=1180, luces=()):
    """Asfalto mojado con reflejos verticales de las luces."""
    c.drawRect(skia.Rect.MakeLTRB(-900, y0, W + 900, H + 900), IL.lin(0, y0, 0, 1900, [0xFF141C2C, 0xFF080C14]))
    c.drawRect(skia.Rect.MakeLTRB(-900, y0, W + 900, y0 + 24), IL.P(0xFF3A4252))           # bordillo
    for (x, col, a) in luces:
        reflejo(c, x, y0 + 30, 70, 700, col, a)
    for q in range(10):                                       # charcos
        xx = (q * 263) % 1300 - 100
        c.drawOval(skia.Rect.MakeXYWH(xx, y0 + 120 + (q * 71) % 500, 200, 30), IL.P(0xFF6A7A9A, 0.08))


def h2_fondo(c, tl):
    calle_cielo(c, tl)


def h2_casas(c, tl):
    victorianas(c, tl, x0=-420, n=7, base=1150, seed=2)


def h2_medio(c, tl):
    farola(c, 820, 1200, tl, 1.0)
    asfalto(c, tl, 1200, luces=((955, AMBAR, 0.4), (200, 0xFF6AC8FF, 0.2)))


def buzon(c, x, y, s=1.0):
    """Buzón azul de la calle (EE. UU., 1969)."""
    c.save(); c.translate(x, y); c.scale(s, s)
    body = skia.Path(); body.moveTo(-150, 0); body.lineTo(-150, -420); body.quadTo(-150, -520, 0, -520)
    body.quadTo(150, -520, 150, -420); body.lineTo(150, 0); body.close()
    c.drawPath(body, IL.lin(-150, 0, 150, 0, [0xFF2A5A9A, 0xFF1A3A6A, 0xFF0E2040], [0, 0.55, 1]))
    c.drawPath(body, IL.S(0xFF05070C, 6))
    c.drawRect(skia.Rect.MakeXYWH(-110, -410, 220, 36), IL.P(0xFF0A1428)); c.drawRect(skia.Rect.MakeXYWH(-110, -410, 220, 36), IL.S(0xFF05070C, 4))
    f = font(SERIF_B, 40)
    c.drawString("U.S. MAIL", -f.measureText("U.S. MAIL") / 2, -300, f, IL.P(0xFFE8EEF8))
    c.drawPath(skia.Path().addArc(skia.Rect.MakeXYWH(-140, -510, 120, 200), 190, 60), IL.S(0xFF8AB0E8, 6, 0.5))   # reflejo ámbar/azul
    for sx in (-120, 90):
        c.drawRect(skia.Rect.MakeXYWH(sx, 0, 30, 60), IL.P(0xFF14181E))
    c.restore()


def h2_buzon(c, tl):
    buzon(c, 430, 1480, 1.05)
    sombra_suelo(c, 430, 1530, 420, a=0.5, sx=-60)
    k = smooth(tl / 0.55)
    g = smooth((tl - 0.55) / 0.3)                            # el sobre cae por la ranura
    c.save(); c.clipRect(skia.Rect.MakeLTRB(-900, -900, W + 900, 1060 + 0))
    sobre(c, 420, 700 + 260 * k + 160 * g, 300, 180, ang=-80 + 10 * k, s=0.9)
    c.restore()
    guante(c, 300 - 60 * g, 640 + 260 * k, 1.0, ang=70, pinza=0.5 - 0.5 * g)


def h2_frente(c, tl):
    lluvia(c, tl, n=70, largo=150, ang=10, a=0.35, vel=2600, grosor=4, seed=3)
    c.drawRect(skia.Rect.MakeXYWH(-80, -200, 90, 2400), IL.lin(-80, 0, 10, 0, [0xFF1A1E26, 0xFF0A0C10]))


hook2 = Escena([Capa(10, h2_fondo, blur=5), Capa(4.0, h2_casas, blur=3), Capa(2.0, h2_medio, blur=1.2),
                Capa(1.0, h2_buzon), Capa(1.0, lambda c, tl: lluvia(c, tl, n=140, largo=60, a=0.3, seed=7)),
                Capa(0.5, h2_frente, blur=6)],
               cam=mover(1.12, x=(90, -60), d=(0.0, 0.1)))

s = toma(t_victima, "Hook · el sobre cae en un buzón azul de una calle de San Francisco bajo la lluvia (2.5D: cielo y "
                    "colinas, casas victorianas con neón, farola ámbar, buzón, lluvia en primer plano)",
         ambient="rain", fx_=fx(vignette=0.72))
s.draw(0, 3, hook2.draw, space="world_back")
titulo(s, 0.0, 1.12, "LA CAMISA", 0.1, size=150, anim="none", col=AMARILLO, fade_out=0.0)
titulo(s, 0.0, 1.12, "DE SU VÍCTIMA", 0.18, size=110, anim="none", fade_out=0.0)
s.sfx(0.6, "drop", -28)


def r_fondo(c, tl):
    """Redacción de 1969 al fondo: ventanales nocturnos, lámparas de techo."""
    c.drawRect(BIG, IL.lin(0, 0, 0, H, [0xFF141A24, 0xFF20242C]))
    for q in range(4):
        x = -100 + q * 340
        c.drawRect(skia.Rect.MakeXYWH(x, 200, 300, 700), IL.lin(0, 200, 0, 900, [0xFF0A1630, 0xFF1A2A4A]))
        c.save(); c.clipRect(skia.Rect.MakeXYWH(x, 200, 300, 700))
        bokeh(c, tl, n=8, seed=q + 10, area=(x, 500, x + 300, 900), r=(10, 26), a=0.45)
        c.restore()
        c.drawRect(skia.Rect.MakeXYWH(x, 200, 300, 700), IL.S(0xFF05070C, 18))
    for q in range(5):
        x = -60 + q * 280
        c.drawRect(skia.Rect.MakeXYWH(x, 60, 200, 22), IL.P(0xFFF0F4E8))
        haz(c, x + 100, 82, x + 100, 1100, 180, 700, 0xFFE8F0D8, 0.12, blur_=40)


def r_medio(c, tl):
    """Escritorios con máquinas de escribir, humo de cigarro y periodistas al fondo."""
    for q in range(3):
        x = 60 + q * 380
        c.drawRect(skia.Rect.MakeXYWH(x - 160, 1120, 320, 40), IL.P(0xFF4A3424))
        c.drawRect(skia.Rect.MakeXYWH(x - 160, 1160, 320, 300), IL.P(0xFF2A1E16))
        c.drawRoundRect(skia.Rect.MakeXYWH(x - 80, 1040, 160, 90), 14, 14, IL.P(0xFF2A2E36))
        halo(c, x, 1000, 160, 0xFFFFD890, 0.2)
    pj("periodista2", 820, 1130, 0.62, -1).draw(c, tl + 3)
    pj("periodista", 260, 1130, 0.6, 1).draw(c, tl + 1)
    niebla(c, tl, 700, 1100, a=0.12, col=0xFFC8CCD4, vel=14, seed=2)


def maquina(c, x, y, s=1.0):
    """Máquina de escribir de los 60."""
    c.save(); c.translate(x, y); c.scale(s, s)
    c.drawRoundRect(skia.Rect.MakeXYWH(-230, -150, 460, 170), 30, 30, IL.lin(0, -150, 0, 20, [0xFF4A5A5A, 0xFF1E2626]))
    c.drawRoundRect(skia.Rect.MakeXYWH(-230, -150, 460, 170), 30, 30, IL.S(0xFF05070C, 5))
    c.drawRoundRect(skia.Rect.MakeXYWH(-260, -200, 520, 50), 22, 22, IL.P(0xFF1A1E22)); c.drawRoundRect(skia.Rect.MakeXYWH(-260, -200, 520, 50), 22, 22, IL.S(0xFF05070C, 4))
    c.drawRect(skia.Rect.MakeXYWH(-150, -330, 300, 140), IL.P(0xFFF2EEE4)); c.drawRect(skia.Rect.MakeXYWH(-150, -330, 300, 140), IL.S(0xFF2A2420, 3))
    for r_ in range(3):
        for k in range(10):
            c.drawCircle(-170 + k * 38 + r_ * 12, -100 + r_ * 36, 14, IL.P(0xFFE8E4D8)); c.drawCircle(-170 + k * 38 + r_ * 12, -100 + r_ * 36, 14, IL.S(0xFF05070C, 3))
    c.restore()


def r_escritorio(c, tl):
    """Escritorio en primer término: máquina de escribir, teléfono, una mano abre el sobre."""
    top = 1240
    c.drawRect(skia.Rect.MakeLTRB(-900, top, W + 900, H + 900), IL.lin(0, top, 0, 1900, [0xFF5A3E28, 0xFF24160C]))
    halo(c, 500, 1420, 520, 0xFFFFD890, 0.35)
    maquina(c, 200, 1330, 0.8)
    c.drawRoundRect(skia.Rect.MakeXYWH(760, 1260, 180, 90), 30, 30, IL.P(0xFF14161A))      # teléfono
    c.drawRoundRect(skia.Rect.MakeXYWH(740, 1230, 220, 50), 24, 24, IL.P(0xFF22252C))
    k = smooth(tl / 0.9)
    sobre(c, 560, 1500, 400, 240, ang=6, abierto=k)
    c.save(); c.translate(560 + 120, 1390); c.rotate(-30 + 40 * k)       # abrecartas (no arma) + mano
    c.drawRect(skia.Rect.MakeXYWH(-10, -150, 20, 150), IL.P(0xFFC8CCD4)); c.drawRect(skia.Rect.MakeXYWH(-10, -150, 20, 150), IL.S(0xFF05070C, 3))
    c.restore()
    c.save(); c.translate(720 + 40 * k, 1350); c.rotate(-20)
    c.drawRoundRect(skia.Rect.MakeXYWH(-40, -50, 130, 100), 46, 46, IL.P(0xFFEAC8A6)); c.drawRoundRect(skia.Rect.MakeXYWH(-40, -50, 130, 100), 46, 46, IL.S(INK, 5))
    c.drawRect(skia.Rect.MakeXYWH(80, -56, 200, 112), IL.P(0xFFE8E2D4)); c.drawRect(skia.Rect.MakeXYWH(80, -56, 200, 112), IL.S(INK, 5))
    c.restore()
    if tl > 0.7:                                               # asoma la tela
        tela(c, 520, 1420 - 50 * smooth((tl - 0.7) / 0.6), 150, 90, ang=-6)


def r_frente(c, tl):
    for q in range(6):
        c.drawRect(skia.Rect.MakeXYWH(-160 + q * 6, 1560 - q * 26, 440, 26), IL.lin(0, 0, 440, 0, [0xFFD8D2C4, 0xFFA8A296]))
    f = font(SERIF_B, 60)
    c.drawString("CHRONICLE", -120, 1560 - 6 * 26 - 10, f, IL.P(0xFF1A1A1A, 0.85))


hook3 = Escena([Capa(7.0, r_fondo, blur=6), Capa(2.6, r_medio, blur=3), Capa(1.0, r_escritorio),
                Capa(0.55, r_frente, blur=8)],
               cam=mover(1.9, x=(-60, 30), d=(0.0, 0.18), rot=(-1.5, 1.0)))


def estampa(c, tl, u=None):
    """El símbolo se imprime en rojo sobre la pantalla, como un sello."""
    if tl < 0.0:
        return
    k = smooth(tl / 0.12)
    sc = 1.5 - 0.5 * k
    c.save(); c.translate(475, 980); c.scale(sc, sc)
    g = IL.S(ROJO, 70, 0.35 * k); IL.blur(g, 30)
    c.drawCircle(0, 0, 300, g)
    simbolo(c, 0, 0, 300, col=ROJO, w=46, k=1.0, a=0.92 * k)
    r = np.random.default_rng(3)
    for q in range(40):                                       # textura de tinta (huecos del sello)
        a = r.uniform(0, 2 * math.pi); rr = r.uniform(250, 350)
        c.drawCircle(math.cos(a) * rr, math.sin(a) * rr, r.uniform(3, 9), IL.P(0xFF0A0E18, 0.6 * k))
    c.restore()


s = toma(t_nunca, "Hook · redacción de un periódico de 1969: una mano abre el sobre y asoma la tela; en NUNCA LO "
                  "ATRAPARON el círculo con la cruz se imprime en rojo sobre la pantalla + golpe grave (2.5D: "
                  "ventanales, escritorios con periodistas y humo, escritorio, periódicos en primer plano)",
         grade=INTERIOR, ambient="room", fx_=fx(vignette=0.74))
s.draw(0, 3, hook3.draw, space="world_back")
s.draw(0.08, 3, lambda c, tl, u: estampa(c, tl - 0.08), space="screen")
titulo(s, 0.05, 1.9, "NUNCA LO", 0.1, size=150, col=BLANCO)
titulo(s, 0.15, 1.9, "ATRAPARON", 0.18, size=150, col=AMARILLO)
s.sfx(0.08, "golpe_grave", -18)
s.sfx(0.0, "maquina_escribir", -30)
s.sfx(0.3, "papel", -29)


# =================================================================== 7. EL TAXI (San Francisco, octubre de 1969)
t_semanas = v.at("Semanas después")
t_subio = v.at("subió a un")
t_disparo = 55.88
t_conductor = 57.12
t_arranco = v.at("arrancó")
t_dias = v.at("Días después")
t_llego = v.at("ese pedazo llegó")
t_carta = v.at("dentro de una")


def sf_fondo(c, tl):
    calle_cielo(c, tl)
    for q in range(5):                                          # niebla iluminada sobre la ciudad
        halo(c, 100 + q * 250, 980, 260, 0xFF3A5070, 0.35)


def sf_casas_lejos(c, tl):
    victorianas(c, tl, x0=-500, n=8, base=1120, seed=5)
    niebla(c, tl, 900, 1150, a=0.18, col=0xFF8AA0C0, vel=18, seed=4)


def sf_medio(c, tl, cables=True):
    for i, x in enumerate((-60, 520, 1100)):
        farola(c, x, 1210, tl + i, 0.95, haz_a=0.28)
    if cables:                                                  # cables del tranvía
        for q in range(3):
            c.drawPath(skia.Path().addArc(skia.Rect.MakeXYWH(-400, 300 + q * 30, 2000, 400), 200, 140), IL.S(0xFF05070C, 3))


def sf_calle(c, tl):
    asfalto(c, tl, 1210, luces=((70, AMBAR, 0.35), (650, AMBAR, 0.35), (300, 0xFF6AC8FF, 0.18), (900, 0xFFB8F0FF, 0.15)))


def sf1_silueta(c, tl):
    zx = 700 - 60 * tl
    z = pj("zodiaco", zx, 1500, 0.72, -1)
    z.do(0, 5, "walk", **{"from": zx, "to": zx - 0.01})
    sombra_suelo(c, zx, 1505, 220, a=0.5, sx=-40)
    reflejo(c, zx, 1515, 40, 200, 0xFF0A0E18, 0.5)
    z.draw(c, tl)


def sf_lluvia_cerca(c, tl):
    lluvia(c, tl, n=60, largo=170, ang=9, a=0.4, vel=2800, grosor=5, seed=11)
    c.drawRect(skia.Rect.MakeXYWH(980, -300, 110, 2600), IL.lin(980, 0, 1090, 0, [0xFF0A0C10, 0xFF1A1E26]))   # poste


s = toma(t_semanas, "San Francisco de noche, octubre de 1969: la cámara avanza entre la lluvia por una calle con casas "
                    "victorianas, neón y farolas ámbar (2.5D, 6 capas) — texto SAN FRANCISCO · 1969",
         ambient="rain", fx_=fx(vignette=0.72))
sf1 = Escena([Capa(10, sf_fondo, blur=5), Capa(4.5, sf_casas_lejos, blur=2.5), Capa(2.0, sf_medio, blur=1),
              Capa(1.0, sf_calle), Capa(1.0, sf1_silueta),
              Capa(1.4, lambda c, tl: lluvia(c, tl, n=160, largo=70, a=0.3, seed=2), blur=1),
              Capa(0.55, sf_lluvia_cerca, blur=7)],
             cam=mover(1.52, x=(0, 30), y=(40, 0), d=(0.0, 0.32)))
s.draw(0, 3, sf1.draw, space="world_back")
titulo(s, 0.05, 1.5, "SAN FRANCISCO", 0.1, size=120)
titulo(s, 0.2, 1.5, "OCTUBRE · 1969", 0.17, size=90, col=AMARILLO)
s.sfx(0.0, "city", -30)


def taxi(c, x, y, s=1.0, tl=0.0, faros=1.0, letrero=1.0, puerta=0.0, flash=0.0, rueda=0.0):
    """Taxi amarillo de 1969 visto de lado (mira a la izquierda)."""
    c.save(); c.translate(x, y); c.scale(s, s)
    sombra_suelo(c, 0, 0, 900, a=0.6)
    body = skia.Path(); body.moveTo(-430, -40); body.lineTo(-440, -170); body.quadTo(-430, -200, -380, -205)
    body.lineTo(-240, -215); body.lineTo(-160, -330); body.lineTo(170, -335); body.lineTo(260, -215)
    body.lineTo(420, -205); body.quadTo(450, -190, 445, -120); body.lineTo(440, -40); body.close()
    c.drawPath(body, IL.lin(0, -335, 0, -40, [0xFFFFD040, 0xFFE8A818, 0xFF8A5A0A], [0, 0.55, 1]))
    c.drawPath(body, IL.S(0xFF05070C, 6))
    c.drawLine(-430, -140, 440, -140, IL.S(0xFFFFF0A0, 4, 0.5))                       # brillo de la carrocería
    for (a, b) in ((-230, -20), (10, 240)):                                           # ventanas
        win = skia.Path(); win.moveTo(a, -215); win.lineTo(a + (60 if a < 0 else 0), -318); win.lineTo(b - (0 if a < 0 else 70), -318); win.lineTo(b, -215); win.close()
        c.drawPath(win, IL.lin(0, -318, 0, -215, [0xFF1A2A40, 0xFF0A1220])); c.drawPath(win, IL.S(0xFF05070C, 5))
        if flash > 0:
            c.drawPath(win, IL.P(0xFFFFF4D0, 0.85 * flash))
    if puerta > 0:                                                                     # puerta trasera abierta
        c.drawRect(skia.Rect.MakeXYWH(30, -320, 200 * puerta, 280), IL.P(0xFF0A0E16))
    c.drawLine(0, -210, 0, -50, IL.S(0xFF6A4A0A, 4))
    c.drawRect(skia.Rect.MakeXYWH(-460, -90, 920, 34), IL.lin(0, -90, 0, -56, [0xFFE8ECF4, 0xFF7A808C]))   # parachoques cromado
    for wx in (-270, 290):
        c.save(); c.translate(wx, -40); c.rotate(rueda)
        c.drawCircle(0, 0, 76, IL.P(0xFF0A0A0E)); c.drawCircle(0, 0, 40, IL.lin(-40, 0, 40, 0, [0xFFD8DCE4, 0xFF6A707C]))
        c.drawLine(-30, 0, 30, 0, IL.S(0xFF3A3E48, 6))
        c.restore()
    c.drawRect(skia.Rect.MakeXYWH(-60, -380, 120, 46), IL.P(IL.mix(0xFF3A3020, 0xFFFFF0C0, letrero)))    # letrero TAXI
    f = font(FONT_ANTON, 38)
    c.drawString("TAXI", -f.measureText("TAXI") / 2, -343, f, IL.P(0xFF1A1206))
    c.drawRect(skia.Rect.MakeXYWH(-60, -380, 120, 46), IL.S(0xFF05070C, 4))
    if letrero > 0:
        halo(c, 0, -357, 120, 0xFFFFF0C0, 0.35 * letrero)
    if faros > 0:
        halo(c, -440, -130, 70, 0xFFFFF4D8, 0.8 * faros)
        haz(c, -440, -130, -1300, -20, 40, 520, 0xFFFFF0D0, 0.4 * faros, blur_=30)
        halo(c, 445, -130, 40, 0xFFFF8A2A, 0.6)                                       # luces traseras ámbar
    c.restore()


def t2_taxi(c, tl):
    k = smooth(tl / 0.7)
    x = 1500 - 980 * k                                                                 # el taxi llega y se detiene
    if tl > 0.6:                                                                       # la silueta camina a la puerta trasera
        ks = smooth((tl - 0.6) / 0.8)
        zx = 1000 - 330 * ks
        z = pj("zodiaco", zx, 1370 - 30 * smooth((tl - 1.4) / 0.4), 0.8, -1)
        z.do(0, 5, "walk" if ks < 1 else "pose", **({"from": zx, "to": zx - 0.01} if ks < 1 else {"name": "neutral"}))
        c.saveLayerAlpha(None, int(255 * (1 - smooth((tl - 1.45) / 0.3))))
        sombra_suelo(c, zx, 1372, 200, a=0.5)
        z.draw(c, tl)
        c.restore()
    taxi(c, x, 1420, 0.9, tl, puerta=smooth((tl - 1.0) / 0.25) * (1 - smooth((tl - 1.6) / 0.2)),
         rueda=-(1 - k) * 300)
    reflejo(c, x - 396, 1440, 60, 380, 0xFFFFF0D0, 0.3)
    reflejo(c, x, 1440, 70, 300, 0xFFFFD040, 0.2)


s = toma(t_subio, "Un taxi amarillo de 1969 se detiene junto a la acera mojada; una silueta sube al asiento trasero "
                  "(travelling lateral 2.5D, faros atravesando la lluvia)", ambient="rain", fx_=fx(vignette=0.72))
sf2 = Escena([Capa(10, sf_fondo, blur=5), Capa(4.0, lambda c, tl: victorianas(c, tl, x0=-640, n=9, base=1150, seed=8),
                                               blur=2.5),
              Capa(2.0, lambda c, tl: sf_medio(c, tl + 4, cables=False), blur=1), Capa(1.0, sf_calle),
              Capa(1.0, t2_taxi), Capa(0.6, sf_lluvia_cerca, blur=6)],
             cam=mover(1.98, x=(-120, 80), y=(-130, -120), d=(0.05, 0.12)))
s.draw(0, 3, sf2.draw, space="world_back")
s.sfx(0.0, "motor", -27) if "motor" in __import__("sfx").LIB else s.sfx(0.0, "rumble", -29)
s.sfx(0.95, "click", -28)
s.sfx(1.6, "knock", -30)


def t3_esquina(c, tl):
    """Esquina lejana: el taxi detenido bajo una farola; un destello dentro y corte a negro."""
    asfalto(c, tl, 1240, luces=((600, AMBAR, 0.4), (330, 0xFFFFF0D0, 0.25)))
    farola(c, 470, 1250, tl, 0.9, haz_a=0.35)
    fl = 1.0 if 0.52 < tl < 0.6 else 0.0
    taxi(c, 520, 1330, 0.42, tl, faros=1.0, flash=fl)
    if fl:
        halo(c, 520, 1260, 260, 0xFFFFF4D0, 0.5)


s = toma(t_disparo, "Desde lejos, entre la lluvia, el taxi detenido en una esquina: un destello lejano dentro del "
                    "auto y corte a negro (no se ve el ataque)", ambient="rain", fx_=fx(vignette=0.8))
sf3 = Escena([Capa(10, sf_fondo, blur=6), Capa(3.5, lambda c, tl: victorianas(c, tl, x0=-300, n=6, base=1180, seed=3),
                                               blur=3),
              Capa(1.0, t3_esquina), Capa(0.7, lambda c, tl: lluvia(c, tl, n=180, largo=80, a=0.35, seed=5), blur=1.5),
              Capa(0.45, lambda c, tl: (c.drawRect(skia.Rect.MakeXYWH(-200, -300, 240, 2600), IL.P(0xFF06080C)),
                                        c.drawRect(skia.Rect.MakeXYWH(-200, 1500, 1500, 900), IL.P(0xFF06080C, 0.8))),
                   blur=12)],
             cam=mover(1.24, x=(30, -10), d=(0.0, 0.16)))
s.draw(0, 3, sf3.draw, space="world_back")
s.draw(0.62, 3, lambda c, tl, u: c.drawRect(BIG, IL.P(0xFF000000)), space="screen")
s.sfx(0.53, "thud", -30)


def t4_letrero(c, tl):
    """El letrero TAXI encendido bajo la lluvia... parpadea y se apaga."""
    c.drawRect(BIG, IL.lin(0, 0, 0, H, [0xFF0A0E18, 0xFF141A28]))
    on = 1.0 if tl < 0.35 else (0.0 if (tl > 0.75 or int(tl * 18) % 2) else 0.7)
    taxi(c, 470, 1520, 2.6, tl, faros=0.0, letrero=on)
    for q in range(30):
        h = (q * 7919) % 1000 / 1000
        g = (q * 3571) % 1000 / 1000
        c.drawCircle(80 + h * 900, 200 + g * 900, 6 + 8 * g, IL.P(0xFFCFE0F4, 0.25))         # gotas en el techo


s = toma(t_conductor, "Primer plano bajo la lluvia: el letrero TAXI del techo parpadea y se apaga", ambient="rain",
         fx_=fx(vignette=0.82))
sf4 = Escena([Capa(6, lambda c, tl: (IL.sky(c, 0xFF050A18, 0xFF0E1A34, 0xFF1A2440, y1=1200),
                                     bokeh(c, tl, n=24, seed=8, area=(-100, 300, 1180, 1300), r=(30, 80), a=0.35)),
                   blur=8),
              Capa(1.0, t4_letrero), Capa(0.6, lambda c, tl: lluvia(c, tl, n=60, largo=160, a=0.4, grosor=5, seed=9),
                                         blur=5)],
             cam=mover(1.1, x=(-40, 40), d=(0.0, 0.12)))
s.draw(0, 3, sf4.draw, space="world_back")
s.sfx(0.4, "neon", -30)


def t5_tela(c, tl):
    """Manos con guantes arrancan un trozo de tela de camisa (sin sangre), en la oscuridad."""
    c.drawRect(BIG, IL.P(0xFF06080E))
    halo(c, 520, 640, 560, 0xFF6A8AB8, 0.3)
    k = smooth((tl - 0.35) / 0.25)
    c.save(); c.translate(520, 640); c.scale(1.15, 1.15)
    tela(c, -110 - 30 * k, 0, 220, 250, ang=-4 - 10 * k, rasgado=False)
    tela(c, 110 + 60 * k, 10 + 30 * k, 200, 240, ang=6 + 14 * k, rasgado=True)
    guante(c, -200 - 30 * k, -40, 0.9, ang=-10, pinza=0.8)
    guante(c, 220 + 60 * k, -10 + 30 * k, 0.9, ang=190, pinza=0.8)
    c.restore()


s = toma(t_arranco, "En la penumbra, manos enguantadas arrancan un trozo de tela de camisa (sin sangre)",
         grade=NOCHE, fx_=fx(vignette=0.85))
sf5 = Escena([Capa(4, lambda c, tl: (c.drawRect(BIG, IL.P(0xFF06080E)), bokeh(c, tl, n=10, seed=21, area=(0, 200, 1080, 1500),
                                                                             r=(40, 90), a=0.2)), blur=10),
              Capa(1.0, t5_tela), Capa(0.6, lambda c, tl: lluvia(c, tl, n=40, largo=140, a=0.25, grosor=4, seed=4), blur=6)],
             cam=mover(1.58, x=(20, -20), d=(0.0, 0.22)))
s.draw(0, 3, sf5.draw, space="world_back")
s.sfx(0.38, "rasgar", -24)


def chronicle_edificio(c, tl):
    """Edificio del San Francisco Chronicle al amanecer, con niebla y su torre del reloj."""
    IL.sky(c, 0xFF2A3450, 0xFF6A6A80, 0xFFD8A878, y1=1200)
    c.drawRect(skia.Rect.MakeXYWH(140, 380, 720, 900), IL.lin(140, 0, 860, 0, [0xFF6A6058, 0xFF3A322C]))
    c.drawRect(skia.Rect.MakeXYWH(390, 120, 220, 300), IL.lin(390, 0, 610, 0, [0xFF7A7066, 0xFF3A322C]))
    c.drawCircle(500, 250, 70, IL.P(0xFFF2E8D0)); c.drawCircle(500, 250, 70, IL.S(0xFF1A1612, 5))
    c.drawLine(500, 250, 500, 200, IL.S(0xFF1A1612, 6)); c.drawLine(500, 250, 536, 262, IL.S(0xFF1A1612, 6))
    for r_ in range(6):
        for k in range(6):
            on = (r_ * 3 + k) % 5 == 0
            c.drawRect(skia.Rect.MakeXYWH(180 + k * 110, 460 + r_ * 130, 60, 80), IL.P(0xFFFFC870 if on else 0xFF1A1E26))
    f = font(SERIF_B, 50)
    c.drawString("THE CHRONICLE", 500 - f.measureText("THE CHRONICLE") / 2, 1250, f, IL.P(0xFFE8E2D4))
    c.drawRect(skia.Rect.MakeXYWH(140, 380, 720, 900), IL.S(0xFF05070C, 5))


def t6_camion(c, tl):
    asfalto(c, tl, 1300, luces=((470, 0xFFFFD8A0, 0.2),))
    k = smooth(tl / 1.6)
    x = -400 + 700 * k                                                                    # furgoneta de correo
    c.save(); c.translate(x, 1520)
    sombra_suelo(c, 0, 0, 560, a=0.5)
    c.drawRoundRect(skia.Rect.MakeXYWH(-260, -330, 520, 300), 30, 30, IL.lin(0, -330, 0, -30, [0xFFE8EEF4, 0xFF9AA4B4]))
    c.drawRect(skia.Rect.MakeXYWH(-260, -190, 520, 30), IL.P(0xFF2A5A9A))
    c.drawRoundRect(skia.Rect.MakeXYWH(-260, -330, 520, 300), 30, 30, IL.S(0xFF05070C, 5))
    c.drawRect(skia.Rect.MakeXYWH(150, -300, 90, 100), IL.P(0xFF1A2A40))
    for wx in (-160, 160):
        c.drawCircle(wx, -30, 50, IL.P(0xFF0A0A0E)); c.drawCircle(wx, -30, 22, IL.P(0xFF8A909C))
    f = font(SERIF_B, 34)
    c.drawString("U.S. MAIL", -200, -220, f, IL.P(0xFF2A5A9A))
    c.restore()


s = toma(t_dias, "Días después, al amanecer con niebla: una furgoneta de correo llega al edificio del periódico "
                 "(2.5D: cielo, edificio con torre del reloj, niebla, calle, furgoneta) — texto DÍAS DESPUÉS",
         grade=DIA, ambient="city", fx_=fx(vignette=0.66))
sf6 = Escena([Capa(8, lambda c, tl: IL.sky(c, 0xFF2A3450, 0xFF6A6A80, 0xFFD8A878, y1=1200), blur=4),
              Capa(3.0, chronicle_edificio, blur=2),
              Capa(2.0, lambda c, tl: niebla(c, tl, 1000, 1400, a=0.35, col=0xFFE0D8D0, vel=26, seed=9), blur=4),
              Capa(1.0, t6_camion), Capa(0.6, lambda c, tl: niebla(c, tl, 1500, 1900, a=0.3, col=0xFFE0D8D0, vel=40,
                                                                  seed=3), blur=8)],
             cam=mover(1.86, x=(-60, 60), y=(30, -10), d=(0.0, 0.14)))
s.draw(0, 3, sf6.draw, space="world_back")
titulo(s, 0.05, 1.8, "DÍAS DESPUÉS", 0.1, size=110)
s.sfx(0.0, "rumble", -30)


def t7_fondo(c, tl):
    r_fondo(c, tl + 5)


def t7_medio(c, tl):
    for q in range(4):
        x = -100 + q * 360
        c.drawRect(skia.Rect.MakeXYWH(x - 150, 1100, 300, 40), IL.P(0xFF4A3424))
        c.drawRoundRect(skia.Rect.MakeXYWH(x - 70, 1020, 140, 84), 14, 14, IL.P(0xFF2A2E36))
    niebla(c, tl, 600, 1100, a=0.14, col=0xFFC8CCD4, vel=12, seed=6)


def t7_periodista(c, tl):
    top = 1330
    c.drawRect(skia.Rect.MakeLTRB(-900, top, W + 900, H + 900), IL.lin(0, top, 0, 1900, [0xFF5A3E28, 0xFF24160C]))
    halo(c, 520, 1300, 460, 0xFFFFD890, 0.32)
    p = pj("periodista", 330, 1330, 1.4, 1)
    p.do(0, 0.8, "pose", name="hold", extra=dict(look_y=0.7, mouth="flat"))
    p.do(0.8, 3, "pose", name="surprise", fade=0.2, extra=dict(look_x=0.6, look_y=0.4, ls=-10, le=0))
    sombra_suelo(c, 330, 1335, 420, a=0.4)
    p.draw(c, tl)
    for q in range(5):                                                                    # pila de correo
        sobre(c, 700, 1380 - q * 14, 300, 170, ang=(q % 3 - 1) * 5, texto=False, s=0.9)
    k = smooth((tl - 0.3) / 0.5)
    sobre(c, 700 - 120 * k, 1300 - 150 * k, 300, 170, ang=-6 + 10 * k, s=0.9)            # el sobre destacado


s = toma(t_llego, "En la redacción, un periodista revisa la pila de correo y levanta un sobre escrito a mano; se "
                  "queda helado (2.5D)", grade=INTERIOR, ambient="room", fx_=fx(vignette=0.7))
sf7 = Escena([Capa(7, t7_fondo, blur=6), Capa(2.6, t7_medio, blur=3), Capa(1.0, t7_periodista),
              Capa(0.5, r_frente, blur=9)],
             cam=mover(2.1, x=(40, -40), d=(0.0, 0.2), rot=(1.0, -1.0)))
s.draw(0, 3, sf7.draw, space="world_back")
s.sfx(0.0, "maquina_escribir", -30)
s.sfx(0.3, "papel", -28)


def carta_cerca(c, tl):
    """La carta desplegada con letra a mano y el símbolo; el trozo de tela encima."""
    c.drawRect(skia.Rect.MakeLTRB(-900, -900, W + 900, H + 900), IL.lin(0, 0, 0, H, [0xFF4A3020, 0xFF1E120A]))
    halo(c, 480, 900, 700, 0xFFFFD890, 0.35)
    k = smooth(tl / 0.8)
    c.save(); c.translate(480, 980); c.rotate(-3)
    pr = skia.Rect.MakeXYWH(-330, -520 * (0.35 + 0.65 * k), 660, 1040 * (0.35 + 0.65 * k))
    c.drawRect(pr, IL.lin(0, -520, 0, 520, [0xFFF4EEE0, 0xFFD8CEB8])); c.drawRect(pr, IL.S(0xFF2A2420, 4))
    r = np.random.default_rng(12)
    for q in range(int(14 * k)):
        pth = skia.Path(); yy = -440 + q * 60
        pth.moveTo(-270, yy)
        for i in range(26):
            pth.lineTo(-270 + i * 21, yy + r.uniform(-8, 8))
        c.drawPath(pth, IL.S(0xFF1A2A5A, 3.5))
    if k > 0.9:
        simbolo(c, 150, -330, 110, col=ROJO, w=14, k=smooth((tl - 0.8) / 0.5))
    c.restore()
    tela(c, 380, 1260 - 30 * k, 230, 160, ang=-14)


s = toma(t_carta, "Primer plano de la carta escrita a mano, firmada con el círculo cruzado, y el trozo de tela encima",
         grade=INTERIOR, ambient="room", fx_=fx(vignette=0.76))
sf8 = Escena([Capa(1.0, carta_cerca), Capa(0.55, r_frente, blur=10)], cam=mover(1.8, x=(-20, 20), d=(0.0, 0.25)))
s.draw(0, 3, sf8.draw, space="world_back")
s.sfx(0.0, "papel", -27)


# ===================================================================
def escribir_tomas(path):
    v._finalize()
    rows = []
    for i, s_ in enumerate(v.shots):
        rows.append(f"{i + 1:02d}  {s_.start:6.2f} - {s_.end:6.2f} s  ({s_.end - s_.start:4.2f} s)  "
                    f"{TOMAS.get(s_.start, '')}")
    with open(path, "w", encoding="utf-8") as f:
        f.write("EL ASESINO DEL ZODIACO — Horror2D (2.5D) · lista de tomas\n")
        f.write(f"Duración: {v.duration:.2f} s · {len(v.shots)} tomas · 1080x1920 · 30 fps · sin música\n\n")
        f.write("\n".join(rows) + "\n")
    return path


if __name__ == "__main__":
    if "--still" in sys.argv:
        t = float(sys.argv[sys.argv.index("--still") + 1])
        print(v.still(t, os.path.join(HERE, f"still_{t:.2f}.png")))
    elif "--prueba" in sys.argv:
        a = v.render("prueba_hook.mp4", preview_sec=t_california)
        b = v.render("prueba_taxi.mp4", start_sec=t_semanas, preview_sec=v.at("Unos jóvenes") - t_semanas)
        print(a, b)
    elif "--shots" in sys.argv:
        print(open(escribir_tomas(os.path.join(HERE, "tomas.txt"))).read())
    else:
        v.render("final.mp4")
        print(v.write_srt("final.srt"))
        print(escribir_tomas(os.path.join(HERE, "tomas.txt")))
