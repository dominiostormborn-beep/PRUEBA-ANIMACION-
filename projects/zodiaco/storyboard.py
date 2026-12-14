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


def taxi(c, x, y, s=1.0, tl=0.0, faros=1.0, letrero=1.0, puerta=0.0, flash=0.0, rueda=0.0, cols=None, sign=True,
         cabezas=(), flip=False, linterna=0.0):
    """Auto de 1968-69 visto de lado (mira a la izquierda; flip -> a la derecha). Por defecto el taxi amarillo.
    cabezas: [(x, pelo_largo)] siluetas de ocupantes (sin rostro). linterna: reflejo de una linterna en la ventana."""
    c.save(); c.translate(x, y); c.scale(-s if flip else s, s)
    sombra_suelo(c, 0, 0, 900, a=0.6)
    body = skia.Path(); body.moveTo(-430, -40); body.lineTo(-440, -170); body.quadTo(-430, -200, -380, -205)
    body.lineTo(-240, -215); body.lineTo(-160, -330); body.lineTo(170, -335); body.lineTo(260, -215)
    body.lineTo(420, -205); body.quadTo(450, -190, 445, -120); body.lineTo(440, -40); body.close()
    cols = cols or (0xFFFFD040, 0xFFE8A818, 0xFF8A5A0A)
    c.drawPath(body, IL.lin(0, -335, 0, -40, list(cols), [0, 0.55, 1]))
    c.drawPath(body, IL.S(0xFF05070C, 6))
    c.drawLine(-430, -140, 440, -140, IL.S(IL.mix(cols[0], 0xFFFFFFFF, 0.5), 4, 0.5))     # brillo de la carrocería
    for (a, b) in ((-230, -20), (10, 240)):                                           # ventanas
        win = skia.Path(); win.moveTo(a, -215); win.lineTo(a + (60 if a < 0 else 0), -318); win.lineTo(b - (0 if a < 0 else 70), -318); win.lineTo(b, -215); win.close()
        c.drawPath(win, IL.lin(0, -318, 0, -215, [0xFF1A2A40, 0xFF0A1220]))
        c.save(); c.clipPath(win, doAntiAlias=True)
        for (hx, largo) in cabezas:
            if a <= hx <= b:
                hd = skia.Path(); hd.addOval(skia.Rect.MakeXYWH(hx - 42, -300, 84, 100))
                hd.addRect(skia.Rect.MakeXYWH(hx - 70, -215, 140, 40))
                if largo:
                    hd.addRoundRect(skia.Rect.MakeXYWH(hx - 50, -290, 100, 110), 40, 40)
                g = IL.S(0xFF8AA4D0, 8, 0.5); IL.blur(g, 5)
                c.drawPath(hd, g); c.drawPath(hd, IL.P(0xFF04060A))
        if linterna > 0 and a > 0:
            halo(c, (a + b) / 2, -270, 160, 0xFFFFF6E0, 0.9 * linterna)
        c.restore()
        c.drawPath(win, IL.S(0xFF05070C, 5))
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
    if sign:
        c.drawRect(skia.Rect.MakeXYWH(-60, -380, 120, 46), IL.P(IL.mix(0xFF3A3020, 0xFFFFF0C0, letrero)))    # letrero TAXI
        f = font(FONT_ANTON, 38)
        c.drawString("TAXI", -f.measureText("TAXI") / 2, -343, f, IL.P(0xFF1A1206))
        c.drawRect(skia.Rect.MakeXYWH(-60, -380, 120, 46), IL.S(0xFF05070C, 4))
    if sign and letrero > 0:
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
s.sfx(0.0, "motor", -28)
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
s.sfx(0.53, "destello_lejano", -30)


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


# =================================================================== reparto (resto del video)
v.cast("chica16", silhouette=True, espalda=True, hair="largo:#1A1410", seed=21)      # víctima real: sólo de espaldas
v.cast("chico17", silhouette=True, espalda=True, seed=22)
v.cast("policia", color=0xFFE6C2A0, hat="policia", body_color=0xFF1E2A44, legs_color=0xFF1A2236,
       neckwear="corbata:negro", shoe_color=0xFF101010, seed=31)
v.cast("testigo1", color=0xFFF0D0B0, hair="corto_h:#6A4A2A", body_color=0xFF3A6A8A, legs_color=0xFF2A3A5A, seed=41)
v.cast("testigo2", color=0xFFE8C4A0, hair="corto_h:#2A1E14", body_color=0xFFB08A3A, legs_color=0xFF3A3A44, seed=42)
v.cast("testigo3", color=0xFFF2D6BC, hair="largo:#8A5A2A", body_color=0xFF8A4A6A, legs_color=0xFF2A2A40, seed=43)
v.cast("afic1", color=0xFFE8C4A0, hair="corto_h:#3A2A1A", glasses="redondas", body_color=0xFF3A4A5A, seed=51)
v.cast("afic2", color=0xFFC89A74, hair="corto_h:#1A1410", body_color=0xFF5A3A3A, beard="#2A1E14", seed=52)
v.cast("afic3", color=0xFFF0D2B8, hair="corto_h:#C8A060", glasses="redondas", body_color=0xFF2A5A4A, seed=53)

AUTO68 = (0xFFB8C4D0, 0xFF7A8AA0, 0xFF2A3444)       # sedán de 1968, gris azulado
AUTO69 = (0xFFC8B89A, 0xFF8A7A5E, 0xFF2E261A)       # sedán beige


def cielo_noche(c, tl, luna=(780, 380), r=62, n=260):
    IL.sky(c, 0xFF03070F, 0xFF0B1530, 0xFF1C2848, y1=1250)
    IL.stars(c, tl, n=n, rect=(-400, -400, W + 400, 1000), milky=False, bright=0.5)
    if luna:
        IL.moon(c, luna[0], luna[1], r, col=0xFFE6ECF8, glow=0xFF6A84C0)


def colinas(c, seed, base, amp, top, bot, rim=None, x0=-700, x1=W + 700):
    pts = IL.ridge(seed, x0, x1, base, amp, n=7)
    IL.mountain(c, pts, base + 1400, top, bot, rim=rim, shade=0.2, seed=seed)


def pino(c, x, y, h, col=0xFF060A12, rim=None, rim_a=0.35):
    p = skia.Path()
    w = h * 0.3
    for k in range(5):
        yy = y - h + k * h * 0.18
        ww = w * (0.3 + 0.2 * k)
        p.moveTo(x, yy); p.lineTo(x + ww, yy + h * 0.3); p.lineTo(x - ww, yy + h * 0.3); p.close()
    c.drawRect(skia.Rect.MakeXYWH(x - h * 0.03, y - h * 0.12, h * 0.06, h * 0.14), IL.P(col))
    if rim:
        g = IL.S(rim, 5, rim_a); IL.blur(g, 4)
        c.drawPath(p, g)
    c.drawPath(p, IL.P(col))


def roble(c, x, y, h, verde=0xFF4A5A2A, sombra=0xFF22301A, tronco=0xFF3A2A1A, seed=0):
    """Roble de las colinas de California (día)."""
    c.drawPath(skia.Path().moveTo(x - h * 0.05, y).lineTo(x - h * 0.03, y - h * 0.5).lineTo(x + h * 0.04, y - h * 0.5)
               .lineTo(x + h * 0.06, y).close(), IL.P(tronco))
    r = np.random.default_rng(abs(int(seed)))
    blobs = [(x + r.uniform(-0.38, 0.38) * h, y - h * r.uniform(0.55, 0.95), h * r.uniform(0.2, 0.3)) for _ in range(7)]
    for bx, by, br in blobs:
        c.drawCircle(bx, by + br * 0.15, br, IL.P(sombra))
    for bx, by, br in blobs:
        c.drawCircle(bx - br * 0.1, by - br * 0.1, br * 0.86, IL.rad(bx - br * 0.4, by - br * 0.4, br * 1.3, [IL.mix(verde, 0xFFFFF0C0, 0.25), verde]))
    for bx, by, br in blobs:
        c.drawCircle(bx, by, br, IL.S(0xFF141A0C, 4, 0.5))


def lago(c, tl, y0, y1, c0=0xFF101C34, c1=0xFF060A16, luna_x=None, luz=0xFFE6ECF8, brillo=0.6):
    c.drawRect(skia.Rect.MakeLTRB(-900, y0, W + 900, y1), IL.lin(0, y0, 0, y1, [c0, c1]))
    r = np.random.default_rng(7)
    for q in range(70):
        xx = r.uniform(-500, W + 500) + math.sin(tl * 0.8 + q) * 20
        yy = y0 + (y1 - y0) * r.uniform(0, 1) ** 1.6
        c.drawLine(xx, yy, xx + r.uniform(30, 120), yy, IL.S(0xFF8AA0C8, 2, 0.18))
    if luna_x is not None:
        for q in range(26):
            yy = y0 + 8 + q * (y1 - y0) / 30
            ww = 30 + q * 7 + 20 * math.sin(tl * 3 + q * 1.7)
            c.drawLine(luna_x - ww / 2 + 10 * math.sin(tl * 2 + q), yy, luna_x + ww / 2, yy, IL.S(luz, 4, brillo * (1 - q / 30)))


def union(*paths):
    out = paths[0]
    for q in paths[1:]:
        out = skia.Op(out, q, skia.PathOp.kUnion_PathOp) or out
    return out


def figura_espalda(c, x, y, s=1.0, largo=False, falda=False, col=0xFF05070C, rim=0xFF8AA4D0, rim_a=0.5, tl=0.0):
    """Joven de pie, de espaldas y en silueta (víctima real: sin rostro). y = pies."""
    c.save(); c.translate(x, y); c.scale(s, s)
    parts = []
    head = skia.Path(); head.addOval(skia.Rect.MakeXYWH(-80, -900, 160, 190)); parts.append(head)
    neck = skia.Path(); neck.addRect(skia.Rect.MakeXYWH(-34, -730, 68, 60)); parts.append(neck)
    body = skia.Path(); body.moveTo(-150, -690); body.cubicTo(-175, -560, -160, -420, -130, -380 if not falda else -300)
    body.lineTo(130, -380 if not falda else -300); body.cubicTo(160, -420, 175, -560, 150, -690); body.close(); parts.append(body)
    if falda:
        sk = skia.Path(); sk.moveTo(-130, -420); sk.lineTo(130, -420); sk.lineTo(175, -230); sk.lineTo(-175, -230); sk.close()
        parts.append(sk)
    for sx in (-1, 1):
        leg = skia.Path(); leg.addRoundRect(skia.Rect.MakeXYWH(sx * 50 - 30, -420, 60, 420), 24, 24); parts.append(leg)
        arm = skia.Path(); arm.addRoundRect(skia.Rect.MakeXYWH(sx * 165 - 26, -680, 52, 320), 24, 24); parts.append(arm)
    if largo:
        hp = skia.Path(); hp.moveTo(-86, -840); hp.cubicTo(-110 - 6 * math.sin(tl * 2), -700, -100, -620, -80, -560)
        hp.lineTo(80, -560); hp.cubicTo(100, -620, 110 + 6 * math.sin(tl * 2 + 1), -700, 86, -840); hp.close(); parts.append(hp)
    p = union(*parts)
    if rim_a > 0:
        g = IL.S(rim, 16, rim_a); IL.blur(g, 10)
        c.drawPath(p, g)
    c.drawPath(p, IL.P(col))
    c.restore()


def nuca(c, x, y, s=1.0, largo=False, col=0xFF05070C, rim=0xFF8AA4D0, rim_a=0.5):
    """Cabeza y hombros vistos de espaldas, en silueta (víctima: sin rostro)."""
    c.save(); c.translate(x, y); c.scale(s, s)
    hd = skia.Path(); hd.addOval(skia.Rect.MakeXYWH(-95, -260, 190, 230))
    nk = skia.Path(); nk.addRect(skia.Rect.MakeXYWH(-45, -70, 90, 80))
    sh = skia.Path(); sh.moveTo(-250, 300); sh.cubicTo(-250, 60, -170, 10, -60, 0); sh.lineTo(60, 0)
    sh.cubicTo(170, 10, 250, 60, 250, 300); sh.close()
    parts = [hd, nk, sh]
    if largo:
        hp = skia.Path(); hp.moveTo(-100, -170); hp.cubicTo(-130, -20, -120, 80, -90, 120); hp.lineTo(90, 120)
        hp.cubicTo(120, 80, 130, -20, 100, -170); hp.close()
        parts.append(hp)
    p = union(*parts)
    if rim_a > 0:
        g = IL.S(rim, 16, rim_a); IL.blur(g, 10)
        c.drawPath(p, g)
    c.drawPath(p, IL.P(col))
    c.restore()


def encapuchado(c, x, y, s=1.0, tl=0.0, espalda=False, rim=0xFFB8C4DA, rim_a=0.35, lentes=0.0, simb=1.0):
    """El Zodiaco en Berryessa: capucha negra de verdugo de copa cuadrada, rendijas para los ojos y peto
    con el círculo cruzado blanco en el pecho. y = pies. Sin armas visibles."""
    c.save(); c.translate(x, y + math.sin(tl * 1.4) * 2); c.scale(s, s)
    dark, dark2 = 0xFF07080C, 0xFF14161E
    body = skia.Path()
    for sx in (-1, 1):                                        # piernas
        body.addRoundRect(skia.Rect.MakeXYWH(sx * 58 - 46, -440, 92, 440), 30, 30)
    torso = skia.Path(); torso.moveTo(-150, -800); torso.cubicTo(-170, -650, -150, -520, -125, -400)
    torso.lineTo(125, -400); torso.cubicTo(150, -520, 170, -650, 150, -800); torso.close()
    body.addPath(torso)
    for sx in (-1, 1):                                        # brazos caídos
        arm = skia.Path(); arm.moveTo(sx * 140, -790); arm.cubicTo(sx * 200, -700, sx * 205, -560, sx * 190, -440)
        arm.lineTo(sx * 150, -440); arm.cubicTo(sx * 160, -560, sx * 150, -680, sx * 110, -770); arm.close()
        body.addPath(arm)
        body.addCircle(sx * 172, -428, 30)
    hood = skia.Path()                                        # capucha de copa cuadrada + peto
    hood.moveTo(-88, -1060); hood.lineTo(88, -1060); hood.lineTo(96, -860)
    hood.cubicTo(140, -840, 165, -800, 160, -760); hood.lineTo(150, -600); hood.quadTo(0, -560, -150, -600)
    hood.lineTo(-160, -760); hood.cubicTo(-165, -800, -140, -840, -96, -860); hood.close()
    if rim_a > 0:
        g = IL.S(rim, 18, rim_a); IL.blur(g, 10)
        c.drawPath(body, g); c.drawPath(hood, g)
    c.drawPath(body, IL.P(dark))
    c.drawPath(hood, IL.lin(-90, 0, 90, 0, [dark2, dark, dark2]))
    c.drawPath(hood, IL.S(0xFF000000, 5))
    c.drawLine(-80, -1050, 80, -1050, IL.S(0xFF2A2E3A, 4, 0.7))         # aristas de la copa
    for sx in (-1, 1):
        c.drawLine(sx * 86, -1056, sx * 92, -880, IL.S(0xFF2A2E3A, 3, 0.5))
    if not espalda:
        for sx in (-1, 1):                                    # rendijas
            sl = skia.Path(); sl.moveTo(sx * 18, -960); sl.lineTo(sx * 70, -964); sl.lineTo(sx * 66, -944)
            sl.lineTo(sx * 20, -942); sl.close()
            c.drawPath(sl, IL.P(0xFF000000)); c.drawPath(sl, IL.S(0xFF3A3E4A, 2, 0.6))
            if lentes > 0:
                halo(c, sx * 44, -953, 34, 0xFFDDE6FF, 0.6 * lentes)
        if simb > 0:
            simbolo(c, 0, -690, 62, col=0xFFF4F2EA, w=11, a=simb)
    c.restore()


