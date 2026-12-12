"""
"La muñeca Okiku" (Hokkaido, Japón) — Horror2D. Terror japonés silencioso, inquietante y triste. Nada gráfico.
Audio: narracion_limpia.mp3 (silencios > 0.4 s recortados a 0.3 s) + 1 s de cola. SIN música (la agrega el usuario).

  python3 projects/okiku/storyboard.py --hook        -> hook_prueba.mp4 (primeros ~8 s)
  python3 projects/okiku/storyboard.py               -> final.mp4 + final.srt + tomas.txt
  python3 projects/okiku/storyboard.py --still 3.0   -> cuadro de prueba

Reglas: la muñeca (kimono ROJO con estampado dorado, obi beige, cara de porcelana blanca, boca pequeña entreabierta)
es 100 % dibujo 2D. Su cabello crece: barbilla (1918) -> bajo los hombros -> cintura (hoy). Versión TENEBROSA sólo en
hook y momentos de terror: ojos negros brillantes con reflejo de vela, cabello largo y desordenado, grietas, luz desde
abajo. Kikuko (3 años) nunca tenebrosa, sin ojos en X, su muerte no se muestra. Personajes femeninos sin vello facial.
Paleta: madera japonesa oscura, papel shoji, velas e incienso. El ROJO del kimono es el color que más resalta
(resaltes de subtítulos en rojo según el brief).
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
import illus as IL  # noqa: E402

W, H = 1080, 1920
ROJO = 0xFFD8182A               # kimono de la muñeca: el rojo protagonista
ROJO_TXT = 0xFFFF2A38
ORO = 0xFFE8B84A
BEIGE = 0xFFE2D2A8
PORCELANA = 0xFFF7F3EA
BLANCO = 0xFFF6F1E6
VELA = 0xFFFFA040
INK = 0xFF1C1830
CX = 0.44
BIG = skia.Rect.MakeLTRB(-700, -700, W + 700, H + 700)

v = Video(HERE, audio="narracion_limpia.mp3", lang="es", tail=1.0,
          sub_style=dict(font=FONT_ANTON, size=84, y=0.60, x=CX, maxw=0.72, upper=True, stroke=0.24,
                         color=BLANCO, max_words=3, max_chars=20,
                         keywords={"cabello": ROJO_TXT, "creciendo": ROJO_TXT, "murió": ROJO_TXT,
                                   "espíritu": ROJO_TXT, "dientes": ROJO_TXT, "prohibido": ROJO_TXT,
                                   "verla": ROJO_TXT},
                         phrases=[("vuelve a crecer", ROJO_TXT)]))
# SFX en dB: -26..-30 normal, impactos máx. -18. Sin música.
v.mix_opts = dict(sfx_db=True, amb_db=-31.0, default_db=-28.0, max_db=-18.0)
v.default_fx = dict(grain=0.08, vignette=0.6, fog=0.0)

VELAS = dict(sat=0.88, contrast=1.14, warm=0.12, bright=-0.03)      # interior a la luz de velas
NIEVE = dict(sat=0.8, contrast=1.08, warm=-0.04, bright=0.0)        # Sapporo nevado
CASA = dict(sat=0.92, contrast=1.08, warm=0.1, bright=0.0)          # hogar cálido (escenas tiernas)


def fx(**kw):
    d = dict(v.default_fx)
    d.update(kw)
    return d


def titulo(s, t0, t1, txt, y, size=112, colors=None, anim="slam", sfx=None, col=BLANCO, fade_out=0.12):
    return s.text(t0, t1, txt, x=CX, y=y, size=size, color=col, stroke=0xFF000000, anim=anim, font=FONT_ANTON,
                  colors=colors, maxw=0.8, stroke_w=0.2, sfx=sfx, fade_in=0.0, fade_out=fade_out, space="top")


def font(path, size):
    return skia.Font(typeface(path), size)


def glow(c, x, y, r, col, a=0.6, b=None):
    p = IL.P(col, a)
    IL.blur(p, b or r * 0.5)
    c.drawCircle(x, y, r, p)


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def smooth(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


# =================================================================== lista de tomas (se exporta a tomas.txt)
TOMAS = {}


def toma(t0, desc, bg=0xFF120C08, cam=None, transition="cut", grade=None, ambient=None, fx_=None):
    TOMAS[t0] = desc
    return v.shot(t0, bg, cam or Cam(), transition=transition, grade=grade or VELAS, ambient=ambient,
                  fx=fx_ if fx_ is not None else fx())


# =================================================================== utilería japonesa
MADERA = 0xFF4A3020
MADERA_OSC = 0xFF2A1A10
SHOJI = 0xFFEDE2C8
TATAMI = 0xFFB8A46A


def vela(c, x, y, tl, s=1.0, k=1.0, seed=0):
    """Vela de cera con llama parpadeante. k: 1 encendida -> 0 apagada (la llama se encoge y sale humo)."""
    c.save(); c.translate(x, y); c.scale(s, s)
    c.drawRoundRect(skia.Rect.MakeXYWH(-18, -110, 36, 110), 6, 6, IL.lin(-18, 0, 18, 0, [0xFFF2E6CC, 0xFFD8C8A4]))
    c.drawRoundRect(skia.Rect.MakeXYWH(-18, -110, 36, 110), 6, 6, IL.S(INK, 5))
    c.drawRoundRect(skia.Rect.MakeXYWH(-34, -8, 68, 16), 6, 6, IL.P(0xFF6A4A2A)); c.drawRoundRect(skia.Rect.MakeXYWH(-34, -8, 68, 16), 6, 6, IL.S(INK, 4))
    c.drawLine(0, -110, 0, -124, IL.S(INK, 4))
    if k > 0.02:
        fl = (1 + 0.14 * math.sin(tl * 17 + seed) + 0.07 * math.sin(tl * 41 + seed * 2)) * k
        glow(c, 0, -150, 230 * fl, VELA, 0.32 * k)
        glow(c, 0, -150, 70 * fl, 0xFFFFE0A0, 0.5 * k)
        sw = math.sin(tl * 9 + seed) * 4
        f_ = skia.Path(); f_.moveTo(-12 * fl, -122); f_.quadTo(-16 * fl, -150 * fl, sw, -176 * fl - 10 * (1 - k))
        f_.quadTo(16 * fl, -150 * fl, 12 * fl, -122); f_.close()
        c.drawPath(f_, IL.P(0xFFFFC050)); c.drawPath(f_, IL.S(0xFF8A3A10, 3, 0.6))
        c.drawOval(skia.Rect.MakeXYWH(-5 * fl, -146 * fl, 10 * fl, 22 * fl), IL.P(0xFFFFF6D8))
    if k < 0.98:
        humo(c, 0, -126, tl, a=0.5 * (1 - k), w=0.6, seed=seed)
    c.restore()


def humo(c, x, y, tl, a=0.35, w=1.0, seed=0, h=520):
    """Hilo de humo de incienso que sube ondulando."""
    for q in range(3):
        p = skia.Path(); p.moveTo(x, y)
        for i in range(1, 9):
            yy = y - h * i / 8
            xx = x + math.sin(tl * 1.6 + i * 0.7 + q * 2 + seed) * (8 + i * 7) * w + q * 6
            p.lineTo(xx, yy)
        pp = IL.S(0xFFD8D0C4, (6 + q * 4) * w, a * (0.7 - q * 0.2)); IL.blur(pp, 4 + q * 3)
        c.drawPath(p, pp)


def incienso(c, x, y, tl, s=1.0, a=0.4):
    """Quemador con varitas de incienso encendidas y humo."""
    c.save(); c.translate(x, y); c.scale(s, s)
    for dx in (-10, 0, 10):
        c.drawLine(dx, -10, dx * 1.6, -120, IL.S(0xFF6A3A22, 5))
        glow(c, dx * 1.6, -122, 10, 0xFFFF6A2A, 0.8)
        humo(c, dx * 1.6, -124, tl, a=a, w=0.5, seed=dx, h=420)
    pot = skia.Path(); pot.moveTo(-60, -20); pot.lineTo(60, -20); pot.quadTo(56, 30, 0, 34); pot.quadTo(-56, 30, -60, -20); pot.close()
    c.drawPath(pot, IL.lin(0, -20, 0, 34, [0xFF8A7048, 0xFF4A3820])); c.drawPath(pot, IL.S(INK, 5))
    c.restore()


def tatami(c, y0, y1=H + 400, col=TATAMI, k=1.0, x0=470):
    """Piso de tatami en perspectiva: esteras con bordes oscuros que convergen al fondo."""
    c.drawRect(skia.Rect.MakeLTRB(-700, y0, W + 700, y1), IL.lin(0, y0, 0, y1, [IL.mix(col, 0xFF000000, 0.55 * k + 0.1), IL.mix(col, 0xFF000000, 0.2 * k)]))
    for i in range(-6, 8):
        xa = x0 + i * 130
        xb = x0 + i * 420
        c.drawLine(xa, y0, xb, y1, IL.S(IL.mix(col, 0xFF000000, 0.5), 3, 0.5))
    for j, f in enumerate((0.12, 0.32, 0.62, 1.05)):
        yy = y0 + (y1 - y0) * f * 0.6
        c.drawRect(skia.Rect.MakeLTRB(-700, yy - 6, W + 700, yy + 6 + j * 2), IL.P(0xFF2A2018, 0.85 * k + 0.1))


def shoji(c, x, y, w, h, luz=0.6, roto=False):
    """Panel shoji: marco de madera, retícula y papel que deja pasar la luz."""
    c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), IL.lin(x, y, x, y + h, [IL.mix(SHOJI, 0xFF000000, 1 - luz), IL.mix(SHOJI, 0xFF1A120A, 1 - luz * 0.85)]))
    for i in range(1, 4):
        c.drawLine(x + w * i / 4, y, x + w * i / 4, y + h, IL.S(MADERA_OSC, 6))
    for j in range(1, 7):
        c.drawLine(x, y + h * j / 7, x + w, y + h * j / 7, IL.S(MADERA_OSC, 6))
    c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), IL.S(MADERA_OSC, 16))


def washitsu(c, tl, luz=0.4, piso=1250, oscuro=0.0, tokonoma=True):
    """Habitación japonesa: vigas de madera oscura, paneles shoji, tatami."""
    c.drawRect(BIG, IL.P(0xFF1A110A))
    for i, x in enumerate((-260, 40, 340, 640, 940)):
        shoji(c, x, 140, 290, piso - 160, luz * (0.8 + 0.2 * (i % 2)))
    for x in (-270, 330, 930):
        c.drawRect(skia.Rect.MakeXYWH(x - 22, 0, 44, piso + 20), IL.lin(x - 22, 0, x + 22, 0, [0xFF5A3A24, MADERA_OSC]))
        c.drawRect(skia.Rect.MakeXYWH(x - 22, 0, 44, piso + 20), IL.S(INK, 5))
    c.drawRect(skia.Rect.MakeLTRB(-700, 80, W + 700, 150), IL.P(MADERA)); c.drawRect(skia.Rect.MakeLTRB(-700, 80, W + 700, 150), IL.S(INK, 5))
    tatami(c, piso)
    if oscuro > 0:
        c.drawRect(BIG, IL.P(0xFF000000, oscuro))


def vitrina(c, x, y, w, h, interior=None, reflejo=1.0, tl=0.0):
    """Vitrina de madera con vidrio. (x, y) = centro de la base. interior(c) dibuja lo de adentro."""
    L, T = x - w / 2, y - h
    c.drawRect(skia.Rect.MakeXYWH(L - 30, y, w + 60, 60), IL.lin(0, y, 0, y + 60, [0xFF5A3A22, 0xFF2A1A0E]))
    c.drawRect(skia.Rect.MakeXYWH(L - 30, y, w + 60, 60), IL.S(INK, 6))
    c.drawRect(skia.Rect.MakeXYWH(L, T, w, h), IL.lin(0, T, 0, y, [0xFF1E140C, 0xFF3A2616]))
    c.drawRect(skia.Rect.MakeXYWH(L, y - 30, w, 30), IL.P(0xFF2A1C10))
    if interior:
        c.save(); c.clipRect(skia.Rect.MakeXYWH(L, T, w, h))
        interior(c)
        c.restore()
    if reflejo > 0:                                   # vidrio
        c.save(); c.clipRect(skia.Rect.MakeXYWH(L, T, w, h))
        for i, (dx, ww) in enumerate(((0.12, 0.08), (0.24, 0.03), (0.7, 0.05))):
            p = skia.Path(); xx = L + w * dx + math.sin(tl * 0.5) * 6
            p.moveTo(xx, T); p.lineTo(xx + w * ww, T); p.lineTo(xx + w * ww - h * 0.35, y); p.lineTo(xx - h * 0.35, y); p.close()
            c.drawPath(p, IL.P(0xFFFFFFFF, 0.07 * reflejo))
        c.restore()
    for (rx, ry, rw, rh) in ((L - 22, T - 22, 22, h + 22), (L + w, T - 22, 22, h + 22), (L - 22, T - 30, w + 44, 30)):
        c.drawRect(skia.Rect.MakeXYWH(rx, ry, rw, rh), IL.lin(rx, 0, rx + rw, 0, [0xFF6A4628, 0xFF3A2416]))
        c.drawRect(skia.Rect.MakeXYWH(rx, ry, rw, rh), IL.S(INK, 5))


# =================================================================== LA MUÑECA OKIKU
def okiku(c, x, y, s=1.0, tl=0.0, pelo=60.0, tenebrosa=0.0, look=(0.0, 0.0), grietas=0.0, boca=0.0,
          dientes=0.0, yaw=0.0, desorden=None, luz_abajo=None, alpha=1.0):
    """Muñeca japonesa sentada (unos 40 cm). (x, y) = base. Unidades locales: la cabeza está en (0, -300).
    pelo: largo del cabello medido desde el centro de la cabeza (60 = barbilla, 150 = bajo los hombros,
    260 = cintura, 330+ = hasta el suelo). tenebrosa 0..1: ojos negros brillantes, cabello desordenado, sombra dura.
    look: hacia dónde miran los ojos (-1..1). yaw: giro de la cabeza (-1..1). boca: 0..1 más abierta.
    dientes 0..1: pequeños dientes blancos en la sombra de la boca."""
    te = clamp(tenebrosa)
    desorden = te if desorden is None else desorden
    luz_abajo = te if luz_abajo is None else luz_abajo
    c.save(); c.translate(x, y); c.scale(s, s)
    if alpha < 1.0:
        c.saveLayerAlpha(None, int(255 * alpha))
    hx, hy = yaw * 14, -300
    sway = math.sin(tl * 1.1) * 3
    PEL = 0xFF0C0A0E

    # --- cabello de atrás (cae detrás del cuerpo)
    Lb = hy + max(40.0, pelo)
    p = skia.Path(); p.moveTo(hx - 86, hy - 10)
    p.cubicTo(hx - 96, hy - 120, hx + 96, hy - 120, hx + 86, hy - 10)
    wide = 96 + min(60, max(0, pelo - 120) * 0.25) + desorden * 30
    p.cubicTo(hx + 98, hy + 60, wide + sway, Lb - 60, wide - 8 + sway, Lb)
    n = 9
    for i in range(n + 1):
        xx = wide - 8 + sway - (2 * wide - 16) * i / n
        jag = (14 if i % 2 else -4) + desorden * (26 if i % 3 == 0 else -10)
        p.lineTo(xx, Lb + jag)
    p.cubicTo(-wide, Lb - 60, hx - 98, hy + 60, hx - 86, hy - 10); p.close()
    c.drawPath(p, IL.P(PEL)); c.drawPath(p, IL.S(INK, 6))
    for k in (-50, -10, 30, 64):
        q = skia.Path(); q.moveTo(hx + k * 0.5, hy - 60); q.quadTo(hx + k * 1.1, (hy + Lb) / 2, k * 1.2 + sway, Lb - 10)
        c.drawPath(q, IL.S(0xFF2A2630, 3, 0.8))

    # --- cuerpo sentado: kimono rojo con estampado dorado y mangas furisode
    body = skia.Path(); body.moveTo(-70, -215)
    body.cubicTo(-120, -190, -150, -80, -165, 0); body.lineTo(165, 0)
    body.cubicTo(150, -80, 120, -190, 70, -215); body.close()
    c.drawPath(body, IL.lin(0, -215, 0, 0, [IL.mix(ROJO, 0xFFFFFFFF, 0.08), ROJO, IL.mix(ROJO, 0xFF000000, 0.3)], [0, 0.5, 1]))
    c.save(); c.clipPath(body, doAntiAlias=True)
    estampado(c, -170, -220, 340, 230, seed=1)
    c.restore()
    c.drawPath(body, IL.S(INK, 6))
    for sg in (-1, 1):                                       # mangas largas
        sl = skia.Path(); sl.moveTo(sg * 64, -205); sl.cubicTo(sg * 150, -190, sg * 170, -120, sg * 160, -40)
        sl.quadTo(sg * 120, -24, sg * 90, -60); sl.cubicTo(sg * 84, -110, sg * 70, -160, sg * 54, -180); sl.close()
        c.drawPath(sl, IL.lin(0, -205, 0, -40, [ROJO, IL.mix(ROJO, 0xFF000000, 0.28)]))
        c.save(); c.clipPath(sl, doAntiAlias=True); estampado(c, sg * 50 - 120, -210, 240, 190, seed=3 + sg); c.restore()
        c.drawPath(sl, IL.S(INK, 5))
    obi = skia.Rect.MakeXYWH(-92, -165, 184, 46)             # obi beige
    c.drawRoundRect(obi, 6, 6, IL.lin(0, -165, 0, -119, [BEIGE, IL.mix(BEIGE, 0xFF000000, 0.18)]))
    for q in range(2):
        c.drawLine(-92, -156 + q * 28, 92, -156 + q * 28, IL.S(IL.mix(BEIGE, 0xFF8A6A3A, 0.6), 3))
    c.drawLine(-92, -142, 92, -142, IL.S(ROJO, 4))                           # obijime
    c.drawRoundRect(obi, 6, 6, IL.S(INK, 5))
    col = skia.Path(); col.moveTo(-40, -218); col.lineTo(10, -168); col.moveTo(40, -218); col.lineTo(-4, -178)
    c.drawPath(col, IL.S(0xFFF2ECDE, 12)); c.drawPath(col, IL.S(INK, 3))
    hd = skia.Path(); hd.moveTo(-30, -84); hd.quadTo(0, -100, 30, -84); hd.quadTo(0, -64, -30, -84); hd.close()   # manitas juntas
    c.drawPath(hd, IL.P(PORCELANA)); c.drawPath(hd, IL.S(INK, 4))

    # --- cabeza de porcelana
    c.drawRect(skia.Rect.MakeXYWH(-16 + hx * 0.5, hy + 60, 32, 40), IL.P(PORCELANA))
    sq = 1 - abs(yaw) * 0.12
    face = skia.Rect.MakeXYWH(hx - 68 * sq, hy - 76, 136 * sq, 154)
    c.drawOval(face, IL.P(PORCELANA))
    c.save(); c.clipRRect(skia.RRect.MakeOval(face), doAntiAlias=True)
    c.drawOval(skia.Rect.MakeXYWH(hx - 50 + 40, hy - 20, 110, 120), IL.P(0xFFD8CFC0, 0.35))
    if luz_abajo > 0:                                        # luz de vela desde abajo: arriba en sombra
        c.drawRect(face, IL.lin(0, hy - 76, 0, hy + 78, [IL.mix(0x00000000, 0xC0000000, luz_abajo), 0x00000000,
                                                           IL.mix(0x00FFA040, 0x60FFA040, luz_abajo)], [0, 0.55, 1]))
    for gx, gy in ((-44, -36), (40, -50)):                   # rubor pintado
        if te < 0.5:
            c.drawOval(skia.Rect.MakeXYWH(hx + gx - 14, hy + 20 + (gy + 40) * 0.2, 28, 16), IL.P(0xFFF0A8A8, 0.4 * (1 - te)))
    c.restore()
    c.drawOval(face, IL.S(INK, 6))
    fx_ = hx + yaw * 34
    # cejas pintadas altas y finas
    for sg in (-1, 1):
        b = skia.Path(); b.moveTo(fx_ + sg * 16, hy - 44); b.quadTo(fx_ + sg * 32, hy - 52, fx_ + sg * 46, hy - 44)
        c.drawPath(b, IL.S(INK, 3, 0.8 * (1 - desorden * 0.6)))
    # ojos
    lx, ly = look
    for sg in (-1, 1):
        ex, ey = fx_ + sg * 30, hy - 12
        if te < 0.5:                                         # ojos rasgados pequeños, negros, con brillo
            e = skia.Path(); e.moveTo(ex - 16, ey); e.quadTo(ex, ey - 13, ex + 16, ey); e.quadTo(ex, ey + 9, ex - 16, ey); e.close()
            c.drawPath(e, IL.P(0xFF0E0A0C))
            c.drawCircle(ex - 4 + lx * 5, ey - 3 + ly * 2, 3.2, IL.P(0xFFFFFFFF, 0.9))
        else:                                                # tenebrosa: ojos negros grandes y brillantes
            e = skia.Rect.MakeXYWH(ex - 20, ey - 17, 40, 32)
            c.drawOval(e, IL.P(0xFF050306))
            c.drawOval(e, IL.S(INK, 4))
            px, py = ex - 6 + lx * 8, ey - 5 + ly * 5
            glow(c, px, py, 9, VELA, 0.7 * te)
            c.drawCircle(px, py, 4.5, IL.P(0xFFFFE8C0))
            c.drawCircle(px + 9, py + 8, 2.0, IL.P(0xFFFFB060, 0.8))
    # boca pequeña entreabierta
    mw, mh = 13, 7 + 7 * boca
    m = skia.Rect.MakeXYWH(fx_ - mw, hy + 40, 2 * mw, mh)
    c.drawOval(skia.Rect.MakeXYWH(fx_ - mw - 5, hy + 36, 2 * mw + 10, mh + 8), IL.P(0xFFC8243A))
    c.drawOval(m, IL.P(0xFF1A0608))
    if dientes > 0:
        for q in range(4):
            tx = fx_ - mw + 4 + q * (2 * mw - 8) / 3
            c.drawRect(skia.Rect.MakeXYWH(tx - 2.5, hy + 40, 5, 3 + 4 * dientes), IL.P(0xFFF4F0E8, dientes))
    if grietas > 0:                                          # grietas finas en la porcelana
        gp = IL.S(0xFF3A3236, 2.4, grietas)
        for pts in (((fx_ - 50, hy - 64), (fx_ - 38, hy - 46), (fx_ - 44, hy - 30), (fx_ - 30, hy - 18)),
                    ((fx_ + 60, hy + 4), (fx_ + 44, hy + 16), (fx_ + 50, hy + 32), (fx_ + 36, hy + 42)),
                    ((fx_ - 10, hy - 76), (fx_ - 4, hy - 60), (fx_ - 14, hy - 52))):
            pp = skia.Path(); pp.moveTo(*pts[0])
            for q in pts[1:]:
                pp.lineTo(*q)
            c.drawPath(pp, gp)

    # --- flequillo recto (hime) y mechones delanteros
    fr = skia.Path(); fr.moveTo(hx - 88, hy - 4)
    fr.cubicTo(hx - 98, hy - 116, hx + 98, hy - 116, hx + 88, hy - 4)
    fr.lineTo(hx + 72, hy - 38)
    for i in range(10):
        xx = hx + 72 - 144 * (i + 1) / 10
        jag = desorden * (16 if i % 3 == 0 else -6)
        fr.lineTo(xx + 4, hy - 46 + jag); fr.lineTo(xx, hy - 42 + jag)
    fr.lineTo(hx - 88, hy - 4); fr.close()
    c.drawPath(fr, IL.P(PEL)); c.drawPath(fr, IL.S(INK, 6))
    c.drawOval(skia.Rect.MakeXYWH(hx - 50, hy - 98, 64, 16), IL.P(0xFFFFFFFF, 0.12))
    Lf = hy + max(56.0, pelo * 0.92)
    for sg in (-1, 1):
        q = skia.Path(); q.moveTo(hx + sg * 88, hy - 30)
        q.cubicTo(hx + sg * 98, hy + 40, sg * (90 + sway), Lf - 40, sg * (84 + sway), Lf)
        q.lineTo(sg * (60 + sway), Lf - 6)
        q.cubicTo(sg * 66, Lf - 60, hx + sg * 76, hy + 40, hx + sg * 70, hy - 30); q.close()
        c.drawPath(q, IL.P(PEL)); c.drawPath(q, IL.S(INK, 5))
    if desorden > 0:                                         # mechones sueltos que cruzan la cara
        for k, (x0, cx1, x1, L) in enumerate(((-30, 4, -18, 58), (24, 44, 34, 40), (-58, -46, -76, 96), (52, 66, 82, 84))):
            q = skia.Path(); q.moveTo(hx + x0, hy - 46)
            q.cubicTo(hx + cx1, hy - 10, hx + x1 + math.sin(tl * 1.3 + k) * 5, hy + L * 0.4, hx + x1 + sway, hy + L)
            q.quadTo(hx + x1 + 10, hy + L * 0.5, hx + x0 + 8, hy - 46)
            c.drawPath(q, IL.P(PEL, desorden)); c.drawPath(q, IL.S(INK, 2.5, desorden))
    if alpha < 1.0:
        c.restore()
    c.restore()


def estampado(c, x, y, w, h, seed=1):
    """Estampado dorado del kimono: flores de cerezo y olas pequeñas."""
    r = np.random.default_rng(seed)
    for q in range(int(w * h / 2600)):
        px, py = x + r.uniform(0, w), y + r.uniform(0, h)
        rr = r.uniform(7, 12)
        if q % 3 == 0:
            a = skia.Path().addArc(skia.Rect.MakeXYWH(px - rr * 1.6, py - rr, rr * 3.2, rr * 2), 200, 140)
            c.drawPath(a, IL.S(ORO, 3, 0.85))
        else:
            for k in range(5):
                ang = k * 2 * math.pi / 5 + q
                c.drawCircle(px + math.cos(ang) * rr * 0.6, py + math.sin(ang) * rr * 0.6, rr * 0.42, IL.P(ORO, 0.9))
            c.drawCircle(px, py, rr * 0.25, IL.P(0xFFFFF0C0))


def pelo_suelo(c, x0, y0, x_ancho, y_fin, tl, n=26, seed=5, k=1.0):
    """Cabello negro que cae de la vitrina y se arrastra por el suelo hacia la cámara: mechones ondulados
    que se afinan en las puntas. (x0, y0) = salida; y_fin = hasta dónde llega; x_ancho = apertura en abanico."""
    r = np.random.default_rng(seed)
    if y_fin <= y0 + 4:
        return
    c.drawOval(skia.Rect.MakeXYWH(x0 - 150, y0 - 10, 300, 70), IL.P(0xFF0C0A0E, 0.9))
    for i in range(n):
        f = (i / (n - 1)) - 0.5
        ox = x0 + f * 260
        ex = x0 + f * x_ancho * (0.6 + 0.4 * r.random())
        ey = y0 + (y_fin - y0) * (0.7 + 0.3 * r.random())
        w0 = r.uniform(12, 24)
        ph = r.uniform(0, 6)
        pts = []
        for q in range(25):
            u = q / 24
            bx = ox + (ex - ox) * (u ** 1.3)
            by = y0 + (ey - y0) * u
            bx += math.sin(u * 7 + ph + tl * 2.0) * 34 * u
            pts.append((bx, by))
        for q in range(24):
            w = w0 * (1 - 0.85 * q / 24)
            c.drawLine(pts[q][0], pts[q][1], pts[q + 1][0], pts[q + 1][1], IL.S(0xFF0C0A0E, w))
        hl = skia.Path(); hl.moveTo(*pts[2])
        for q in range(3, 16):
            hl.lineTo(pts[q][0] - 3, pts[q][1])
        c.drawPath(hl, IL.S(0xFF4A4650, 2, 0.35))


# =================================================================== reparto
v.cast("kikuko", color=0xFFF4DCC6, hair="corto:#120E10", body_color=0xFFC86A78, garment="kimono:E8909A/F2E2B8",
       legs_color=0xFFC86A78, shoe_color=0xFF8A5A3A, height=0.62, head_size=1.15, seed=3)        # niña de 3 años
v.cast("hermano", color=0xFFEAC8A6, hat="gakuboshi", hair="corto_h:#141014", body_color=0xFF16141C,
       garment="gakuran:16141C", legs_color=0xFF16141C, shoe_color=0xFF2A1A12, seed=4)          # 17 años, 1918
v.cast("madre", color=0xFFF0D2B8, hair="moño:#141014", body_color=0xFF4A5666, garment="kimono:4A5666/C8B48A",
       legs_color=0xFF4A5666, shoe_color=0xFF6A4A30, seed=5)                                     # sin vello facial
v.cast("padre", color=0xFFE6C29E, hair="corto_h:#1A1416", body_color=0xFF2E2A28, garment="haori:3A3430/1E1A18",
       legs_color=0xFF2E2A28, shoe_color=0xFF3A2A1E, seed=6)
v.cast("tendero", color=0xFFE2C09C, hair="corto_h:#8A8480", body_color=0xFF4A3A2A, garment="haori:6A5440/3A2A1E",
       legs_color=0xFF4A3A2A, mustache=True, seed=7)
for i in range(3):
    v.cast(f"monje{i}", color=(0xFFE6C29E, 0xFFEAC8A6, 0xFFDDB894)[i], body_color=0xFF2A2830,
           garment="kesa:2A2830/B8862E", legs_color=0xFF2A2830, shoe_color=0xFF3A2A1E, seed=20 + i)
v.cast("visitante", color=0xFFEAC8A6, hair="corto_h:#3A2A22", body_color=0xFF3A4A5A, garment="parka:3A4A5A",
       legs_color=0xFF2A2A30, seed=30)
v.cast("transeunte", color=0xFFE6C29E, hat="gakuboshi:2A2420", body_color=0xFF2A2420, garment="haori:3A3028/2A221C",
       legs_color=0xFF2A2420, seed=31)


# =================================================================== 1. HOOK: "A esta muñeca le crece el cabello."
T_HOOK = 0.0
t_hokkaido = v.at("Hokkaido")
t_cabello = 1.42
t_apaga = 1.96


def hook(c, tl, u=None):
    """Plano continuo: zoom lento a la cara de la muñeca tenebrosa en su vitrina; en 'le crece el cabello' la cámara
    retrocede, el cabello crece en cámara rápida, sale de la vitrina y se arrastra por el tatami hacia nosotros."""
    k_in = smooth(tl / 0.9)
    k_out = smooth((tl - 0.86) / 0.7)
    z = 1.0 + 0.75 * k_in - 0.95 * k_out
    fx_, fy_ = 470, 700
    c.save(); c.translate(fx_, fy_ + 160 * k_out); c.scale(z, z); c.translate(-fx_, -fy_)
    luz = 1.0 - clamp((tl - t_apaga) / 0.12)
    washitsu(c, tl, luz=0.18 * luz + 0.04, piso=1180, oscuro=0.25)
    glow(c, 250, 1060, 520, VELA, 0.22 * luz)
    crece = smooth((tl - 0.95) / 1.0)
    pelo = 120 + 420 * crece

    def dentro(c_):
        okiku(c_, 470, 1000, 1.25, tl, pelo=pelo, tenebrosa=1.0, grietas=0.8,
              look=(-0.6 + 1.0 * smooth((tl - 0.3) / 0.5), 0.4 * smooth((tl - 0.3) / 0.5)), boca=0.3)
    vitrina(c, 470, 1040, 560, 700, interior=dentro, tl=tl)
    if crece > 0:                                            # el cabello sale por la rendija y avanza por el suelo
        pelo_suelo(c, 470, 1040, 1500 * crece, 1100 + 1400 * smooth((tl - 1.05) / 1.0), tl, n=44)
    vela(c, 180, 1170, tl, 1.1, k=luz)
    incienso(c, 780, 1170, tl, 0.9, a=0.3 * luz + 0.1)
    c.restore()
    if luz < 1:                                              # vela apagada: casi negro, sólo el brillo de los ojos
        c.drawRect(BIG, IL.P(0xFF000000, 0.88 * (1 - luz)))


s = toma(T_HOOK, "Hook · habitación japonesa a oscuras, una sola vela: la muñeca TENEBROSA en su vitrina; zoom lento "
                 "a su cara, los ojos giran hacia la cámara; el cabello crece en cámara rápida, sale de la vitrina y "
                 "se arrastra por el suelo hacia nosotros; golpe grave y la vela se apaga — textos LA MUÑECA OKIKU / "
                 "SU CABELLO CRECE", cam=Cam(zoom=(1.0, 1.0), shake=[(t_apaga, t_apaga + 0.25, 7)]),
         ambient="incienso", fx_=fx(vignette=0.85, flicker=0.12))
s.draw(0, 3, hook, space="world_back")
titulo(s, 0.0, t_hokkaido, "LA MUÑECA OKIKU", 0.1, size=118, fade_out=0.0, anim="none")
titulo(s, t_cabello, t_hokkaido, "SU CABELLO CRECE", 0.19, size=96, col=ROJO_TXT, fade_out=0.0)
s.sfx(0.0, "fuego", -30)
s.sfx(0.35, "creak", -29)
s.sfx(0.95, "whoosh_rev", -27)
s.sfx(1.0, "ropa", -27)
s.sfx(t_apaga, "golpe_grave", -18)
s.sfx(t_apaga, "vela_apagar", -26)


# =================================================================== 2. HOKKAIDO, 1918
t_tienda = 4.10
t_joven = v.at("Un joven compró")
t_hermanita = v.at("su hermanita")
t_adoraba = v.at("Ella la adoraba")


def machiya(c, x, y, w, h, seed=0, nieve=1.0, luz=0.6, noren=None):
    """Casa-tienda de madera japonesa (machiya) de dos pisos con tejado de tejas y nieve."""
    r = np.random.default_rng(seed)
    col = (0xFF5A3A24, 0xFF4A3020, 0xFF6A4428)[seed % 3]
    c.drawRect(skia.Rect.MakeXYWH(x, y - h, w, h), IL.lin(x, 0, x + w, 0, [IL.mix(col, 0xFFFFFFFF, 0.06), col]))
    for q in range(int(w / 18)):                              # listones verticales (koshi)
        c.drawLine(x + 9 + q * 18, y - h * 0.48, x + 9 + q * 18, y, IL.S(IL.mix(col, 0xFF000000, 0.35), 4))
    for q in range(2):                                        # ventanas con luz cálida del piso alto
        wx = x + w * (0.18 + q * 0.42)
        c.drawRect(skia.Rect.MakeXYWH(wx, y - h * 0.86, w * 0.28, h * 0.22), IL.P(IL.mix(SHOJI, 0xFF1A120A, 1 - luz)))
        glow(c, wx + w * 0.14, y - h * 0.75, w * 0.2, 0xFFFFC070, 0.25 * luz)
        for j in range(1, 4):
            c.drawLine(wx + w * 0.28 * j / 4, y - h * 0.86, wx + w * 0.28 * j / 4, y - h * 0.64, IL.S(MADERA_OSC, 4))
        c.drawRect(skia.Rect.MakeXYWH(wx, y - h * 0.86, w * 0.28, h * 0.22), IL.S(INK, 5))
    for yy, ww in ((y - h * 0.52, 30), (y - h - 10, 50)):    # aleros
        roof = skia.Path(); roof.moveTo(x - ww, yy + 30); roof.lineTo(x + w + ww, yy + 30); roof.lineTo(x + w + ww * 0.4, yy - 40)
        roof.lineTo(x - ww * 0.4, yy - 40); roof.close()
        c.drawPath(roof, IL.lin(0, yy - 40, 0, yy + 30, [0xFF3A3436, 0xFF22202A])); c.drawPath(roof, IL.S(INK, 5))
        for q in range(int((w + 2 * ww) / 28)):
            c.drawLine(x - ww + q * 28, yy - 36, x - ww + q * 28 - 6, yy + 28, IL.S(0xFF16141A, 3))
        if nieve > 0:
            sn = skia.Path(); sn.moveTo(x - ww * 0.5, yy - 38); sn.lineTo(x + w + ww * 0.5, yy - 38)
            for q in range(10):
                sn.lineTo(x + w + ww * 0.5 - (q + 1) * (w + ww) / 10, yy - 52 - (q % 2) * 8 - r.uniform(0, 8))
            sn.close()
            c.drawPath(sn, IL.P(0xFFF2F4F8, nieve)); c.drawPath(sn, IL.S(INK, 4, nieve))
    if noren:                                                  # cortina noren de la tienda
        nw = w * 0.6; nx = x + w * 0.2; ny = y - h * 0.46
        for q in range(4):
            c.drawRect(skia.Rect.MakeXYWH(nx + q * nw / 4 + 2, ny, nw / 4 - 4, h * 0.2), IL.P(noren))
            c.drawRect(skia.Rect.MakeXYWH(nx + q * nw / 4 + 2, ny, nw / 4 - 4, h * 0.2), IL.S(INK, 4))
        c.drawCircle(nx + nw / 2, ny + h * 0.1, h * 0.05, IL.S(0xFFF2E6CC, 6))
    c.drawRect(skia.Rect.MakeXYWH(x, y - h, w, h), IL.S(INK, 6))


def nevada(c, tl, n=140, seed=2, a=0.85, area=(-100, -100, 1300, 2100), vel=1.0):
    r = np.random.default_rng(seed)
    x0, y0, x1, y1 = area
    for q in range(n):
        sp = r.uniform(60, 160) * vel
        x = x0 + (r.uniform(0, x1 - x0) + math.sin(tl * 1.2 + q) * 30) % (x1 - x0)
        y = y0 + (r.uniform(0, y1 - y0) + tl * sp) % (y1 - y0)
        rr = r.uniform(3, 9)
        c.drawCircle(x, y, rr, IL.P(0xFFF4F6FA, a * (0.5 + 0.5 * rr / 9)))


def farol(c, x, y, tl, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.drawLine(0, -60, 0, 0, IL.S(INK, 5))
    glow(c, 0, 60, 120, 0xFFFFB060, 0.35 + 0.05 * math.sin(tl * 7))
    c.drawRoundRect(skia.Rect.MakeXYWH(-38, 0, 76, 120), 34, 34, IL.lin(0, 0, 0, 120, [0xFFFFE0A0, 0xFFF0A050]))
    for q in range(1, 5):
        c.drawLine(-38, q * 24, 38, q * 24, IL.S(0xFFB86A30, 3))
    c.drawRoundRect(skia.Rect.MakeXYWH(-38, 0, 76, 120), 34, 34, IL.S(INK, 5))
    c.restore()


def sapporo(c, tl, u=None):
    """Calle de Sapporo en 1918 con nieve: casas de madera, faroles, postes de telégrafo."""
    IL.sky(c, 0xFF4A5468, 0xFF7A8496, 0xFFB8BEC8, y1=900)
    for i, (x, w, h, sd) in enumerate(((-120, 300, 520, 1), (200, 280, 480, 2), (500, 320, 540, 3))):
        machiya(c, x - tl * 12, 880, w * 0.62, h * 0.62, seed=sd + 10, luz=0.5)          # al fondo
    c.drawRect(skia.Rect.MakeLTRB(-700, 870, W + 700, H + 700), IL.lin(0, 870, 0, 1700, [0xFFD8DEE6, 0xFFB8C0CC]))
    for q in range(6):                                        # huellas y surcos en la nieve
        c.drawLine(380 + q * 40, 880, 200 + q * 160, 1900, IL.S(0xFFA8B0BC, 6, 0.5))
    machiya(c, -330 - tl * 30, 1260, 420, 640, seed=4, luz=0.7, noren=0xFF2A3A5A)
    machiya(c, 700 - tl * 30, 1260, 440, 660, seed=5, luz=0.7, noren=0xFF6A2A22)
    for x in (120, 880):                                      # postes de telégrafo
        xx = x - tl * 40
        c.drawRect(skia.Rect.MakeXYWH(xx - 12, 250, 24, 1050), IL.P(0xFF3A2A1E)); c.drawRect(skia.Rect.MakeXYWH(xx - 12, 250, 24, 1050), IL.S(INK, 4))
        c.drawRect(skia.Rect.MakeXYWH(xx - 80, 300, 160, 16), IL.P(0xFF3A2A1E))
    c.drawPath(skia.Path().addArc(skia.Rect.MakeXYWH(120 - tl * 40, 220, 760, 220), 10, 160), IL.S(INK, 3))
    farol(c, 330 - tl * 30, 760, tl, 0.9)
    farol(c, 690 - tl * 30, 760, tl + 1, 0.9)
    nevada(c, tl)


s = toma(t_hokkaido, "Calle nevada de Sapporo en 1918: casas de madera, faroles y postes de telégrafo — texto "
                     "HOKKAIDO, JAPÓN · 1918", grade=NIEVE, ambient="wind",
         cam=Cam(zoom=(1.12, 1.02), center=((0.47, 0.48), (0.46, 0.5)), ease="out"), fx_=fx(vignette=0.55))
s.draw(0, 3, sapporo, space="world_back")
tr = s.actor("transeunte", x=0.72, y=0.66, size=0.42, facing=-1)
tr.do(0, 3, "walk", to=470)
titulo(s, 0.1, 1.82, "HOKKAIDO, JAPÓN", 0.12, size=108)
titulo(s, 0.28, 1.82, "1918", 0.205, size=124, col=ORO)
s.sfx(0.0, "campana_templo", -30)
s.sfx(0.2, "footsteps", -30)


def munecas_estante(c, x, y, s, tl, seed=0, n=5):
    """Fila de muñecas japonesas (normales, pelo corto) en un estante de la tienda."""
    cols = (0xFF3A5A8A, 0xFF6A4A8A, 0xFF2A6A5A, 0xFFB86A2A, 0xFF8A3A5A)
    for q in range(n):
        xx = x + q * 150 * s
        c.save(); c.translate(xx, y); c.scale(s * 0.42, s * 0.42)
        # kimonos de otros colores (el rojo queda para Okiku)
        body = skia.Path(); body.moveTo(-60, -210); body.cubicTo(-110, -180, -140, -80, -150, 0); body.lineTo(150, 0)
        body.cubicTo(140, -80, 110, -180, 60, -210); body.close()
        col = cols[(q + seed) % 5]
        c.drawPath(body, IL.lin(0, -210, 0, 0, [col, IL.mix(col, 0xFF000000, 0.3)])); c.drawPath(body, IL.S(INK, 8))
        c.drawRect(skia.Rect.MakeXYWH(-84, -160, 168, 40), IL.P(0xFFD8C8A0)); c.drawRect(skia.Rect.MakeXYWH(-84, -160, 168, 40), IL.S(INK, 6))
        c.drawOval(skia.Rect.MakeXYWH(-64, -370, 128, 146), IL.P(PORCELANA)); c.drawOval(skia.Rect.MakeXYWH(-64, -370, 128, 146), IL.S(INK, 8))
        hp = skia.Path(); hp.moveTo(-80, -280); hp.cubicTo(-90, -400, 90, -400, 80, -280); hp.lineTo(70, -330); hp.lineTo(-70, -330); hp.close()
        c.drawPath(hp, IL.P(0xFF0C0A0E)); c.drawPath(hp, IL.S(INK, 7))
        for sg in (-1, 1):
            c.drawOval(skia.Rect.MakeXYWH(sg * 28 - 12, -310, 24, 10), IL.P(0xFF0E0A0C))
        c.drawOval(skia.Rect.MakeXYWH(-9, -262, 18, 10), IL.P(0xFFC8243A))
        c.restore()


def tienda(c, tl, u=None, par=0.0):
    """Interior de la tienda de muñecas: estantes de madera llenos de muñecas, farol cálido."""
    c.drawRect(BIG, IL.lin(0, 0, 0, H, [0xFF2A1A10, 0xFF3A2616]))
    c.save(); c.translate(-par, 0)
    for j, y in enumerate((520, 860, 1200)):
        c.drawRect(skia.Rect.MakeXYWH(-300, y, 1800, 30), IL.lin(0, y, 0, y + 30, [0xFF7A5434, 0xFF4A3020]))
        c.drawRect(skia.Rect.MakeXYWH(-300, y, 1800, 30), IL.S(INK, 5))
        munecas_estante(c, -180 + (j % 2) * 70, y, 1.0, tl, seed=j, n=10)
    for x in (-120, 520, 1160):
        c.drawRect(skia.Rect.MakeXYWH(x - 20, 0, 40, H), IL.P(MADERA_OSC)); c.drawRect(skia.Rect.MakeXYWH(x - 20, 0, 40, H), IL.S(INK, 4))
    c.restore()
    glow(c, 820, 300, 500, 0xFFFFB060, 0.18)
    c.drawRect(skia.Rect.MakeLTRB(-700, 1440, W + 700, H + 700), IL.lin(0, 1440, 0, 1900, [0xFF3A2414, 0xFF1A100A]))


s = toma(t_tienda, "Tienda de muñecas: estantes de madera con muñecas japonesas tradicionales (paneo lento)",
         grade=CASA, ambient="room", cam=Cam(zoom=(1.18, 1.1), center=((0.42, 0.42), (0.52, 0.44)), ease="linear"),
         fx_=fx(vignette=0.62))
s.draw(0, 3, lambda c, tl, u: tienda(c, tl, par=tl * 40), space="world_back")
s.sfx(0.3, "creak", -30)


def mostrador(c, tl, u=None):
    tienda(c, tl + 3, par=260)
    c.drawRect(BIG, IL.P(0xFF000000, 0.25))
    c.drawRect(skia.Rect.MakeXYWH(-100, 1240, 1300, 80), IL.lin(0, 1240, 0, 1320, [0xFF8A6038, 0xFF5A3A22]))
    c.drawRect(skia.Rect.MakeXYWH(-100, 1320, 1300, 700), IL.P(0xFF3A2414))
    c.drawRect(skia.Rect.MakeXYWH(-100, 1240, 1300, 80), IL.S(INK, 6))


s = toma(t_joven, "Un joven de 17 años con uniforme de 1918 compra la muñeca: el tendero se la entrega en el mostrador",
         grade=CASA, ambient="room", cam=Cam(zoom=(1.22, 1.3), center=((0.46, 0.56), (0.46, 0.55)), ease="linear"),
         fx_=fx(vignette=0.62))
s.draw(0, 3, mostrador, space="world_back")
he = s.actor("hermano", x=0.2, y=0.7, size=0.82, facing=1)
he.do(0, 3, "pose", name="hold", extra=dict(mouth="smile", brow=0.5))
te_ = s.actor("tendero", x=0.74, y=0.7, size=0.82, facing=-1)
te_.do(0, 1.0, "pose", name="hold", extra=dict(mouth="smile", lid=0.3))
te_.do(1.0, 3, "pose", name="neutral", fade=0.3, extra=dict(mouth="smile", lid=0.3))


def okiku_mano(c, tl, u=None):
    """La muñeca (normal, pelo corto) pasa del tendero al joven sobre el mostrador."""
    k = smooth(tl / 1.0)
    okiku(c, 640 - 220 * k, 1240, 0.55, tl, pelo=60, tenebrosa=0.0)


s.draw(0, 3, okiku_mano, space="world")
s.sfx(0.3, "papel", -29)
s.sfx(0.9, "coins", -30)


def casa_dia(c, tl, u=None, par=0.0):
    washitsu(c, tl, luz=0.85, piso=1200)
    glow(c, 470, 600, 700, 0xFFFFE0A8, 0.15)


s = toma(t_hermanita, "En casa, el hermano le da la muñeca a su hermanita Kikuko (3 años), que salta de alegría",
         grade=CASA, ambient="room", cam=Cam(zoom=(1.12, 1.2), center=((0.45, 0.58), (0.45, 0.57)), ease="out"),
         fx_=fx(vignette=0.55))
s.draw(0, 3, casa_dia, space="world_back")
he = s.actor("hermano", x=0.27, y=0.72, size=0.85, facing=1)
he.do(0, 0.5, "pose", name="hold", extra=dict(mouth="smile", look_y=0.6, lean=8))
he.do(0.5, 3, "pose", name="neutral", fade=0.3, extra=dict(mouth="smile", look_x=0.6, look_y=0.6, brow=0.5))
ki = s.actor("kikuko", x=0.6, y=0.72, size=0.85, facing=-1)
ki.do(0, 0.45, "pose", name="neutral", extra=dict(mouth="o", look_x=-0.4, brow=0.6))
ki.do(0.45, 3, "pose", name="arms_up", fade=0.15, extra=dict(mouth="grin", brow=0.8, look_y=-0.3))
ki.do(0.5, 0.95, "jump", height=50)
ki.do(0.95, 1.4, "jump", height=35)


def okiku_regalo(c, tl, u=None):
    """La muñeca pasa de las manos del hermano a Kikuko, que la levanta sobre su cabeza y salta."""
    k = smooth((tl - 0.15) / 0.35)
    x = 400 + 240 * k
    y = 1190 - 175 * k
    for a, b, hgt in ((0.5, 0.95, 50), (0.95, 1.4, 35)):
        if a <= tl <= b:
            y -= math.sin(math.pi * (tl - a) / (b - a)) * hgt * 0.85
    okiku(c, x, y, 0.36, tl, pelo=60)


s.draw(0, 3, okiku_regalo, space="world")
s.sfx(0.5, "sparkle", -29)


# =================================================================== 2 (cont). ELLA LA ADORABA
t_hablaba = v.at("Le hablaba")
t_todos = v.at("todos los días")


def casa_tarde(c, tl, u=None, luz=0.75, par=0.0):
    c.save(); c.translate(-par, 0)
    washitsu(c, tl, luz=luz, piso=1200)
    c.restore()
    glow(c, 820, 500, 600, 0xFFFFD090, 0.18)


s = toma(t_adoraba, "Kikuko abraza a su muñeca con ternura, sentada en el tatami", grade=CASA, ambient="room",
         cam=Cam(zoom=(1.3, 1.45), center=((0.46, 0.62), (0.46, 0.61)), ease="linear"), fx_=fx(vignette=0.55))
s.draw(0, 3, lambda c, tl, u: casa_tarde(c, tl, par=10 * tl), space="world_back")
ki = s.actor("kikuko", x=0.46, y=0.74, size=0.95, facing=0)
ki.do(0, 3, "pose", name="neutral", extra=dict(ls=-40, le=-120, rs=40, re=120, lid=0.55, mouth="smile", head_tilt=10))
ki.do(0, 3, "shake", amp=1.5)
s.draw(0, 3, lambda c, tl, u: okiku(c, 512 + math.sin(tl * 2) * 3, 1290, 0.33, tl, pelo=62), space="world")
s.sfx(0.2, "ropa", -30)


s = toma(t_hablaba, "Kikuko le habla a la muñeca sentada frente a ella, como a una amiga", grade=CASA, ambient="room",
         cam=Cam(zoom=(1.2, 1.28), center=((0.44, 0.63), (0.46, 0.63)), ease="linear"), fx_=fx(vignette=0.55))
s.draw(0, 3, lambda c, tl, u: casa_tarde(c, tl + 3, luz=0.8, par=80), space="world_back")
ki = s.actor("kikuko", x=0.32, y=0.74, size=0.92, facing=1)
ki.do(0, 3, "arrodillar", dur=0.01)
ki.do(0, 3, "talk", gesture=0.8)
ki.do(0, 3, "look", x=0.6, y=0.3)
s.draw(0, 3, lambda c, tl, u: okiku(c, 640, 1420, 0.42, tl, pelo=64, look=(-0.6, 0.2)), space="world_back")
s.sfx(0.3, "susurro_nina", -30)


def temari(c, x, y, r, tl):
    c.save(); c.translate(x, y); c.rotate(tl * 160)
    c.drawCircle(0, 0, r, IL.P(0xFFF2E6CC))
    for k, col in enumerate((0xFF3A6A9A, 0xFFE8B84A, 0xFF5A8A5A)):
        c.save(); c.rotate(k * 60)
        c.drawOval(skia.Rect.MakeXYWH(-r, -r * 0.3, 2 * r, r * 0.6), IL.S(col, r * 0.16))
        c.restore()
    c.drawCircle(0, 0, r, IL.S(INK, 5))
    c.restore()


def jugar(c, tl, u=None):
    casa_tarde(c, tl + 6, luz=0.9, par=-60)
    for q in range(4):                                     # rayos de sol entre los shoji
        p = skia.Path(); x = 120 + q * 240 + tl * 20
        p.moveTo(x, 150); p.lineTo(x + 90, 150); p.lineTo(x + 320, 1500); p.lineTo(x + 180, 1500); p.close()
        c.drawPath(p, IL.P(0xFFFFE8B0, 0.08))


s = toma(t_todos, "Todos los días: juegan en el tatami con una pelota temari; la luz del sol entra por los shoji",
         grade=CASA, ambient="room", cam=Cam(zoom=(1.05, 1.15), center=((0.47, 0.62), (0.45, 0.62)), ease="linear"),
         fx_=fx(vignette=0.52))
s.draw(0, 3, jugar, space="world_back")
ki = s.actor("kikuko", x=0.62, y=0.74, size=0.92, facing=-1)
ki.do(0, 3, "pose", name="neutral", extra=dict(rs=60, re=-40, mouth="grin", brow=0.6))
ki.do(0.2, 0.7, "jump", height=30)
ki.do(0.8, 1.3, "jump", height=26)
s.draw(0, 3, lambda c, tl, u: (okiku(c, 330, 1420, 0.42, tl, pelo=66),
                               temari(c, 470 + math.sin(tl * 3) * 90, 1340 - abs(math.sin(tl * 6)) * 140, 34, tl)),
       space="world")
s.sfx(0.3, "pop", -30)
s.sfx(0.8, "pop", -30)


# =================================================================== 3. UN AÑO DESPUÉS... ENFERMÓ Y MURIÓ
t_anio = v.at("Un año después")
t_enfermo = 14.90
t_murio = v.at("murió")
t_vacio = 17.30


def estaciones(c, tl, u=None):
    """Afuera del shoji abierto pasan las estaciones: nieve -> cerezos -> nieve."""
    k = (tl / 1.06) % 1.0
    IL.sky(c, IL.mix(0xFF8A94A8, 0xFFC8B0C0, math.sin(math.pi * k)), 0xFFE8E0E0, 0xFFF2EEE8, y1=1200)
    c.drawRect(skia.Rect.MakeLTRB(-700, 1000, W + 700, H + 700), IL.P(IL.mix(0xFFE8ECF2, 0xFF8AA06A, math.sin(math.pi * k))))
    for x, y_, s_ in ((200, 1000, 1.0), (760, 980, 1.2)):  # árbol
        c.drawLine(x, y_, x, y_ - 500 * s_, IL.S(0xFF3A2A22, 26 * s_))
        for a in (-40, -10, 25, 50):
            c.drawLine(x, y_ - 300 * s_, x + math.sin(math.radians(a)) * 260 * s_, y_ - 300 * s_ - math.cos(math.radians(a)) * 260 * s_, IL.S(0xFF3A2A22, 12 * s_))
        bloom = math.sin(math.pi * k)
        if bloom > 0.05:
            for q in range(26):
                a = q * 2.4
                c.drawCircle(x + math.cos(a) * (60 + q * 9) * s_, y_ - 560 * s_ + math.sin(a) * (40 + q * 6) * s_, 30 * s_ * bloom,
                             IL.P(0xFFF4B8C8, 0.9))
    if math.sin(math.pi * k) < 0.5:
        nevada(c, tl, n=90, a=0.8 * (1 - math.sin(math.pi * k)))
    else:
        r = np.random.default_rng(4)
        for q in range(40):
            x = (r.uniform(-100, 1200) + tl * 80) % 1300 - 100
            y = (r.uniform(0, 1900) + tl * 120) % 1900
            c.drawOval(skia.Rect.MakeXYWH(x, y, 16, 10), IL.P(0xFFF4B8C8, 0.8))
    # marco del shoji abierto (interior oscuro)
    c.drawRect(skia.Rect.MakeLTRB(-700, -700, 140, H + 700), IL.P(0xFF2A1A10))
    c.drawRect(skia.Rect.MakeLTRB(820, -700, W + 700, H + 700), IL.P(0xFF2A1A10))
    c.drawRect(skia.Rect.MakeLTRB(-700, -700, W + 700, 160), IL.P(0xFF2A1A10))
    c.drawRect(skia.Rect.MakeLTRB(-700, 1440, W + 700, H + 700), IL.P(0xFF2A1A10))
    shoji(c, -170, 160, 300, 1280, 0.7)
    shoji(c, 830, 160, 300, 1280, 0.7)
    c.drawRect(skia.Rect.MakeXYWH(130, 150, 700, 1300), IL.S(MADERA_OSC, 24))


s = toma(t_anio, "Un año después: por el shoji abierto pasan las estaciones (nieve, cerezos, nieve) — texto "
                 "UN AÑO DESPUÉS", grade=CASA, ambient="wind",
         cam=Cam(zoom=(1.0, 1.08), center=((0.46, 0.46), (0.46, 0.45)), ease="linear"), fx_=fx(vignette=0.6))
s.draw(0, 3, estaciones, space="world_back")
titulo(s, 0.05, 1.06, "UN AÑO DESPUÉS", 0.13, size=104)
s.sfx(0.0, "wind", -30)


def futon(c, x, y, w=620, h=280, ocupado=True, tl=0.0, respira=True):
    """Futón en el tatami con almohada; si está ocupado, Kikuko dormida (ojos cerrados, rostro sereno)."""
    c.save(); c.translate(x, y)
    c.drawRoundRect(skia.Rect.MakeXYWH(-w / 2 - 20, -h / 2 + 30, w + 40, h), 30, 30, IL.P(0xFFE8E0D0))
    c.drawRoundRect(skia.Rect.MakeXYWH(-w / 2 - 20, -h / 2 + 30, w + 40, h), 30, 30, IL.S(INK, 6))
    c.drawRoundRect(skia.Rect.MakeXYWH(-w / 2 + 10, -h / 2 + 4, 150, 80), 30, 30, IL.P(0xFFD8CCB8))
    c.drawRoundRect(skia.Rect.MakeXYWH(-w / 2 + 10, -h / 2 + 4, 150, 80), 30, 30, IL.S(INK, 5))
    if ocupado:
        hx, hy = -w / 2 + 90, -h / 2 + 30
        c.drawCircle(hx, hy, 62, IL.P(0xFF120E10)); c.drawCircle(hx, hy, 62, IL.S(INK, 5))
        c.drawCircle(hx + 14, hy + 6, 52, IL.P(0xFFF4DCC6)); c.drawCircle(hx + 14, hy + 6, 52, IL.S(INK, 5))
        fr = skia.Path(); fr.moveTo(hx - 40, hy - 30); fr.quadTo(hx + 10, hy - 70, hx + 64, hy - 18); fr.lineTo(hx + 30, hy - 14); fr.close()
        c.drawPath(fr, IL.P(0xFF120E10))
        for ex in (hx + 8, hx + 38):
            c.drawPath(skia.Path().addArc(skia.Rect.MakeXYWH(ex - 10, hy + 2, 20, 14), 10, 160), IL.S(INK, 4))
        c.drawOval(skia.Rect.MakeXYWH(hx + 34, hy + 20, 18, 10), IL.P(0xFFF0A8A8, 0.5))
    br = 1 + (0.02 * math.sin(tl * 2.2) if (ocupado and respira) else 0)
    kb = skia.Path(); kb.moveTo(-w / 2 + 130, -h / 2 + 50 - 10 * br); kb.quadTo(0, -h / 2 + 20 - 20 * br, w / 2, -h / 2 + 50)
    kb.lineTo(w / 2 + 10, h / 2 + 20); kb.lineTo(-w / 2 + 120, h / 2 + 20); kb.close()
    c.drawPath(kb, IL.lin(0, -h / 2, 0, h / 2, [0xFF6A7A9A, 0xFF4A5A7A]))
    c.save(); c.clipPath(kb, doAntiAlias=True)
    for q in range(8):
        c.drawCircle(-w / 2 + 170 + q * 70, -h / 2 + 90 + (q % 2) * 70, 16, IL.P(0xFFE8E0D0, 0.5))
    c.restore()
    c.drawPath(kb, IL.S(INK, 6))
    c.restore()


s = toma(t_enfermo, "Kikuko enfermó: duerme en su futón y la madre, arrodillada a su lado, la mira preocupada",
         grade=VELAS, ambient="fuego", cam=Cam(zoom=(1.1, 1.18), center=((0.48, 0.66), (0.48, 0.66)), ease="linear"),
         fx_=fx(vignette=0.78, flicker=0.08))
s.draw(0, 3, lambda c, tl, u: (washitsu(c, tl, luz=0.25, piso=1150, oscuro=0.2), glow(c, 860, 1180, 420, VELA, 0.2),
                               futon(c, 640, 1380, tl=tl), vela(c, 960, 1300, tl, 0.85)), space="world_back")
ma = s.actor("madre", x=0.21, y=0.74, size=0.9, facing=1)
ma.do(0, 3, "arrodillar", dur=0.01)
ma.do(0, 3, "pose", name="sad", extra=dict(look_x=0.6, look_y=0.7, brow_tilt=1.0, mouth="wobble", ls=30, le=-60))
s.sfx(0.0, "respiracion", -30)


def vela_cerca(c, tl, u=None):
    c.drawRect(BIG, IL.lin(0, 0, 0, H, [0xFF0E0806, 0xFF1A100A]))
    k = 1 - smooth((tl - 0.2) / 0.9)
    glow(c, 470, 780, 700, VELA, 0.18 * k)
    vela(c, 470, 1180, tl, 2.6, k=k)


s = toma(t_murio, "Primer plano: una vela se apaga lentamente (Kikuko murió — no se muestra)", grade=VELAS,
         cam=Cam(zoom=(1.0, 1.1), center=((0.44, 0.5), (0.44, 0.48)), ease="linear"), fx_=fx(vignette=0.85))
s.draw(0, 3, vela_cerca, space="world_back")
s.sfx(0.75, "vela_apagar", -27)


s = toma(t_vacio, "La muñeca sola sobre el futón vacío, en la penumbra", grade=VELAS,
         cam=Cam(zoom=(1.25, 1.12), center=((0.47, 0.6), (0.47, 0.6)), ease="out"), fx_=fx(vignette=0.85))
s.draw(0, 3, lambda c, tl, u: (washitsu(c, tl, luz=0.12, piso=1150, oscuro=0.45), futon(c, 520, 1380, ocupado=False),
                               okiku(c, 470, 1330, 0.48, tl, pelo=80)), space="world_back")
s.sfx(0.2, "wind", -30)


# =================================================================== 4. EL ALTAR
t_altar = 18.56
t_junto = v.at("Y junto a ellas")
t_notaron = v.at("Entonces notaron")


def butsudan(c, x, y, s, tl, doll=True, pelo=90, k_luz=1.0, tenebrosa=0.0, look=(0.0, 0.0), espiritu=0.0):
    """Altar budista familiar: gabinete de laca negra con interior dorado, urna envuelta en tela blanca,
    incienso, velas y la muñeca al lado."""
    c.save(); c.translate(x, y); c.scale(s, s)
    c.drawRect(skia.Rect.MakeXYWH(-330, -820, 660, 820), IL.lin(0, -820, 0, 0, [0xFF141012, 0xFF241A16]))
    c.drawRect(skia.Rect.MakeXYWH(-300, -790, 600, 560), IL.lin(0, -790, 0, -230, [0xFF8A6A2A, 0xFF5A4018]))
    for q in range(5):
        c.drawLine(-300, -760 + q * 110, 300, -760 + q * 110, IL.S(0xFFB8903A, 3, 0.4))
    c.drawPath(skia.Path().addArc(skia.Rect.MakeXYWH(-120, -760, 240, 240), 180, 180), IL.S(0xFFE8C860, 6, 0.6))
    c.drawRect(skia.Rect.MakeXYWH(-330, -820, 660, 820), IL.S(INK, 8))
    for sg in (-1, 1):                                      # puertas abiertas
        d = skia.Path(); d.moveTo(sg * 330, -820); d.lineTo(sg * 450, -860); d.lineTo(sg * 450, 30); d.lineTo(sg * 330, 0); d.close()
        c.drawPath(d, IL.P(0xFF1A1214)); c.drawPath(d, IL.S(INK, 6))
        c.drawLine(sg * 360, -700, sg * 420, -720, IL.S(0xFFB8903A, 4))
    c.drawRect(skia.Rect.MakeXYWH(-300, -230, 600, 30), IL.P(0xFF3A2A1E))
    # urna envuelta en tela blanca
    c.drawRoundRect(skia.Rect.MakeXYWH(-70, -400, 140, 170), 10, 10, IL.P(0xFFF2EEE4)); c.drawRoundRect(skia.Rect.MakeXYWH(-70, -400, 140, 170), 10, 10, IL.S(INK, 5))
    kn = skia.Path(); kn.moveTo(-30, -400); kn.quadTo(0, -450, 30, -400); kn.quadTo(0, -420, -30, -400)
    c.drawPath(kn, IL.P(0xFFF2EEE4)); c.drawPath(kn, IL.S(INK, 4))
    c.drawLine(-70, -330, 70, -330, IL.S(0xFFD8D0C0, 4))
    for vx in (-240, 240):
        vela(c, vx, -200, tl + vx, 0.75, k=k_luz)
    incienso(c, -130, -200, tl, 0.8, a=0.35)
    if doll:
        okiku(c, 160, -200, 0.5, tl, pelo=pelo, tenebrosa=tenebrosa, look=look)
    if espiritu > 0:
        nina_espiritu(c, 40, -190, 0.95, espiritu, tl)
    c.restore()


def nina_espiritu(c, x, y, s, a, tl):
    """Silueta tenue y luminosa de una niña pequeña (triste, nada de terror)."""
    if a <= 0.01:
        return
    c.save(); c.translate(x, y); c.scale(s, s)
    c.saveLayerAlpha(None, int(255 * clamp(a)))
    g = IL.P(0xFFD8E8FF, 0.45); IL.blur(g, 50)
    c.drawOval(skia.Rect.MakeXYWH(-130, -420, 260, 440), g)
    col = 0xFFE8F0FF
    body = skia.Path(); body.moveTo(-40, -200); body.cubicTo(-70, -150, -90, -60, -86, 0); body.lineTo(86, 0)
    body.cubicTo(90, -60, 70, -150, 40, -200); body.close()
    c.drawPath(body, IL.P(col, 0.55))
    c.drawCircle(0, -270, 70, IL.P(col, 0.6))
    bob = skia.Path(); bob.moveTo(-76, -260); bob.cubicTo(-86, -360, 86, -360, 76, -260); bob.lineTo(76, -214); bob.lineTo(-76, -214); bob.close()
    c.drawPath(bob, IL.P(0xFFB8C8E8, 0.45))
    c.drawPath(body, IL.S(0xFFFFFFFF, 3, 0.5))
    for q in range(10):
        ang = q * 0.63 + tl * 0.8
        c.drawCircle(math.cos(ang) * (90 + q * 6), -200 + math.sin(ang * 1.3) * 150 - tl * 30 % 60, 4, IL.P(0xFFFFFFFF, 0.6))
    c.restore()
    c.restore()


def altar_cuarto(c, tl, u=None, oscuro=0.25, **kw):
    washitsu(c, tl, luz=0.2, piso=1250, oscuro=oscuro)
    glow(c, 470, 900, 600, VELA, 0.22)
    butsudan(c, 470, 1250, 0.95, tl, **kw)


s = toma(t_altar, "El altar budista (butsudan) de la casa: la pequeña urna con las cenizas, incienso y velas",
         grade=VELAS, ambient="incienso", cam=Cam(zoom=(1.0, 1.15), center=((0.44, 0.48), (0.42, 0.46)), ease="linear"),
         fx_=fx(vignette=0.75, flicker=0.08))
s.draw(0, 3, lambda c, tl, u: altar_cuarto(c, tl, doll=False), space="world_back")
s.sfx(0.0, "campana_templo", -30)


s = toma(t_junto, "Y junto a ellas, su muñeca: la familia reza de espaldas frente al altar", grade=VELAS, ambient="incienso",
         cam=Cam(zoom=(1.05, 1.0), center=((0.46, 0.46), (0.46, 0.47)), ease="out"), fx_=fx(vignette=0.75, flicker=0.08))
s.draw(0, 3, lambda c, tl, u: altar_cuarto(c, tl + 2, pelo=96), space="world_back")
for nm, x, sz in (("padre", 0.2, 0.9), ("madre", 0.47, 0.86), ("hermano", 0.74, 0.88)):
    a_ = s.actor(nm, x=x, y=0.9, size=sz, facing=0, espalda=True, hat=None)
    a_.do(0, 3, "arrodillar", dur=0.01)
    a_.do(0, 3, "pose", name="neutral", extra=dict(ls=-60, le=-115, rs=60, re=115, head_tilt=6))
s.sfx(0.3, "whisper", -30)


def madre_mira(c, tl, u=None):
    altar_cuarto(c, tl + 4, pelo=100, oscuro=0.35)


s = toma(t_notaron, "Entonces notaron algo: la madre levanta la cabeza y mira fijamente a la muñeca", grade=VELAS,
         ambient="incienso", cam=Cam(zoom=(1.5, 1.7), center=((0.38, 0.66), (0.36, 0.68)), ease="in"),
         fx_=fx(vignette=0.82, flicker=0.08))
s.draw(0, 3, madre_mira, space="world_back")
ma = s.actor("madre", x=0.24, y=0.86, size=0.95, facing=1)
ma.do(0, 3, "arrodillar", dur=0.01)
ma.do(0, 0.55, "pose", name="neutral", extra=dict(ls=-60, le=-115, rs=60, re=115, lid=0.85, head_tilt=14, look_y=0.8))
ma.do(0.55, 3, "pose", name="paralizado", fade=0.25, extra=dict(look_x=0.9, look_y=-0.2, mouth="flat", fear=0.5, lid=0.0,
                                                              head_tilt=0, eye_scale=1.25))
s.sfx(0.55, "creak", -28)
s.sfx(0.6, "heartbeat", -29)


# =================================================================== 5. ESTABA CRECIENDO
t_mechon = v.at("El cabello de la")
t_crec = 25.06


def mechon(c, tl, u=None):
    """Primer plano del cabello: un mechón negro se alarga lentamente frente a la cámara."""
    c.drawRect(BIG, IL.lin(0, 0, 0, H, [0xFF1A120C, 0xFF0A0604]))
    glow(c, 200, 1200, 500, VELA, 0.18)
    c.save(); c.translate(-140, -700); c.scale(2.6, 2.6)
    okiku(c, 400, 1000, 1.0, tl, pelo=100, tenebrosa=0.0)
    c.restore()
    k = smooth(tl / 1.3)
    L = 700 + 500 * k                                       # mechón que baja por delante
    for q in range(5):
        p = skia.Path(); p.moveTo(820 + q * 14, 300)
        p.cubicTo(830 + q * 16, 300 + L * 0.4, 800 + q * 10 + math.sin(tl * 1.5 + q) * 10, 300 + L * 0.7, 790 + q * 12, 300 + L)
        c.drawPath(p, IL.S(0xFF0C0A0E, 22 - q * 2))
        c.drawPath(p, IL.S(0xFF4A4650, 2, 0.3))


s = toma(t_mechon, "Primer plano: un mechón del cabello de la muñeca se alarga lentamente frente a la cámara",
         grade=VELAS, cam=Cam(zoom=(1.0, 1.08), center=((0.5, 0.5), (0.5, 0.56)), ease="linear"),
         fx_=fx(vignette=0.85))
s.draw(0, 3, mechon, space="world_back")
s.sfx(0.0, "tension_fria", -30)
s.sfx(0.3, "ropa", -30)


s = toma(t_crec, "Corte a la cara de terror de la madre — texto ESTABA CRECIENDO", grade=VELAS,
         cam=Cam(zoom=(1.0, 1.12), center=((0.45, 0.76), (0.45, 0.75)), ease="in", shake=[(0.6, 0.9, 5)]),
         fx_=fx(vignette=0.85, flicker=0.1))
s.draw(0, 3, lambda c, tl, u: (washitsu(c, tl, luz=0.15, piso=1500, oscuro=0.4), glow(c, 470, 1300, 600, VELA, 0.25)),
       space="world_back")
ma = s.actor("madre", x=0.45, y=1.25, size=2.1, facing=0, light="abajo")
ma.do(0, 3, "pose", name="terror", extra=dict(mouth="wobble", mouth_open=0.5, ls=-30, rs=30))
ma.do(0.6, 3, "shake", amp=3)
titulo(s, 0.6, 1.7, "ESTABA CRECIENDO", 0.13, size=110, col=ROJO_TXT)
s.sfx(0.6, "golpe_grave", -21)


# =================================================================== 6. PELO CORTO / AHORA / EL ESPÍRITU
t_corto = v.at("Cuando la compraron")
t_ahora = v.at("Ahora le caía")
t_segura = v.at("La familia estaba")
t_espiritu = v.at("El espíritu de")
t_dentro = 34.18


def comparacion(c, tl, u=None, k_ahora=0.0, foco=0.0):
    """Pantalla dividida: izquierda 1918 (pelo corto) / derecha AHORA (pelo largo)."""
    c.drawRect(BIG, IL.P(0xFF120C08))
    for i, (x0, pelo, lab) in enumerate(((0, 60, "1918"), (540, 60 + 110 * k_ahora, "AHORA"))):
        c.save(); c.clipRect(skia.Rect.MakeXYWH(x0, 0, 540, H))
        c.drawRect(skia.Rect.MakeXYWH(x0, 0, 540, H), IL.lin(0, 0, 0, H, [0xFF3A2616, 0xFF1A100A] if i == 0 else [0xFF2A1A12, 0xFF0E0806]))
        glow(c, x0 + 270, 800, 420, VELA, 0.15 + 0.08 * i)
        okiku(c, x0 + 270, 1280, 1.15, tl, pelo=pelo, look=(0.0, 0.0))
        c.restore()
        if i == 1 and k_ahora <= 0.01:
            c.drawRect(skia.Rect.MakeXYWH(540, 0, 540, H), IL.P(0xFF000000, 0.75))
    c.drawRect(skia.Rect.MakeXYWH(530, 0, 20, H), IL.P(0xFF000000))
    c.drawLine(540, 0, 540, H, IL.S(0xFFE8D8B0, 4, 0.6))


def etiquetas(s, ahora):
    def fn(c, tl, u=None):
        f = font(FONT_ANTON, 92)
        for x, txt, on in ((270, "1918", True), (810, "AHORA", ahora)):
            if not on:
                continue
            k = clamp(tl / 0.15) if (txt == "AHORA") else 1.0
            w_ = f.measureText(txt)
            c.drawString(txt, x - w_ / 2 - 50, 250, f, IL.S(0xFF000000, 14, k))
            c.drawString(txt, x - w_ / 2 - 50, 250, f, IL.P(ORO if txt == "1918" else ROJO_TXT, k))
    s.draw(0, 3, fn, space="top")


s = toma(t_corto, "Pantalla dividida: «1918» la muñeca con el pelo corto a la barbilla (el otro lado aún a oscuras)",
         grade=VELAS, cam=Cam(zoom=(1.0, 1.04), center=((0.47, 0.5), (0.47, 0.5)), ease="linear"), fx_=fx(vignette=0.7))
s.draw(0, 3, lambda c, tl, u: comparacion(c, tl, k_ahora=0.0), space="world_back")
etiquetas(s, False)
s.sfx(0.0, "swish", -29)


s = toma(t_ahora, "Pantalla dividida completa: «AHORA» el cabello le cae por debajo de los hombros y sigue bajando",
         grade=VELAS, cam=Cam(zoom=(1.04, 1.1), center=((0.5, 0.5), (0.53, 0.5)), ease="linear"), fx_=fx(vignette=0.72))
s.draw(0, 3, lambda c, tl, u: comparacion(c, tl + 2, k_ahora=0.3 + 0.7 * smooth(tl / 1.4)), space="world_back")
etiquetas(s, True)
s.sfx(0.0, "whoosh", -29)
s.sfx(0.2, "ropa", -30)


s = toma(t_segura, "La familia, arrodillada frente al altar, mira a la muñeca: están seguros", grade=VELAS, ambient="incienso",
         cam=Cam(zoom=(1.0, 1.08), center=((0.47, 0.64), (0.47, 0.64)), ease="linear"), fx_=fx(vignette=0.78, flicker=0.08))
s.draw(0, 3, lambda c, tl, u: (washitsu(c, tl, luz=0.2, piso=1150, oscuro=0.3), glow(c, 820, 900, 500, VELA, 0.2),
                               butsudan(c, 900, 1150, 0.62, tl, pelo=150)), space="world_back")
for nm, x, sz in (("padre", 0.14, 0.9), ("madre", 0.34, 0.86), ("hermano", 0.54, 0.88)):
    a_ = s.actor(nm, x=x, y=0.78, size=sz, facing=1)
    a_.do(0, 3, "arrodillar", dur=0.01)
    a_.do(0, 3, "pose", name="sad", extra=dict(look_x=0.9, look_y=-0.1, mouth="flat", brow_tilt=1.0, lean=4))
s.sfx(0.2, "creak", -30)


s = toma(t_espiritu, "EL ESPÍRITU DE KIKUKO: una silueta tenue y luminosa de niña aparece un instante junto a la muñeca",
         grade=VELAS, ambient="incienso", cam=Cam(zoom=(1.3, 1.42), center=((0.47, 0.42), (0.48, 0.42)), ease="linear"),
         fx_=fx(vignette=0.8, flicker=0.06))
s.draw(0, 3, lambda c, tl, u: altar_cuarto(c, tl + 6, pelo=150, oscuro=0.3,
                                            espiritu=smooth(tl / 0.4) * (1 - 0.3 * smooth((tl - 1.0) / 0.4))),
       space="world_back")
s.sfx(0.0, "susurro_nina", -28)
s.sfx(0.0, "sparkle", -30)


def espiritu_entra(c, tl, u=None):
    """La luz de la niña se desvanece dentro de la muñeca."""
    c.drawRect(BIG, IL.lin(0, 0, 0, H, [0xFF1A100A, 0xFF0A0604]))
    glow(c, 470, 900, 600, VELA, 0.18)
    k = smooth(tl / 1.2)
    nina_espiritu(c, 470 + 60 * k, 1250, 1.6 - 0.8 * k, 0.75 * (1 - k), tl)
    okiku(c, 470, 1300, 1.2, tl, pelo=150)
    glow(c, 470, 950, 200 * k, 0xFFD8E8FF, 0.35 * k * (1 - smooth((tl - 1.1) / 0.3)))


s = toma(t_dentro, "Vivía dentro de ella: la luz de la niña se desvanece dentro de la muñeca", grade=VELAS,
         cam=Cam(zoom=(1.0, 1.16), center=((0.44, 0.48), (0.44, 0.47)), ease="in"), fx_=fx(vignette=0.82))
s.draw(0, 3, espiritu_entra, space="world_back")
s.sfx(0.1, "susurro_nina", -29)


# =================================================================== 7. SE MUDARON — EL TEMPLO
t_mudaron = v.at("Años después")
t_dejaron = v.at("Y la dejaron")
t_templo = 39.12
t_monjes = v.at("Y los monjes")
t_dias = 41.76


def casa_fuera(c, tl, u=None):
    """La casa familiar por fuera, en invierno."""
    IL.sky(c, 0xFF5A6478, 0xFF8A94A6, 0xFFC8CED8, y1=900)
    machiya(c, 60, 1260, 760, 900, seed=8, luz=0.25)
    c.drawRect(skia.Rect.MakeLTRB(-700, 1250, W + 700, H + 700), IL.lin(0, 1250, 0, 1800, [0xFFD8DEE6, 0xFFB8C0CC]))
    nevada(c, tl, n=110, vel=0.7)


def bulto(c, x, y, s, col):
    c.save(); c.translate(x, y); c.scale(s, s)
    b = skia.Path(); b.moveTo(-60, 0); b.quadTo(-70, -70, 0, -80); b.quadTo(70, -70, 60, 0); b.close()
    c.drawPath(b, IL.P(col)); c.drawPath(b, IL.S(INK, 5))
    c.drawLine(-20, -80, 0, -110, IL.S(INK, 5)); c.drawLine(20, -80, 0, -110, IL.S(INK, 5))
    c.restore()


s = toma(t_mudaron, "Años después: la familia sale de la casa bajo la nieve, cargando sus bultos de equipaje",
         grade=NIEVE, ambient="wind", cam=Cam(zoom=(1.0, 1.08), center=((0.47, 0.56), (0.45, 0.56)), ease="linear"),
         fx_=fx(vignette=0.6))
s.draw(0, 3, casa_fuera, space="world_back")
for i, (nm, x, sz) in enumerate((("padre", 0.62, 0.86), ("madre", 0.46, 0.82), ("hermano", 0.3, 0.86))):
    a_ = s.actor(nm, x=x, y=0.73, size=sz, facing=-1)
    a_.do(0, 3, "walk", to=(x - 0.28) * 1080)
    a_.do(0, 3, "pose", name="sad", extra=dict(rs=40, re=-30, look_y=0.6))
s.draw(0, 3, lambda c, tl, u: [bulto(c, (x - 0.28 * min(1, tl / 2.2) * 1.0) * 1080 + 70, 1250, 0.8, col)
                               for x, col in ((0.62, 0xFF6A4A6A), (0.3, 0xFF3A5A6A))], space="world")
s.sfx(0.0, "footsteps", -29)


def puerta_templo(c, tl, u=None):
    """Puerta de madera del templo (sanmon) con nieve."""
    IL.sky(c, 0xFF4A5468, 0xFF7A8496, 0xFFB8BEC8, y1=900)
    c.drawRect(skia.Rect.MakeLTRB(-700, 1200, W + 700, H + 700), IL.lin(0, 1200, 0, 1800, [0xFFD8DEE6, 0xFFB0B8C4]))
    for x in (40, 900):
        c.drawRect(skia.Rect.MakeXYWH(x, 500, 60, 720), IL.lin(x, 0, x + 60, 0, [0xFF7A3A22, 0xFF4A2214]))
        c.drawRect(skia.Rect.MakeXYWH(x, 500, 60, 720), IL.S(INK, 6))
    roof = skia.Path(); roof.moveTo(-200, 520); roof.quadTo(470, 440, 1140, 520); roof.lineTo(1000, 360)
    roof.quadTo(470, 320, -60, 360); roof.close()
    c.drawPath(roof, IL.lin(0, 320, 0, 520, [0xFF3A3436, 0xFF1E1A20])); c.drawPath(roof, IL.S(INK, 6))
    sn = skia.Path(); sn.moveTo(-50, 362); sn.quadTo(470, 316, 990, 362); sn.lineTo(1000, 340); sn.quadTo(470, 290, -60, 340); sn.close()
    c.drawPath(sn, IL.P(0xFFF2F4F8)); c.drawPath(sn, IL.S(INK, 4))
    c.drawRect(skia.Rect.MakeXYWH(100, 500, 800, 50), IL.P(0xFF5A2A18)); c.drawRect(skia.Rect.MakeXYWH(100, 500, 800, 50), IL.S(INK, 5))
    c.drawRect(skia.Rect.MakeXYWH(100, 550, 800, 670), IL.P(0xFF1A1210, 0.85))
    glow(c, 470, 900, 300, VELA, 0.15)
    nevada(c, tl, n=90, vel=0.6)


s = toma(t_dejaron, "En la puerta del templo, el padre entrega la muñeca a un monje budista", grade=NIEVE, ambient="wind",
         cam=Cam(zoom=(1.12, 1.2), center=((0.46, 0.62), (0.46, 0.62)), ease="linear"), fx_=fx(vignette=0.62))
s.draw(0, 3, puerta_templo, space="world_back")
pa = s.actor("padre", x=0.26, y=0.72, size=0.86, facing=1)
pa.do(0, 3, "pose", name="hold", extra=dict(mouth="frown", brow_tilt=1.0, lean=10, head_tilt=8))
mo = s.actor("monje0", x=0.66, y=0.72, size=0.86, facing=-1)
mo.do(0, 3, "pose", name="hold", extra=dict(mouth="flat", lid=0.4))
s.draw(0, 3, lambda c, tl, u: okiku(c, 470 + 40 * smooth(tl / 1.0), 1150, 0.36, tl, pelo=170), space="world")
s.sfx(0.2, "ropa", -30)


def templo_nieve(c, tl, u=None):
    """Templo budista en la nieve con su campanario (bonshō)."""
    IL.sky(c, 0xFF3A4458, 0xFF6A7486, 0xFFA8AEB8, y1=1000)
    c.save(); c.translate(-tl * 25, 0)
    body = skia.Rect.MakeXYWH(140, 700, 760, 420)
    c.drawRect(body, IL.lin(0, 700, 0, 1120, [0xFF6A3A24, 0xFF3A2014])); c.drawRect(body, IL.S(INK, 6))
    for q in range(6):
        c.drawRect(skia.Rect.MakeXYWH(170 + q * 120, 780, 90, 300), IL.P(IL.mix(SHOJI, 0xFF1A120A, 0.45)))
        c.drawRect(skia.Rect.MakeXYWH(170 + q * 120, 780, 90, 300), IL.S(MADERA_OSC, 6))
    roof = skia.Path(); roof.moveTo(-80, 720); roof.quadTo(520, 610, 1120, 720); roof.lineTo(920, 420)
    roof.quadTo(520, 380, 120, 420); roof.close()
    c.drawPath(roof, IL.lin(0, 380, 0, 720, [0xFF3A3436, 0xFF1E1A20])); c.drawPath(roof, IL.S(INK, 6))
    sn = skia.Path(); sn.moveTo(110, 424); sn.quadTo(520, 384, 930, 424); sn.lineTo(940, 400); sn.quadTo(520, 350, 100, 400); sn.close()
    c.drawPath(sn, IL.P(0xFFF2F4F8)); c.drawPath(sn, IL.S(INK, 4))
    c.restore()
    c.drawRect(skia.Rect.MakeLTRB(-700, 1110, W + 700, H + 700), IL.lin(0, 1110, 0, 1700, [0xFFD8DEE6, 0xFFB0B8C4]))
    # campanario en primer plano
    c.save(); c.translate(-tl * 60, 0)
    for x in (650, 950):
        c.drawRect(skia.Rect.MakeXYWH(x, 760, 34, 560), IL.P(0xFF4A2A18)); c.drawRect(skia.Rect.MakeXYWH(x, 760, 34, 560), IL.S(INK, 5))
    rf = skia.Path(); rf.moveTo(580, 780); rf.quadTo(816, 730, 1060, 780); rf.lineTo(990, 650); rf.lineTo(650, 650); rf.close()
    c.drawPath(rf, IL.P(0xFF2A2428)); c.drawPath(rf, IL.S(INK, 5))
    sw = math.sin(tl * 2.5) * 3
    c.save(); c.translate(816, 790); c.rotate(sw)
    bell = skia.Path(); bell.moveTo(-70, 0); bell.lineTo(70, 0); bell.lineTo(80, 210); bell.quadTo(0, 226, -80, 210); bell.close()
    c.drawPath(bell, IL.lin(-80, 0, 80, 0, [0xFF4A5A4A, 0xFF2A342A])); c.drawPath(bell, IL.S(INK, 6))
    for q in range(3):
        c.drawLine(-74, 50 + q * 50, 74, 50 + q * 50, IL.S(0xFF1A221A, 4))
    c.restore()
    c.restore()
    for x in (200,):                                         # farol de piedra
        c.drawRect(skia.Rect.MakeXYWH(x - 20, 1080, 40, 200), IL.P(0xFF7A7A78)); c.drawRect(skia.Rect.MakeXYWH(x - 60, 1000, 120, 90), IL.P(0xFF8A8A86))
        c.drawRect(skia.Rect.MakeXYWH(x - 60, 1000, 120, 90), IL.S(INK, 5)); glow(c, x, 1045, 60, VELA, 0.4)
    nevada(c, tl, n=100, vel=0.6)


s = toma(t_templo, "Un templo budista en la nieve: la gran campana del templo se balancea", grade=NIEVE, ambient="wind",
         cam=Cam(zoom=(1.08, 1.0), center=((0.47, 0.5), (0.47, 0.5)), ease="out"), fx_=fx(vignette=0.6))
s.draw(0, 3, templo_nieve, space="world_back")
s.sfx(0.05, "campana_templo", -26)


def sala_templo(c, tl, u=None, oscuro=0.2, vit=True, pelo=200, tenebrosa=0.0, look=(0.0, 0.0), x=470, y=1150, s_=1.0,
                velas_=True):
    """Interior del templo: madera oscura, columnas, velas y la vitrina de la muñeca sobre el altar."""
    c.drawRect(BIG, IL.lin(0, 0, 0, H, [0xFF140C08, 0xFF24160E]))
    for cx in (60, 880):
        c.drawRect(skia.Rect.MakeXYWH(cx - 40, 0, 80, 1500), IL.lin(cx - 40, 0, cx + 40, 0, [0xFF6A3A22, 0xFF2A160C]))
        c.drawRect(skia.Rect.MakeXYWH(cx - 40, 0, 80, 1500), IL.S(INK, 6))
    c.drawRect(skia.Rect.MakeLTRB(-700, 80, W + 700, 170), IL.P(MADERA)); c.drawRect(skia.Rect.MakeLTRB(-700, 80, W + 700, 170), IL.S(INK, 5))
    for q in range(8):
        c.drawCircle(160 + q * 110, 140, 14, IL.P(0xFFB8903A, 0.6))
    c.drawRect(skia.Rect.MakeLTRB(-700, y, W + 700, H + 700), IL.lin(0, y, 0, y + 600, [0xFF4A2E1C, 0xFF1A100A]))
    for q in range(8):
        c.drawLine(-200, y + 30 + q * q * 12, 1300, y + 30 + q * q * 12, IL.S(0xFF2A1A0E, 3, 0.6))
    if vit:
        vitrina(c, x, y, 420 * s_, 600 * s_, tl=tl,
                interior=lambda c_: okiku(c_, x, y - 10, 0.95 * s_, tl, pelo=pelo, tenebrosa=tenebrosa, look=look,
                                          grietas=0.6 * tenebrosa))
    if velas_:
        for vx in (x - 330 * s_, x + 330 * s_):
            vela(c, vx, y + 40, tl + vx, 0.9 * s_)
        incienso(c, x + 200 * s_, y + 60, tl, 0.7 * s_, a=0.3)
    if oscuro > 0:
        c.drawRect(BIG, IL.P(0xFF000000, oscuro))


s = toma(t_monjes, "Y los monjes vieron lo mismo: tres monjes de rostro serio miran la muñeca en su vitrina",
         grade=VELAS, ambient="incienso", cam=Cam(zoom=(1.0, 1.07), center=((0.47, 0.67), (0.47, 0.67)), ease="linear"),
         fx_=fx(vignette=0.78, flicker=0.08))
s.draw(0, 3, lambda c, tl, u: sala_templo(c, tl, pelo=200, x=470, y=1000, s_=0.8), space="world_back")
for i, (x, fc) in enumerate(((0.16, 1), (0.47, 0), (0.78, -1))):
    a_ = s.actor(f"monje{i}", x=x, y=0.93, size=0.95 if i != 1 else 0.9, facing=fc, espalda=(i == 1))
    a_.do(0, 3, "pose", name="neutral", extra=dict(ls=-60, le=-115, rs=60, re=115, mouth="flat", brow_tilt=0.6,
                                                   look_x=0.0, look_y=-0.4))
s.sfx(0.0, "campana_templo", -30)


def contador_dias(c, tl, u=None):
    c.drawRect(BIG, IL.lin(0, 0, 0, H, [0xFF1A100A, 0xFF0A0604]))
    glow(c, 470, 900, 600, VELA, 0.2)
    k = smooth(tl / 1.3)
    okiku(c, 470, 1350, 1.35, tl, pelo=170 + 80 * k)


s = toma(t_dias, "Contador de días: el cabello de la muñeca sigue más largo cada día — DÍA 1 / DÍA 40 / DÍA 90",
         grade=VELAS, cam=Cam(zoom=(1.0, 1.08), center=((0.44, 0.48), (0.44, 0.5)), ease="linear"), fx_=fx(vignette=0.8))
s.draw(0, 3, contador_dias, space="world_back")
for a, b, txt in ((0.0, 0.44, "DÍA 1"), (0.44, 0.88, "DÍA 40"), (0.88, 1.6, "DÍA 90")):
    titulo(s, a, b, txt, 0.12, size=120, col=ORO, fade_out=0.0, anim="none")
    s.sfx(a, "tick", -28)


# =================================================================== 8. HOY: 25 CM, CORTAN Y VUELVE A CRECER
t_hoy = v.at("Hoy su cabello")
t_regla = 44.66
t_humano = v.at("Dicen que es")
t_corte = v.at("Se lo cortan")
t_vuelve = 49.86


s = toma(t_hoy, "Hoy: la muñeca en su vitrina del templo, con el cabello hasta la cintura — texto HOY",
         grade=VELAS, ambient="incienso", cam=Cam(zoom=(1.15, 1.3), center=((0.44, 0.44), (0.44, 0.44)), ease="linear"),
         fx_=fx(vignette=0.78, flicker=0.08))
s.draw(0, 3, lambda c, tl, u: sala_templo(c, tl + 3, pelo=265, x=470, y=1150, s_=1.15), space="world_back")
titulo(s, 0.05, 1.5, "HOY", 0.12, size=130, col=ORO)


def regla_pelo(c, tl, u=None):
    """Regla de madera junto al cabello: 25 CM."""
    c.drawRect(BIG, IL.lin(0, 0, 0, H, [0xFF1E140C, 0xFF0E0806]))
    glow(c, 400, 900, 600, VELA, 0.2)
    okiku(c, 330, 1500, 2.0, tl, pelo=265)
    y0, y1 = 900, 1430                                       # de la cabeza a la cintura
    c.drawRect(skia.Rect.MakeXYWH(640, y0 - 40, 110, y1 - y0 + 80), IL.lin(640, 0, 750, 0, [0xFFE8D0A0, 0xFFC8A870]))
    c.drawRect(skia.Rect.MakeXYWH(640, y0 - 40, 110, y1 - y0 + 80), IL.S(INK, 5))
    k = smooth(tl / 0.8)
    for q in range(26):
        yy = y0 + (y1 - y0) * q / 25
        c.drawLine(640, yy, 640 + (46 if q % 5 == 0 else 24), yy, IL.S(INK, 3))
    c.drawLine(620, y0, 620, y0 + (y1 - y0) * k, IL.S(ORO, 6))
    for yy in (y0, y0 + (y1 - y0) * k):
        c.drawLine(600, yy, 640, yy, IL.S(ORO, 6))


s = toma(t_regla, "Una regla junto al cabello de la muñeca mide de la cabeza a la cintura — texto 25 CM", grade=VELAS,
         cam=Cam(zoom=(1.0, 1.06), center=((0.48, 0.5), (0.5, 0.5)), ease="linear"), fx_=fx(vignette=0.8))
s.draw(0, 3, regla_pelo, space="world_back")
titulo(s, 0.6, 1.62, "25 CM", 0.12, size=150, col=ORO)
s.sfx(0.2, "scratch", -29)


def lupa_pelo(c, tl, u=None):
    """Bajo una lupa, las hebras del cabello: parece cabello humano."""
    c.drawRect(BIG, IL.lin(0, 0, 0, H, [0xFF1A120C, 0xFF0A0604]))
    for q in range(40):
        x = 80 + q * 24 + math.sin(q) * 10
        p = skia.Path(); p.moveTo(x, -50); p.cubicTo(x + 30, 600, x - 30, 1200, x + 10 + math.sin(tl + q) * 8, 2000)
        c.drawPath(p, IL.S(0xFF0E0C10, 14)); c.drawPath(p, IL.S(0xFF3A3640, 2, 0.4))
    lx, ly = 470 + math.sin(tl * 1.2) * 60, 820
    c.save(); c.clipPath(skia.Path().addCircle(lx, ly, 230), doAntiAlias=True)
    c.drawCircle(lx, ly, 230, IL.P(0xFF2A1E18))
    for q in range(5):                                        # hebras gruesas con cutícula, vistas de cerca
        x = lx - 200 + q * 95
        c.drawRect(skia.Rect.MakeXYWH(x, ly - 260, 46, 520), IL.lin(x, 0, x + 46, 0, [0xFF2A2428, 0xFF0C0A0E, 0xFF3A3440]))
        for j in range(12):
            yy = ly - 240 + j * 44
            c.drawPath(skia.Path().addArc(skia.Rect.MakeXYWH(x, yy, 46, 26), 200, 140), IL.S(0xFF5A5460, 2.5, 0.6))
    c.restore()
    c.drawCircle(lx, ly, 230, IL.S(0xFF9A8A6A, 26)); c.drawCircle(lx, ly, 230, IL.S(INK, 6))
    c.drawLine(lx + 160, ly + 160, lx + 330, ly + 380, IL.S(0xFF5A3A22, 46)); c.drawLine(lx + 160, ly + 160, lx + 330, ly + 380, IL.S(INK, 6))
    p = IL.P(0xFFFFFFFF, 0.1)
    c.drawOval(skia.Rect.MakeXYWH(lx - 150, ly - 180, 120, 70), p)


s = toma(t_humano, "Bajo una lupa, las hebras del cabello: dicen que es cabello humano", grade=VELAS,
         cam=Cam(zoom=(1.0, 1.08), center=((0.46, 0.45), (0.46, 0.44)), ease="linear"), fx_=fx(vignette=0.8))
s.draw(0, 3, lupa_pelo, space="world_back")
s.sfx(0.1, "tension_fria", -30)


def tijeras_dib(c, x, y, s, abierta, ang=0):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    for sg in (-1, 1):
        c.save(); c.rotate(sg * abierta * 14)
        bl = skia.Path(); bl.moveTo(0, -6); bl.lineTo(-170, -2 * sg); bl.lineTo(0, 8); bl.close()
        c.drawPath(bl, IL.P(0xFFC8CCD4)); c.drawPath(bl, IL.S(INK, 4))
        c.drawOval(skia.Rect.MakeXYWH(20, -30 + sg * 24, 70, 44), IL.S(0xFF2A2A30, 14)); c.drawOval(skia.Rect.MakeXYWH(20, -30 + sg * 24, 70, 44), IL.S(INK, 4))
        c.restore()
    c.drawCircle(0, 0, 8, IL.P(0xFF6A6A70)); c.drawCircle(0, 0, 8, IL.S(INK, 3))
    c.restore()


def corte(c, tl, u=None):
    c.drawRect(BIG, IL.lin(0, 0, 0, H, [0xFF1E140C, 0xFF0E0806]))
    glow(c, 470, 900, 600, VELA, 0.2)
    cortado = tl > 0.75
    okiku(c, 400, 1560, 2.0, tl, pelo=120 if cortado else 265)
    ab = abs(math.sin(tl * 6)) if tl < 0.8 else 0.0
    tijeras_dib(c, 620, 1300, 1.2, ab, ang=-12)
    if cortado:                                              # el mechón cortado cae
        k = smooth((tl - 0.75) / 0.6)
        for q in range(6):
            p = skia.Path(); x = 520 + q * 14
            yy = 1360 + 340 * k
            p.moveTo(x, yy); p.cubicTo(x + 10, yy + 60, x - 10, yy + 120, x + 6, yy + 180)
            c.drawPath(p, IL.S(0xFF0C0A0E, 12))


s = toma(t_corte, "Un monje le corta el cabello con tijeras y el mechón cae", grade=VELAS,
         cam=Cam(zoom=(1.0, 1.06), center=((0.46, 0.5), (0.46, 0.5)), ease="linear"), fx_=fx(vignette=0.8))
s.draw(0, 3, corte, space="world_back")
mo = s.actor("monje1", x=0.95, y=1.05, size=1.6, facing=-1)
mo.do(0, 3, "pose", name="hold", extra=dict(mouth="flat", lid=0.5, look_x=0.6, look_y=0.6))
s.sfx(0.3, "tijeras", -27)


def recrece(c, tl, u=None):
    c.drawRect(BIG, IL.lin(0, 0, 0, H, [0xFF1E140C, 0xFF0E0806]))
    k = smooth(tl / 0.6)
    te = smooth((tl - 0.24) / 0.2)                          # 1 s final tenebrosa
    glow(c, 470, 1100, 600, VELA, 0.2 + 0.1 * te)
    okiku(c, 470, 1450, 1.7, tl, pelo=120 + 160 * k + 140 * te, tenebrosa=te, grietas=0.7 * te,
          look=(0.0, 0.3 * te))
    if te > 0:
        c.drawRect(BIG, IL.P(0xFF000000, 0.15 * te))


s = toma(t_vuelve, "Y VUELVE A CRECER: en cámara rápida el cabello crece de nuevo; el último segundo la muñeca se ve "
                   "TENEBROSA", grade=VELAS, cam=Cam(zoom=(1.0, 1.22), center=((0.44, 0.44), (0.44, 0.42)), ease="in"),
         fx_=fx(vignette=0.85, flicker=0.12))
s.draw(0, 3, recrece, space="world_back")
s.sfx(0.0, "whoosh_rev", -28)
s.sfx(0.24, "stinger", -24)


# =================================================================== 9. LOS DIENTES
t_quienes = v.at("Y hay quienes")
t_boca = 52.78
t_silencio = 54.60
t_dientes = 56.30


def visitas(c, tl, u=None):
    sala_templo(c, tl + 7, pelo=265, x=640, y=1100, s_=0.75, oscuro=0.1)


s = toma(t_quienes, "Visitantes del templo se susurran algo frente a la vitrina", grade=VELAS, ambient="incienso",
         cam=Cam(zoom=(1.08, 1.0), center=((0.45, 0.56), (0.46, 0.56)), ease="out"), fx_=fx(vignette=0.75, flicker=0.08))
s.draw(0, 3, visitas, space="world_back")
a_ = s.actor("visitante", x=0.16, y=0.74, size=0.86, facing=1)
a_.do(0, 3, "pose", name="escuchar", extra=dict(look_x=-0.9, fear=0.4))
b_ = s.actor("madre", x=0.34, y=0.74, size=0.82, facing=-1, hair="moño:#3A2A22", garment="parka:6A4A5A",
             body_color=0xFF6A4A5A)
b_.do(0, 3, "talk", gesture=0.4)
b_.do(0, 3, "look", x=-0.4, y=0.0)
s.sfx(0.0, "whisper", -29)


def boca_zoom(c, tl, u=None, zmax=2.2, tenebrosa=0.0, dientes=0.0):
    c.drawRect(BIG, IL.lin(0, 0, 0, H, [0xFF140C08, 0xFF0A0604]))
    k = smooth(tl / 1.8)
    z = 1.0 + (zmax - 1.0) * k
    fx_, fy_ = 470, 900 + 40 * 2.6                           # la boca
    c.save(); c.translate(470, 800); c.scale(z, z); c.translate(-fx_, -fy_)
    glow(c, 470, 1300, 500, VELA, 0.3)
    okiku(c, 470, 1680, 2.6, tl, pelo=265, tenebrosa=tenebrosa, luz_abajo=0.8, boca=0.4,
          dientes=dientes, grietas=0.6 * tenebrosa)
    c.restore()


s = toma(t_boca, "Si te acercas: zoom lento hacia la boca entreabierta de la muñeca, con luz de vela desde abajo",
         grade=VELAS, cam=Cam(zoom=(1.0, 1.0)), fx_=fx(vignette=0.85, flicker=0.1))
s.draw(0, 3, lambda c, tl, u: boca_zoom(c, tl, zmax=1.9), space="world_back")
s.sfx(0.0, "heartbeat", -29)


s = toma(t_silencio, "Zoom extremo a la boca: dentro, en la sombra, pequeños dientes blancos. Silencio total",
         grade=VELAS, cam=Cam(zoom=(1.0, 1.0)), fx_=fx(vignette=0.9, flicker=0.12))
s.draw(0, 3, lambda c, tl, u: boca_zoom(c, tl + 1.8, zmax=4.6, tenebrosa=1.0, dientes=smooth((tl - 0.3) / 0.8)),
       space="world_back")


def cara_tenebrosa(c, tl, u=None):
    c.drawRect(BIG, IL.P(0xFF080504))
    glow(c, 470, 1250, 520, VELA, 0.3)
    humo(c, 200, 1500, tl, a=0.3, w=1.2)
    humo(c, 780, 1500, tl + 2, a=0.3, w=1.2)
    okiku(c, 470, 1720, 2.6, tl, pelo=420, tenebrosa=1.0, grietas=1.0, dientes=1.0, boca=0.5,
          look=(math.sin(tl * 0.8) * 0.5, 0.4))


s = toma(t_dientes, "La muñeca TENEBROSA de frente: ojos negros brillantes, pelo hasta el suelo, humo de incienso — "
                    "texto SUS DIENTES TAMBIÉN CRECEN", grade=VELAS, ambient="incienso",
         cam=Cam(zoom=(1.2, 1.32), center=((0.44, 0.56), (0.44, 0.56)), ease="linear"), fx_=fx(vignette=0.88, flicker=0.12))
s.draw(0, 3, cara_tenebrosa, space="world_back")
titulo(s, 0.1, 1.96, "SUS DIENTES", 0.11, size=118, col=ROJO_TXT)
titulo(s, 0.25, 1.96, "TAMBIÉN CRECEN", 0.19, size=104)
s.sfx(0.0, "golpe_grave", -20)


# =================================================================== 10. TEORÍA / EL TEMPLO LA CUIDA
t_esc = v.at("Los escépticos")
t_desliza = 60.52
t_lupa = 62.18
t_cuida = v.at("Pero el templo la")
t_ahi = v.at("Como si Kikuko")


def teoria(s, t1=3.0):
    """Etiqueta TEORÍA arriba a la izquierda (beige: el rojo queda para el kimono)."""
    def fn(c, tl, u=None):
        k = min(1.0, tl / 0.12)
        c.save(); c.translate(40, 70); c.scale(0.8 + 0.2 * k, 0.8 + 0.2 * k)
        c.drawRoundRect(skia.Rect.MakeXYWH(0, 0, 250, 78), 14, 14, IL.P(BEIGE, 0.95 * k))
        c.drawRoundRect(skia.Rect.MakeXYWH(0, 0, 250, 78), 14, 14, IL.S(0xFF000000, 5, k))
        f = font(FONT_ANTON, 58)
        c.drawString("TEORÍA", 125 - f.measureText("TEORÍA") / 2, 60, f, IL.P(0xFF1A1208, k))
        c.restore()
    s.draw(0, t1, fn, space="top")


def diagrama(c, tl, u=None, k_sale=0.0, zoom=1.0, rotulos=True):
    """Corte transversal estilizado de la cabeza de la muñeca: cabello enrollado por dentro que se desliza afuera."""
    c.drawRect(BIG, IL.P(0xFFE8DCC0))
    for q in range(0, 1300, 60):                              # papel cuadriculado
        c.drawLine(q - 100, -100, q - 100, 2100, IL.S(0xFFC8B890, 2, 0.6))
    for q in range(0, 2100, 60):
        c.drawLine(-100, q, 1200, q, IL.S(0xFFC8B890, 2, 0.6))
    cx, cy, R = 470, 820, 300
    c.save(); c.translate(cx, cy); c.scale(zoom, zoom); c.translate(-cx, -cy)
    c.drawCircle(cx, cy, R, IL.P(0xFFF6F2EA)); c.drawCircle(cx, cy, R - 40, IL.P(0xFFD8CCB4))
    c.drawCircle(cx, cy, R, IL.S(INK, 8)); c.drawCircle(cx, cy, R - 40, IL.S(INK, 4))
    sp = skia.Path()                                          # rollo de cabello en espiral
    n = 140
    for q in range(n):
        a = q * 0.22 - tl * 1.4 * k_sale
        r = 30 + q * 1.4
        x, y = cx + math.cos(a) * r, cy + 20 + math.sin(a) * r * 0.8
        sp.moveTo(x, y) if q == 0 else sp.lineTo(x, y)
    c.drawPath(sp, IL.S(0xFF0C0A0E, 9))
    L = 140 + 360 * k_sale                                    # el pelo sale por un orificio
    for q in range(4):
        p = skia.Path(); p.moveTo(cx + 150 + q * 8, cy - 150); p.quadTo(cx + 260 + q * 10, cy - 120, cx + 300 + q * 10, cy - 40)
        p.lineTo(cx + 300 + q * 10, cy - 40 + L)
        c.drawPath(p, IL.S(0xFF0C0A0E, 8))
    for q in range(3):                                         # flechas
        yy = cy - 120 + q * 110 + (tl * 120 * k_sale) % 110
        ar = skia.Path(); ar.moveTo(cx + 380, yy); ar.lineTo(cx + 380, yy + 60); ar.moveTo(cx + 360, yy + 40); ar.lineTo(cx + 380, yy + 64); ar.lineTo(cx + 400, yy + 40)
        c.drawPath(ar, IL.S(0xFF8A5A2A, 6))
    c.restore()
    f = font(FONT_ANTON, 56)
    for txt, x, y in ((("CABEZA DE PORCELANA", 160, 1260), ("CABELLO ENROLLADO", 200, 1340)) if rotulos else ()):
        c.drawString(txt, x, y, f, IL.P(0xFF3A2A1A))


s = toma(t_esc, "TEORÍA: diagrama del corte transversal de la cabeza de la muñeca, con el cabello enrollado por dentro",
         grade=CASA, cam=Cam(zoom=(1.0, 1.06), center=((0.46, 0.46), (0.46, 0.45)), ease="linear"), fx_=fx(vignette=0.5))
s.draw(0, 3, lambda c, tl, u: diagrama(c, tl, k_sale=0.0), space="world_back")
teoria(s)
s.sfx(0.0, "papel", -28)


s = toma(t_desliza, "TEORÍA: el cabello enrollado se desliza hacia afuera por la cabeza (flechas)", grade=CASA,
         cam=Cam(zoom=(1.25, 1.4), center=((0.6, 0.42), (0.62, 0.44)), ease="linear"), fx_=fx(vignette=0.5))
s.draw(0, 3, lambda c, tl, u: diagrama(c, tl + 1, k_sale=smooth(tl / 1.5), rotulos=False), space="world_back")
teoria(s)
s.sfx(0.1, "scratch", -29)


def nuca_lupa(c, tl, u=None):
    """La nuca de la muñeca vista de cerca: el cabello sale de pequeños orificios en la porcelana."""
    c.drawRect(BIG, IL.lin(0, 0, 0, H, [0xFF1E140C, 0xFF0E0806]))
    glow(c, 470, 800, 600, VELA, 0.2)
    c.drawCircle(470, 820, 380, IL.P(PORCELANA)); c.drawCircle(470, 820, 380, IL.S(INK, 8))
    for q in range(60):
        a = q * 2.4
        rr = 40 + (q * 37) % 300
        x, y = 470 + math.cos(a) * rr, 820 + math.sin(a) * rr * 0.9
        c.drawCircle(x, y, 7, IL.P(0xFF3A3034))
        L = 30 + 60 * smooth(tl / 1.2) * ((q % 3) / 2 + 0.3)
        c.drawLine(x, y, x + 6, y + L, IL.S(0xFF0C0A0E, 5))


s = toma(t_lupa, "TEORÍA: la nuca de porcelana de cerca, el cabello sale de pequeños orificios", grade=VELAS,
         cam=Cam(zoom=(1.0, 1.12), center=((0.44, 0.42), (0.44, 0.43)), ease="in"), fx_=fx(vignette=0.8))
s.draw(0, 3, nuca_lupa, space="world_back")
teoria(s)
s.sfx(0.0, "tension_fria", -30)


s = toma(t_cuida, "El templo la sigue cuidando: un monje enciende incienso frente a la vitrina y hace una reverencia",
         grade=VELAS, ambient="incienso", cam=Cam(zoom=(1.0, 1.08), center=((0.5, 0.54), (0.5, 0.54)), ease="linear"),
         fx_=fx(vignette=0.78, flicker=0.08))
s.draw(0, 3, lambda c, tl, u: sala_templo(c, tl + 11, pelo=265, x=700, y=1100, s_=0.8), space="world_back")
mo = s.actor("monje2", x=0.32, y=0.74, size=0.9, facing=1)
mo.do(0, 0.9, "pose", name="hold", extra=dict(mouth="flat", lid=0.6))
mo.do(0.9, 3, "pose", name="neutral", fade=0.3, extra=dict(ls=-60, le=-115, rs=60, re=115, lean=24, head_tilt=10, lid=0.9))
s.sfx(0.1, "fosforo", -28)
s.sfx(0.4, "incienso", -28)


def ahi(c, tl, u=None):
    sala_templo(c, tl + 14, pelo=265, x=470, y=1150, s_=1.0, oscuro=0.15)
    a = smooth(tl / 0.5) * (1 - smooth((tl - 1.6) / 0.5))
    nina_espiritu(c, 210, 1170, 0.9, 0.7 * a, tl)


s = toma(t_ahi, "Como si Kikuko todavía estuviera ahí: la silueta tenue de la niña aparece un instante junto a la vitrina",
         grade=VELAS, ambient="incienso", cam=Cam(zoom=(1.05, 1.12), center=((0.42, 0.5), (0.42, 0.5)), ease="linear"),
         fx_=fx(vignette=0.8, flicker=0.08))
s.draw(0, 3, ahi, space="world_back")
s.sfx(0.2, "susurro_nina", -28)


# =================================================================== 11. PROHIBIDO FOTOGRAFIARLA
t_aunque = v.at("Pero aunque")
t_prohib = v.at("Está prohibido")
t_icono = 71.38


def camara(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.drawRoundRect(skia.Rect.MakeXYWH(-70, -46, 140, 92), 14, 14, IL.P(0xFF2A2A30)); c.drawRoundRect(skia.Rect.MakeXYWH(-70, -46, 140, 92), 14, 14, IL.S(INK, 5))
    c.drawRect(skia.Rect.MakeXYWH(-30, -62, 50, 18), IL.P(0xFF3A3A40)); c.drawRect(skia.Rect.MakeXYWH(-30, -62, 50, 18), IL.S(INK, 4))
    c.drawCircle(0, 0, 32, IL.P(0xFF101014)); c.drawCircle(0, 0, 32, IL.S(0xFF8A8A90, 6)); c.drawCircle(-8, -8, 8, IL.P(0xFFFFFFFF, 0.5))
    c.restore()


s = toma(t_aunque, "Un visitante levanta su cámara frente a la vitrina", grade=VELAS, ambient="incienso",
         cam=Cam(zoom=(1.0, 1.1), center=((0.46, 0.55), (0.48, 0.55)), ease="linear"), fx_=fx(vignette=0.75, flicker=0.08))
s.draw(0, 3, lambda c, tl, u: sala_templo(c, tl + 17, pelo=265, x=720, y=1100, s_=0.78), space="world_back")
vi = s.actor("visitante", x=0.26, y=0.74, size=0.9, facing=1)
vi.do(0, 3, "pose", name="linterna", extra=dict(fear=0.0, mouth="flat", look_x=0.9))
s.draw(0, 3, lambda c, tl, u: camara(c, 420, 1000 - 40 * smooth(tl / 0.6), 0.9), space="world")
s.sfx(0.6, "click", -28)


s = toma(t_prohib, "Un monje levanta la mano y niega con la cabeza: está prohibido", grade=VELAS, ambient="incienso",
         cam=Cam(zoom=(1.25, 1.35), center=((0.5, 0.52), (0.5, 0.52)), ease="linear"), fx_=fx(vignette=0.78, flicker=0.08))
s.draw(0, 3, lambda c, tl, u: sala_templo(c, tl + 20, pelo=265, x=900, y=1100, s_=0.75, oscuro=0.2), space="world_back")
mo = s.actor("monje0", x=0.5, y=0.74, size=0.95, facing=0)
mo.do(0, 3, "pose", name="wave", extra=dict(mouth="flat", brow=-0.2, brow_tilt=-0.4, rs=110, re=10))
mo.do(0.2, 1.2, "look", x=0.5, y=0.0)
mo.do(0.2, 1.2, "shake", amp=7)
s.sfx(0.3, "creak", -30)


def icono(c, tl, u=None):
    c.drawRect(BIG, IL.P(0xFF0E0806))
    k = smooth(tl / 0.25)
    glow(c, 470, 760, 400, 0xFFFF2A38, 0.15 * k)
    camara(c, 470, 760, 3.0)
    c.drawCircle(470, 760, 330, IL.S(0xFFFF2A38, 40, k))
    c.drawLine(470 - 233 * k, 760 - 233 * k, 470 + 233 * k, 760 + 233 * k, IL.S(0xFFFF2A38, 40))


s = toma(t_icono, "Ícono de cámara tachado en rojo — texto PROHIBIDO FOTOGRAFIARLA", grade=VELAS,
         cam=Cam(zoom=(1.0, 1.06), center=((0.44, 0.42), (0.44, 0.42)), ease="linear"), fx_=fx(vignette=0.7))
s.draw(0, 3, icono, space="world_back")
titulo(s, 0.15, 1.4, "PROHIBIDO", 0.11, size=130, col=ROJO_TXT)
titulo(s, 0.3, 1.4, "FOTOGRAFIARLA", 0.19, size=104)
s.sfx(0.0, "golpe_grave", -22)


# =================================================================== 12. CIERRE
t_verla = 72.68
t_negro = 74.10


def pasillo(c, tl, u=None):
    """Pasillo oscuro del templo hacia la vitrina; zoom lento; la muñeca gira la cabeza hacia la cámara y la vela se
    apaga."""
    k = smooth(tl / 1.4)
    z = 1.0 + 0.9 * k
    c.save(); c.translate(470, 900); c.scale(z, z); c.translate(-470, -900)
    c.drawRect(BIG, IL.P(0xFF0A0604))
    vx, vy = 470, 900
    for q in range(7):                                        # columnas que se alejan
        f = 1.0 / (1 + q * 0.55)
        for sg in (-1, 1):
            x = vx + sg * 640 * f
            c.drawRect(skia.Rect.MakeXYWH(x - 40 * f, vy - 900 * f, 80 * f, 1500 * f), IL.P(IL.mix(0xFF4A2A18, 0xFF0A0604, q / 7)))
            c.drawRect(skia.Rect.MakeXYWH(x - 40 * f, vy - 900 * f, 80 * f, 1500 * f), IL.S(INK, 4 * f))
    fl = skia.Path(); fl.moveTo(vx - 640, vy + 600); fl.lineTo(vx + 640, vy + 600); fl.lineTo(vx + 60, vy + 70); fl.lineTo(vx - 60, vy + 70); fl.close()
    c.drawPath(fl, IL.lin(0, vy + 70, 0, vy + 600, [0xFF1A100A, 0xFF3A2414]))
    for q in range(8):
        yy = vy + 70 + (530) * (q / 8) ** 2
        c.drawLine(vx - 640, yy, vx + 640, yy, IL.S(0xFF1A100A, 3))
    luz = 1 - clamp((tl - 1.15) / 0.1)
    glow(c, vx, vy - 20, 200, VELA, 0.3 * luz)
    yaw = 0.9 * (1 - smooth((tl - 0.2) / 1.0))
    vitrina(c, vx, vy + 70, 170, 230, tl=tl,
            interior=lambda c_: okiku(c_, vx, vy + 60, 0.4, tl, pelo=420, tenebrosa=1.0, grietas=1.0,
                                      yaw=-yaw, look=(-yaw, 0.3)))
    vela(c, vx - 130, vy + 90, tl, 0.3, k=luz)
    c.restore()
    if luz < 1:
        c.drawRect(BIG, IL.P(0xFF000000, 0.92 * (1 - luz)))


s = toma(t_verla, "Cierre: pasillo oscuro del templo hacia la vitrina; zoom lento; la muñeca TENEBROSA gira la cabeza "
                  "hacia la cámara y la vela se apaga", grade=VELAS, cam=Cam(zoom=(1.0, 1.0)),
         fx_=fx(vignette=0.88, flicker=0.1))
s.draw(0, 3, pasillo, space="world_back")
s.sfx(0.2, "creak", -28)
s.sfx(1.2, "vela_apagar", -26)

s = toma(t_negro, "Negro — texto ¿TE ATREVERÍAS A VERLA?", bg=0xFF000000, cam=Cam(zoom=(1.0, 1.04)),
         fx_=fx(vignette=0.0, grain=0.05))
titulo(s, 0.0, 3.0, "¿TE ATREVERÍAS", 0.36, size=130)
titulo(s, 0.1, 3.0, "A VERLA?", 0.46, size=170, col=ROJO_TXT)
s.sfx(0.0, "golpe_grave", -18)


# ===================================================================
def escribir_tomas(path):
    v._finalize()
    rows = []
    for i, s_ in enumerate(v.shots):
        rows.append(f"{i + 1:02d}  {s_.start:6.2f} - {s_.end:6.2f} s  ({s_.end - s_.start:4.2f} s)  "
                    f"{TOMAS.get(s_.start, '')}")
    with open(path, "w", encoding="utf-8") as f:
        f.write("LA MUÑECA OKIKU — Horror2D · lista de tomas\n")
        f.write(f"Duración: {v.duration:.2f} s · {len(v.shots)} tomas · 1080x1920 · 30 fps · sin música\n\n")
        f.write("\n".join(rows) + "\n")
    return path


T_PRUEBA = 8.86

if __name__ == "__main__":
    if "--still" in sys.argv:
        t = float(sys.argv[sys.argv.index("--still") + 1])
        print(v.still(t, os.path.join(HERE, f"still_{t:.2f}.png")))
    elif "--hook" in sys.argv:
        print(v.render("hook_prueba.mp4", preview_sec=T_PRUEBA))
    elif "--shots" in sys.argv:
        print(open(escribir_tomas(os.path.join(HERE, "tomas.txt"))).read())
    else:
        v.render("final.mp4")
        print(v.write_srt("final.srt"))
        print(escribir_tomas(os.path.join(HERE, "tomas.txt")))
