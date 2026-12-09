"""
"El Paso Dyatlov" (Montes Urales, Rusia, 1959) — Horror2D. Terror helado, misterio, tensión. Nada gráfico.
Audio: narracion_limpia.mp3 (silencios > 0.4 s recortados a 0.3 s) + 1 s de cola. SIN música.

  python3 projects/dyatlov/storyboard.py --hook        -> hook_prueba.mp4
  python3 projects/dyatlov/storyboard.py               -> final.mp4 + final.srt + tomas.txt
  python3 projects/dyatlov/storyboard.py --still 3.0   -> cuadro de prueba

Reglas: víctimas sólo como siluetas negras recostadas, sin rostro ni detalles, lejos, máx. 2 s. Heridas NUNCA:
sólo radiografías estilizadas y expedientes. Las dos mujeres del grupo sin vello facial. Paleta helada (blancos,
azules, negro, gris de tormenta); cálido sólo en linternas, fogatas y luces naranjas del cielo.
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
ROJO = 0xFFE0302A
HIELO = 0xFF9FD8FF
BLANCO = 0xFFF2F4F8
NARANJA = 0xFFFF8A2A          # cálido sólo en linternas, fogatas y luces del cielo
LINTERNA = 0xFFFFD27A
CX = 0.44                     # centro horizontal de textos (libre el 15% derecho)
BIG = skia.Rect.MakeLTRB(-700, -700, W + 700, H + 700)
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
SERIF_I = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

v = Video(HERE, audio="narracion_limpia.mp3", lang="es", tail=1.0,
          sub_style=dict(font=FONT_ANTON, size=84, y=0.60, x=CX, maxw=0.72, upper=True, stroke=0.24,
                         color=BLANCO, max_words=3, max_chars=20,
                         keywords={"congelados": HIELO, "congelados.": HIELO, "descalzos": ROJO, "descalzos.": ROJO,
                                   "inexplicable": ROJO, "inexplicable,": ROJO, "radiación": ROJO,
                                   "radiación.": ROJO, "yeti": HIELO, "yeti,": HIELO, "diez": ROJO, "diez.": ROJO,
                                   "nadie": HIELO},
                         phrases=[("Montaña Muerta", ROJO), ("desde adentro", ROJO)]))
# SFX en dB (relativos al master; la voz queda en ~-14 LUFS): -26..-30 normal, impactos máx. -18. Sin música.
v.mix_opts = dict(sfx_db=True, amb_db=-31.0, default_db=-28.0, max_db=-18.0)
v.default_fx = dict(grain=0.08, vignette=0.6, fog=0.0)

FRIO = dict(sat=0.8, contrast=1.12, warm=-0.06, bright=-0.02)
NOCHE = dict(sat=0.78, contrast=1.16, warm=-0.1, bright=-0.05)
INTERIOR = dict(sat=0.85, contrast=1.12, warm=0.0, bright=-0.02)


def fx(**kw):
    d = dict(v.default_fx)
    d.update(kw)
    return d


def titulo(s, t0, t1, txt, y, size=112, colors=None, anim="slam", sfx=None, col=BLANCO, fade_out=0.12):
    return s.text(t0, t1, txt, x=CX, y=y, size=size, color=col, stroke=0xFF000000, anim=anim, font=FONT_ANTON,
                  colors=colors, maxw=0.8, stroke_w=0.2, sfx=sfx, fade_in=0.0, fade_out=fade_out, space="top")


def font(path, size):
    return skia.Font(typeface(path), size)


def fondo(c, cols, pos=None, y0=0, y1=H):
    c.drawRect(BIG, IL.lin(0, y0, 0, y1, cols, pos))


def glow(c, x, y, r, col, a=0.6, b=None):
    p = IL.P(col, a)
    IL.blur(p, b or r * 0.5)
    c.drawCircle(x, y, r, p)


# =================================================================== paisajes (base del canal)
def cielo_nublado(c, tl, top=0xFF070B12, mid=0xFF1C2838, bot=0xFF4A5A6E, y1=1250):
    IL.sky(c, top, mid, bot, y1=y1, mid_pos=0.55)
    r = np.random.default_rng(12)
    for k in range(14):        # nubes bajas que se deslizan
        p = IL.P(0xFF2E3C50 if k % 2 else 0xFF3A4A60, 0.55)
        IL.blur(p, 40)
        x = (r.uniform(-400, 1400) + tl * (12 + 8 * (k % 3))) % 1900 - 400
        c.drawOval(skia.Rect.MakeXYWH(x, r.uniform(80, 760), r.uniform(380, 720), r.uniform(90, 200)), p)


def pino(c, x, y, h, col=0xFF0E151E, a=1.0):
    w = h * 0.34
    pth = skia.Path()
    pth.moveTo(x, y - h)
    for k in range(4):
        yy = y - h + h * (k + 1) * 0.24
        ww = w * (0.35 + 0.22 * (k + 1))
        pth.lineTo(x + ww, yy); pth.lineTo(x + ww * 0.45, yy)
    pth.lineTo(x + w * 0.12, y); pth.lineTo(x - w * 0.12, y)
    for k in range(3, -1, -1):
        yy = y - h + h * (k + 1) * 0.24
        ww = w * (0.35 + 0.22 * (k + 1))
        pth.lineTo(x - ww * 0.45, yy); pth.lineTo(x - ww, yy)
    pth.close()
    c.drawPath(pth, IL.P(col, a))


def montes(c, tl, par=0.0, base=1150, seed=1, snow=True, near_col=0xFF151D28):
    """Montañas de Bergen: tres capas grises azuladas con parallax y bancos de niebla."""
    capas = ((seed, base - 160, 300, 0xFF56667C, 0xFF3E4C60, 0.15),
             (seed + 1, base - 40, 260, 0xFF34425A, 0xFF222C3C, 0.45),
             (seed + 2, base + 120, 200, near_col, 0xFF0A0E14, 1.0))
    for i, (sd, b, amp, ct, cb, f) in enumerate(capas):
        c.save(); c.translate(-par * f, 0)
        p = IL.ridge(sd, -700, 1900, b, amp, n=10, rough=0.5, peaks=[(0.3, 1.1, 0.14), (0.7, 1.25, 0.12)])
        IL.mountain(c, p, b + 1400, ct, cb, snow=(b - amp * 0.55) if (snow and i < 2) else None,
                    snow_col=0xFFC9D3DE, snow_shade=0xFF8A9AAE, shade=0.35, seed=sd)
        c.restore()
        IL.fog(c, b + 30, 90, 0xFF8494A8, 0.28 if i < 2 else 0.18)


def rocas(c, seed, y, n=10, x0=-200, x1=1300, s=1.0, col=0xFF3A424C):
    r = np.random.default_rng(seed)
    for k in range(n):
        IL.stone(c, r.uniform(x0, x1), y + r.uniform(-30, 40), r.uniform(60, 150) * s, r.uniform(40, 90) * s,
                 seed=seed * 10 + k, col=col, dark=0xFF141A20, hi=0xFF66717E, outline=0xFF07090C)


def suelo_valle(c, y=1350, col=0xFF1E262E):
    c.drawRect(skia.Rect.MakeLTRB(-700, y, W + 700, H + 700), IL.lin(0, y, 0, y + 600, [col, 0xFF080B0F]))
    r = np.random.default_rng(4)
    for k in range(160):        # matas de brezo y hierba seca (gris frío)
        x, yy = r.uniform(-300, 1400), r.uniform(y + 10, y + 700)
        c.drawLine(x, yy, x + r.uniform(-8, 8), yy - r.uniform(10, 30), IL.S(0xFF4A5560, 2, 0.6))




# =================================================================== lista de tomas (se exporta a tomas.txt)
TOMAS = {}


def toma(t0, desc, bg=0xFF03050A, cam=None, transition="cut", grade=None, ambient=None, fx_=None):
    TOMAS[t0] = desc
    return v.shot(t0, bg, cam or Cam(), transition=transition, grade=grade or NOCHE, ambient=ambient,
                  fx=fx_ if fx_ is not None else fx())


# =================================================================== Urales: cielo, montes, nieve, bosque
def cielo_tormenta(c, tl, par=0.0, top=0xFF02040A, mid=0xFF0B1320, bot=0xFF273750, y1=1250, n=16, seed=5):
    IL.sky(c, top, mid, bot, y1=y1, mid_pos=0.55)
    r = np.random.default_rng(seed)
    for k in range(n):        # nubes de tormenta que corren con el viento
        p = IL.P(IL.mix(top, bot, 0.35 + 0.25 * (k % 3) / 2), 0.62)
        IL.blur(p, 46)
        x = (r.uniform(-400, 1400) - par * 0.1 + tl * (40 + 18 * (k % 3))) % 1900 - 400
        c.drawOval(skia.Rect.MakeXYWH(x, r.uniform(-80, y1 - 520), r.uniform(420, 820), r.uniform(100, 230)), p)


def cielo_gris(c, tl, par=0.0):
    """Día de invierno cubierto: gris de tormenta claro."""
    cielo_tormenta(c, tl, par, top=0xFF3C4858, mid=0xFF6E7C8E, bot=0xFFB4C0CE, y1=1150, n=12, seed=8)


def urales(c, tl, par=0.0, base=1050, seed=3, noche=True, k_luz=1.0):
    """Montes Urales: lomas redondeadas y nevadas, tres capas con parallax."""
    if noche:
        cols = ((0xFF4A5A72, 0xFF2A3448), (0xFF3A4860, 0xFF1A2230), (0xFF5A6C86, 0xFF243044))
        sn = (0xFF8C9CB4, 0xFF5E6E88)
    else:
        cols = ((0xFFA8B4C4, 0xFF8090A4), (0xFFC4CED8, 0xFF8E9CAE), (0xFFDCE4EC, 0xFF9AAABC))
        sn = (0xFFF0F4F8, 0xFFB4C2D2)
    for i, (b, amp, f) in enumerate(((base - 150, 260, 0.15), (base - 30, 220, 0.4), (base + 110, 170, 0.8))):
        c.save(); c.translate(-par * f, 0)
        p = IL.ridge(seed + i, -700, 1900, b, amp, n=8, rough=0.25, peaks=[(0.35, 1.0, 0.22), (0.75, 0.9, 0.2)])
        IL.mountain(c, p, b + 1500, cols[i][0], cols[i][1], snow=b - amp * 0.35, snow_col=sn[0], snow_shade=sn[1],
                    shade=0.22, seed=seed + i)
        c.restore()
        IL.fog(c, b + 40, 90, 0xFF8494A8 if not noche else 0xFF2A3850, 0.3 if noche else 0.4)


def nieve_suelo(c, y=1250, noche=True, tilt=0.0, sastrugi=True, seed=2, par=0.0):
    """Campo de nieve con surcos de viento (sastrugi)."""
    top, bot = (0xFF5E7090, 0xFF1A2436) if noche else (0xFFE4EAF0, 0xFFA4B2C4)
    pth = skia.Path(); pth.moveTo(-700, y - tilt * 700); pth.lineTo(W + 700, y + tilt * (W + 700))
    pth.lineTo(W + 700, H + 700); pth.lineTo(-700, H + 700); pth.close()
    c.drawPath(pth, IL.lin(0, y, 0, y + 700, [top, bot]))
    if sastrugi:
        r = np.random.default_rng(seed)
        for k in range(46):
            x0 = (r.uniform(-500, 1500) - par) % 2000 - 500
            yy = y + tilt * x0 + r.uniform(10, 700) ** 1.0
            L = r.uniform(80, 260)
            q = skia.Path(); q.moveTo(x0, yy); q.quadTo(x0 + L / 2, yy - 10, x0 + L, yy + tilt * L)
            c.drawPath(q, IL.S(0xFFFFFFFF if not noche else 0xFF9AAAC4, 3, 0.35))
            c.drawPath(q, IL.S(0xFF22304A if noche else 0xFF8C9AB0, 2, 0.25))


def pino_nevado(c, x, y, h, col=0xFF0C141C, snow=0xFFD4DEEA, a=1.0, sn=1.0):
    """Pino con nieve en cada piso de ramas."""
    w = h * 0.36
    c.drawRect(skia.Rect.MakeXYWH(x - h * 0.025, y - h * 0.12, h * 0.05, h * 0.12), IL.P(0xFF1A140F, a))
    for k in range(5):
        yt = y - h + h * k * 0.17
        yb = yt + h * 0.32
        ww = w * (0.38 + 0.16 * k)
        t = skia.Path(); t.moveTo(x, yt); t.lineTo(x + ww, yb); t.quadTo(x, yb - h * 0.04, x - ww, yb); t.close()
        c.drawPath(t, IL.P(col, a))
        if sn > 0:
            s_ = skia.Path(); s_.moveTo(x, yt); s_.lineTo(x + ww * 0.7, yt + (yb - yt) * 0.72)
            s_.quadTo(x + ww * 0.3, yt + (yb - yt) * 0.62, x, yt + (yb - yt) * 0.7)
            s_.quadTo(x - ww * 0.4, yt + (yb - yt) * 0.6, x - ww * 0.75, yt + (yb - yt) * 0.74); s_.close()
            c.drawPath(s_, IL.P(snow, a * sn))


def bosque(c, y, x0=-300, x1=1400, h=260, seed=6, col=0xFF0C141C, snow=0xFFC4D0DE, a=1.0, dens=1.0, sn=1.0):
    r = np.random.default_rng(seed)
    n = int((x1 - x0) / 46 * dens)
    xs = sorted(r.uniform(x0, x1, n))
    for x in xs:
        pino_nevado(c, x, y + r.uniform(-14, 14), h * r.uniform(0.7, 1.25), col, snow, a, sn)


def vaho(c, tl, x, y, d=1, k=1.0, seed=0):
    """Vaho de respiración: nubecitas blancas que salen y se disipan."""
    for j in range(3):
        u = (tl * 0.9 + j / 3 + seed * 0.37) % 1.0
        p = IL.P(0xFFEAF2FA, 0.4 * k * math.sin(math.pi * u))
        IL.blur(p, 8 + 16 * u)
        c.drawCircle(x + d * (14 + 70 * u), y - 30 * u, 10 + 26 * u, p)


# =================================================================== la tienda
def tienda(c, x, y, s=1.0, rasgada=0.0, tl=0.0, nieve=0.0, luz=0.0, rot=0.0):
    """Tienda soviética de lona (larga, a dos aguas) en perspectiva. rasgada: cortes en el costado (0..1);
    nieve: semienterrada (0..1); luz: linterna encendida adentro."""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    BX, BY = 380, -80                       # fondo de la tienda
    lona, lona_d, lona_l = 0xFF6E7468, 0xFF41463F, 0xFF8C9284
    lado = skia.Path(); lado.moveTo(0, -180); lado.lineTo(BX, -180 + BY); lado.lineTo(BX + 130, BY)
    lado.lineTo(130, 0); lado.close()
    c.drawPath(lado, IL.lin(0, -180, 60, 0, [lona_l, lona, lona_d]))
    for k in range(1, 5):                   # costuras
        q = k / 5
        c.drawLine(BX * q, -180 + BY * q, 130 + BX * q, BY * q, IL.S(0xFF2A2E28, 3, 0.5))
    if luz > 0:                              # brillo cálido de linterna a través de la lona
        g = IL.P(LINTERNA, 0.45 * luz); IL.blur(g, 50)
        c.drawOval(skia.Rect.MakeXYWH(90, -150 + BY * 0.4, 260, 120), g)
    if rasgada > 0:
        for j, (cx_, top, bot) in enumerate(((0.28, 0.1, 0.92), (0.52, 0.18, 0.95), (0.74, 0.12, 0.8))):
            kk = min(1.0, max(0.0, rasgada * 3 - j))
            if kk <= 0:
                continue
            ax, ay = BX * cx_ + 130 * top, -180 + BY * cx_ + 180 * top
            bx, by = BX * cx_ + 130 * (top + (bot - top) * kk), -180 + BY * cx_ + 180 * (top + (bot - top) * kk)
            fl = 10 + 22 * kk + 6 * math.sin(tl * 9 + j)
            cut = skia.Path(); cut.moveTo(ax, ay)
            cut.quadTo((ax + bx) / 2 - fl, (ay + by) / 2, bx, by); cut.quadTo((ax + bx) / 2 + fl * 0.6, (ay + by) / 2, ax, ay)
            c.drawPath(cut, IL.P(0xFF05070A))
            flap = skia.Path(); flap.moveTo(ax, ay); flap.quadTo((ax + bx) / 2 - fl * 1.8, (ay + by) / 2 + 6, bx, by)
            flap.quadTo((ax + bx) / 2 - fl, (ay + by) / 2, ax, ay)
            c.drawPath(flap, IL.P(lona_l)); c.drawPath(flap, IL.S(0xFF000000, 3))
    frente = skia.Path(); frente.moveTo(-130, 0); frente.lineTo(0, -180); frente.lineTo(130, 0); frente.close()
    c.drawPath(frente, IL.lin(0, -180, 0, 0, [lona_l, lona]))
    c.drawLine(0, -170, 0, 0, IL.S(0xFF2A2E28, 4, 0.7))                         # abertura
    c.drawPath(lado, IL.S(0xFF000000, 5)); c.drawPath(frente, IL.S(0xFF000000, 5))
    c.drawLine(0, -180, 0, -230, IL.S(0xFF000000, 7)); c.drawLine(BX, -180 + BY, BX, -230 + BY, IL.S(0xFF000000, 7))
    c.drawLine(0, -228, -200, 10, IL.S(0xFF000000, 2, 0.7)); c.drawLine(BX, -228 + BY, BX + 220, BY + 10, IL.S(0xFF000000, 2, 0.7))
    sr = skia.Path(); sr.moveTo(-6, -184); sr.lineTo(BX - 6, -184 + BY); sr.lineTo(BX + 30, -150 + BY)  # nieve en la cumbrera
    sr.lineTo(36, -150); sr.close()
    c.drawPath(sr, IL.P(0xFFD8E2EE, 0.9))
    if nieve > 0:
        m = skia.Path(); m.moveTo(-260, 40)
        h_ = 60 + 150 * nieve
        m.cubicTo(-120, -h_ * 0.6, 60, -h_ * 1.1, 200, -h_ * 0.7 + BY * 0.4)
        m.cubicTo(330, -h_ * 0.9 + BY * 0.8, 460, -h_ * 0.5 + BY, 640, 40 + BY); m.lineTo(640, 140); m.lineTo(-260, 140); m.close()
        c.drawPath(m, IL.lin(0, -h_, 0, 140, [0xFFB8C6D8, 0xFF5E7090])); c.drawPath(m, IL.S(0xFF1A2232, 3, 0.6))
    c.restore()


# =================================================================== 1. HOOK
T_HOOK = 0.0
t_pies = 0.95
t_mas = v.at("más que morir")
t_grupo = v.at("Un grupo de estudiantes")
t_montes = v.at("Montes Urales")
t_feb = v.at("febrero de 1959")
t_bosque = 8.9
t_igor = v.at("guiados por Igor")

# --- reparto: excursionistas soviéticos 1959 (20-25 años), gorros de lana, abrigos acolchados, esquís de madera
ESQUI = 0xFF7A6C5C
HIK = dict(body_color=0xFF262B36, legs_color=0xFF232A38)
v.cast("dyatlov", color=0xFFEBCDB0, hat="gorro:2E4A6A", garment="parka:4E6A8A", skis=ESQUI, seed=1, **HIK)
v.cast("zina", color=0xFFF0D2B8, hat="gorro:B9C4D2", hair="largo:#3A2A20", garment="parka:7FA6C9",
       skis=ESQUI, height=0.92, seed=2, **HIK)                                            # sin vello facial
v.cast("lyuda", color=0xFFF0D2B8, hat="gorro:5E7488", hair="largo:#6A4A30", garment="parka:A9B8C8",
       skis=ESQUI, height=0.9, seed=3, **HIK)                                             # sin vello facial
v.cast("yuri", color=0xFFE9CBB0, hat="gorro:3E5C4E", garment="parka:5A6E7E", skis=ESQUI, seed=4, **HIK)
v.cast("rustem", color=0xFFE6C6A8, hat="gorro:4A4E5A", garment="parka:3E4C5E", skis=ESQUI, seed=5, **HIK)
v.cast("kolya", color=0xFFEBCDB0, hat="gorro:D8DEE6", garment="parka:6E7C8C", skis=ESQUI, seed=6, **HIK)
v.cast("yura", color=0xFFE9CBB0, hat="gorro:2A3A52", garment="parka:56606E", skis=ESQUI, seed=7, **HIK)
v.cast("sasha", color=0xFFE2C2A4, hat="gorro:44506A", garment="parka:4A5A4E", skis=ESQUI, seed=8, **HIK)
v.cast("semyon", color=0xFFE6C6A8, hat="gorro:6A7A8A", garment="parka:3A4656", skis=ESQUI, seed=9, **HIK)
for i in range(6):                   # huyendo en la oscuridad: sólo siluetas sin rostro
    v.cast(f"sil{i}", silhouette=True, eyes="ninguno", rim=0x66A8C4E6, height=0.95 + 0.05 * (i % 3), seed=20 + i)
SONRISA = dict(mouth="grin", brow=0.35)


def ladera_noche(c, tl, par=0.0, base=760, bosque_y=820):
    cielo_tormenta(c, tl, par, y1=bosque_y + 150)
    urales(c, tl, par, base=base, seed=41)
    bosque(c, bosque_y, x0=420 - par * 0.6, x1=1500 - par * 0.6, h=210, seed=3, col=0xFF05080C, snow=0xFF56667E)
    nieve_suelo(c, bosque_y + 40, tilt=-0.06, par=par)


def huida(c, tl, u=None):
    ladera_noche(c, tl, par=20 + tl * 40)
    tienda(c, 120 - tl * 10, 1020, 0.85, rasgada=1.0, tl=tl, rot=-3)


s = toma(T_HOOK, "Hook · ladera nevada de noche: tienda rasgada, siluetas descalzas corren hacia el bosque",
         cam=Cam(zoom=(1.12, 1.04), center=((0.46, 0.52), (0.5, 0.5)), ease="out"), ambient="wind",
         fx_=fx(snow=0.7, wind=1.6, vignette=0.7))
s.draw(0, 3, huida, space="world_back")
for i, (x0, x1, y0, y1, sz) in enumerate(((0.42, 0.66, 0.5, 0.45, 0.4), (0.5, 0.78, 0.53, 0.47, 0.44),
                                          (0.36, 0.58, 0.54, 0.48, 0.46), (0.6, 0.84, 0.51, 0.46, 0.38))):
    a_ = s.actor(f"sil{i}", x=x0, y=y0, size=sz, facing=1)
    a_.do(0, 1.2, "run", to=x1 * W, y=y1 * H)
    a_.do(0, 1.2, "scale_to", to=sz * 0.75)
titulo(s, 0.0, 0.95, "HUYERON", 0.11, size=140, anim="none")
titulo(s, 0.0, 0.95, "DESCALZOS", 0.19, size=140, col=ROJO, anim="none")
s.sfx(0.0, "whoosh", -28)
s.sfx(0.05, "footsteps", -28)


def pies_nieve(c, tl, u=None):
    """Primer plano lateral: pies en calcetines de lana que se hunden en la nieve (cámara de viaje)."""
    LIP = 1000
    cielo_tormenta(c, tl, 0, top=0xFF010206, mid=0xFF060A12, bot=0xFF141C2A, y1=900)
    bosque(c, 820, h=520, seed=9, col=0xFF03050A, snow=0xFF2A3446, dens=1.3, x0=-400 - tl * 200, x1=1600 - tl * 200)
    par = tl * 1100
    c.drawRect(skia.Rect.MakeLTRB(-700, 840, W + 700, H + 700), IL.lin(0, 840, 0, 1300, [0xFF6E82A2, 0xFF2A3650]))
    r = np.random.default_rng(3)
    for k in range(14):                       # huellas previas que pasan
        hx = (r.uniform(0, 2400) - par) % 2400 - 600
        c.drawOval(skia.Rect.MakeXYWH(hx, 900 + r.uniform(0, 60), 220, 50), IL.P(0xFF1E2A40, 0.7))
    for j, ph in enumerate((0.0, 0.5)):        # dos pies alternados
        cyc = (tl * 2.6 + ph) % 1.0
        down = cyc < 0.5
        k = math.sin(math.pi * (cyc - 0.5) / 0.5) if not down else 0.0
        hx = 300 + j * 60 + (-(cyc / 0.5) * 260 if down else -260 + (cyc - 0.5) / 0.5 * 520)
        hy = LIP + 70 + (min(1.0, cyc / 0.18) * 60 if down else -k * 300)
        c.save(); c.translate(hx, hy); c.scale(1.5, 1.5)
        leg = skia.Path(); leg.moveTo(-70, -800); leg.lineTo(50, -800); leg.lineTo(52, -150); leg.lineTo(-50, -150); leg.close()
        c.drawPath(leg, IL.lin(-70, 0, 50, 0, [0xFF1C2230, 0xFF0C1018])); c.drawPath(leg, IL.S(0xFF000000, 6))
        sock = skia.Path(); sock.moveTo(-50, -180); sock.lineTo(52, -180); sock.lineTo(56, -60)
        sock.cubicTo(110, -56, 190, -46, 196, -6); sock.cubicTo(200, 26, 40, 30, -40, 24)
        sock.cubicTo(-70, 20, -66, -20, -50, -60); sock.close()
        c.drawPath(sock, IL.lin(0, -180, 0, 30, [0xFFA6AEB8, 0xFF707884])); c.drawPath(sock, IL.S(0xFF000000, 6))
        for q in range(6):                    # canalé de lana
            c.drawLine(-42 + q * 17, -176, -40 + q * 17, -120, IL.S(0xFF5A626C, 3, 0.7))
        c.drawLine(-48, -118, 54, -118, IL.S(0xFF4A525C, 4, 0.8))
        heel = skia.Path(); heel.moveTo(-58, -40); heel.quadTo(-62, 20, 0, 24); heel.lineTo(-10, -30); heel.close()
        c.drawPath(heel, IL.P(0xFF5E6672))
        c.drawOval(skia.Rect.MakeXYWH(130, -34, 66, 50), IL.P(0xFF5E6672))      # puntera gastada
        c.restore()
        if not down and k > 0.3:              # nieve que salpica al sacar el pie
            for q in range(10):
                c.drawCircle(hx + 40 + q * 22, LIP - 20 - k * 120 * ((q * 37) % 5) / 4, 7 + q % 3 * 4,
                             IL.P(0xFFDCE6F2, 0.75 * k))
    lip = skia.Path(); lip.moveTo(-700, LIP + 10)
    for i in range(0, 1900, 120):             # borde delantero de la nieve: tapa los pies hundidos
        lip.quadTo(i - 640, LIP - 14 + ((i // 120) % 3) * 14, i - 580, LIP + 6)
    lip.lineTo(W + 700, H + 700); lip.lineTo(-700, H + 700); lip.close()
    c.drawPath(lip, IL.lin(0, LIP - 20, 0, LIP + 600, [0xFFB4C6DC, 0xFF3A4A66]))
    c.drawPath(lip, IL.S(0xFF1A2436, 4, 0.6))
    IL.frost(c, (-100, LIP, 1300, 700), tl, n=200, seed=4, a=0.6)


s = toma(t_pies, "Hook · primer plano: pies en calcetines de lana hundiéndose en la nieve",
         cam=Cam(zoom=(1.0, 1.06), center=((0.5, 0.5), (0.48, 0.5)), ease="linear", shake=[(0, 0.8, 5)]),
         ambient="wind", fx_=fx(snow=0.9, wind=2.0, vignette=0.75))
s.draw(0, 3, pies_nieve, space="world_back")
s.sfx(0.05, "step", -27)
s.sfx(0.27, "step", -28)
s.sfx(0.48, "step", -27)


# --- cristales de hielo que crecen sobre la pantalla (dendritas precalculadas)
def _dendritas(seed=11, n=26):
    r = np.random.default_rng(seed)
    segs = []
    def rama(x, y, a, L, d, t0):
        if d > 3 or L < 14:
            return
        x2, y2 = x + math.cos(a) * L, y + math.sin(a) * L
        segs.append((x, y, x2, y2, t0, t0 + L / 900, 5.5 - d * 1.3))
        t1 = t0 + L / 900
        for f in (0.35, 0.65):
            bx, by = x + (x2 - x) * f, y + (y2 - y) * f
            for sg in (-1, 1):
                rama(bx, by, a + sg * math.radians(60), L * 0.42, d + 1, t0 + (t1 - t0) * f)
        rama(x2, y2, a + r.uniform(-0.25, 0.25), L * 0.72, d + 1, t1)
    for k in range(n):
        side = k % 4
        q = r.uniform(0.0, 1.0)
        x, y, a = ((q * W, -10, math.pi / 2), (W + 10, q * H, math.pi), (q * W, H + 10, -math.pi / 2),
                   (-10, q * H, 0.0))[side]
        rama(x, y, a + r.uniform(-0.5, 0.5), r.uniform(160, 300), 0, r.uniform(0, 0.25))
    return segs


DENDRITAS = _dendritas()


def cristales(c, k):
    """k: 0..~1.3 tiempo de crecimiento. Se dibuja en pantalla (encima de todo menos los textos)."""
    if k <= 0:
        return
    g = skia.Paint(AntiAlias=True)
    g.setShader(skia.GradientShader.MakeRadial((W / 2, H / 2), 1150,
                                               [0x00DCEBFA, (int(150 * min(1, k)) << 24) | 0xC8DCF0, 0xE6EAF4FF],
                                               [0.45, 0.82, 1.0]))
    c.drawRect(skia.Rect.MakeWH(W, H), g)
    glow_p = IL.S(0xFF9FD8FF, 1, 0.35); IL.blur(glow_p, 6)
    for x, y, x2, y2, t0, t1, w in DENDRITAS:
        if k <= t0:
            continue
        f = min(1.0, (k - t0) / (t1 - t0))
        xe, ye = x + (x2 - x) * f, y + (y2 - y) * f
        glow_p.setStrokeWidth(w * 3)
        c.drawLine(x, y, xe, ye, glow_p)
        c.drawLine(x, y, xe, ye, IL.S(0xFFF4FAFF, w, 0.9))


def termometro(c, tl, u=None):
    cielo_tormenta(c, tl, 0, top=0xFF010206, mid=0xFF070C16, bot=0xFF16202E, y1=1500)
    bosque(c, 1500, h=900, seed=12, col=0xFF04070B, snow=0xFF1E2838, dens=0.8)
    x0, y0, y1 = 330, 470, 1060
    c.save(); c.rotate(-4)
    c.drawRoundRect(skia.Rect.MakeLTRB(x0 - 110, y0 - 60, x0 + 110, y1 + 70), 26, 26,
                    IL.lin(0, y0, 0, y1, [0xFF4C4E52, 0xFF2C2E32]))
    c.drawRoundRect(skia.Rect.MakeLTRB(x0 - 110, y0 - 60, x0 + 110, y1 + 70), 26, 26, IL.S(0xFF000000, 7))
    c.drawCircle(x0, y0 - 30, 12, IL.P(0xFF111316))
    f = font(SANS_B, 30)
    for i, val in enumerate(range(20, -41, -10)):
        yy = y0 + 30 + i * (y1 - y0 - 90) / 6
        c.drawLine(x0 - 70, yy, x0 - 30, yy, IL.S(0xFFE4E8EE, 4))
        c.drawString(f"{val:+d}".replace("+0", "0"), x0 + 26, yy + 11, f, IL.P(0xFFE4E8EE))
        if val > -40:
            for q in range(1, 5):
                c.drawLine(x0 - 52, yy + q * (y1 - y0 - 90) / 30, x0 - 30, yy + q * (y1 - y0 - 90) / 30, IL.S(0xFFB4BCC8, 2))
    def y_de(val):
        return y0 + 30 + (20 - val) / 10 * (y1 - y0 - 90) / 6
    temp = 0 + (-25 - 0) * min(1.0, tl / 0.45) ** 0.6
    c.drawRoundRect(skia.Rect.MakeLTRB(x0 - 14, y0, x0 + 14, y1 + 10), 14, 14, IL.P(0xFF1A2230))
    liq = IL.P(HIELO)
    c.drawRect(skia.Rect.MakeLTRB(x0 - 7, y_de(temp), x0 + 7, y1 + 20), liq)
    c.drawCircle(x0, y1 + 26, 30, liq)
    gl = IL.P(HIELO, 0.4); IL.blur(gl, 20)
    c.drawCircle(x0, y1 + 26, 40, gl)
    c.drawRoundRect(skia.Rect.MakeLTRB(x0 - 14, y0, x0 + 14, y1 + 10), 14, 14, IL.S(0xFF000000, 5))
    c.drawCircle(x0, y1 + 26, 30, IL.S(0xFF000000, 5))
    c.drawLine(x0 - 6, y0 + 20, x0 - 6, y1 - 20, IL.S(0xFFFFFFFF, 3, 0.5))
    IL.frost(c, (x0 - 120, y0 - 70, 240, y1 - y0 + 150), tl, n=int(60 + 220 * min(1, tl / 1.2)), seed=21, a=0.9)
    c.restore()


s = toma(t_mas, "Hook · termómetro congelado baja a -25 °C, cristales de hielo cubren la pantalla — "
         "texto -25 °C → ¿QUÉ LOS ASUSTÓ? + golpe grave",
         cam=Cam(zoom=(1.0, 1.1), center=((0.5, 0.45), (0.46, 0.42)), ease="out", shake=[(0.0, 0.35, 12)]),
         ambient="wind", fx_=fx(snow=0.5, wind=1.2, vignette=0.75))
s.draw(0, 3, termometro, space="world_back")
s.draw(0, 3, lambda c, tl, u: cristales(c, max(0.0, (tl - 0.25) * 0.75)), space="screen")
titulo(s, 0.0, 1.0, "-25 °C", 0.13, size=200, col=HIELO)
titulo(s, 1.0, 3, "¿QUÉ LOS", 0.1, size=140)
titulo(s, 1.06, 3, "ASUSTÓ?", 0.18, size=150, col=ROJO)
s.sfx(0.0, "golpe_grave", -18)
s.sfx(0.05, "hielo", -26)
s.sfx(0.9, "hielo", -28)
s.sfx(1.0, "whoosh_rev", -29)


# =================================================================== 2. LOS URALES, 1959
def fila_esquiadores(s, nombres, x0, x1, y0, y1, sz0, sz1, t1=3, gap=0.13, kind="walk", smile=True):
    """Fila diagonal de excursionistas con esquís que avanzan (de atrás hacia delante)."""
    n = len(nombres)
    acts = []
    for i, nm in enumerate(nombres):
        q = i / max(1, n - 1)
        xa, ya = x0 + (x1 - x0) * q, y0 + (y1 - y0) * q
        sz = sz0 + (sz1 - sz0) * q
        a_ = s.actor(nm, x=xa, y=ya, size=sz, facing=1 if x1 > x0 or True else -1)
        a_.do(0, t1, kind, to=(xa + gap) * W, y=ya * H)
        if smile:
            a_.do(0, t1, "pose", name="neutral", extra=SONRISA)
        acts.append(a_)
    return acts


def dia_esqui(c, tl, u=None):
    cielo_gris(c, tl, tl * 30)
    urales(c, tl, 30 + tl * 30, base=880, seed=51, noche=False)
    bosque(c, 930, h=190, seed=4, col=0xFF2A3644, snow=0xFFE8EEF4, x0=-300 - tl * 20, x1=1500 - tl * 20)
    nieve_suelo(c, 980, noche=False, tilt=0.06, par=tl * 60)
    for k in range(2):                         # huellas de esquí paralelas
        c.drawLine(-200, 900 + k * 22, 1300, 1080 + k * 22, IL.S(0xFF9EAEC2, 5, 0.8))


s = toma(t_grupo, "Grupo de estudiantes esquiando en fila, sonriendo (día cubierto)", grade=FRIO, ambient="wind",
         cam=Cam(zoom=(1.08, 1.0), center=((0.46, 0.5), (0.5, 0.5)), ease="linear"),
         fx_=fx(snow=0.25, wind=0.6, vignette=0.55))
s.draw(0, 3, dia_esqui, space="world_back")
acts = fila_esquiadores(s, ["semyon", "kolya", "lyuda", "yuri", "zina", "dyatlov"], -0.04, 0.58, 0.47, 0.57, 0.32, 0.6)
s.sfx(0.0, "footsteps", -29)


def panorama_urales(c, tl, u=None):
    cielo_tormenta(c, tl, tl * 40, top=0xFF141C28, mid=0xFF3A4658, bot=0xFF8C9AAC, y1=1100, seed=13)
    urales(c, tl, 60 + tl * 50, base=860, seed=61, noche=False)
    bosque(c, 1020, h=150, seed=15, col=0xFF1E2834, snow=0xFFD0DAE6, x0=-400 - tl * 60, x1=1600 - tl * 60, dens=1.4)
    nieve_suelo(c, 1060, noche=False, par=tl * 80)
    for i in range(9):                       # la fila de nueve, diminuta, cruza el campo nevado
        x = 180 + i * 34 + tl * 26
        y = 1330 - i * 10
        c.drawRoundRect(skia.Rect.MakeXYWH(x - 6, y - 34, 12, 30), 5, 5, IL.P(0xFF1A2230))
        c.drawCircle(x, y - 40, 7, IL.P(0xFF1A2230))
        c.drawLine(x - 16, y, x + 18, y - 2, IL.S(0xFF1A2230, 3))
    c.drawLine(0, 1352, 180 + tl * 26, 1330, IL.S(0xFF9EAEC2, 4, 0.8))


s = toma(t_montes, "Panorámica de los Montes Urales nevados bajo nubes de tormenta; la fila de 9 cruza el campo "
         "— texto MONTES URALES · RUSIA · 1959", grade=FRIO, ambient="wind",
         cam=Cam(zoom=(1.2, 1.05), center=((0.45, 0.5), (0.52, 0.5)), ease="inout2"),
         fx_=fx(snow=0.35, wind=1.0, vignette=0.55))
s.draw(0, 3, panorama_urales, space="world_back")
titulo(s, 0.0, 2.3, "MONTES URALES", 0.11, size=124)
titulo(s, t_feb - t_montes - 1.0, 2.3, "RUSIA · 1959", 0.19, size=124, col=HIELO)
s.sfx(0.0, "whoosh", -29)


def caras(c, tl, u=None):
    cielo_gris(c, tl, tl * 20)
    bosque(c, 1250, h=700, seed=17, col=0xFF2E3A48, snow=0xFFE4EAF0, x0=-400 + tl * 30, x1=1500 + tl * 30, dens=0.9)
    c.drawRect(BIG, IL.P(0xFFC8D2DE, 0.35))       # bruma: fondo desenfocado


def vaho_caras(c, tl, u=None):
    for i, (x, y) in enumerate(((235, 735), (500, 690), (760, 760))):
        vaho(c, tl, x, y, d=-1 if i == 0 else 1, k=0.9, seed=i)


s = toma(t_feb, "Primer plano de tres jóvenes sonrientes con gorros de lana escarchados y vaho (febrero de 1959)",
         grade=FRIO, ambient="wind", cam=Cam(zoom=(1.0, 1.07), center=((0.47, 0.46), (0.47, 0.44)), ease="linear"),
         fx_=fx(snow=0.35, wind=0.7, vignette=0.6))
s.draw(0, 3, caras, space="world_back")
for nm, x, y, sz, fc in (("zina", 0.2, 0.86, 1.05, 1), ("yuri", 0.46, 0.84, 1.15, 0), ("lyuda", 0.71, 0.88, 1.0, -1)):
    a_ = s.actor(nm, x=x, y=y, size=sz, facing=fc)
    a_.do(0, 3, "pose", name="neutral", extra=dict(mouth="grin", brow=0.4, look_x=0.2 * -fc))
s.draw(0, 3, vaho_caras, space="world")
s.sfx(0.0, "whoosh", -30)


def bosque_esqui(c, tl, u=None):
    cielo_gris(c, tl, 0)
    bosque(c, 900, h=420, seed=23, col=0xFF3A4654, snow=0xFFE8EEF4, x0=-500 - tl * 40, x1=1700 - tl * 40, dens=1.2)
    nieve_suelo(c, 940, noche=False, par=tl * 120)
    for k in range(2):
        c.drawLine(-200, 1150 + k * 24, 1400, 1210 + k * 24, IL.S(0xFF9EAEC2, 6, 0.8))


def bosque_cerca(c, tl, u=None):
    for k, x in enumerate((-60, 980)):
        pino_nevado(c, x - tl * 140, 1700, 1500, col=0xFF1A2430, snow=0xFFEEF2F6)


s = toma(t_bosque, "La fila esquía entre pinos nevados dejando huellas (travelling)", grade=FRIO, ambient="wind",
         cam=Cam(zoom=(1.05, 1.0), center=((0.5, 0.5), (0.47, 0.5)), ease="linear"),
         fx_=fx(snow=0.4, wind=0.8, vignette=0.55))
s.draw(0, 3, bosque_esqui, space="world_back")
fila_esquiadores(s, ["sasha", "yura", "rustem", "kolya", "lyuda"], -0.05, 0.6, 0.6, 0.63, 0.5, 0.56,
                 gap=0.18, smile=False)
s.draw(0, 3, bosque_cerca, space="world")
s.sfx(0.0, "footsteps", -29)

T_HOOK_END = t_igor


def escribir_tomas(path):
    v._finalize()
    rows = []
    for i, s_ in enumerate(v.shots):
        rows.append(f"{i + 1:02d}  {s_.start:6.2f} - {s_.end:6.2f} s  ({s_.end - s_.start:4.2f} s)  "
                    f"{TOMAS.get(s_.start, '')}")
    with open(path, "w", encoding="utf-8") as f:
        f.write("EL PASO DYATLOV — Horror2D · lista de tomas\n")
        f.write(f"Duración: {v.duration:.2f} s · {len(v.shots)} tomas · 1080x1920 · 30 fps · sin música\n\n")
        f.write("\n".join(rows) + "\n")
    return path


# ===================================================================
if __name__ == "__main__":
    if "--still" in sys.argv:
        t = float(sys.argv[sys.argv.index("--still") + 1])
        print(v.still(t, os.path.join(HERE, f"still_{t:.2f}.png")))
    elif "--hook" in sys.argv:
        print(v.render("hook_prueba.mp4", preview_sec=T_HOOK_END))
    elif "--shots" in sys.argv:
        print(open(escribir_tomas(os.path.join(HERE, "tomas.txt"))).read())
    else:
        v.render("final.mp4")
        print(v.write_srt("final.srt"))
        print(escribir_tomas(os.path.join(HERE, "tomas.txt")))