def blanket(c, x, y, w, h, tl=0.0, col1=0xFFC8B48A, col2=0xFF5A7A9A):
    """Manta de picnic a cuadros en perspectiva."""
    p = skia.Path(); p.moveTo(x - w * 0.4, y - h / 2); p.lineTo(x + w * 0.4, y - h / 2)
    p.lineTo(x + w / 2, y + h / 2); p.lineTo(x - w / 2, y + h / 2); p.close()
    c.drawPath(p, IL.P(col1))
    c.save(); c.clipPath(p, doAntiAlias=True)
    for q in range(7):
        xx = x - w / 2 + q * w / 6
        c.drawLine(xx + (q - 3) * w * 0.03, y - h / 2, xx, y + h / 2, IL.S(col2, w * 0.05, 0.5))
    for q in range(4):
        c.drawLine(x - w, y - h / 2 + q * h / 3, x + w, y - h / 2 + q * h / 3, IL.S(col2, h * 0.1, 0.45))
    c.restore()
    c.drawPath(p, IL.S(0xFF2A2018, 4))


def sentado_espalda(c, x, y, s=1.0, pelo=0xFF2A1A10, ropa=0xFF6A8AB0, largo=False):
    """Joven sentado visto de espaldas (víctima real: sin rostro)."""
    c.save(); c.translate(x, y); c.scale(s, s)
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


# =================================================================== 2. CAMINO JUNTO AL LAGO (diciembre de 1968)
t_c2b = 6.60
t_camino = v.at("En un camino")
t_lago_c = v.at("lago,")
t_auto_c = 11.60
t_ella = v.at("Ella tenía")
t_el17 = v.at("él 17")


def c2_fondo(c, tl):
    cielo_noche(c, tl, luna=(760, 360))
    colinas(c, 3, 1000, 260, 0xFF141E36, 0xFF0A1020, rim=0xFF4A5E8A)


def c2_lago(c, tl):
    lago(c, tl, 1060, 1300, luna_x=760)
    for q in range(14):
        pino(c, -300 + q * 120, 1080, 120 + (q * 37) % 60, col=0xFF070B14)
    niebla(c, tl, 980, 1200, a=0.3, col=0xFF8A9CC0, vel=14, seed=2)


def camino(c, tl, y0=1240, x_fuga=540, ancho=1400):
    """Camino de tierra que se pierde hacia el lago."""
    p = skia.Path(); p.moveTo(x_fuga - 30, y0); p.lineTo(x_fuga + 30, y0); p.lineTo(x_fuga + ancho / 2, H + 400)
    p.lineTo(x_fuga - ancho / 2, H + 400); p.close()
    c.drawRect(skia.Rect.MakeLTRB(-900, y0, W + 900, H + 900), IL.lin(0, y0, 0, H, [0xFF0E1420, 0xFF06080E]))
    c.drawPath(p, IL.lin(0, y0, 0, H, [0xFF2A3040, 0xFF14161E]))
    for q in range(30):                                       # pasto a los lados
        xx = (q * 137) % 1600 - 260
        yy = y0 + 20 + (q * 53) % 600
        c.drawLine(xx, yy, xx + 8, yy - 30, IL.S(0xFF1A2432, 4))


def c2a_auto(c, tl):
    camino(c, tl)
    for x in (-200, 1220, 1340):
        pino(c, x, 1300, 520, rim=0xFF5A70A0)
    taxi(c, 640, 1330, 0.42, tl, faros=1.0, sign=False, cols=AUTO68, cabezas=((-120, True), (120, False)))
    reflejo(c, 455, 1345, 60, 200, 0xFFFFF0D0, 0.25)


s = toma(4.74, "Camino rural junto a un lago, de noche y con niebla: un sedán de 1968 estacionado con los faros "
               "encendidos (2.5D: cielo y luna, colinas, lago con pinos, camino, ramas en primer plano) — texto "
               "CALIFORNIA · DICIEMBRE 1968", ambient="grillos", fx_=fx(vignette=0.74))
esc = Escena([Capa(12, c2_fondo, blur=4), Capa(4, c2_lago, blur=2.5), Capa(1.0, c2a_auto),
              Capa(0.8, lambda c, tl: niebla(c, tl, 1150, 1500, a=0.28, col=0xFF9AACCC, vel=22, seed=5), blur=6),
              Capa(0.45, lambda c, tl: (pino(c, -60, 2100, 1700, col=0xFF020306), pino(c, 1180, 2200, 1500,
                                                                                    col=0xFF020306)), blur=12)],
             cam=mover(1.86, x=(-40, 30), y=(40, 0), d=(0.0, 0.28)))
s.draw(0, 3, esc.draw, space="world_back")
titulo(s, 0.0, 1.8, "CALIFORNIA", 0.1, size=130)
titulo(s, 0.12, 1.8, "DICIEMBRE · 1968", 0.175, size=90, col=AMARILLO)
s.sfx(0.0, "wind", -30)


def c2b_auto(c, tl):
    c.drawRect(skia.Rect.MakeLTRB(-900, 1330, W + 900, H + 900), IL.lin(0, 1330, 0, H, [0xFF0E1420, 0xFF05070C]))
    taxi(c, 540, 1420, 1.05, tl, faros=1.0, sign=False, cols=AUTO68, cabezas=((-130, True), (130, False)))
    halo(c, 540 - 30, 1420 - 250, 160, 0xFF6A8AC0, 0.1)


s = toma(t_c2b, "Travelling lateral junto al auto: dos siluetas jóvenes dentro, sin rostro; niebla y grillos",
         ambient="grillos", fx_=fx(vignette=0.76))
esc = Escena([Capa(12, c2_fondo, blur=6), Capa(4, c2_lago, blur=4), Capa(1.0, c2b_auto),
              Capa(0.6, lambda c, tl: niebla(c, tl, 1300, 1800, a=0.3, col=0xFF9AACCC, vel=30, seed=8), blur=8)],
             cam=mover(1.7, x=(-140, 110), y=(-60, -60), d=(0.05, 0.1)))
s.draw(0, 3, esc.draw, space="world_back")
s.sfx(0.2, "motor", -30)


def c2c_orilla(c, tl):
    lago(c, tl, 1000, 1500, c0=0xFF14223E, luna_x=540, brillo=0.8)
    p = skia.Path(); p.moveTo(-900, 1420); p.cubicTo(200, 1380, 700, 1460, W + 900, 1400)       # orilla y camino
    p.lineTo(W + 900, H + 900); p.lineTo(-900, H + 900); p.close()
    c.drawPath(p, IL.lin(0, 1380, 0, H, [0xFF141A26, 0xFF06080E]))
    c.drawPath(skia.Path().moveTo(-900, 1470).cubicTo(200, 1430, 700, 1500, W + 900, 1450), IL.S(0xFF2A3040, 26))
    taxi(c, 300, 1462, 0.2, tl, faros=1.0, sign=False, cols=AUTO68)


s = toma(t_camino, "Plano general: la luna sobre el lago y el auto diminuto en el camino solitario de la orilla",
         ambient="grillos", fx_=fx(vignette=0.74))
esc = Escena([Capa(14, lambda c, tl: (cielo_noche(c, tl, luna=(540, 520), r=80),
                                      colinas(c, 9, 980, 200, 0xFF121A30, 0xFF0A1020, rim=0xFF5A70A0)), blur=3),
              Capa(1.0, c2c_orilla),
              Capa(0.5, lambda c, tl: (pino(c, 40, 2300, 2000, col=0xFF020306),
                                       c.drawRect(skia.Rect.MakeXYWH(-500, 1640, 2100, 900), IL.P(0xFF020306, 0.9))),
                   blur=10)],
             cam=mover(1.64, x=(80, -60), d=(0.0, 0.14), rot=(1.2, -0.6)))
s.draw(0, 3, esc.draw, space="world_back")


def c2d_interior(c, tl):
    """Desde el asiento trasero: dos nucas en silueta frente al parabrisas con el lago y la niebla."""
    c.drawRect(BIG, IL.P(0xFF020306))
    win = skia.Path(); win.moveTo(60, 620); win.lineTo(1020, 620); win.lineTo(1080, 1180); win.lineTo(0, 1180); win.close()
    c.save(); c.clipPath(win, doAntiAlias=True)
    cielo_noche(c, tl, luna=(820, 720), r=40, n=60)
    lago(c, tl, 980, 1200, luna_x=820, brillo=0.5)
    niebla(c, tl, 900, 1150, a=0.35, col=0xFF8A9CC0, vel=10, seed=3)
    c.restore()
    c.drawPath(win, IL.S(0xFF10141C, 30))
    c.drawRect(skia.Rect.MakeLTRB(-900, 1180, W + 900, H + 900), IL.lin(0, 1180, 0, 1500, [0xFF141820, 0xFF06080C]))  # tablero
    c.drawRect(skia.Rect.MakeXYWH(440, 560, 200, 60), IL.P(0xFF0A0C12))                      # retrovisor
    nuca(c, 300, 1380, 1.1, largo=True)
    nuca(c, 780, 1400, 1.15, largo=False)


s = toma(t_lago_c, "Desde el asiento trasero: las nucas en silueta de los dos jóvenes frente al parabrisas, el lago y "
                   "la niebla afuera (sin rostros)", ambient="grillos", fx_=fx(vignette=0.8))
esc = Escena([Capa(1.0, c2d_interior)], cam=mover(1.66, x=(0, 0), d=(0.0, 0.12)))
s.draw(0, 3, esc.draw, space="world_back")


def c2e_faros(c, tl):
    """Unos faros se acercan entre la niebla por detrás del auto estacionado."""
    camino(c, tl, y0=1200, x_fuga=300, ancho=900)
    k = smooth(tl / 1.25)
    fx_, fy = 300 + 40 * k, 1230 + 120 * k
    sep = 30 + 130 * k
    for sx in (-1, 1):
        halo(c, fx_ + sx * sep / 2, fy, 40 + 120 * k, 0xFFFFF4D8, 0.5 + 0.4 * k)
        haz(c, fx_ + sx * sep / 2, fy, 800 + sx * 120, 1700, 20, 500 + 300 * k, 0xFFFFF0D0, 0.18 + 0.2 * k, blur_=40)
    taxi(c, 760, 1560, 0.75, tl, faros=0.0, sign=False, cols=AUTO68, cabezas=((-130, True), (130, False)), flip=True)
    halo(c, 760, 1400, 500, 0xFFFFF4D8, 0.12 * k)                                          # la luz lo baña


s = toma(t_auto_c, "Unos faros se acercan entre la niebla por detrás del auto estacionado; la luz lo baña... y "
                   "corte a negro (no se ve el ataque)", ambient="grillos", fx_=fx(vignette=0.8))
esc = Escena([Capa(12, c2_fondo, blur=6), Capa(4, c2_lago, blur=4), Capa(1.0, c2e_faros),
              Capa(0.7, lambda c, tl: niebla(c, tl, 1000, 1700, a=0.35, col=0xFFB0BCD8, vel=18, seed=11), blur=6)],
             cam=mover(1.72, x=(60, 0), d=(0.0, 0.18)))
s.draw(0, 3, esc.draw, space="world_back")
s.draw(1.32, 3, lambda c, tl, u: c.drawRect(BIG, IL.P(0xFF000000)), space="screen")
s.sfx(0.0, "motor", -28)


def c2f_chica(c, tl):
    c.drawRect(skia.Rect.MakeLTRB(-900, 1330, W + 900, H + 900), IL.lin(0, 1330, 0, H, [0xFF121826, 0xFF05070C]))
    for q in range(26):
        xx = (q * 97) % 1500 - 200
        c.drawLine(xx, 1700, xx + 10 * math.sin(tl * 2 + q), 1560 - (q * 31) % 80, IL.S(0xFF0A0E16, 8))
    sombra_suelo(c, 540, 1485, 340, a=0.5)
    figura_espalda(c, 540, 1480, 0.62, largo=True, falda=True, tl=tl)


s = toma(t_ella, "Una silueta de muchacha, de espaldas, frente al lago bajo la luna (sin rostro)", ambient="grillos",
         fx_=fx(vignette=0.8))
esc = Escena([Capa(12, lambda c, tl: cielo_noche(c, tl, luna=(560, 520), r=70), blur=4),
              Capa(4, lambda c, tl: (colinas(c, 5, 1150, 220, 0xFF121A30, 0xFF0A1020, rim=0xFF5A70A0),
                                     lago(c, tl, 1200, 1400, luna_x=560, brillo=0.7)), blur=3),
              Capa(1.0, c2f_chica),
              Capa(0.55, lambda c, tl: [pino(c, x, 2300, 1500, col=0xFF020306) for x in (-160, 1260)], blur=10)],
             cam=mover(2.4, x=(30, -30), y=(0, -20), d=(0.0, 0.2)))
s.draw(0, 3, esc.draw, space="world_back")


def c2g_chico(c, tl):
    c.drawRect(skia.Rect.MakeLTRB(-900, 1300, W + 900, H + 900), IL.lin(0, 1300, 0, H, [0xFF121826, 0xFF05070C]))
    taxi(c, 300, 1480, 0.85, tl, faros=0.0, sign=False, cols=AUTO68)
    sombra_suelo(c, 800, 1505, 300, a=0.5)
    figura_espalda(c, 800, 1500, 0.62, tl=tl)


s = toma(t_el17, "Una silueta de muchacho, de espaldas junto al auto, mirando el lago; la luz se apaga lentamente",
         ambient="grillos", fx_=fx(vignette=0.82))
