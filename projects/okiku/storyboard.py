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