esc = Escena([Capa(12, lambda c, tl: cielo_noche(c, tl, luna=(300, 600), r=56), blur=5),
              Capa(4, lambda c, tl: (colinas(c, 12, 1120, 200, 0xFF121A30, 0xFF0A1020, rim=0xFF5A70A0),
                                     lago(c, tl, 1180, 1330, luna_x=300, brillo=0.6)), blur=3),
              Capa(1.0, c2g_chico),
              Capa(0.7, lambda c, tl: niebla(c, tl, 1200, 1700, a=0.3, col=0xFF9AACCC, vel=20, seed=6), blur=6)],
             cam=mover(2.04, x=(-90, 60), d=(0.02, 0.1)))
s.draw(0, 3, esc.draw, space="world_back")
s.draw(1.4, 3, lambda c, tl, u: c.drawRect(BIG, IL.P(0xFF000000, smooth(tl / 0.6) * 0.85)), space="screen")


# =================================================================== 3. OTRA PAREJA (julio de 1969)
t_meses = v.at("Meses después")
t_otroauto = 19.40
t_otranoche = 21.30


def fuegos(c, tl, x, y, t0, col, r=200):
    """Fuegos artificiales lejanos del 4 de julio (dorados y azules)."""
    u = tl - t0
    if u < 0 or u > 1.6:
        return
    k = smooth(u / 0.5)
    a = 1 - smooth((u - 0.6) / 1.0)
    for q in range(22):
        ang = q / 22 * 2 * math.pi
        rr = r * k
        x1, y1 = x + math.cos(ang) * rr, y + math.sin(ang) * rr + 40 * u * u
        c.drawLine(x + math.cos(ang) * rr * 0.6, y + math.sin(ang) * rr * 0.6 + 30 * u * u, x1, y1, IL.S(col, 5, a))
        c.drawCircle(x1, y1, 5, IL.P(0xFFFFFFFF, a))
    halo(c, x, y, r * 1.2, col, 0.25 * a)


def c3a_cielo(c, tl):
    cielo_noche(c, tl, luna=None, n=160)
    fuegos(c, tl, 300, 420, -0.3, 0xFFFFD070)
    fuegos(c, tl, 760, 300, 0.4, 0xFF8AB8FF, 160)
    fuegos(c, tl, 520, 560, 1.0, 0xFFFFE6A0, 180)


def c3a_lote(c, tl):
    c.drawRect(skia.Rect.MakeLTRB(-900, 1250, W + 900, H + 900), IL.lin(0, 1250, 0, H, [0xFF1A1E28, 0xFF08090E]))
    for q in range(6):
        c.drawLine(-100 + q * 240, 1300, -300 + q * 300, 1700, IL.S(0xFFD8D8C8, 5, 0.3))      # líneas del estacionamiento
    farola(c, 820, 1300, tl, 0.85, haz_a=0.3)
    taxi(c, 700, 1430, 0.5, tl, faros=0.0, sign=False, cols=AUTO69, cabezas=((-120, True), (120, False)), flip=True)
    reflejo(c, 935, 1320, 60, 300, AMBAR, 0.25)


s = toma(t_meses, "Meses después: el estacionamiento de un parque, con fuegos artificiales lejanos del 4 de julio y un "
                  "auto solo (2.5D: cielo, colinas con luces, árboles, estacionamiento, alambrado en primer plano) — "
                  "texto JULIO · 1969", ambient="grillos", fx_=fx(vignette=0.74))
esc = Escena([Capa(12, c3a_cielo, blur=2),
              Capa(5, lambda c, tl: (colinas(c, 21, 1150, 160, 0xFF101828, 0xFF080C16),
                                     [halo(c, 60 + q * 95, 1170 + (q % 3) * 14, 10, AMBAR, 0.6) for q in range(12)]),
                   blur=3),
              Capa(2.5, lambda c, tl: [roble(c, x, 1300, 420, verde=0xFF101A1A, sombra=0xFF060A0C, tronco=0xFF06080A,
                                             seed=x) for x in (-120, 260, 1120)], blur=2),
              Capa(1.0, c3a_lote),
              Capa(0.5, lambda c, tl: [c.drawLine(-400 + q * 60, 1000, -400 + q * 60 + 600, 2400,
                                                  IL.S(0xFF1A1E26, 6)) for q in range(0, 40, 2)], blur=12, alpha=0.6)],
             cam=mover(1.64, x=(-30, 40), y=(-60, -60), d=(0.0, 0.2)))
s.draw(0, 3, esc.draw, space="world_back")
titulo(s, 0.05, 1.6, "JULIO · 1969", 0.1, size=110, col=AMARILLO)
s.sfx(0.3, "subboom", -30)
s.sfx(1.1, "subboom", -30)


def c3b_farol(c, tl):
    c.drawRect(skia.Rect.MakeLTRB(-900, 1320, W + 900, H + 900), IL.lin(0, 1320, 0, H, [0xFF181C26, 0xFF06070A]))
    farola(c, 330, 1380, tl, 1.4, haz_a=0.42)
    halo(c, 520, 1480, 420, AMBAR, 0.22)
    taxi(c, 560, 1500, 0.8, tl, faros=0.0, sign=False, cols=AUTO69, cabezas=((-130, True), (130, False)), flip=True)
    reflejo(c, 520, 1520, 80, 380, AMBAR, 0.3)


s = toma(t_otroauto, "Otro auto estacionado, solo, bajo el cono de luz ámbar de una farola entre la niebla (órbita suave)",
         ambient="grillos", fx_=fx(vignette=0.8))
esc = Escena([Capa(10, lambda c, tl: (IL.sky(c, 0xFF03060E, 0xFF0A1226, 0xFF141C30, y1=1300),
                                      bokeh(c, tl, n=14, seed=31, area=(-100, 900, 1180, 1350), r=(14, 40), a=0.35)),
                   blur=7),
              Capa(1.0, c3b_farol),
              Capa(0.7, lambda c, tl: niebla(c, tl, 1100, 1700, a=0.32, col=0xFFC8B89A, vel=20, seed=13), blur=6)],
             cam=mover(1.9, x=(-60, 60), d=(0.0, 0.12), rot=(-2.0, 1.5)))
s.draw(0, 3, esc.draw, space="world_back")


def c3c_ventana(c, tl):
    """Primer plano de la ventanilla: el haz de una linterna llega desde fuera de cuadro y deslumbra."""
    c.drawRect(BIG, IL.lin(0, 0, 0, H, [0xFF0A0E18, 0xFF040608]))
    door = skia.Path(); door.addRoundRect(skia.Rect.MakeXYWH(-200, 260, 1500, 1500), 60, 60)
    c.drawPath(door, IL.lin(0, 260, 0, 1760, [0xFF5A5040, 0xFF3A3226, 0xFF141008]))
    win = skia.Path(); win.moveTo(40, 1000); win.lineTo(150, 400); win.lineTo(1100, 400); win.lineTo(1100, 1000); win.close()
    c.drawPath(win, IL.lin(0, 400, 0, 1000, [0xFF141C2C, 0xFF06080E]))
    c.save(); c.clipPath(win, doAntiAlias=True)
    nuca(c, 330, 1060, 1.0, largo=True, rim_a=0.35)
    nuca(c, 800, 1080, 1.05, rim_a=0.35)
    k = smooth((tl - 0.3) / 0.25)
    jx = 30 * math.sin(tl * 9) + 14 * math.sin(tl * 23)
    halo(c, 700 + jx - 300 * (1 - k), 640, 300, 0xFFFFF8E8, 0.9 * k)
    halo(c, 700 + jx - 300 * (1 - k), 640, 90, 0xFFFFFFFF, k)
    p = IL.P(0xFFFFFFFF, 0.08); p.setBlendMode(skia.BlendMode.kScreen)
    c.drawPath(skia.Path().moveTo(150, 400).lineTo(420, 400).lineTo(100, 1000).lineTo(40, 1000).close(), p)
    c.restore()
    c.drawPath(win, IL.S(0xFF05070C, 14))
    c.drawPath(win, IL.S(0xFFC8CCD4, 4, 0.5))
    c.drawLine(-200, 1180, 1300, 1180, IL.S(0xFFC8CCD4, 10, 0.5))           # moldura cromada
    c.drawRoundRect(skia.Rect.MakeXYWH(820, 1240, 160, 40), 16, 16, IL.P(0xFFB8BCC4))   # manija
    haz(c, 1500, 200, 760 + jx, 640, 60, 260, 0xFFFFF6E0, 0.4 * k, blur_=24)


s = toma(t_otranoche, "Otra noche oscura: el haz de una linterna, desde fuera de cuadro, ilumina la ventanilla del auto "
                      "y deslumbra... corte a negro", ambient="grillos", fx_=fx(vignette=0.82))
esc = Escena([Capa(1.0, c3c_ventana)], cam=mover(1.58, x=(-30, 30), d=(0.0, 0.1)))
s.draw(0, 3, esc.draw, space="world_back")
s.draw(1.25, 3, lambda c, tl, u: c.drawRect(BIG, IL.P(0xFF000000)), space="screen")
s.sfx(0.3, "click", -26)


# =================================================================== 4. LAS CARTAS
t_entonces = v.at("y entonces")
t_alguien = v.at("Alguien escribió")
t_firmo = 27.70
t_circulo = v.at("un círculo cruzado")
t_sehacia = v.at("Se hacía llamar")
t_zodiaco = v.at("Zodiaco.")


def lluvia_cartas(c, tl, n, seed, s=1.0, vel=520, area=(-200, 1300)):
    r = np.random.default_rng(seed)
    for q in range(n):
        x = r.uniform(*area)
        y0 = r.uniform(-1400, -200)
        y = y0 + vel * tl
        ang = r.uniform(-40, 40) + 30 * math.sin(tl * 2 + q)
        sobre(c, x + 60 * math.sin(tl * 1.5 + q), y, 300, 180, ang=ang, s=s, abierto=0.0)


def c4a_mesa(c, tl):
    c.drawRect(BIG, IL.lin(0, 0, 0, H, [0xFF2A2018, 0xFF120C08]))
    c.drawRect(skia.Rect.MakeLTRB(-900, 1250, W + 900, H + 900), IL.lin(0, 1250, 0, H, [0xFF5A3E28, 0xFF1E1208]))
    halo(c, 540, 1300, 600, 0xFFFFD890, 0.3)
    r = np.random.default_rng(4)
    k = smooth(tl / 2.3)
    for q in range(int(4 + 16 * k)):                       # la pila crece
        sobre(c, 540 + r.uniform(-260, 260), 1420 - q * 12 + r.uniform(-20, 20), 320, 190, ang=r.uniform(-25, 25), s=0.95)
    lluvia_cartas(c, tl, 8, 3, s=0.9, vel=700, area=(100, 980))


s = toma(t_entonces, "...y entonces llegaron las cartas: sobres que caen en capas sobre una mesa de la redacción y "
                     "forman una pila", grade=INTERIOR, ambient="room", fx_=fx(vignette=0.74))
esc = Escena([Capa(4, lambda c, tl: lluvia_cartas(c, tl, 10, 9, s=0.7, vel=400), blur=7), Capa(1.0, c4a_mesa),
              Capa(0.5, lambda c, tl: lluvia_cartas(c, tl, 4, 17, s=1.4, vel=900), blur=10)],
             cam=mover(2.54, x=(0, 0), y=(-40, 20), d=(0.0, 0.18)))
s.draw(0, 3, esc.draw, space="world_back")
s.sfx(0.2, "papel", -27)
s.sfx(1.2, "papel", -28)


def c4b_medio(c, tl):
    for q in range(3):
        x = 60 + q * 420
        c.drawRect(skia.Rect.MakeXYWH(x - 170, 1160, 340, 40), IL.P(0xFF4A3424))
        c.drawRect(skia.Rect.MakeXYWH(x - 170, 1200, 340, 300), IL.P(0xFF2A1E16))
    niebla(c, tl, 700, 1100, a=0.16, col=0xFFC8CCD4, vel=14, seed=5)


def c4b_gente(c, tl):
    c.drawRect(skia.Rect.MakeLTRB(-900, 1420, W + 900, H + 900), IL.lin(0, 1420, 0, H, [0xFF3A2A1E, 0xFF140C08]))
    p = pj("periodista", 280, 1500, 1.6, 1)
    p.do(0, 3, "talk")
    p.do(0, 3, "pose", name="count", extra=dict(look_x=0.8, look_y=0.4))
    sombra_suelo(c, 280, 1505, 440, a=0.4)
    p.draw(c, tl)
    q = pj("periodista2", 820, 1500, 1.55, -1)
    q.do(0, 3, "pose", name="think", extra=dict(look_x=-0.7))
    sombra_suelo(c, 820, 1505, 420, a=0.4)
    q.draw(c, tl + 1)
    maquina(c, 540, 1640, 1.0)


s = toma(t_alguien, "La redacción del San Francisco Chronicle en 1969: máquinas de escribir, humo y periodistas "
                    "(2.5D: ventanales nocturnos, escritorios y humo, periodistas, máquina en primer plano)",
         grade=INTERIOR, ambient="room", fx_=fx(vignette=0.7))
esc = Escena([Capa(7, lambda c, tl: r_fondo(c, tl + 2), blur=6), Capa(2.6, c4b_medio, blur=3), Capa(1.0, c4b_gente),
              Capa(0.5, r_frente, blur=9)],
             cam=mover(2.28, x=(-60, 50), y=(-40, -40), d=(0.0, 0.16), rot=(-1.2, 0.8)))
s.draw(0, 3, esc.draw, space="world_back")
titulo(s, 0.05, 2.2, "SAN FRANCISCO CHRONICLE", 0.1, size=84)
s.sfx(0.0, "maquina_escribir", -28)
s.sfx(1.0, "telefono", -30)


def papel(c, x, y, w, h, ang=0.0, lineas=0.0, seed=1, tinta=0xFF1A2A5A):
    c.save(); c.translate(x, y); c.rotate(ang)
    r = skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h)
    c.drawRect(r, IL.lin(0, -h / 2, 0, h / 2, [0xFFF4EEE0, 0xFFD8CEB8])); c.drawRect(r, IL.S(0xFF2A2420, 4))
    rr = np.random.default_rng(seed)
    nl = int((h - 120) / 62)
    for q in range(nl):
        kk = clamp(lineas * nl - q)
        if kk <= 0:
            break
        pth = skia.Path(); yy = -h / 2 + 80 + q * 62
        pth.moveTo(-w / 2 + 60, yy)
        nseg = int(26 * kk)
        for i in range(nseg):
            pth.lineTo(-w / 2 + 60 + i * (w - 120) / 26, yy + rr.uniform(-9, 9))
        c.drawPath(pth, IL.S(tinta, 4))
    c.restore()


def c4c_escribe(c, tl):
    c.drawRect(BIG, IL.lin(0, 0, 0, H, [0xFF3A2818, 0xFF140C06]))
    halo(c, 600, 800, 700, 0xFFFFD890, 0.35)
    k = clamp(tl / 2.1)
    papel(c, 520, 900, 760, 1100, ang=-4, lineas=0.25 + 0.6 * k, seed=5)
    nl = int((1100 - 120) / 62)
    q = int((0.25 + 0.6 * k) * nl)
    frac = (0.25 + 0.6 * k) * nl - q
    px = 520 - 380 + 60 + frac * 640
    py = 900 - 550 + 80 + q * 62
    c.save(); c.translate(px, py); c.rotate(30)                       # pluma
    c.drawRoundRect(skia.Rect.MakeXYWH(-8, -260, 18, 260), 8, 8, IL.lin(-8, 0, 10, 0, [0xFF3A3E48, 0xFF101218]))
    c.restore()
    guante(c, px + 65 + 30 + 60, py - 112 - 52 - 40, 0.9, ang=120, pinza=0.7)


s = toma(t_firmo, "Una mano con guante negro escribe una carta con pluma bajo la lámpara", grade=INTERIOR,
         ambient="room", fx_=fx(vignette=0.78))
esc = Escena([Capa(1.0, c4c_escribe)],
             cam=mover(2.12, x=(30, -40), y=(0, -30), d=(0.0, 0.2), rot=(1.5, -0.5)))
s.draw(0, 3, esc.draw, space="world_back")
s.sfx(0.0, "pluma", -27)


def c4d_simbolo(c, tl):
    c.drawRect(BIG, IL.lin(0, 0, 0, H, [0xFFEDE4D0, 0xFFC8BCA2]))
    papel(c, 540, 960, 1400, 2400, lineas=0.0)
    r = np.random.default_rng(2)
    for q in range(6):                                                     # renglones escritos alrededor
        pth = skia.Path(); yy = 260 + q * 70
        pth.moveTo(140, yy)
        for i in range(26):
            pth.lineTo(140 + i * 30, yy + r.uniform(-8, 8))
        c.drawPath(pth, IL.S(0xFF1A2A5A, 5, 0.85))
    k = smooth(tl / 1.15)
    g = IL.S(ROJO, 60, 0.25 * k); IL.blur(g, 30)
    c.drawCircle(500, 640, 230, g)
    simbolo(c, 500, 640, 230, col=ROJO, w=30, k=k)


s = toma(t_circulo, "El círculo cruzado se dibuja solo, en tinta roja, sobre el papel", grade=INTERIOR, ambient="room",
         fx_=fx(vignette=0.7))
esc = Escena([Capa(1.0, c4d_simbolo)], cam=mover(1.5, x=(0, 0), y=(-30, 0), d=(0.0, 0.12), rot=(-1, 0)))
s.draw(0, 3, esc.draw, space="world_back")
s.sfx(0.0, "pluma", -26)


def c4e_ventana(c, tl):
    """Ventanal de la redacción de noche: en el vidrio se refleja la silueta encapuchada."""
    c.drawRect(BIG, IL.P(0xFF0A0E16))
    win = skia.Rect.MakeXYWH(60, 120, 900, 1400)
    c.save(); c.clipRect(win)
    calle_cielo(c, tl)
    victorianas(c, tl, x0=-300, n=6, base=1500, seed=6)
    lluvia(c, tl, n=80, largo=50, a=0.25, seed=3, area=(60, 120, 960, 1520))
    k = smooth((tl - 0.5) / 0.9)                                          # el reflejo aparece
    c.saveLayerAlpha(None, int(255 * 0.7 * k))
    encapuchado(c, 520, 1800, 1.3, tl, simb=1.0, rim_a=0.5)
    c.restore()
    p = IL.P(0xFFFFFFFF, 0.06); p.setBlendMode(skia.BlendMode.kScreen)
    c.drawPath(skia.Path().moveTo(100, 120).lineTo(400, 120).lineTo(60, 900).lineTo(60, 500).close(), p)
    c.restore()
    for q in range(3):
        c.drawRect(skia.Rect.MakeXYWH(60 + q * 450 - 14, 120, 28, 1400), IL.P(0xFF14181E))
    c.drawRect(skia.Rect.MakeXYWH(60, 800, 900, 26), IL.P(0xFF14181E))
    c.drawRect(win, IL.S(0xFF05070C, 30))
    c.drawRect(skia.Rect.MakeLTRB(-900, 1520, W + 900, H + 900), IL.lin(0, 1520, 0, H, [0xFF4A3424, 0xFF140C06]))


s = toma(t_sehacia, "Se hacía llamar el Zodiaco: en el ventanal nocturno de la redacción se refleja la silueta "
                    "encapuchada sobre las luces de la ciudad — texto EL ZODIACO", ambient="rain",
         fx_=fx(vignette=0.8))
esc = Escena([Capa(1.0, c4e_ventana), Capa(0.6, lambda c, tl: niebla(c, tl, 1300, 1900, a=0.2, col=0xFFC8CCD4,
                                                                         vel=10, seed=2), blur=8)],
             cam=mover(2.56, x=(40, -40), d=(0.0, 0.2)))
s.draw(0, 3, esc.draw, space="world_back")
titulo(s, t_zodiaco - t_sehacia - 0.3, 2.56, "EL ZODIACO", 0.1, size=150)
s.sfx(t_zodiaco - t_sehacia - 0.3, "golpe_grave", -22)


# =================================================================== 5. EL CÓDIGO
t_sus = v.at("Sus cartas")
t_enuno = 35.74
t_esclavos = v.at("esclavos")
GLIFOS = "ΔΘΓΞΠΣΦΨΩ⊕⊗◊▲▼◄►Ʉ+/KЯƎΛɅ"


def hoja_cifrada(c, x, y, w, h, tl, k_brillo=1.0, cols=12, filas=14, seed=3, size=54):
    c.save(); c.translate(x, y)
    r = skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h)
    c.drawRect(r, IL.lin(0, -h / 2, 0, h / 2, [0xFFF2ECDC, 0xFFD2C8B0])); c.drawRect(r, IL.S(0xFF2A2420, 4))
    f = font("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", size)
    rr = np.random.default_rng(seed)
    n = 0
    for fy in range(filas):
        for fx_ in range(cols):
            g = GLIFOS[rr.integers(len(GLIFOS))]
            gx = -w / 2 + 50 + fx_ * (w - 100) / cols
            gy = -h / 2 + 90 + fy * (h - 140) / filas
            on = clamp(k_brillo * 60 - n) if k_brillo > 0 else 0
            if on > 0:
                halo(c, gx + size * 0.3, gy - size * 0.35, size * 0.9, AMBAR, 0.45 * on)
            c.drawString(g, gx, gy, f, IL.P(IL.mix(0xFF1A2A5A, 0xFF6A3A08, on)))
            n += 1
    c.restore()


s = toma(t_sus, "Una hoja con símbolos cifrados inventados: los signos se encienden uno a uno bajo la lámpara",
         grade=INTERIOR, ambient="room", fx_=fx(vignette=0.76))
esc = Escena([Capa(4, lambda c, tl: (c.drawRect(BIG, IL.lin(0, 0, 0, H, [0xFF2A1E14, 0xFF0E0A06])),
                                     bokeh(c, tl, n=10, seed=4, area=(-100, 0, 1180, 900), r=(40, 90), a=0.2)), blur=8),
              Capa(1.0, lambda c, tl: (halo(c, 540, 900, 700, 0xFFFFD890, 0.3),
                                       hoja_cifrada(c, 540, 1000, 900, 1300, tl, k_brillo=tl / 1.8))),
              Capa(0.55, lambda c, tl: papel(c, 900, 1800, 600, 500, ang=12), blur=8)],
             cam=mover(1.86, x=(-80, 60), y=(60, -40), d=(0.05, 0.22), rot=(-3, -1)))
s.draw(0, 3, esc.draw, space="world_back")
s.sfx(0.0, "papel", -28)
s.sfx(0.3, "tick", -30)


def c5b_lupa(c, tl):
    c.drawRect(BIG, IL.lin(0, 0, 0, H, [0xFF2A2018, 0xFF0E0A06]))
    c.drawRect(skia.Rect.MakeLTRB(-900, 1380, W + 900, H + 900), IL.lin(0, 1380, 0, H, [0xFF5A3E28, 0xFF1E1208]))
    halo(c, 520, 1200, 600, 0xFFFFD890, 0.3)
    p = pj("periodista", 560, 1420, 1.45, -1)
    p.do(0, 3, "pose", name="think", extra=dict(look_x=-0.5, look_y=0.6, mouth="flat"))
    sombra_suelo(c, 560, 1425, 380, a=0.4)
    p.draw(c, tl)
    c.save(); c.translate(540, 1560); c.scale(1, 0.55)
    hoja_cifrada(c, 0, 0, 900, 700, tl, k_brillo=1.0, filas=7, seed=8)
    c.restore()


def c5b_lente(c, tl):
    lx, ly = 420 + 140 * smooth(tl / 2.4), 1540
    c.save()
    pth = skia.Path().addCircle(lx, ly, 150)
    c.clipPath(pth, doAntiAlias=True)
    c.translate(lx, ly); c.scale(1.8, 1.8); c.translate(-lx, -ly)
    c.save(); c.translate(540, 1560); c.scale(1, 0.55)
    hoja_cifrada(c, 0, 0, 900, 700, tl, k_brillo=1.0, filas=7, seed=8)
    c.restore()
    c.restore()
    c.drawCircle(lx, ly, 150, IL.S(0xFF3A2A1A, 22))
    c.drawCircle(lx, ly, 150, IL.S(0xFFC8A070, 6, 0.6))
    c.drawLine(lx + 106, ly + 106, lx + 280, ly + 280, IL.S(0xFF3A2A1A, 34))
    halo(c, lx - 50, ly - 60, 60, 0xFFFFFFFF, 0.25)


s = toma(t_enuno, "Un periodista estudia el código con una lupa sobre el escritorio", grade=INTERIOR, ambient="room",
         fx_=fx(vignette=0.74))
esc = Escena([Capa(6, lambda c, tl: r_fondo(c, tl + 7), blur=7), Capa(1.0, c5b_lupa), Capa(0.85, c5b_lente)],
             cam=mover(2.46, x=(50, -30), y=(130, 130), d=(0.0, 0.14)))
s.draw(0, 3, esc.draw, space="world_back")
s.sfx(0.4, "papel", -29)


def c5c_luz(c, tl):
    c.drawRect(BIG, IL.lin(0, 0, 0, H, [0xFF05040C, 0xFF140E24]))
    halo(c, 540, 820, 420, 0xFFE8E4FF, 0.6)
    halo(c, 540, 820, 120, 0xFFFFFFFF, 0.9)
    for q in range(7):
        ang = -60 + q * 20
        haz(c, 540, 820, 540 + math.sin(math.radians(ang)) * 1600, 820 + math.cos(math.radians(ang)) * 1600,
            20, 260, 0xFFD8D4FF, 0.07, blur_=40)
    c.drawRect(skia.Rect.MakeLTRB(-900, 1000, W + 900, H + 900), IL.lin(0, 1000, 0, H, [0xFF140E24, 0xFF04030A]))


def fila_sombras(c, tl, y, s, n, x0, dx, seed):
    for q in range(n):
        x = x0 + q * dx + 18 * tl
        bob = abs(math.sin(tl * 5 + q * 1.3)) * 14
        figura_espalda(c, x, y - bob, s, largo=(q + seed) % 3 == 0, falda=(q + seed) % 3 == 0,
                       rim=0xFFB8B0FF, rim_a=0.45, tl=tl)


s = toma(t_esclavos, "Figuras de sombra caminan en fila hacia una luz lejana — texto ESCLAVOS EN EL MÁS ALLÁ",
         grade=NOCHE, ambient="drone", fx_=fx(vignette=0.82))
esc = Escena([Capa(10, c5c_luz, blur=3),
              Capa(4, lambda c, tl: fila_sombras(c, tl, 1080, 0.2, 7, 180, 120, 60), blur=3),
              Capa(2, lambda c, tl: fila_sombras(c, tl, 1220, 0.34, 5, 60, 230, 70), blur=1),
              Capa(1.0, lambda c, tl: fila_sombras(c, tl, 1560, 0.6, 3, 40, 440, 80)),
              Capa(0.7, lambda c, tl: niebla(c, tl, 1100, 1800, a=0.3, col=0xFFB8B0E0, vel=16, seed=4), blur=6)],
             cam=mover(2.28, x=(-40, 40), d=(0.0, 0.26)))
s.draw(0, 3, esc.draw, space="world_back")
titulo(s, 0.0, 2.2, "ESCLAVOS", 0.1, size=140, col=BLANCO)
titulo(s, 0.15, 2.2, "EN EL MÁS ALLÁ", 0.18, size=100, col=AMARILLO)
s.sfx(0.0, "whisper", -30)


# =================================================================== 6. LAGO BERRYESSA (septiembre de 1969)
t_berry = v.at("En el lago Berryessa")
t_otrapareja2 = 42.38
t_capucha = v.at("una capucha")
t_pecho_c = 46.10
t_nosobre = v.at("Ella no sobrevivió")
t_elsi = v.at("Él sí")
t_describir = 50.80


def b_cielo(c, tl):
    IL.sky(c, 0xFF5A90C8, 0xFF9AC4E4, 0xFFE8E4D0, y1=1150)
    for q in range(4):
        cx = (q * 330 + 20 * tl) % 1500 - 200
        for k in range(4):
            c.drawCircle(cx + k * 60, 300 + q * 60 + (k % 2) * 20, 70 - k * 6, IL.P(0xFFFFFFFF, 0.55))


def b_colinas(c, tl):
    colinas(c, 31, 1020, 260, 0xFFC8A060, 0xFF8A6A3A, rim=0xFFF0D8A0)
    colinas(c, 37, 1100, 160, 0xFFB08A4A, 0xFF6A4A24)


def b_lago(c, tl, y0=1100, y1=1400):
    c.drawRect(skia.Rect.MakeLTRB(-900, y0, W + 900, y1), IL.lin(0, y0, 0, y1, [0xFF4A7AA8, 0xFF2A5A88]))
    r = np.random.default_rng(3)
    for q in range(60):
        xx = r.uniform(-500, W + 500) + math.sin(tl + q) * 16
        yy = y0 + (y1 - y0) * r.uniform(0, 1)
        c.drawLine(xx, yy, xx + r.uniform(30, 90), yy, IL.S(0xFFE8F0FF, 3, 0.35))


def b_orilla(c, tl, y0=1380):
    p = skia.Path(); p.moveTo(-900, y0); p.cubicTo(200, y0 - 40, 600, y0 + 30, W + 900, y0 - 20)
    p.lineTo(W + 900, H + 900); p.lineTo(-900, H + 900); p.close()
    c.drawPath(p, IL.lin(0, y0 - 40, 0, H, [0xFFD8B070, 0xFF8A6A38]))
    r = np.random.default_rng(9)
    for q in range(90):                                       # pasto seco
        xx = r.uniform(-300, W + 300); yy = r.uniform(y0, H)
        c.drawLine(xx, yy, xx + 6 + 6 * math.sin(tl * 2 + q), yy - 26, IL.S(0xFF6A4A20, 3, 0.6))


s = toma(t_berry, "Lago Berryessa de día: colinas doradas, agua azul, robles en capas y una manta de picnic a lo "
                  "lejos (2.5D) — texto LAGO BERRYESSA · SEPTIEMBRE 1969", grade=DIA, ambient="wind",
         fx_=fx(vignette=0.6))
esc = Escena([Capa(14, b_cielo, blur=2), Capa(6, b_colinas, blur=2),
              Capa(3, lambda c, tl: (b_lago(c, tl), [roble(c, x, 1160, 220, seed=x) for x in (80, 900)]), blur=1.2),
              Capa(1.0, lambda c, tl: (b_orilla(c, tl, 1400), blanket(c, 640, 1470, 260, 70),
                                       sentado_espalda(c, 600, 1470, 0.22, largo=True, ropa=0xFF8AA0C8),
                                       sentado_espalda(c, 680, 1470, 0.24, ropa=0xFFB86A4A))),
              Capa(0.5, lambda c, tl: [roble(c, x, 2500, 1300, seed=x + 3) for x in (-420, 1500)], blur=10)],
             cam=mover(1.9, x=(-60, 40), y=(40, 20), d=(0.0, 0.22)))
s.draw(0, 3, esc.draw, space="world_back")
titulo(s, 0.05, 1.85, "LAGO BERRYESSA", 0.1, size=120)
titulo(s, 0.15, 1.85, "SEPTIEMBRE · 1969", 0.175, size=88, col=AMARILLO)
s.sfx(0.0, "water_slow", -30)


def b_pareja(c, tl):
    b_orilla(c, tl, 1240)
    blanket(c, 540, 1520, 900, 260)
    sentado_espalda(c, 400, 1540, 0.95, largo=True, ropa=0xFF8AA0C8, pelo=0xFF3A2414)
    sentado_espalda(c, 700, 1540, 1.0, ropa=0xFFB86A4A, pelo=0xFF2A1A10)
    c.drawRect(skia.Rect.MakeXYWH(860, 1440, 140, 100), IL.P(0xFF8A5A2A)); c.drawRect(skia.Rect.MakeXYWH(860, 1440, 140, 100), IL.S(INK, 4))


s = toma(t_otrapareja2, "Otra pareja, de espaldas, sentada en la manta frente al lago (sin rostros)", grade=DIA,
         ambient="wind", fx_=fx(vignette=0.62))
esc = Escena([Capa(14, b_cielo, blur=3), Capa(6, b_colinas, blur=3), Capa(3, lambda c, tl: b_lago(c, tl, 1050, 1300),
                                                                          blur=2),
              Capa(1.0, b_pareja), Capa(0.5, lambda c, tl: roble(c, 1520, 2400, 1300, seed=7), blur=10)],
             cam=mover(2.16, x=(60, -40), y=(80, 80), d=(0.0, 0.14)))
s.draw(0, 3, esc.draw, space="world_back")
s.sfx(0.0, "water_slow", -30)


def tronco(c, x, w, y1=1500, col=0xFF3A2A1A):
    c.drawRect(skia.Rect.MakeXYWH(x - w / 2, -400, w, y1 + 400), IL.lin(x - w / 2, 0, x + w / 2, 0,
                                                                          [IL.mix(col, 0xFFFFE0A0, 0.2), col, IL.mix(col, 0xFF000000, 0.5)]))
    c.drawRect(skia.Rect.MakeXYWH(x - w / 2, -400, w, y1 + 400), IL.S(0xFF140C06, 4))


def copas(c, tl, y=180, seed=3):
    r = np.random.default_rng(seed)
    for q in range(14):
        bx = -300 + q * 130 + 20 * math.sin(tl * 0.8 + q); by = y + r.uniform(-120, 120); br = r.uniform(140, 230)
        c.drawCircle(bx, by, br, IL.rad(bx - br * 0.3, by - br * 0.3, br * 1.3, [0xFF5A6A2A, 0xFF22301A]))


def b_arboleda(c, tl):
    """Arboleda de robles: entre los troncos aparece el encapuchado."""
    b_orilla(c, tl, 1300)
    for x, w in ((60, 90), (980, 110)):
        tronco(c, x, w, 1480)
    k = smooth(tl / 0.9)
    c.saveLayerAlpha(None, int(255 * k))
    sombra_suelo(c, 540, 1775, 340, a=0.5, sx=40)
    encapuchado(c, 540, 1770, 1.0, tl, rim=0xFFFFF0C8, rim_a=0.3)
    c.restore()


s = toma(t_capucha, "Entre los robles aparece el encapuchado: capucha negra de verdugo de copa cuadrada y el círculo "
                    "cruzado blanco en el pecho (sin armas a la vista)", grade=dict(DIA, sat=0.8, contrast=1.14),
         ambient="wind", fx_=fx(vignette=0.72))
esc = Escena([Capa(14, b_cielo, blur=4), Capa(6, b_colinas, blur=4),
              Capa(2.5, lambda c, tl: ([tronco(c, x, 50, 1340) for x in (240, 700, 1150)], copas(c, tl, 150, 5)), blur=3),
              Capa(1.0, b_arboleda),
              Capa(0.55, lambda c, tl: (tronco(c, -120, 260, 2400, 0xFF2A1E12), copas(c, tl, -120, 9)), blur=12)],
             cam=mover(1.56, x=(-30, 20), y=(0, 0), d=(0.0, 0.14)))
s.draw(0, 3, esc.draw, space="world_back")
s.sfx(0.0, "tension_fria", -28)
s.sfx(0.4, "creak", -30)


def b_pecho(c, tl):
    c.drawRect(BIG, IL.lin(0, 0, 0, H, [0xFF4A5A2A, 0xFF1A2410]))
    encapuchado(c, 540, 3040, 2.5, tl, rim=0xFFFFF0C8, rim_a=0.3)


s = toma(t_pecho_c, "Acercamiento lento a la capucha y al símbolo del pecho... corte a negro", grade=dict(DIA, sat=0.75,
                                                                                                    contrast=1.18),
         ambient="wind", fx_=fx(vignette=0.82))
esc = Escena([Capa(5, lambda c, tl: [roble(c, x, 1500, 1200, verde=0xFF3A4A22, sombra=0xFF1A2410, seed=x)
                                     for x in (-100, 500, 1100)], blur=10),
              Capa(1.0, b_pecho)],
             cam=mover(1.56, x=(0, 0), y=(0, 0), d=(0.0, 0.12)))
s.draw(0, 3, esc.draw, space="world_back")
s.draw(1.22, 3, lambda c, tl, u: c.drawRect(BIG, IL.P(0xFF000000)), space="screen")
s.sfx(0.6, "golpe_grave", -22)


def b_manta(c, tl):
    b_orilla(c, tl, 1240)
    blanket(c, 540, 1540, 900, 260)
    c.save(); c.translate(760, 1500); c.rotate(-14 + 4 * math.sin(tl * 3))                    # libro abierto al viento
    c.drawRect(skia.Rect.MakeXYWH(-90, -50, 180, 100), IL.P(0xFFF0E8D4)); c.drawRect(skia.Rect.MakeXYWH(-90, -50, 180, 100), IL.S(INK, 4))
    c.drawLine(0, -50, 0, 50, IL.S(INK, 3))
    c.restore()
    c.save(); c.translate(330, 1470); c.rotate(70)                                            # canasta volcada
    c.drawRect(skia.Rect.MakeXYWH(-70, -50, 140, 100), IL.P(0xFF8A5A2A)); c.drawRect(skia.Rect.MakeXYWH(-70, -50, 140, 100), IL.S(INK, 4))
    c.restore()


s = toma(t_nosobre, "Al atardecer, la manta de picnic vacía junto al lago; un libro se agita con el viento",
         grade=dict(DIA, warm=0.12, bright=-0.06, sat=0.7), ambient="wind", fx_=fx(vignette=0.8))
esc = Escena([Capa(14, lambda c, tl: IL.sky(c, 0xFF3A4A7A, 0xFFB07A5A, 0xFFE8B070, y1=1150), blur=3),
              Capa(6, lambda c, tl: colinas(c, 41, 1060, 200, 0xFF6A4A3A, 0xFF3A2A20, rim=0xFFFFC890), blur=3),
              Capa(3, lambda c, tl: b_lago(c, tl, 1080, 1300), blur=2), Capa(1.0, b_manta),
              Capa(0.6, lambda c, tl: [c.drawLine(x, 2000, x + 20 * math.sin(tl * 2 + x), 1600, IL.S(0xFF2A1A0A, 14))
                                       for x in range(-100, 1200, 70)], blur=8)],
             cam=mover(1.56, x=(-40, 40), y=(60, 60), d=(0.0, 0.1)))
s.draw(0, 3, esc.draw, space="world_back")


def b_policia(c, tl):
    b_orilla(c, tl, 1240)
    taxi(c, 980, 1330, 0.55, tl, faros=0.0, sign=False, cols=(0xFFF0F0F0, 0xFF1A1A22, 0xFF0A0A10))    # patrulla blanco y negro
    pol = pj("policia", 720, 1600, 1.35, -1)
    pol.do(0, 3, "pose", name="hold", extra=dict(look_x=-0.6, look_y=0.5, mouth="flat"))
    sombra_suelo(c, 700, 1565, 340, a=0.4)
    pol.draw(c, tl)
    c.save(); c.translate(610, 1180); c.rotate(-8)                                            # libreta
    c.drawRect(skia.Rect.MakeXYWH(-60, -80, 120, 160), IL.P(0xFFF4F0E4)); c.drawRect(skia.Rect.MakeXYWH(-60, -80, 120, 160), IL.S(INK, 4))
    c.restore()
    sentado_espalda(c, 260, 1720, 1.1, ropa=0xFF8A8A90, pelo=0xFF2A1A10)                     # el joven, de espaldas, con manta
    c.save(); c.translate(260, 1720); c.scale(1.1, 1.1)
    c.drawPath(skia.Path().moveTo(-150, 0).cubicTo(-160, -150, -120, -250, -60, -270).lineTo(60, -270)
               .cubicTo(120, -250, 160, -150, 150, 0).close(), IL.P(0xFF6A6A72, 0.9))
    c.drawRect(skia.Rect.MakeXYWH(-82, -400, 164, 30), IL.P(0xFFF4F4F0)); c.drawRect(skia.Rect.MakeXYWH(-82, -400, 164, 30), IL.S(INK, 3))
    c.restore()


s = toma(t_elsi, "Él sí: el joven, de espaldas, con una manta sobre los hombros y un vendaje (sin sangre), habla con un "
                 "policía que anota en su libreta", grade=DIA, ambient="wind", fx_=fx(vignette=0.64))
esc = Escena([Capa(14, b_cielo, blur=3), Capa(6, b_colinas, blur=3), Capa(3, lambda c, tl: b_lago(c, tl, 1080, 1260),
                                                                          blur=2),
              Capa(1.0, b_policia)],
             cam=mover(1.58, x=(-50, 30), y=(150, 150), d=(0.0, 0.12)))
s.draw(0, 3, esc.draw, space="world_back")


def b_libreta(c, tl):
    c.drawRect(BIG, IL.lin(0, 0, 0, H, [0xFF8A6A3A, 0xFF4A3418]))
    papel(c, 540, 950, 900, 1300, ang=-3)
    k = clamp(tl / 1.4)
    c.save(); c.translate(540, 560); c.rotate(-3)
    pen = IL.S(0xFF3A3A40, 7, 0.9)
    hood = skia.Path(); hood.moveTo(-130, -260); hood.lineTo(130, -260); hood.lineTo(140, 0); hood.cubicTo(220, 30, 230, 80, 220, 140)
    hood.lineTo(210, 320); hood.quadTo(0, 370, -210, 320); hood.lineTo(-220, 140); hood.cubicTo(-230, 80, -220, 30, -140, 0); hood.close()
    meas = skia.PathMeasure(hood, True)
    seg = skia.Path()
    meas.getSegment(0, meas.getLength() * clamp(k / 0.6), seg, True)
    c.drawPath(seg, pen)
    if k > 0.6:
        for sx in (-1, 1):
            c.drawLine(sx * 30, -150, sx * 100, -155, IL.S(0xFF3A3A40, 10, clamp((k - 0.6) / 0.1)))
        simbolo(c, 0, 180, 80, col=0xFF3A3A40, w=7, k=clamp((k - 0.7) / 0.3))
    pos = meas.getPosTan(meas.getLength() * clamp(k / 0.6))
    c.restore()
    (px, py) = (540 + pos[0].x(), 560 + pos[0].y()) if k < 0.6 else (540 + 60 * math.sin(tl * 9), 740)
    c.save(); c.translate(px, py - 30); c.rotate(35)
    c.drawRoundRect(skia.Rect.MakeXYWH(-11, -300, 22, 300), 8, 8, IL.P(0xFFD8A030))
    c.drawPath(skia.Path().moveTo(-11, 0).lineTo(11, 0).lineTo(0, 30).close(), IL.P(0xFF2A2A2A))
    c.drawRoundRect(skia.Rect.MakeXYWH(-70, -210, 150, 120), 54, 54, IL.P(0xFFE6C2A0))
    c.drawRoundRect(skia.Rect.MakeXYWH(-70, -210, 150, 120), 54, 54, IL.S(INK, 5))
    c.drawRect(skia.Rect.MakeXYWH(-80, -400, 170, 200), IL.P(0xFF1E2A44)); c.drawRect(skia.Rect.MakeXYWH(-80, -400, 170, 200), IL.S(INK, 5))
    c.restore()


s = toma(t_describir, "Pudo describirlo: en la libreta del policía, a lápiz, la capucha de copa cuadrada y el símbolo",
         grade=DIA, ambient="wind", fx_=fx(vignette=0.7))
esc = Escena([Capa(1.0, b_libreta)], cam=mover(1.58, x=(20, -20), y=(-20, 20), d=(0.0, 0.14), rot=(2, 0)))
s.draw(0, 3, esc.draw, space="world_back")
s.sfx(0.0, "scratch", -28)


# =================================================================== 8. LOS TESTIGOS Y EL RETRATO HABLADO
t_jovenes = v.at("Unos jóvenes")
t_lapolicia = v.at("La policía hizo")
t_aunasi = v.at("aún así")


def c8a_casa(c, tl):
    """Fachada victoriana de noche: tres adolescentes miran por la ventana iluminada."""
    c.drawRect(BIG, IL.lin(0, 0, W, 0, [0xFF2A3448, 0xFF1A2232]))
    for q in range(40):
        c.drawLine(-200, -200 + q * 60, W + 200, -200 + q * 60, IL.S(0xFF10161F, 4, 0.6))       # tablas
    win = skia.Rect.MakeXYWH(110, 260, 860, 760)
    c.save(); c.clipRect(win)
    c.drawRect(win, IL.lin(0, 260, 0, 1020, [0xFFFFD890, 0xFFB07A3A]))
    halo(c, 540, 400, 500, 0xFFFFF0C0, 0.5)
    for i, (nm, x, sc, fc) in enumerate((("testigo1", 300, 1.05, 1), ("testigo3", 540, 1.0, 1), ("testigo2", 790, 1.08, -1))):
        ch = pj(nm, x, 1260, sc, fc)
        ch.do(0, 3, "pose", name="surprise" if i != 1 else "asomarse",
              extra=dict(look_x=0.4 * fc, look_y=0.6, fear=0.5), fade=0.25)
        ch.draw(c, tl + i)
    p = IL.P(0xFFFFFFFF, 0.1); p.setBlendMode(skia.BlendMode.kScreen)
    c.drawPath(skia.Path().moveTo(110, 260).lineTo(420, 260).lineTo(110, 760).close(), p)
    c.restore()
    for xx in (110 + 430 - 12,):
        c.drawRect(skia.Rect.MakeXYWH(xx, 260, 24, 760), IL.P(0xFFE8E4D8))
    c.drawRect(skia.Rect.MakeXYWH(110, 620, 860, 22), IL.P(0xFFE8E4D8))
    c.drawRect(win, IL.S(0xFFE8E4D8, 30))
    c.drawRect(win, IL.S(0xFF05070C, 4))
    c.drawRect(skia.Rect.MakeXYWH(70, 1020, 940, 60), IL.lin(0, 1020, 0, 1080, [0xFFE8E4D8, 0xFF8A8A84]))  # alféizar
    for sx in (60, 990):                                                                          # cortinas
        cp = skia.Path(); cp.moveTo(sx - 60, 240); cp.cubicTo(sx + 30, 500, sx - 20, 800, sx + 10, 1030)
        cp.lineTo(sx - 70, 1030); cp.close()
        c.drawPath(cp, IL.P(0xFF6A2A3A, 0.0))
    halo(c, 540, 1050, 600, 0xFFFFC870, 0.2)


s = toma(t_jovenes, "Tres adolescentes (testigos) miran sorprendidos por la ventana iluminada de una casa victoriana, "
                    "bajo la lluvia (2.5D: fachada, ventana con los testigos, lluvia en primer plano)",
         ambient="rain", fx_=fx(vignette=0.72))
esc = Escena([Capa(1.0, c8a_casa),
              Capa(0.6, lambda c, tl: lluvia(c, tl, n=70, largo=150, a=0.35, grosor=4, seed=19), blur=5),
              Capa(0.45, lambda c, tl: c.drawRect(skia.Rect.MakeXYWH(-300, 1500, 1700, 900), IL.P(0xFF06080C)), blur=10)],
             cam=mover(1.72, x=(-40, 30), y=(150, 150), d=(0.0, 0.14)))
s.draw(0, 3, esc.draw, space="world_back")
s.sfx(0.0, "city", -30)


_PUNTA = (560, 400)


def c8b_dibujo(c, tl):
    c.drawRect(BIG, IL.lin(0, 0, 0, H, [0xFF2A2420, 0xFF0E0A08]))
    halo(c, 560, 600, 620, 0xFFFFE0A8, 0.42)
    c.save(); c.translate(560, 620); c.rotate(-4)
    c.drawRect(skia.Rect.MakeXYWH(-360, -470, 720, 930), IL.lin(0, -470, 0, 460, [0xFFF4F0E4, 0xFFD8D0BC]))
    c.drawRect(skia.Rect.MakeXYWH(-360, -470, 720, 930), IL.S(0xFF2A2420, 4))
    k = clamp(tl / 1.9)
    pen = IL.S(0xFF3A3A40, 6, 0.85)
    head = skia.Path(); head.addOval(skia.Rect.MakeXYWH(-170, -330, 340, 430))
    meas = skia.PathMeasure(head, True); seg = skia.Path()
    meas.getSegment(0, meas.getLength() * clamp(k / 0.45), seg, True)
    c.drawPath(seg, pen)
    global _PUNTA
    if k < 0.45:
        pt = meas.getPosTan(meas.getLength() * clamp(k / 0.45))[0]
        _PUNTA = (560 + pt.x(), 620 + pt.y())
    else:
        _PUNTA = (560 - 150 + 300 * ((tl * 1.7) % 1.0), 620 - 280 + (100 if k > 0.65 else 0))
    if k > 0.45:                                                                 # cabello corto
        kk = clamp((k - 0.45) / 0.2)
        for q in range(int(14 * kk)):
            c.drawLine(-150 + q * 22, -300 + abs(q - 7) * 6, -140 + q * 22, -250 + abs(q - 7) * 4, IL.S(0xFF3A3A40, 5, 0.8))
    if k > 0.65:                                                                 # anteojos
        kk = clamp((k - 0.65) / 0.2)
        for sx in (-1, 1):
            c.drawRoundRect(skia.Rect.MakeXYWH(sx * 80 - 60, -150, 120, 70 * kk), 14, 14, IL.S(0xFF3A3A40, 6, 0.85))
        c.drawLine(-20, -120, 20, -120, IL.S(0xFF3A3A40, 5, kk))
    if k > 0.85:                                                                 # hombros
        kk = clamp((k - 0.85) / 0.15)
        c.drawLine(-60, 90, -300 * kk, 300, pen); c.drawLine(60, 90, 300 * kk, 300, pen)
    c.restore()


def c8b_dibujante(c, tl):
    """El dibujante de la policía, de espaldas (aún no vemos su cara), con el lápiz en la mano."""
    nuca(c, 200, 1500, 1.5, col=0xFF2A2018, rim=0xFFFFD890, rim_a=0.4)
    px, py = _PUNTA
    c.save(); c.translate(px, py - 30); c.rotate(30)
    c.drawRoundRect(skia.Rect.MakeXYWH(-11, -300, 22, 300), 8, 8, IL.P(0xFFD8A030))
    c.drawPath(skia.Path().moveTo(-11, 0).lineTo(11, 0).lineTo(0, 30).close(), IL.P(0xFF2A2A2A))
    c.drawRoundRect(skia.Rect.MakeXYWH(-80, -220, 160, 120), 54, 54, IL.P(0xFFE6C2A0))
    c.drawRoundRect(skia.Rect.MakeXYWH(-80, -220, 160, 120), 54, 54, IL.S(INK, 5))
    c.drawRect(skia.Rect.MakeXYWH(-90, -560, 180, 360), IL.P(0xFFE8E2D4)); c.drawRect(skia.Rect.MakeXYWH(-90, -560, 180, 360), IL.S(INK, 5))
    c.restore()


s = toma(t_lapolicia, "La policía hace un retrato hablado: sobre el hombro del dibujante (de espaldas), el lápiz traza "
                      "una cabeza con anteojos bajo la lámpara", grade=INTERIOR, ambient="room", fx_=fx(vignette=0.76))
esc = Escena([Capa(1.0, c8b_dibujo), Capa(0.8, c8b_dibujante, blur=1.5)],
             cam=mover(2.12, x=(30, -30), y=(0, -20), d=(0.0, 0.16), rot=(1.5, -0.5)))
s.draw(0, 3, esc.draw, space="world_back")
s.sfx(0.0, "scratch", -28)
s.sfx(1.0, "scratch", -29)


def c8c_calle(c, tl):
    c.drawRect(skia.Rect.MakeLTRB(-900, 1200, W + 900, H + 900), IL.lin(0, 1200, 0, H, [0xFF1A2030, 0xFF06080C]))
    farola(c, 820, 1240, tl, 1.0, haz_a=0.3)
    reflejo(c, 955, 1260, 70, 400, AMBAR, 0.3)
    k = smooth(tl / 2.0)
    zx, zy, zs = 480 - 40 * k, 1600 - 330 * k, 1.0 - 0.6 * k
    c.saveLayerAlpha(None, int(255 * (1 - smooth((tl - 1.0) / 1.0))))
    sombra_suelo(c, zx, zy + 4, 260 * zs, a=0.5)
    z = pj("zodiaco", zx, zy, zs, 0, espalda=True)
    z.do(0, 5, "walk", **{"from": zx, "to": zx - 0.01})
    z.draw(c, tl)
    c.restore()


s = toma(t_aunasi, "Y aun así desapareció: la silueta se aleja caminando entre la niebla y se desvanece (2.5D: "
                   "árboles del Presidio, farola, calle mojada, niebla espesa)", ambient="wind", fx_=fx(vignette=0.8))
esc = Escena([Capa(10, lambda c, tl: (IL.sky(c, 0xFF050A16, 0xFF101A30, 0xFF2A3448, y1=1300)), blur=4),
              Capa(4, lambda c, tl: [pino(c, x, 1240, 700 + (x % 5) * 40, col=0xFF0A1020, rim=0xFF4A5A80)
                                     for x in range(-200, 1300, 170)], blur=3),
              Capa(2, lambda c, tl: niebla(c, tl, 900, 1300, a=0.45, col=0xFFA8B4CC, vel=12, seed=12), blur=5),
              Capa(1.0, c8c_calle),
              Capa(0.7, lambda c, tl: niebla(c, tl, 1100, 1700, a=0.4, col=0xFFB8C4D8, vel=24, seed=14), blur=6)],
             cam=mover(2.16, x=(-30, 20), d=(0.0, 0.12)))
s.draw(0, 3, esc.draw, space="world_back")
s.sfx(0.0, "footsteps", -30)


# =================================================================== 9. EL TABLERO DE LA COMISARÍA + RETRATO REAL
from PIL import Image as _PImg  # noqa: E402
RETRATO = skia.Image.fromarray(np.ascontiguousarray(
    np.array(_PImg.open(os.path.join(HERE, "assets", "retrato_zodiaco.png")).convert("RGBA"))))
t_confirmo = v.at("La policía confirmó")
t_aseguro = v.at("Él aseguró")
t_37 = v.at("37.")
SAMPLING = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)


def retrato_real(c, x, y, w):
    """El retrato real (cartel del SFPD, 1969), sin alterar: sólo se coloca y se ilumina."""
    h = w * RETRATO.height() / RETRATO.width()
    sh = IL.P(0xFF000000, 0.55); IL.blur(sh, 18)
    c.drawRect(skia.Rect.MakeXYWH(x + 14, y + 18, w, h), sh)
    c.drawImageRect(RETRATO, skia.Rect.MakeXYWH(x, y, w, h), SAMPLING)
    return h


def sello_se_busca(c, x, y, s=1.0, a=0.9):
    c.save(); c.translate(x, y); c.rotate(-12); c.scale(s, s)
    f = font(FONT_ANTON, 64)
    tw = f.measureText("SE BUSCA")
    c.drawRoundRect(skia.Rect.MakeXYWH(-tw / 2 - 26, -62, tw + 52, 88), 12, 12, IL.S(ROJO, 9, a))
    c.drawString("SE BUSCA", -tw / 2, 8, f, IL.P(ROJO, a))
    c.restore()


def chincheta(c, x, y, col=0xFFF2C640):
    c.drawCircle(x + 4, y + 6, 14, IL.P(0xFF000000, 0.4))
    c.drawCircle(x, y, 14, IL.rad(x - 4, y - 4, 16, [IL.mix(col, 0xFFFFFFFF, 0.5), col]))
    c.drawCircle(x, y, 14, IL.S(0xFF1A1206, 3))


def hilo(c, x0, y0, x1, y1):
    p = skia.Path(); p.moveTo(x0, y0); p.quadTo((x0 + x1) / 2, (y0 + y1) / 2 + 30, x1, y1)
    c.drawPath(p, IL.S(0xFF000000, 5, 0.3)); c.drawPath(p, IL.S(0xFFB83030, 3.5, 0.9))


def tarjeta(c, x, y, w, h, ang=0.0, seed=0, col=0xFFF2EEDC, foto=False):
    c.save(); c.translate(x, y); c.rotate(ang)
    c.drawRect(skia.Rect.MakeXYWH(-w / 2 + 8, -h / 2 + 10, w, h), IL.P(0xFF000000, 0.35))
    c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), IL.P(col)); c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), IL.S(0xFF2A2420, 3))
    if foto:
        c.drawRect(skia.Rect.MakeXYWH(-w / 2 + 14, -h / 2 + 14, w - 28, h * 0.72), IL.lin(0, -h / 2, 0, h / 4, [0xFF5A5A5A, 0xFF1A1A1A]))
    else:
        r = np.random.default_rng(seed)
        for q in range(int(h / 26) - 1):
            c.drawLine(-w / 2 + 16, -h / 2 + 26 + q * 24, -w / 2 + 16 + r.uniform(0.4, 0.9) * (w - 32), -h / 2 + 26 + q * 24,
                       IL.S(0xFF3A3A3A, 4, 0.7))
    c.restore()


def mapa(c, x, y, w, h, ang=0.0):
    c.save(); c.translate(x, y); c.rotate(ang)
    c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), IL.lin(0, -h / 2, 0, h / 2, [0xFFE8E4CC, 0xFFC8C4A8]))
    bay = skia.Path(); bay.moveTo(-w * 0.1, -h / 2); bay.cubicTo(-w * 0.2, -h * 0.1, w * 0.2, 0, w * 0.05, h / 2)
    bay.lineTo(w * 0.3, h / 2); bay.cubicTo(w * 0.4, 0, 0, -h * 0.1, w * 0.12, -h / 2); bay.close()
    c.drawPath(bay, IL.P(0xFF8AB0C8))
    for q in range(8):
        c.drawLine(-w / 2, -h / 2 + q * h / 8, w / 2, -h / 2 + q * h / 8, IL.S(0xFFB8B49A, 2))
        c.drawLine(-w / 2 + q * w / 8, -h / 2, -w / 2 + q * w / 8, h / 2, IL.S(0xFFB8B49A, 2))
    c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), IL.S(0xFF2A2420, 3))
    c.restore()


def corcho(c):
    c.drawRect(BIG, IL.lin(0, 0, W, H, [0xFF8A6A44, 0xFF5A4028]))
    r = np.random.default_rng(1)
    for q in range(900):
        c.drawCircle(r.uniform(-600, W + 600), r.uniform(-600, H + 600), r.uniform(2, 5), IL.P(0xFF3A2814, 0.35))
    c.drawRect(skia.Rect.MakeXYWH(-600, -600, W + 1200, H + 1200), IL.S(0xFF2A1A0A, 60))


def tablero(c, tl):
    corcho(c)
    mapa(c, 120, 1280, 420, 340, ang=4)
    mapa(c, 960, 260, 360, 300, ang=-6)
    tarjeta(c, 110, 380, 220, 280, ang=-5, foto=True)
    tarjeta(c, 980, 760, 210, 270, ang=6, foto=True)
    tarjeta(c, 940, 1260, 300, 200, ang=-3, seed=2)
    tarjeta(c, 150, 860, 230, 170, ang=4, seed=5)
    tarjeta(c, 560, 1350, 320, 160, ang=2, seed=7, col=0xFFF0E6C0)
    x0, y0, w = 230, 160, 620
    hh = retrato_real(c, x0, y0, w)
    sello_se_busca(c, x0 + w - 170, y0 + hh * 0.79, 0.85)
    pins = [(x0 + 20, y0 + 20), (x0 + w - 20, y0 + 20), (x0 + 20, y0 + hh - 20), (x0 + w - 20, y0 + hh - 20)]
    for (px, py) in pins:
        chincheta(c, px, py)
    for (a, b) in (((x0 + 20, y0 + hh - 20), (120, 1180)), ((x0 + w - 20, y0 + hh - 20), (940, 1180)),
                   ((x0 + w - 20, y0 + 20), (960, 180)), ((x0 + 20, y0 + 20), (110, 260)),
                   ((x0 + 20, y0 + hh - 20), (150, 800)), ((x0 + w - 20, y0 + hh - 20), (980, 650))):
        hilo(c, *a, *b)
    for (px, py) in ((120, 1180), (940, 1180), (960, 180), (110, 260), (150, 800), (980, 650), (560, 1290)):
        chincheta(c, px, py, 0xFFE8E8E8)


def rotulo_retrato(c, tl=0.0, u=None):
    f = font(FONT_ANTON, 56)
    for (txt, x, y, ff, col) in (("RETRATO REAL · 1969", 48, 110, f, BLANCO),
                                 ("SFPD, 1969 · Dominio público (EE. UU.)", 48, 1488, font(SERIF_B, 28), 0xFFE8E2D4)):
        c.drawString(txt, x, y, ff, IL.S(0xFF000000, 10 if ff is f else 6))
        c.drawString(txt, x, y, ff, IL.P(col))


def contador(c, tl, x, y, n, col, size=260, sub=None):
    f = font(FONT_ANTON, size)
    txt = str(n)
    tw = f.measureText(txt)
    if col == ROJO:
        g = IL.P(ROJO, 0.5); IL.blur(g, 30)
        c.drawString(txt, x - tw / 2, y, f, g)
    c.drawString(txt, x - tw / 2, y, f, IL.S(0xFF000000, size * 0.12))
    c.drawString(txt, x - tw / 2, y, f, IL.P(col))
    if sub:
        f2 = font(FONT_ANTON, 64); sw = f2.measureText(sub)
        c.drawString(sub, x - sw / 2, y + 90, f2, IL.S(0xFF000000, 10))
        c.drawString(sub, x - sw / 2, y + 90, f2, IL.P(BLANCO))


s = toma(t_confirmo, "Tablero de una comisaría de 1969: mapas, fotos, hilos y, clavado al centro, el RETRATO REAL del "
                     "cartel del SFPD (sin alterar) con el sello rojo SE BUSCA; luz de lámpara y zoom lento — contador 5 "
                     "VÍCTIMAS CONFIRMADAS", grade=dict(INTERIOR, sat=0.8), ambient="room", fx_=fx(vignette=0.74, grain=0.14))
esc = Escena([Capa(1.0, tablero),
              Capa(0.9, lambda c, tl: (haz(c, -200, -200, 560, 700, 80, 1200, 0xFFFFE0A8, 0.22, blur_=50),
                                       halo(c, 560, 600, 700, 0xFFFFD890, 0.2)), blend=skia.BlendMode.kScreen),
              Capa(0.5, lambda c, tl: (c.drawRect(skia.Rect.MakeXYWH(-300, 1500, 1700, 900), IL.P(0xFF140C06)),
                                       lampara(c, 980, 1720, 1.6, tl, encendida=0.0)), blur=12)],
             cam=mover(2.58, x=(10, -10), y=(-20, 0), d=(0.0, 0.07)))
s.draw(0, 3, esc.draw, space="world_back")
s.draw(0, 3, rotulo_retrato, space="screen")
s.draw(v.at("cinco") - t_confirmo, 3,
       lambda c, tl, u: contador(c, tl, 540, 1360, 5, BLANCO, size=200, sub="VÍCTIMAS CONFIRMADAS"), space="screen")
s.sfx(0.0, "room", -31)
s.sfx(0.3, "telefono", -30)


def tablero2(c, tl):
    corcho(c)
    mapa(c, 540, 820, 980, 820, ang=-2)
    r = np.random.default_rng(37)
    pts = [(r.uniform(140, 940), r.uniform(480, 1160)) for _ in range(37)]
    k = smooth((tl - 0.84) / 0.5)
    for i, (px, py) in enumerate(pts):
        if i < 5 or k * 37 > i:
            chincheta(c, px, py, 0xFFF2C640 if i < 5 else 0xFFE8E8E8)
    tarjeta(c, 160, 1360, 260, 180, ang=-4, seed=11)
    tarjeta(c, 900, 1380, 280, 170, ang=5, seed=13)


s = toma(t_aseguro, "Primer plano del mapa de la bahía en el tablero: las chinchetas se multiplican; el contador sube "
                    "de 5 a 37 (en rojo) — él aseguró que eran 37", grade=dict(INTERIOR, sat=0.8), ambient="room",
         fx_=fx(vignette=0.76, grain=0.14))
esc = Escena([Capa(1.0, tablero2),
              Capa(0.9, lambda c, tl: haz(c, 1300, -200, 540, 800, 80, 1100, 0xFFFFE0A8, 0.2, blur_=50),
                   blend=skia.BlendMode.kScreen)],
             cam=mover(2.14, x=(-30, 30), y=(0, 0), d=(0.0, 0.16), rot=(-2, 1)))
s.draw(0, 3, esc.draw, space="world_back")


def contador_37(c, tl, u=None):
    k = clamp((tl - 0.84) / 0.45)
    n = 5 if tl < 0.84 else int(round(5 + 32 * k))
    col = ROJO if n >= 37 else BLANCO
    sc = 1.0 + 0.25 * (1 - smooth((tl - 1.29) / 0.25)) if n >= 37 else 1.0
    c.save(); c.translate(540, 400); c.scale(sc, sc)
    contador(c, tl, 0, 0, n, col, size=280, sub="SEGÚN ÉL" if n >= 37 else "CONFIRMADAS")
    c.restore()


s.draw(0, 3, contador_37, space="screen")
s.sfx(0.84, "tick", -28)
s.sfx(1.29, "golpe_grave", -19)


# =================================================================== 10. 2020: EL CÓDIGO DESCIFRADO
t_2020 = v.at("En 2020")
t_descif = v.at("descifraron")
t_51 = v.at("51 años")
t_pero = v.at("pero su nombre")
CLARO = "IHOPEYOUAREHAVINGLOTSOFFUNINTRYINGTOCATCHME"


def monitor(c, x, y, w, h, tl, contenido):
    c.drawRoundRect(skia.Rect.MakeXYWH(x - 20, y - 20, w + 40, h + 40), 20, 20, IL.P(0xFF14161C))
    c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), IL.lin(0, y, 0, y + h, [0xFF0E1A2A, 0xFF060C16]))
    c.save(); c.clipRect(skia.Rect.MakeXYWH(x, y, w, h))
    contenido(c, x, y, w, h, tl)
    c.restore()
    c.drawRoundRect(skia.Rect.MakeXYWH(x - 20, y - 20, w + 40, h + 40), 20, 20, IL.S(0xFF05070C, 5))
    halo(c, x + w / 2, y + h / 2, max(w, h) * 0.8, 0xFF8AC0FF, 0.18)


def rejilla(c, x, y, w, h, tl, k_dec=0.0, borrar=0.0, cols=7, size=None):
    rr = np.random.default_rng(340)
    n = len(CLARO)
    size = size or w / cols * 0.75
    fm = font(MONO, size)
    cif = [GLIFOS[rr.integers(len(GLIFOS))] for _ in range(n)]
    for i in range(n):
        gx = x + (i % cols + 0.15) * w / cols
        gy = y + (i // cols + 0.85) * (size * 1.35)
        dec = k_dec * n > i
        g = CLARO[i] if dec else cif[i]
        a = 1.0 - clamp(borrar * n * 1.2 - (n - i) * 0.6) if borrar > 0 else 1.0
        if a <= 0:
            continue
        col = 0xFFB8FFC8 if dec else 0xFF8AA8D8
        if dec and k_dec * n - i < 1.5:
            halo(c, gx + size * 0.3, gy - size * 0.35, size, 0xFFB8FFC8, 0.5)
        c.drawString(g, gx, gy, fm, IL.P(col, a))


def c10a_cuarto(c, tl):
    c.drawRect(BIG, IL.lin(0, 0, 0, H, [0xFF0A0E16, 0xFF05070C]))
    c.drawRect(skia.Rect.MakeLTRB(-900, 1420, W + 900, H + 900), IL.lin(0, 1420, 0, H, [0xFF2A2420, 0xFF0A0806]))
    monitor(c, 640, 640, 420, 300, tl, lambda c, x, y, w, h, tl: rejilla(c, x + 10, y + 10, w - 20, h, tl, k_dec=0.0,
                                                                         cols=8, size=30))
    c.drawRect(skia.Rect.MakeXYWH(820, 960, 60, 460), IL.P(0xFF14161C))
    haz(c, 640, 790, 300, 760, 300, 600, 0xFF8AC0FF, 0.18, blur_=40)
    p = pj("afic1", 330, 1500, 1.6, 1)
    p.do(0, 3, "pose", name="think", extra=dict(look_x=0.9, look_y=0.0))
    p.draw(c, tl)
    halo(c, 420, 760, 260, 0xFF8AC0FF, 0.22)


s = toma(t_2020, "2020: en un cuarto oscuro, un aficionado frente al monitor que brilla con los símbolos del código "
                 "(2.5D: estantes al fondo, escritorio y monitor, taza en primer plano) — texto 2020 · 51 AÑOS DESPUÉS",
         grade=dict(NOCHE, warm=-0.08), ambient="hum", fx_=fx(vignette=0.74))
esc = Escena([Capa(5, lambda c, tl: (bokeh(c, tl, n=16, seed=20, area=(-100, 200, 1180, 1300),
                                           cols=(0xFF8AC0FF, 0xFFFFB050), r=(20, 50), a=0.3),
                                     [c.drawRect(skia.Rect.MakeXYWH(-100, 300 + q * 260, 700, 18), IL.P(0xFF14181E))
                                      for q in range(4)]), blur=8),
              Capa(1.0, c10a_cuarto),
              Capa(0.5, lambda c, tl: c.drawRoundRect(skia.Rect.MakeXYWH(800, 1500, 260, 340), 40, 40,
                                                      IL.lin(800, 0, 1060, 0, [0xFF3A4A5A, 0xFF14181E])), blur=10)],
             cam=mover(2.02, x=(-40, 40), y=(-40, -40), d=(0.0, 0.16)))
s.draw(0, 3, esc.draw, space="world_back")
titulo(s, 0.05, 2.0, "2020", 0.1, size=140, col=AMARILLO)
titulo(s, 0.15, 2.0, "51 AÑOS DESPUÉS", 0.18, size=96)
s.sfx(0.0, "typing", -29)


s = toma(t_descif, "La pantalla de cerca: los símbolos del código se convierten en letras, una a una", grade=NOCHE,
         ambient="hum", fx_=fx(vignette=0.7))
esc = Escena([Capa(1.0, lambda c, tl: monitor(c, 60, 160, 960, 1300, tl,
                                              lambda c, x, y, w, h, tl: rejilla(c, x + 30, y + 30, w - 60, h, tl,
                                                                                k_dec=clamp(tl / 2.0), cols=6,
                                                                                size=112)))],
             cam=mover(2.22, x=(-20, 20), y=(-40, 0), d=(0.0, 0.1), rot=(-1, 0.5)))
s.draw(0, 3, esc.draw, space="world_back")
s.sfx(0.0, "typing", -28)
s.sfx(0.4, "tick", -30)


def videollamada(c, tl):
    c.drawRect(BIG, IL.lin(0, 0, 0, H, [0xFF101822, 0xFF06080C]))
    for (nm, x, y, w, h, lab, fc) in (("afic1", 50, 180, 470, 560, "EE. UU.", 1), ("afic3", 560, 180, 470, 560, "BÉLGICA", -1),
                                       ("afic2", 305, 1060, 470, 470, "AUSTRALIA", 1)):
        r = skia.Rect.MakeXYWH(x, y, w, h)
        c.drawRect(r, IL.lin(0, y, 0, y + h, [0xFF2A3444, 0xFF14181E]))
        c.save(); c.clipRect(r)
        halo(c, x + w / 2, y + h * 0.4, w * 0.7, 0xFF8AC0FF, 0.2)
        ch = pj(nm, x + w / 2, y + h * 0.42 + 1.5 * 488 + 60, 1.5, fc)
        ch.do(0, 3, "pose", name="arms_up" if tl > 0.9 else "surprise", fade=0.3, extra=dict(mouth="grin" if tl > 0.9 else "o"))
        ch.draw(c, tl)
        c.restore()
        c.drawRect(r, IL.S(0xFF8AC0FF, 4, 0.6))
        f = font(SERIF_B, 30)
        c.drawRect(skia.Rect.MakeXYWH(x, y + h - 50, f.measureText(lab) + 30, 50), IL.P(0xFF000000, 0.6))
        c.drawString(lab, x + 15, y + h - 14, f, IL.P(0xFFE8EEF8))


s = toma(t_51, "Videollamada entre los tres aficionados que lo lograron (EE. UU., Bélgica, Australia): sorpresa y "
               "festejo", grade=dict(NOCHE, warm=-0.08), ambient="hum", fx_=fx(vignette=0.66))
esc = Escena([Capa(1.0, videollamada)], cam=mover(2.04, x=(30, -30), y=(0, 0), d=(0.0, 0.1)))
s.draw(0, 3, esc.draw, space="world_back")
s.sfx(0.9, "ding", -28)


def c10d(c, x, y, w, h, tl):
    rejilla(c, x + 30, y + 30, w - 60, h, tl, k_dec=1.0, borrar=clamp((tl - 0.9) / 0.8), cols=6, size=112)
    k = smooth((tl - 1.5) / 0.3)
    if k > 0:
        f = font(FONT_ANTON, 360)
        tw = f.measureText("???")
        c.drawString("???", x + w / 2 - tw / 2, y + 520, f, IL.P(AMARILLO, k))


s = toma(t_pero, "Pero su nombre no estaba ahí: el texto descifrado se borra letra por letra y sólo queda ???",
         grade=NOCHE, ambient="hum", fx_=fx(vignette=0.74))
esc = Escena([Capa(1.0, lambda c, tl: monitor(c, 60, 160, 960, 1300, tl, c10d))],
             cam=mover(2.38, x=(0, 0), y=(0, 0), d=(0.08, 0.0)))
s.draw(0, 3, esc.draw, space="world_back")
s.sfx(0.9, "glitch", -28)
s.sfx(1.5, "golpe_grave", -22)


# =================================================================== 11. CASO ABIERTO
t_hoy = v.at("Hoy el caso")
t_hombre = v.at("el hombre que")
t_nuncafue = v.at("nunca fue")


def estante(c, x, y, w, n=3, seed=0, col=0xFF3A4048):
    r = np.random.default_rng(seed)
    for q in range(n + 1):
        c.drawRect(skia.Rect.MakeXYWH(x, y + q * 300, w, 18), IL.P(col))
        if q < n:
            bx = x + 10
            while bx < x + w - 120:
                bw = r.uniform(140, 220)
                c.drawRect(skia.Rect.MakeXYWH(bx, y + q * 300 + 120, bw - 10, 180), IL.lin(0, 0, 0, 180, [0xFFB89A6A, 0xFF7A6040]))
                c.drawRect(skia.Rect.MakeXYWH(bx, y + q * 300 + 120, bw - 10, 180), IL.S(0xFF2A1E10, 3))
                bx += bw
    c.drawRect(skia.Rect.MakeXYWH(x, y, 18, n * 300 + 18), IL.P(col)); c.drawRect(skia.Rect.MakeXYWH(x + w - 18, y, 18, n * 300 + 18), IL.P(col))


def caja_evidencia(c, x, y, s=1.0, tapa=0.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.drawRect(skia.Rect.MakeXYWH(-330, -240, 660, 400), IL.lin(0, -240, 0, 160, [0xFFC8A878, 0xFF8A6A40]))
    c.drawRect(skia.Rect.MakeXYWH(-330, -240, 660, 400), IL.S(0xFF2A1E10, 5))
    c.drawRect(skia.Rect.MakeXYWH(-350, -300 - 60 * tapa, 700, 70), IL.lin(0, -300, 0, -230, [0xFFD8B888, 0xFFA07A48]))
    c.drawRect(skia.Rect.MakeXYWH(-350, -300 - 60 * tapa, 700, 70), IL.S(0xFF2A1E10, 5))
    c.drawRect(skia.Rect.MakeXYWH(-250, -190, 500, 230), IL.P(0xFFF4F0E2)); c.drawRect(skia.Rect.MakeXYWH(-250, -190, 500, 230), IL.S(0xFF2A1E10, 4))
    f = font(FONT_ANTON, 110)
    tw = f.measureText("ZODIAC")
    c.drawString("ZODIAC", -tw / 2 - 40, -60, f, IL.P(0xFF1A1A1A))
    simbolo(c, 170, -100, 44, col=ROJO, w=8)
    f2 = font(MONO, 40)
    tw2 = f2.measureText("CASO ABIERTO")
    c.drawString("CASO ABIERTO", -tw2 / 2, 12, f2, IL.P(0xFF1A1A1A))
    c.restore()


def c11a_mesa(c, tl):
    c.drawRect(skia.Rect.MakeLTRB(-900, 1300, W + 900, H + 900), IL.lin(0, 1300, 0, H, [0xFF4A4038, 0xFF14100C]))
    halo(c, 540, 1080, 560, 0xFFFFE0A8, 0.35)
    caja_evidencia(c, 540, 1180, 1.0)
    r = np.random.default_rng(2)
    for q in range(40):                                     # polvo en el haz
        x = r.uniform(300, 800) + 40 * math.sin(tl * 0.7 + q); y = r.uniform(100, 1200) + 30 * math.sin(tl * 0.5 + q * 2)
        c.drawCircle(x, y, r.uniform(2, 5), IL.P(0xFFFFF0D0, 0.4))


s = toma(t_hoy, "Hoy: en un archivo policial, una caja de evidencia ZODIAC · CASO ABIERTO bajo un haz de luz con polvo "
                "(2.5D: estantes lejanos, estantes medios, mesa con la caja, borde del estante en primer plano)",
         grade=dict(INTERIOR, sat=0.75), ambient="room", fx_=fx(vignette=0.76))
esc = Escena([Capa(6, lambda c, tl: (c.drawRect(BIG, IL.P(0xFF0E0C0A)), estante(c, -300, 300, 700, 3, 1),
                                     estante(c, 680, 300, 700, 3, 2)), blur=7),
              Capa(2.5, lambda c, tl: (estante(c, -500, 200, 560, 3, 3), estante(c, 1020, 200, 560, 3, 4)), blur=3),
              Capa(1.0, lambda c, tl: (haz(c, 540, -300, 540, 1250, 120, 700, 0xFFFFE6B0, 0.3, blur_=50), c11a_mesa(c, tl))),
              Capa(0.5, lambda c, tl: c.drawRect(skia.Rect.MakeXYWH(-200, -400, 220, 2800), IL.P(0xFF2A2E34)), blur=12)],
             cam=mover(1.64, x=(80, -20), y=(0, 0), d=(0.0, 0.2)))
s.draw(0, 3, esc.draw, space="world_back")
titulo(s, 0.05, 1.6, "CASO ABIERTO", 0.1, size=130, col=AMARILLO)
s.sfx(0.0, "drone", -30)


TITULARES = ("ZODIAC WRITES AGAIN", "ZODIAC: 'CATCH ME'", "KILLER STILL AT LARGE")


def periodico(c, x, y, s, ang, titular, seed=0):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    c.drawRect(skia.Rect.MakeXYWH(-360, -470, 720, 940), IL.lin(0, -470, 0, 470, [0xFFF0EAD8, 0xFFD0C8B0]))
    c.drawRect(skia.Rect.MakeXYWH(-360, -470, 720, 940), IL.S(0xFF2A2420, 4))
    c.drawString("THE CHRONICLE", -300, -380, font(SERIF_B, 64), IL.P(0xFF1A1A1A))
    c.drawLine(-330, -350, 330, -350, IL.S(0xFF1A1A1A, 4))
    f = font(FONT_ANTON, 78)
    words = titular.split(" ")
    lines, cur = [], ""
    for w_ in words:
        if f.measureText((cur + " " + w_).strip()) > 640:
            lines.append(cur); cur = w_
        else:
            cur = (cur + " " + w_).strip()
    lines.append(cur)
    for i, ln in enumerate(lines):
        c.drawString(ln, -f.measureText(ln) / 2, -250 + i * 86, f, IL.P(0xFF0A0A0A))
    r = np.random.default_rng(seed)
    for q in range(14):
        yy = -50 + q * 30
        c.drawLine(-330, yy, -330 + r.uniform(0.5, 1.0) * 300, yy, IL.S(0xFF5A5A5A, 4))
        c.drawLine(20, yy, 20 + r.uniform(0.5, 1.0) * 310, yy, IL.S(0xFF5A5A5A, 4))
    c.restore()


def c11b_giro(c, tl):
    c.drawRect(BIG, IL.lin(0, 0, 0, H, [0xFF14161E, 0xFF06070A]))
    for i, tit in enumerate(TITULARES):
        u = tl - i * 0.45
        if u < 0:
            continue
        k = smooth(u / 0.4)
        periodico(c, 540 + (i - 1) * 90, 520 + i * 70, 0.15 + 0.7 * k, (1 - k) * 540 + (i - 1) * 7, tit, seed=i)


s = toma(t_hombre, "El hombre que se burló de todos: portadas del periódico giran hacia la cámara, una tras otra",
         grade=dict(INTERIOR, sat=0.7), ambient="room", fx_=fx(vignette=0.8))
esc = Escena([Capa(5, lambda c, tl: [periodico(c, x, 900, 0.6, a, "ZODIAC", seed=x) for x, a in ((100, -20), (980, 15))],
                   blur=9),
              Capa(1.0, c11b_giro)], cam=mover(1.52, x=(0, 0), d=(0.0, 0.1), rot=(0, 2)))
s.draw(0, 3, esc.draw, space="world_back")
for i in range(3):
    s.sfx(i * 0.45, "whoosh", -28)


def sf_skyline(c, tl, base=1120):
    r = np.random.default_rng(69)
    x = -400
    while x < W + 400:
        w = r.uniform(60, 140); h = r.uniform(120, 420)
        c.drawRect(skia.Rect.MakeXYWH(x, base - h, w, h + 40), IL.P(0xFF0E1426))
        for q in range(int(h / 40)):
            for k in range(int(w / 30)):
                if r.random() < 0.35:
                    c.drawRect(skia.Rect.MakeXYWH(x + 8 + k * 30, base - h + 14 + q * 40, 12, 16),
                               IL.P(AMBAR if r.random() < 0.7 else 0xFFBFD4FF, 0.8))
        x += w + r.uniform(4, 30)
    for q in range(16):                                     # luces del puente de la bahía
        bx = 600 + q * 60
        halo(c, bx, base - 60 + abs(q - 8) * 6, 14, 0xFFFFE6A0, 0.8)
    for q in range(3):
        c.drawLine(640 + q * 340, base - 260, 640 + q * 340, base, IL.S(0xFF1A2236, 10))


def c11c_muelle(c, tl):
    c.drawRect(skia.Rect.MakeLTRB(-900, 1150, W + 900, H + 900), IL.lin(0, 1150, 0, H, [0xFF0E1830, 0xFF04060C]))
    for q in range(40):
        yy = 1170 + q * 18
        c.drawLine(-400 + (q * 97) % 300, yy, W + 400 - (q * 53) % 300, yy, IL.S(0xFFFFD890, 2, 0.08))
    p = skia.Path(); p.moveTo(470, 1300); p.lineTo(610, 1300); p.lineTo(1300, H + 300); p.lineTo(-220, H + 300); p.close()
    c.drawPath(p, IL.lin(0, 1300, 0, H, [0xFF2A2620, 0xFF0E0C0A]))
    for q in range(14):                                      # tablones
        yy = 1300 + (q / 14) ** 1.6 * 900
        ww = 70 + (yy - 1300) * 0.85
        c.drawLine(540 - ww, yy, 540 + ww, yy, IL.S(0xFF0A0806, 4))
    for sx in (-1, 1):                                      # postes
        for q in range(4):
            yy = 1300 + (q / 4) ** 1.6 * 700
            c.drawRect(skia.Rect.MakeXYWH(540 + sx * (90 + (yy - 1300) * 0.85) - 12, yy - 140 - q * 30, 24 + q * 6, 150 + q * 30),
                       IL.P(0xFF0A0806))
    sombra_suelo(c, 540, 1645, 300, a=0.5)
    encapuchado(c, 540, 1640, 0.8, tl, espalda=True, rim=0xFFFFD890, rim_a=0.35)


s = toma(t_nuncafue, "Nunca fue atrapado: el encapuchado, de espaldas, al final de un muelle con niebla frente a las luces "
                     "de San Francisco de noche (2.5D: cielo, skyline y puente, bahía, muelle, niebla)",
         ambient="wind", fx_=fx(vignette=0.78))
esc = Escena([Capa(14, lambda c, tl: cielo_noche(c, tl, luna=(820, 300), r=46, n=120), blur=3),
              Capa(6, lambda c, tl: sf_skyline(c, tl), blur=3.5),
              Capa(3, lambda c, tl: niebla(c, tl, 1000, 1250, a=0.35, col=0xFFA8B4CC, vel=10, seed=31), blur=5),
              Capa(1.0, c11c_muelle),
              Capa(0.6, lambda c, tl: niebla(c, tl, 1300, 1900, a=0.35, col=0xFFB8C4D8, vel=22, seed=33), blur=8)],
             cam=mover(1.74, x=(-30, 20), y=(0, 0), d=(0.0, 0.22)))
s.draw(0, 3, esc.draw, space="world_back")
s.sfx(0.0, "water_slow", -30)


# =================================================================== 12. CIERRE
t_cierre = 89.84
t_retrato_fin = 91.40
t_negro = 92.40


def c12a_busto(c, tl):
    k = smooth((tl - 0.3) / 0.7)
    silueta_busto(c, 540, 720, 1.4, tl, rim=0xFFFFD890, rim_a=0.45, lentes=smooth((tl - 0.9) / 0.25) * 1.0,
                  giro=-0.7 + 0.9 * k, capucha=True)


s = toma(t_cierre, "La silueta encapuchada gira la cabeza apenas hacia la cámara; brilla el reflejo de sus lentes",
         ambient="wind", fx_=fx(vignette=0.84))
esc = Escena([Capa(10, lambda c, tl: (IL.sky(c, 0xFF050A16, 0xFF0E1830, 0xFF1A2440, y1=1900),
                                      bokeh(c, tl, n=26, seed=12, area=(-100, 700, 1180, 1500), r=(20, 60), a=0.4)),
                   blur=8),
              Capa(1.0, c12a_busto),
              Capa(0.6, lambda c, tl: niebla(c, tl, 1200, 1900, a=0.3, col=0xFFB8C4D8, vel=18, seed=41), blur=8)],
             cam=mover(1.56, x=(20, -10), d=(0.0, 0.16), rot=(0, -1)))
s.draw(0, 3, esc.draw, space="world_back")
s.sfx(1.0, "sparkle", -30)


def c12b_retrato(c, tl):
    c.drawRect(BIG, IL.P(0xFF0A0A0C))
    halo(c, 540, 760, 700, 0xFFFFE0A8, 0.25)
    retrato_real(c, 120, 220, 840)


s = toma(t_retrato_fin, "El retrato real del cartel del SFPD (1 s, sin alterar)", grade=dict(INTERIOR, sat=0.8),
         fx_=fx(vignette=0.78, grain=0.14))
esc = Escena([Capa(1.0, c12b_retrato)], cam=mover(1.0, x=(0, 0), d=(0.0, 0.05)))
s.draw(0, 3, esc.draw, space="world_back")
s.draw(0, 3, rotulo_retrato, space="screen")


def c12c_final(c, tl, u=None):
    c.drawRect(BIG, IL.P(0xFF000000))
    k = smooth(tl / 0.15)
    c.save(); c.translate(540, 640); c.scale(1.4 - 0.4 * k, 1.4 - 0.4 * k)
    g = IL.S(ROJO, 60, 0.35 * k); IL.blur(g, 30)
    c.drawCircle(0, 0, 260, g)
    simbolo(c, 0, 0, 260, col=ROJO, w=40, a=k)
    c.restore()


s = toma(t_negro, "Corte a negro con el círculo cruzado en rojo — texto ¿LO ATRAPARÁN?", fx_=fx(vignette=0.6))
s.draw(0, 3, c12c_final, space="world_back")
titulo(s, 0.05, 3, "¿LO ATRAPARÁN?", 0.66, size=130, fade_out=0.0)
s.sfx(0.0, "golpe_grave", -18)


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
