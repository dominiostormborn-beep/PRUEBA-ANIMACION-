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


# =================================================================== reparto adicional
v.cast("yudin", color=0xFFEBCDB0, hat="gorro:8C9CAE", garment="parka:6A7E92", neckwear="bufanda:azul", skis=ESQUI,
       seed=10, **HIK)                                                       # el único que volvió
for i, (hc, gc, mu) in enumerate((("4A3E34", "4A5044", False), ("3A3430", "3E4652", True), ("5A4C3E", "52584A", False),
                                  ("2E2A28", "464E58", False))):
    v.cast(f"resc{i}", color=(0xFFE9CBB0, 0xFFE2C2A4, 0xFFEBCDB0, 0xFFE6C6A8)[i], hat=f"ushanka:{hc}", garment=f"parka:{gc}",
           mustache=mu, skis=ESQUI, seed=30 + i, **HIK)
v.cast("medico", color=0xFFEBCDB0, glasses="redondas", body_color=0xFFE4E8EE, legs_color=0xFF3A4250,
       neckwear="corbata:negro", mustache=True, seed=40)
v.cast("cientifico", color=0xFFE6C6A8, glasses="redondas", body_color=0xFF2A3040, legs_color=0xFF2A3040,
       neckwear="corbata:azul", seed=41)
for i in range(5):
    v.cast(f"soldado{i}", silhouette=True, eyes="ninguno", hat="casco_sov", garment="abrigo:0D0C14",
           rim=0x88FFB070, seed=50 + i)


def teoria(s, t0=0.0, t1=3.0):
    """Etiqueta TEORÍA arriba a la izquierda."""
    def fn(c, tl, u=None):
        k = min(1.0, max(0.0, (tl - t0) / 0.12))
        if tl > t1:
            return
        c.save(); c.translate(40, 70); c.scale(0.8 + 0.2 * k, 0.8 + 0.2 * k)
        c.drawRoundRect(skia.Rect.MakeXYWH(0, 0, 250, 78), 14, 14, IL.P(ROJO, 0.95 * k))
        c.drawRoundRect(skia.Rect.MakeXYWH(0, 0, 250, 78), 14, 14, IL.S(0xFF000000, 5, k))
        f = font(FONT_ANTON, 58)
        c.drawString("TEORÍA", 125 - f.measureText("TEORÍA") / 2, 60, f, IL.P(BLANCO, k))
        c.restore()
    s.draw(0, 3, fn, space="top")


def rotulo(s, t0, t1, txt, y=0.11, size=104, col=BLANCO, colors=None):
    return titulo(s, t0, t1, txt, y, size=size, col=col, colors=colors)


# =================================================================== 2 (cont). IGOR, LA LADERA, LA MONTAÑA MUERTA
t_acampo = v.at("acampó")
t_monta = 14.30
t_muerta = 15.90


def campamento_dia(c, tl, u=None):
    cielo_gris(c, tl, tl * 20)
    urales(c, tl, 40 + tl * 20, base=820, seed=71, noche=False)
    bosque(c, 900, h=230, seed=31, col=0xFF26323E, snow=0xFFE4EAF0, x0=-500 + tl * 10, x1=1600 + tl * 10)
    nieve_suelo(c, 940, noche=False, par=tl * 20)


s = toma(t_igor, "Igor Dyatlov (líder, 23 años) con el mapa en la mano; dos compañeros miran la ruta",
         grade=FRIO, ambient="wind", cam=Cam(zoom=(1.0, 1.08), center=((0.48, 0.48), (0.46, 0.45)), ease="linear"),
         fx_=fx(snow=0.3, wind=0.6, vignette=0.6))
s.draw(0, 3, campamento_dia, space="world_back")
for nm, x, y, sz, fc in (("rustem", 0.18, 0.64, 0.78, 1), ("zina", 0.72, 0.65, 0.74, -1)):
    a_ = s.actor(nm, x=x, y=y, size=sz, facing=fc)
    a_.do(0, 3, "pose", name="neutral", extra=dict(mouth="smile", look_x=0.6 * fc, look_y=0.4))
ig = s.actor("dyatlov", x=0.45, y=0.67, size=1.0, facing=0)
ig.do(0, 3, "pose", name="hold", prop="mapa", extra=dict(mouth="smile", look_x=0.3, look_y=0.3))
ig.do(0.9, 1.6, "talk")
rotulo(s, 0.15, 2.4, "IGOR DYATLOV", y=0.11, size=110)
rotulo(s, 0.25, 2.4, "LÍDER · 23 AÑOS", y=0.18, size=76, col=HIELO)
s.sfx(0.1, "papel", -29)


def armando_tienda(c, tl, u=None):
    cielo_tormenta(c, tl, tl * 30, top=0xFF0C1220, mid=0xFF2A3446, bot=0xFF6A7A8E, y1=1000)
    urales(c, tl, tl * 30, base=780, seed=81, noche=True)
    nieve_suelo(c, 880, noche=True, tilt=-0.12, par=tl * 30)
    k = min(1.0, tl / 1.2)
    c.save(); c.translate(0, (1 - k) * 30)
    tienda(c, 300, 900, 0.9 * (0.6 + 0.4 * k), tl=tl, luz=0.0, rot=-6)
    c.restore()


s = toma(t_acampo, "Al atardecer arman la tienda larga en la ladera nevada", grade=NOCHE, ambient="wind",
         cam=Cam(zoom=(1.1, 1.02), center=((0.45, 0.5), (0.5, 0.5)), ease="out"),
         fx_=fx(snow=0.45, wind=1.2, vignette=0.65))
s.draw(0, 3, armando_tienda, space="world_back")
for nm, x, y, sz, pose in (("kolya", 0.14, 0.53, 0.55, "hold_up"), ("semyon", 0.66, 0.5, 0.5, "point"),
                           ("lyuda", 0.8, 0.53, 0.52, "neutral")):
    a_ = s.actor(nm, x=x, y=y, size=sz, facing=-1 if x > 0.5 else 1)
    a_.do(0, 3, "pose", name=pose)
s.sfx(0.2, "footsteps", -29)


def montana_muerta(c, tl, par=0.0, ojos=0.0):
    """Kholat Syakhl: cumbre oscura y redondeada bajo nubes de tormenta."""
    cielo_tormenta(c, tl, par, top=0xFF010205, mid=0xFF080E18, bot=0xFF1E2A3C, y1=1150, seed=17)
    c.save(); c.translate(-par * 0.2, 0)
    p = IL.ridge(91, -500, 1700, 950, 520, n=9, rough=0.18, peaks=[(0.46, 1.25, 0.3)])
    IL.mountain(c, p, 2400, 0xFF3A4860, 0xFF0C121C, snow=700, snow_col=0xFF7A8AA4, snow_shade=0xFF46566E,
                shade=0.35, seed=91)
    c.restore()
    IL.fog(c, 980, 140, 0xFF1C2638, 0.55)
    bosque(c, 1180, h=200, seed=41, col=0xFF03050A, snow=0xFF2A3446, x0=-500 - par * 0.6, x1=1700 - par * 0.6, dens=1.2)
    c.drawRect(skia.Rect.MakeLTRB(-700, 1180, W + 700, H + 700), IL.lin(0, 1180, 0, 1700, [0xFF2A3650, 0xFF05080E]))


s = toma(t_monta, "La montaña oscura bajo nubes de tormenta (los locales le temían)", ambient="viento_alto",
         cam=Cam(zoom=(1.0, 1.1), center=((0.5, 0.5), (0.47, 0.45)), ease="linear"),
         fx_=fx(snow=0.6, wind=1.8, vignette=0.75))
s.draw(0, 3, lambda c, tl, u: montana_muerta(c, tl, 20 + tl * 30), space="world_back")
s.sfx(0.3, "trueno", -29)

s = toma(t_muerta, "Zoom brusco a la cumbre; el viento se corta de golpe — texto LA MONTAÑA MUERTA",
         cam=Cam(zoom=(1.3, 1.75), center=((0.47, 0.4), (0.46, 0.34)), ease="out", shake=[(0.26, 0.6, 8)]),
         fx_=fx(snow=0.15, wind=0.2, vignette=0.85))
s.draw(0, 3, lambda c, tl, u: montana_muerta(c, tl * 0.2, 80), space="world_back")
rotulo(s, 0.26, 1.92, "LA MONTAÑA", y=0.11, size=130)
rotulo(s, 0.32, 1.92, "MUERTA", y=0.19, size=150, col=ROJO)
s.sfx(0.0, "whoosh", -28)
s.sfx(0.26, "golpe_grave", -20)
s.sfx(0.26, "tension_fria", -30)


# =================================================================== 3. ESA NOCHE
t_noche = v.at("Esa noche algo")
t_cort = v.at("cortaron su tienda")
t_corr = v.at("y corrieron")
t_desc = 23.30
t_ropa = v.at("Algunos casi sin ropa")
t_linterna = 26.90


def interior(c, tl, u=None):
    """Interior de la tienda: lona inclinada, luz cálida de linterna que tiembla."""
    c.drawRect(BIG, IL.P(0xFF06080C))
    pth = skia.Path(); pth.moveTo(-200, 1500); pth.lineTo(540, 180); pth.lineTo(1280, 1500); pth.close()
    c.drawPath(pth, IL.lin(0, 180, 0, 1500, [0xFF3A3C34, 0xFF1A1C18]))
    for k in range(1, 6):
        c.drawLine(540, 180, 540 + (k - 3) * 260, 1500, IL.S(0xFF101210, 4, 0.6))
    fl = 0.85 + 0.15 * math.sin(tl * 23) * math.sin(tl * 7)
    g = IL.P(LINTERNA, 0.45 * fl); IL.blur(g, 120)
    c.drawCircle(760, 900, 360, g)
    c.drawRect(skia.Rect.MakeLTRB(-700, 1300, W + 700, H + 700), IL.P(0xFF14161A))


def sacos(c, tl, u=None):
    """Sacos de dormir (delante de los cuerpos: sólo se ven torsos y caras)."""
    for x, col in ((200, 0xFF3E4C5E), (540, 0xFF4A5A4A), (880, 0xFF5A4E46)):
        c.drawRoundRect(skia.Rect.MakeXYWH(x - 200, 1000, 400, 620), 120, 120, IL.lin(0, 1000, 0, 1600, [col, 0xFF111418]))
        c.drawRoundRect(skia.Rect.MakeXYWH(x - 200, 1000, 400, 620), 120, 120, IL.S(0xFF000000, 7))
        c.drawLine(x - 160, 1070, x + 160, 1070, IL.S(0xFF000000, 4, 0.5))
    # la linterna en el suelo, encendida
    c.save(); c.translate(700, 1020); c.rotate(-8)
    c.drawRoundRect(skia.Rect.MakeXYWH(-50, -20, 110, 40), 10, 10, IL.P(0xFF2E3238)); c.drawRoundRect(skia.Rect.MakeXYWH(-50, -20, 110, 40), 10, 10, IL.S(0xFF000000, 5))
    g = IL.P(LINTERNA, 0.85); IL.blur(g, 12)
    c.drawCircle(64, 0, 22, g)
    c.restore()


s = toma(t_noche, "Interior de la tienda con luz de linterna: despiertan sobresaltados", grade=INTERIOR,
         ambient="viento_alto", cam=Cam(zoom=(1.0, 1.1), center=((0.5, 0.48), (0.5, 0.45)), ease="in",
                                         shake=[(1.0, 1.4, 7)]), fx_=fx(vignette=0.8, flicker=0.15))
s.draw(0, 3, interior, space="world_back")
for nm, x, pose in (("sasha", 0.19, "surprise"), ("lyuda", 0.5, "scared"), ("yura", 0.81, "surprise")):
    a_ = s.actor(nm, x=x, y=0.63, size=0.82, facing=0)
    a_.do(0, 0.9, "pose", name="sad", extra=dict(lid=0.95, mouth="flat"))
    a_.do(0.9, 3, "pose", name=pose, extra=dict(fear=0.8))
s.draw(0, 3, sacos, space="world")
s.sfx(0.9, "whoosh", -27)
s.sfx(0.95, "heartbeat", -29)


def lona_corte(c, tl, u=None):
    """Desde adentro: la hoja de un cuchillo rasga la lona de arriba abajo y aparece la noche."""
    c.drawRect(BIG, IL.lin(0, 0, 0, H, [0xFF4A4C42, 0xFF26281F]))
    r = np.random.default_rng(5)
    for k in range(90):                     # trama de la lona
        y = k * 22
        c.drawLine(-100, y, W + 100, y + 6, IL.S(0xFF1E2018, 2, 0.35))
    g = IL.P(LINTERNA, 0.35); IL.blur(g, 160)
    c.drawCircle(300, 1200, 500, g)
    k = min(1.0, max(0.0, (tl - 0.15) / 1.0))
    y0, y1 = 300, 300 + 820 * k
    if k > 0:
        cut = skia.Path(); cut.moveTo(480, y0)
        op = 14 + 40 * k
        cut.cubicTo(480 - op, (y0 + y1) * 0.4, 480 - op, (y0 + y1) * 0.6, 470, y1)
        cut.cubicTo(480 + op, (y0 + y1) * 0.6, 480 + op, (y0 + y1) * 0.4, 480, y0); cut.close()
        c.save(); c.clipPath(cut, doAntiAlias=True)
        c.drawRect(BIG, IL.lin(0, 300, 0, 1200, [0xFF02040A, 0xFF0E1624]))
        for q in range(40):
            c.drawCircle(400 + r.uniform(0, 160), (r.uniform(0, 1200) + tl * 500) % 1200 + 200, 3, IL.P(0xFFDCE6F2, 0.8))
        c.restore()
        c.drawPath(cut, IL.S(0xFF000000, 6))
    # mano con guante y cuchillo (la hoja entra desde adentro)
    c.save(); c.translate(480 + 30, y1 + 225); c.rotate(-6)
    c.drawRoundRect(skia.Rect.MakeXYWH(-14, -230, 28, 220), 10, 10, IL.lin(-14, 0, 14, 0, [0xFFE8EEF4, 0xFF8A96A8]))
    c.drawRoundRect(skia.Rect.MakeXYWH(-14, -230, 28, 220), 10, 10, IL.S(0xFF000000, 5))
    c.drawRect(skia.Rect.MakeXYWH(-34, -12, 68, 20), IL.P(0xFF2A2420)); c.drawRect(skia.Rect.MakeXYWH(-34, -12, 68, 20), IL.S(0xFF000000, 4))
    c.drawRoundRect(skia.Rect.MakeXYWH(-20, 6, 40, 120), 12, 12, IL.P(0xFF3A2E26))
    c.restore()
    mano_guante(c, 510 + 70, y1 + 330, s=1.2, rot=-100, col=0xFF2A2E36)


def mano_guante(c, x, y, s=1.0, rot=0.0, col=0xFF1A1E26):
    """Mano con guante de lana (estilo cartoon, trazo negro)."""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    c.drawRoundRect(skia.Rect.MakeXYWH(-60, 40, 120, 200), 30, 30, IL.P(0xFF2A303A))
    c.drawRoundRect(skia.Rect.MakeXYWH(-60, 40, 120, 200), 30, 30, IL.S(0xFF000000, 6))
    palm = skia.Path(); palm.addRoundRect(skia.Rect.MakeXYWH(-56, -40, 112, 100), 40, 40)
    for k in range(4):
        palm.addRoundRect(skia.Rect.MakeXYWH(-52 + k * 27, -100 + abs(k - 1.5) * 10, 25, 80), 12, 12)
    c.drawPath(palm, IL.P(col)); c.drawPath(palm, IL.S(0xFF000000, 6))
    c.restore()


s = toma(t_cort, "Primer plano: un cuchillo rasga la lona DESDE ADENTRO y aparece la noche nevada", grade=INTERIOR,
         ambient="viento_alto", cam=Cam(zoom=(1.12, 1.0), center=((0.46, 0.42), (0.46, 0.45)), ease="out",
                                         shake=[(0.15, 1.2, 4)]), fx_=fx(vignette=0.8))
s.draw(0, 3, lona_corte, space="world_back")
s.sfx(0.15, "rasgar", -26)
s.sfx(0.75, "rasgar", -27)


def huida_bosque(c, tl, u=None):
    cielo_tormenta(c, tl, 0, top=0xFF000103, mid=0xFF04070C, bot=0xFF0E1420, y1=900)
    bosque(c, 760, h=420, seed=51, col=0xFF020306, snow=0xFF1E2636, dens=1.6)
    c.drawRect(skia.Rect.MakeLTRB(-700, 760, W + 700, H + 700), IL.lin(0, 760, 0, 1500, [0xFF243048, 0xFF0A0E16]))
    tienda(c, 820, 1480, 1.4, rasgada=1.0, tl=tl, rot=4)


s = toma(t_corr, "Desde atrás: siluetas corren desde la tienda rasgada hacia el bosque oscuro", ambient="viento_alto",
         cam=Cam(zoom=(1.0, 1.08), center=((0.5, 0.5), (0.48, 0.46)), ease="linear", shake=[(0, 2, 4)]),
         fx_=fx(snow=0.9, wind=2.2, vignette=0.85))
s.draw(0, 3, huida_bosque, space="world_back")
for i, (x, x1, y0, y1, sz) in enumerate(((0.5, 0.36, 0.74, 0.46, 0.7), (0.62, 0.52, 0.78, 0.47, 0.75),
                                         (0.34, 0.24, 0.76, 0.45, 0.66), (0.72, 0.66, 0.73, 0.44, 0.6),
                                         (0.42, 0.44, 0.8, 0.49, 0.8))):
    a_ = s.actor(f"sil{i}", x=x, y=y0, size=sz, facing=-1)
    a_.do(0.1 * i, 2.0, "run", to=x1 * W, y=y1 * H)
    a_.do(0.1 * i, 2.0, "scale_to", to=sz * 0.35)
s.sfx(0.0, "footsteps", -28)
s.sfx(0.6, "footsteps", -29)


def huellas_calcetin(c, tl, u=None):
    """Vista cenital: rastro de huellas de calcetín que se adentra en la oscuridad."""
    c.drawRect(BIG, IL.lin(0, 0, 0, H, [0xFF02040A, 0xFF1C2638, 0xFF5A6E8C], [0.0, 0.35, 1.0]))
    IL.frost(c, (-100, 600, 1300, 1300), tl, n=260, seed=9, a=0.5)
    for k in range(14):
        q = k / 13
        x = 470 + math.sin(q * 5) * 90 + (35 if k % 2 else -35) * (1 - q * 0.6)
        y = 1500 - q * 1100
        sc = 1.0 - q * 0.6
        if tl * 9 < k:
            continue
        c.save(); c.translate(x, y); c.rotate(-8 + math.cos(q * 5) * 20); c.scale(sc, sc)
        pr = skia.Path(); pr.addOval(skia.Rect.MakeXYWH(-34, -90, 68, 110)); pr.addOval(skia.Rect.MakeXYWH(-28, 26, 56, 60))
        c.drawPath(pr, IL.P(0xFF1A2438, 0.85))
        c.drawPath(pr, IL.S(0xFF8A9CB8, 3, 0.5))
        c.restore()


s = toma(t_desc, "Vista cenital: rastro de huellas de pies DESCALZOS (calcetines) que se pierde en la oscuridad",
         ambient="viento_alto", cam=Cam(zoom=(1.0, 1.12), center=((0.47, 0.6), (0.46, 0.45)), ease="inout2"),
         fx_=fx(snow=0.7, wind=1.6, vignette=0.8))
s.draw(0, 3, huellas_calcetin, space="world_back")
s.sfx(0.0, "step", -29)
s.sfx(0.4, "step", -30)
s.sfx(0.8, "step", -30)


def abrigo_suelo(c, x, y, s, rot, col, nieve=0.0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    body = skia.Path(); body.moveTo(-120, -80); body.quadTo(0, -110, 120, -80); body.lineTo(150, 90)
    body.quadTo(0, 130, -150, 90); body.close()
    c.drawPath(body, IL.lin(0, -100, 0, 120, [IL.mix(col, 0xFFFFFFFF, 0.15), IL.mix(col, 0xFF000000, 0.3)]))
    c.drawPath(body, IL.S(0xFF000000, 6))
    for sx in (-1, 1):
        sl = skia.Path(); sl.moveTo(sx * 110, -70); sl.quadTo(sx * 260, -40, sx * 300, 60)
        sl.lineTo(sx * 250, 80); sl.quadTo(sx * 220, 10, sx * 120, -10); sl.close()
        c.drawPath(sl, IL.P(col)); c.drawPath(sl, IL.S(0xFF000000, 6))
    for k in range(4):
        c.drawLine(-140, -40 + k * 34, 140, -30 + k * 34, IL.S(IL.mix(col, 0xFF000000, 0.4), 4))
    if nieve > 0:
        c.drawOval(skia.Rect.MakeXYWH(-160, -90, 300, 80), IL.P(0xFFD4DEEA, nieve))
    c.restore()


def abrigos(c, tl, u=None):
    cielo_tormenta(c, tl, 0, y1=700)
    c.drawRect(skia.Rect.MakeLTRB(-700, 560, W + 700, H + 700), IL.lin(0, 560, 0, 1400, [0xFF3E4E6A, 0xFF141C2A]))
    bosque(c, 600, h=240, seed=61, col=0xFF03050A, snow=0xFF2A3446, dens=1.4)
    abrigo_suelo(c, 300, 820, 0.95, -14, 0xFF4E6A8A, nieve=0.2 + 0.3 * min(1, tl / 2))
    abrigo_suelo(c, 760, 960, 0.8, 22, 0xFF5A6E7E, nieve=0.3 + 0.3 * min(1, tl / 2))
    c.save(); c.translate(560, 700); c.rotate(-30)          # un gorro de lana tirado
    c.drawOval(skia.Rect.MakeXYWH(-60, -40, 120, 80), IL.P(0xFF3E5C4E)); c.drawOval(skia.Rect.MakeXYWH(-60, -40, 120, 80), IL.S(0xFF000000, 5))
    c.drawCircle(60, -10, 18, IL.P(0xFFE6EAF0)); c.restore()
    for k in range(5):                                       # nieve que barre el viento a ras de suelo
        xx = (tl * 700 + k * 360) % 1700 - 300
        p = IL.P(0xFFDCE6F2, 0.3); IL.blur(p, 30)
        c.drawOval(skia.Rect.MakeXYWH(xx, 760 + k * 70, 380, 60), p)


s = toma(t_ropa, "Abrigos y un gorro abandonados en la nieve, el viento los cubre", ambient="viento_alto",
         cam=Cam(zoom=(1.12, 1.0), center=((0.48, 0.45), (0.5, 0.48)), ease="out"),
         fx_=fx(snow=0.8, wind=2.4, vignette=0.75))
s.draw(0, 3, abrigos, space="world_back")
s.sfx(0.1, "whoosh", -30)


def linterna_cae(c, tl, u=None):
    c.drawRect(BIG, IL.lin(0, 0, 0, H, [0xFF010205, 0xFF0A1018, 0xFF2A3650], [0.0, 0.45, 1.0]))
    k = min(1.0, tl / 0.35)
    y = 300 + 620 * k * k
    rot = -70 + 60 * k
    on = 1.0 if tl < 0.75 else (0.0 if tl > 1.05 else (1.0 if int(tl * 30) % 3 else 0.2))
    c.drawRect(skia.Rect.MakeLTRB(-700, 980, W + 700, H + 700), IL.lin(0, 980, 0, 1500, [0xFF6A7C9A, 0xFF1A2232]))
    if on > 0 and k >= 1:
        cone = skia.Path(); cone.moveTo(470, 930); cone.lineTo(1100, 820); cone.lineTo(1100, 1080); cone.close()
        lp = skia.Paint(AntiAlias=True)
        lp.setShader(skia.GradientShader.MakeLinear([(470, 0), (1100, 0)], [0xAAFFE6B0, 0x00FFE6B0]))
        IL.blur(lp, 16)
        c.drawPath(cone, lp)
        g = IL.P(LINTERNA, 0.5 * on); IL.blur(g, 60); c.drawCircle(560, 990, 160, g)
    c.save(); c.translate(440, y); c.rotate(rot)
    c.drawRoundRect(skia.Rect.MakeXYWH(-90, -30, 170, 60), 14, 14, IL.lin(0, -30, 0, 30, [0xFF4A5058, 0xFF22262C]))
    c.drawRoundRect(skia.Rect.MakeXYWH(-90, -30, 170, 60), 14, 14, IL.S(0xFF000000, 6))
    c.drawRoundRect(skia.Rect.MakeXYWH(70, -40, 34, 80), 8, 8, IL.P(0xFF6A7080)); c.drawRoundRect(skia.Rect.MakeXYWH(70, -40, 34, 80), 8, 8, IL.S(0xFF000000, 5))
    c.drawCircle(104, 0, 26, IL.P(IL.mix(0xFF20242A, LINTERNA, on)))
    c.restore()
    c.drawOval(skia.Rect.MakeXYWH(250, 960, 420, 70), IL.P(0xFF8A9CB8, 0.8))     # nieve que tapa la base
    if tl > 1.05:
        c.drawRect(BIG, IL.P(0xFF000000, min(0.85, (tl - 1.05) * 2)))


s = toma(t_linterna, "Una linterna cae en la nieve, parpadea y se apaga", ambient="viento_alto",
         cam=Cam(zoom=(1.05, 1.12), center=((0.46, 0.5), (0.46, 0.5)), ease="linear"),
         fx_=fx(snow=0.6, wind=1.8, vignette=0.85))
s.draw(0, 3, linterna_cae, space="world_back")
s.sfx(0.32, "drop", -28)
s.sfx(1.05, "linterna_off", -27)


# =================================================================== 4. LOS RESCATISTAS · 26 FEB 1959
t_resc = v.at("Los rescatistas")
t_cinco = v.at("a cinco de ellos")
t_frio = 31.70
t_cuatro = 33.20


def perro(c, x, y, s=1.0, tl=0.0, facing=1, col=0xFF8A94A2):
    """Perro de rescate (husky cartoon)."""
    c.save(); c.translate(x, y); c.scale(s * facing, s)
    ph = tl * 12
    for k, lx in enumerate((-70, -40, 50, 80)):
        a = math.sin(ph + k * 1.6) * 14
        c.save(); c.translate(lx, -40); c.rotate(a)
        c.drawRoundRect(skia.Rect.MakeXYWH(-10, 0, 20, 60), 8, 8, IL.P(IL.mix(col, 0xFF000000, 0.2)))
        c.drawRoundRect(skia.Rect.MakeXYWH(-10, 0, 20, 60), 8, 8, IL.S(0xFF000000, 4)); c.restore()
    body = skia.Rect.MakeXYWH(-100, -110, 210, 90)
    c.drawRoundRect(body, 45, 45, IL.P(col)); c.drawRoundRect(body, 45, 45, IL.S(0xFF000000, 5))
    c.drawOval(skia.Rect.MakeXYWH(-80, -60, 150, 40), IL.P(0xFFE6EAF0))
    tail = skia.Path(); tail.moveTo(-96, -96); tail.quadTo(-150, -160 + math.sin(ph) * 10, -110, -170)
    c.drawPath(tail, IL.S(0xFF000000, 18)); c.drawPath(tail, IL.S(col, 10))
    c.save(); c.translate(120, -130)
    hd = skia.Path(); hd.addCircle(0, 0, 44)
    c.drawPath(hd, IL.P(col)); c.drawPath(hd, IL.S(0xFF000000, 5))
    for ex in (-26, 16):
        ear = skia.Path(); ear.moveTo(ex, -30); ear.lineTo(ex + 8, -70); ear.lineTo(ex + 24, -32); ear.close()
        c.drawPath(ear, IL.P(col)); c.drawPath(ear, IL.S(0xFF000000, 4))
    c.drawRoundRect(skia.Rect.MakeXYWH(14, -2, 60, 34), 16, 16, IL.P(0xFFE6EAF0)); c.drawRoundRect(skia.Rect.MakeXYWH(14, -2, 60, 34), 16, 16, IL.S(0xFF000000, 4))
    c.drawCircle(70, 8, 8, IL.P(0xFF000000)); c.drawCircle(10, -10, 6, IL.P(0xFF000000))
    c.restore(); c.restore()


def rescate(c, tl, u=None):
    cielo_gris(c, tl, tl * 20)
    urales(c, tl, 20 + tl * 20, base=760, seed=101, noche=False)
    nieve_suelo(c, 860, noche=False, tilt=-0.05, par=tl * 30)
    tienda(c, 560, 1000, 1.0, rasgada=1.0, tl=tl * 0.3, nieve=0.85, rot=-4)


def perros_fg(c, tl, u=None):
    perro(c, 80 + tl * 120, 1060, 0.85, tl, 1)
    perro(c, -60 + tl * 110, 1100, 0.75, tl + 0.3, 1, col=0xFF6A7482)


s = toma(t_resc, "Rescatistas con perros y esquís llegan a la tienda vacía y semienterrada — texto 26 DE FEBRERO "
         "DE 1959", grade=FRIO, ambient="wind", cam=Cam(zoom=(1.05, 1.0), center=((0.46, 0.5), (0.5, 0.5)),
                                                         ease="linear"), fx_=fx(snow=0.35, wind=0.8, vignette=0.6))
s.draw(0, 3, rescate, space="world_back")
for i, (x, y, sz) in enumerate(((0.1, 0.56, 0.62), (0.26, 0.54, 0.56))):
    a_ = s.actor(f"resc{i}", x=x, y=y, size=sz, facing=1)
    a_.do(0, 1.6, "walk", to=(x + 0.12) * W, y=y * H)
    a_.do(1.0, 1.6, "pose", name="surprise")
s.draw(0, 3, perros_fg, space="world")
rotulo(s, 0.1, 1.6, "26 DE FEBRERO", y=0.11, size=118)
rotulo(s, 0.16, 1.6, "DE 1959", y=0.19, size=118, col=HIELO)
s.sfx(0.0, "perros", -29)
s.sfx(0.1, "footsteps", -30)


def siluetas_lejos(c, tl, u=None):
    """Plano MUY lejano: cinco siluetas negras recostadas (sin rasgos), banderitas rojas. Nada más."""
    cielo_gris(c, tl, tl * 10)
    urales(c, tl, 10 + tl * 10, base=700, seed=111, noche=False)
    bosque(c, 780, h=200, seed=71, col=0xFF2A3644, snow=0xFFE4EAF0)
    c.drawRect(skia.Rect.MakeLTRB(-700, 800, W + 700, H + 700), IL.lin(0, 800, 0, 1500, [0xFFE0E6EE, 0xFFA4B2C4]))
    c.save(); c.translate(160, 640)            # el cedro (el gran pino del sitio)
    pino_nevado(c, 0, 220, 520, col=0xFF1A2430, snow=0xFFE4EAF0)
    c.restore()
    for i, (x, y, rot) in enumerate(((300, 900, 8), (430, 940, -4), (560, 980, 12), (700, 920, -10), (820, 1010, 6))):
        c.save(); c.translate(x, y); c.rotate(rot)
        sh = skia.Path(); sh.addRoundRect(skia.Rect.MakeXYWH(-46, -9, 92, 18), 9, 9)
        sh.addCircle(-52, -4, 9)
        c.drawPath(sh, IL.P(0xFF0D0C14, 0.92))
        c.restore()
        c.drawLine(x + 30, y - 8, x + 30, y - 58, IL.S(0xFF2A2A2A, 3))
        fl = skia.Path(); fl.moveTo(x + 30, y - 58); fl.lineTo(x + 58 + 4 * math.sin(tl * 8 + i), y - 50); fl.lineTo(x + 30, y - 42); fl.close()
        c.drawPath(fl, IL.P(ROJO))
    for k in range(3):                         # rescatistas lejanos, de pie
        x = 920 + k * 30
        c.drawRoundRect(skia.Rect.MakeXYWH(x - 9, 860, 18, 44), 8, 8, IL.P(0xFF262B36)); c.drawCircle(x, 852, 10, IL.P(0xFF262B36))


s = toma(t_cinco, "Plano lejano (1.7 s): cinco siluetas negras sin rasgos en la nieve marcadas con banderitas rojas",
         grade=FRIO, ambient="wind", cam=Cam(zoom=(1.0, 1.04), center=((0.48, 0.48), (0.48, 0.48)), ease="linear"),
         fx_=fx(snow=0.4, wind=0.9, vignette=0.65))
s.draw(0, 3, siluetas_lejos, space="world_back")
s.sfx(0.0, "tension_fria", -30)


s = toma(t_frio, "Un rescatista se quita el gorro en silencio; su compañero baja la mirada", grade=FRIO, ambient="wind",
         cam=Cam(zoom=(1.0, 1.07), center=((0.48, 0.45), (0.48, 0.43)), ease="linear"),
         fx_=fx(snow=0.45, wind=1.0, vignette=0.7))
s.draw(0, 3, lambda c, tl, u: (cielo_gris(c, tl, tl * 20), bosque(c, 1250, h=700, seed=81, col=0xFF2E3A48,
                                                                   snow=0xFFE4EAF0, dens=0.9),
                               c.drawRect(BIG, IL.P(0xFFC8D2DE, 0.35))), space="world_back")
a_ = s.actor("resc1", x=0.33, y=0.71, size=1.05, facing=1)
a_.do(0, 3, "pose", name="sad")
b_ = s.actor("resc2", x=0.7, y=0.73, size=0.95, facing=-1)
b_.do(0, 3, "pose", name="sad", extra=dict(look_y=0.9))
s.draw(0, 3, lambda c, tl, u: (vaho(c, tl, 410, 880, 1, 0.8), vaho(c, tl, 650, 920, -1, 0.7, 1)), space="world")
s.sfx(0.0, "wind", -30)


def sondeo(c, tl, u=None):
    cielo_gris(c, tl, tl * 30)
    bosque(c, 820, h=340, seed=91, col=0xFF2E3A48, snow=0xFFE4EAF0, x0=-500 - tl * 30, x1=1700 - tl * 30)
    nieve_suelo(c, 860, noche=False, par=tl * 50)


def sondas(c, tl, u=None):
    for i, x in enumerate((0.16, 0.34, 0.52, 0.7)):
        dy = 40 * max(0.0, math.sin(tl * 5 + i * 1.3))
        X = x * W + 70
        c.drawLine(X, 640 + dy, X - 10, 1090 + dy, IL.S(0xFF000000, 11)); c.drawLine(X, 640 + dy, X - 10, 1090 + dy, IL.S(0xFF8A6E50, 6))


s = toma(t_cuatro, "Fila de rescatistas sondea la nieve con varas largas: faltan cuatro", grade=FRIO, ambient="wind",
         cam=Cam(zoom=(1.1, 1.0), center=((0.45, 0.5), (0.5, 0.5)), ease="linear"),
         fx_=fx(snow=0.45, wind=1.1, vignette=0.65))
s.draw(0, 3, sondeo, space="world_back")
for i, (nm, x) in enumerate((("resc0", 0.16), ("resc1", 0.34), ("resc2", 0.52), ("resc3", 0.7))):
    a_ = s.actor(nm, x=x, y=0.57, size=0.6, facing=1)
    a_.do(0, 3, "pose", name="hold", extra=dict(look_y=0.8))
s.draw(0, 3, sondas, space="world")
rotulo(s, 0.1, 1.5, "FALTAN 4", y=0.12, size=130, colors={"4": ROJO})
s.sfx(0.2, "pala", -30)


# =================================================================== 5. MAYO DE 1959: EL BARRANCO
t_meses = 34.70
t_barr = 36.20
t_cavar = 37.70


def deshielo(c, tl, u=None):
    """Del invierno a la primavera: la nieve se derrite y aparecen tierra, musgo y el arroyo."""
    k = min(1.0, tl / 1.3)
    IL.sky(c, IL.mix(0xFF6E7C8E, 0xFF8EA4BC, k), IL.mix(0xFFA4B2C2, 0xFFC4D4E2, k), 0xFFDCE4EC, y1=1000)
    urales(c, tl, 30 + tl * 20, base=760, seed=121, noche=False)
    c.drawRect(skia.Rect.MakeLTRB(-700, 860, W + 700, H + 700), IL.lin(0, 860, 0, 1500, [0xFF4A5444, 0xFF262C22]))
    r = np.random.default_rng(6)
    for q in range(120):                       # musgo y hierba que aparece
        x, y = r.uniform(-200, 1300), r.uniform(880, 1500)
        c.drawLine(x, y, x + r.uniform(-6, 6), y - r.uniform(10, 26), IL.S(0xFF5E6E50, 3, 0.8 * k))
    c.drawRect(skia.Rect.MakeLTRB(-700, 860, W + 700, H + 700), IL.P(0xFFE4EAF0, 1.0 - k))
    for q in range(16):                        # parches de nieve que se encogen
        x, y = r.uniform(-100, 1200), r.uniform(900, 1450)
        rw = r.uniform(80, 220) * (1.0 - 0.75 * k)
        c.drawOval(skia.Rect.MakeXYWH(x - rw, y - rw * 0.25, rw * 2, rw * 0.5), IL.P(0xFFE4EAF0, 0.9))
    bosque(c, 900, h=260, seed=101, col=0xFF26323E, snow=0xFFE4EAF0, sn=1.0 - k, x0=-500 + tl * 10, x1=1700 + tl * 10)


s = toma(t_meses, "Time-lapse: la nieve se derrite del invierno a la primavera — texto MAYO DE 1959", grade=FRIO,
         ambient="wind", cam=Cam(zoom=(1.0, 1.08), center=((0.5, 0.5), (0.5, 0.48)), ease="linear"),
         fx_=fx(snow=0.0, vignette=0.55))
s.draw(0, 3, deshielo, space="world_back")
rotulo(s, 0.15, 1.5, "MAYO DE 1959", y=0.12, size=130, col=HIELO)
s.sfx(0.0, "whoosh", -29)
s.sfx(0.2, "water_slow", -30)


def barranco(c, tl, u=None):
    """Barranco con un arroyo al fondo, paredes con nieve vieja."""
    IL.sky(c, 0xFF6E7C8E, 0xFFA4B2C2, 0xFFC8D4E0, y1=700)
    bosque(c, 520, h=300, seed=131, col=0xFF26323E, snow=0xFFD4DEEA, sn=0.5)
    for sx, col in ((-1, 0xFF4A4E46), (1, 0xFF3E423C)):
        w_ = skia.Path(); w_.moveTo(540 + sx * 900, 480); w_.lineTo(540 + sx * 160, 1250)
        w_.lineTo(540 + sx * 160, H + 300); w_.lineTo(540 + sx * 900, H + 300); w_.close()
        c.drawPath(w_, IL.lin(0, 480, 0, 1300, [IL.mix(col, 0xFFFFFFFF, 0.25), col]))
        c.drawPath(w_, IL.S(0xFF000000, 5))
        for q in range(6):
            yy = 560 + q * 120
            xx = 540 + sx * (900 - (yy - 480) / 770 * 740)
            c.drawOval(skia.Rect.MakeXYWH(xx - sx * 40 - 110, yy, 220, 50), IL.P(0xFFDCE4EC, 0.85))
    c.drawRect(skia.Rect.MakeLTRB(380, 1200, 700, H + 300), IL.lin(0, 1200, 0, 1600, [0xFF5E7894, 0xFF223044]))
    for q in range(10):                       # agua que corre
        y = (q * 80 + tl * 260) % 800 + 1200
        c.drawLine(420 + (q % 3) * 60, y, 470 + (q % 3) * 60, y + 30, IL.S(0xFFB4C8DC, 3, 0.7))
    rocas(c, 141, 1260, n=5, x0=360, x1=720, s=0.6)


s = toma(t_barr, "Un barranco con un arroyo bajo la nieve vieja (paneo hacia abajo)", grade=FRIO, ambient="wind",
         cam=Cam(zoom=(1.15, 1.05), center=((0.5, 0.4), (0.5, 0.55)), ease="inout2"),
         fx_=fx(fog=0.25, vignette=0.65))
s.draw(0, 3, barranco, space="world_back")
s.sfx(0.0, "water", -30)


def palas(c, tl, u=None):
    for i, x in enumerate((0.22, 0.62)):
        ph = tl * 4.5 + i * 1.7
        a = math.sin(ph) * 25
        X, Y = x * W + 90, 1000
        c.save(); c.translate(X, Y); c.rotate(-30 + a)
        c.drawLine(0, -200, 0, 120, IL.S(0xFF000000, 12)); c.drawLine(0, -200, 0, 120, IL.S(0xFF8A6E50, 7))
        bl = skia.Path(); bl.moveTo(-34, 110); bl.lineTo(34, 110); bl.lineTo(24, 190); bl.quadTo(0, 206, -24, 190); bl.close()
        c.drawPath(bl, IL.P(0xFF7A8290)); c.drawPath(bl, IL.S(0xFF000000, 5))
        c.restore()
        if math.sin(ph) > 0.6:
            for q in range(6):
                c.drawCircle(X + 60 + q * 16, Y - 40 - q * 12 * math.sin(ph), 9, IL.P(0xFFE4EAF0, 0.9))


def nieve_monton(c, tl, u=None):
    c.drawRect(skia.Rect.MakeLTRB(-700, 1080, W + 700, H + 700), IL.lin(0, 1080, 0, 1500, [0xFFD4DEEA, 0xFF8494A8]))
    pth = skia.Path(); pth.moveTo(-700, 1100)
    for i in range(0, 2000, 160):
        pth.quadTo(i - 620, 1040 + (i // 160 % 2) * 30, i - 540, 1090)
    pth.lineTo(W + 700, 1200); pth.lineTo(-700, 1200); pth.close()
    c.drawPath(pth, IL.P(0xFFD4DEEA)); c.drawPath(pth, IL.S(0xFF4A5A70, 4, 0.6))


s = toma(t_cavar, "Rescatistas cavan con palas en la nieve del barranco", grade=FRIO, ambient="wind",
         cam=Cam(zoom=(1.0, 1.08), center=((0.5, 0.48), (0.48, 0.47)), ease="linear", shake=[(0, 2, 2)]),
         fx_=fx(fog=0.15, vignette=0.65))
s.draw(0, 3, lambda c, tl, u: barranco(c, tl + 3), space="world_back")
for nm, x in (("resc0", 0.22), ("resc2", 0.62)):
    a_ = s.actor(nm, x=x, y=0.6, size=0.78, facing=1)
    a_.do(0, 3, "pose", name="hold", extra=dict(look_y=0.8, lean=14))
s.draw(0, 3, palas, space="world")
s.draw(0, 3, nieve_monton, space="world")
s.sfx(0.1, "pala", -28)
s.sfx(0.8, "pala", -29)


# =================================================================== 6. EL EXPEDIENTE Y LAS RADIOGRAFÍAS
t_exp = 39.30
t_rx = 40.90
t_med = v.at("El médico dijo")
t_auto = v.at("de un auto") - 0.0
t_fuera = v.at("pero por fuera")
t_rasg = 48.10


def mesa_archivo(c, tl, u=None):
    c.drawRect(BIG, IL.lin(0, 0, 0, H, [0xFF0E1218, 0xFF06080B]))
    g = IL.P(0xFFDCE6F2, 0.16); IL.blur(g, 200)
    c.drawCircle(500, 760, 620, g)


def carpeta(c, x, y, s, rot, sello_k=0.0, abierta=0.0, titulo_txt="ДЕЛО № 1959"):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    c.drawRoundRect(skia.Rect.MakeXYWH(-330, -440, 660, 880), 18, 18, IL.P(0xFF000000, 0.5))
    c.drawRoundRect(skia.Rect.MakeXYWH(-340, -450, 660, 880), 18, 18, IL.lin(0, -450, 0, 430, [0xFFC8B894, 0xFFA8986E]))
    c.drawRoundRect(skia.Rect.MakeXYWH(-340, -450, 660, 880), 18, 18, IL.S(0xFF000000, 7))
    f = font(SANS_B, 54)
    c.drawString(titulo_txt, -10 - f.measureText(titulo_txt) / 2, -300, f, IL.P(0xFF2A2418))
    for k in range(4):
        c.drawLine(-260, -200 + k * 60, 240, -200 + k * 60, IL.S(0xFF7A6C4E, 4))
    if sello_k > 0:
        k = min(1.0, sello_k)
        sc = 1.0 + 0.6 * (1 - k)
        c.save(); c.translate(-10, 140); c.rotate(-12); c.scale(sc, sc)
        c.drawRoundRect(skia.Rect.MakeXYWH(-250, -80, 500, 160), 16, 16, IL.S(ROJO, 12, 0.9 * k))
        fs = font(SANS_B, 74)
        c.drawString("СЕКРЕТНО", -fs.measureText("СЕКРЕТНО") / 2, 28, fs, IL.P(ROJO, 0.9 * k))
        c.restore()
    c.restore()


s = toma(t_exp, "Expediente soviético: un sello rojo SECRETO cae sobre la carpeta (LO INEXPLICABLE)",
         grade=INTERIOR, ambient="tension_fria",
         cam=Cam(zoom=(1.1, 1.0), center=((0.47, 0.42), (0.47, 0.44)), ease="out", shake=[(0.35, 0.6, 9)]),
         fx_=fx(vignette=0.75))
s.draw(0, 3, mesa_archivo, space="world_back")
s.draw(0, 3, lambda c, tl, u: carpeta(c, 520, 700, 0.95, -3, sello_k=max(0, (tl - 0.3) / 0.08)), space="world_back")
s.sfx(0.0, "papel", -29)
s.sfx(0.36, "sello", -24)


def radiografia(c, tl, u=None):
    """Negatoscopio con radiografías estilizadas (cráneo y costillas en línea) donde se encienden grietas rojas."""
    c.drawRect(BIG, IL.P(0xFF05070A))
    c.drawRoundRect(skia.Rect.MakeXYWH(80, 200, 820, 920), 20, 20, IL.P(0xFF1A2230))
    c.drawRoundRect(skia.Rect.MakeXYWH(100, 220, 780, 880), 10, 10, IL.lin(0, 220, 0, 1100, [0xFF3A5A7E, 0xFF1C2E44]))
    c.drawRoundRect(skia.Rect.MakeXYWH(80, 200, 820, 920), 20, 20, IL.S(0xFF000000, 8))
    bone = IL.S(0xFFDCEBFA, 9, 0.85)
    glow_ = IL.S(0xFF9FD8FF, 22, 0.25); IL.blur(glow_, 10)
    # cráneo (contorno simple)
    sk = skia.Path(); sk.addOval(skia.Rect.MakeXYWH(330, 260, 260, 300))
    for p_ in (glow_, bone):
        c.drawPath(sk, p_)
    c.drawOval(skia.Rect.MakeXYWH(380, 380, 60, 44), IL.S(0xFFDCEBFA, 6, 0.6)); c.drawOval(skia.Rect.MakeXYWH(480, 380, 60, 44), IL.S(0xFFDCEBFA, 6, 0.6))
    c.drawLine(460, 560, 460, 1040, IL.S(0xFFDCEBFA, 12, 0.7))      # columna
    for k in range(6):                                              # costillas
        y = 640 + k * 64
        for sx in (-1, 1):
            r_ = skia.Path(); r_.moveTo(460, y); r_.cubicTo(460 + sx * 120, y - 30, 460 + sx * 230, y + 10, 460 + sx * 220, y + 70)
            for p_ in (glow_, bone):
                c.drawPath(r_, p_)
    k = min(1.0, max(0.0, (tl - 0.3) / 1.0))
    cr = IL.S(ROJO, 6, 0.95)
    crg = IL.S(ROJO, 18, 0.45 * k); IL.blur(crg, 10)
    cracks = (((400, 300), (430, 350), (415, 390), (450, 440)), ((560, 690), (600, 720), (590, 760)),
              ((330, 760), (300, 790), (320, 830)), ((620, 820), (650, 850), (640, 900)))
    for j, pts in enumerate(cracks):
        kk = min(1.0, max(0.0, k * 4 - j))
        if kk <= 0:
            continue
        pth = skia.Path(); pth.moveTo(*pts[0])
        n = 1 + int((len(pts) - 1) * kk)
        for q in pts[1:n + 1]:
            pth.lineTo(*q)
        c.drawPath(pth, crg); c.drawPath(pth, cr)


s = toma(t_rx, "Radiografías estilizadas (cráneo y costillas en línea): se encienden grietas rojas — sin heridas",
         grade=INTERIOR, ambient="tension_fria",
         cam=Cam(zoom=(1.0, 1.12), center=((0.45, 0.4), (0.44, 0.38)), ease="linear"), fx_=fx(vignette=0.7))
s.draw(0, 3, radiografia, space="world_back")
s.sfx(0.0, "neon", -29)
s.sfx(0.4, "hielo", -27)
s.sfx(0.9, "hielo", -28)


s = toma(t_med, "El médico forense (con rostro, bata y lentes) señala la radiografía y explica", grade=INTERIOR,
         ambient="tension_fria", cam=Cam(zoom=(1.0, 1.06), center=((0.48, 0.45), (0.48, 0.44)), ease="linear"),
         fx_=fx(vignette=0.7))
s.draw(0, 3, lambda c, tl, u: (c.drawRect(BIG, IL.lin(0, 0, 0, H, [0xFF2A323E, 0xFF12161C])),
                               c.save(), c.translate(400, -20), c.scale(0.62, 0.62), radiografia(c, 3.0), c.restore()),
       space="world_back")
md = s.actor("medico", x=0.27, y=0.72, size=1.2, facing=1)
md.do(0, 3, "pose", name="point_up", extra=dict(mouth="flat", brow=0.5, look_x=0.6, look_y=-0.3))
md.do(0.2, 1.8, "talk")
s.sfx(0.0, "papel", -30)


def auto_faros(c, tl, u=None):
    """Faros de un auto de los años 50 que se acercan en la oscuridad; al final, golpe a blanco."""
    c.drawRect(BIG, IL.P(0xFF010204))
    road = skia.Path(); road.moveTo(440, 720); road.lineTo(560, 720); road.lineTo(1300, H); road.lineTo(-300, H); road.close()
    c.drawPath(road, IL.lin(0, 720, 0, H, [0xFF0A0E14, 0xFF1E2634]))
    k = min(1.0, tl / 1.7) ** 2.2
    sp = 80 + 520 * k
    cy = 760 + 220 * k
    for sx in (-1, 1):
        x = 500 + sx * sp * 0.55
        g = IL.P(0xFFFFF6E0, 0.5 + 0.4 * k); IL.blur(g, 30 + 120 * k)
        c.drawCircle(x, cy, 30 + 260 * k, g)
        c.drawCircle(x, cy, 10 + 70 * k, IL.P(0xFFFFFDF4))
    if k > 0.25:                        # silueta del auto (parrilla cromada de los 50)
        c.save(); c.translate(500, cy); c.scale(sp / 300, sp / 300)
        body = skia.Path(); body.moveTo(-300, 60); body.quadTo(-310, -40, -220, -60); body.lineTo(-140, -150)
        body.lineTo(140, -150); body.lineTo(220, -60); body.quadTo(310, -40, 300, 60); body.close()
        c.drawPath(body, IL.P(0xFF0A0C10, 0.9))
        for q in range(5):
            c.drawLine(-120, -20 + q * 14, 120, -20 + q * 14, IL.S(0xFF8A96A8, 4, 0.5))
        c.restore()
    if tl > 1.7:
        c.drawRect(BIG, IL.P(0xFFFFFFFF, min(1.0, (tl - 1.7) / 0.12)))


s = toma(t_auto, "Faros de un auto de los años 50 que se acercan a toda velocidad en la oscuridad; corte a blanco",
         grade=NOCHE, cam=Cam(zoom=(1.0, 1.15), center=((0.47, 0.45), (0.47, 0.45)), ease="in",
                              shake=[(1.2, 1.98, 10)]), fx_=fx(vignette=0.8))
s.draw(0, 3, auto_faros, space="world_back")
s.sfx(0.2, "whoosh", -27)
s.sfx(1.0, "rumble", -28)
s.sfx(1.7, "golpe_grave", -20)


def diagrama(c, tl, u=None, lado=False, scan=True):
    """Diagrama médico limpio: silueta humana de línea sobre papel cuadriculado azul."""
    c.drawRect(BIG, IL.P(0xFFE8EEF4))
    for k in range(-10, 60):
        c.drawLine(k * 40, -200, k * 40, H + 200, IL.S(0xFF9FB8D4, 2, 0.5))
        c.drawLine(-200, k * 40, W + 200, k * 40, IL.S(0xFF9FB8D4, 2, 0.5))
    c.save(); c.translate(470, 640)
    ln = IL.S(0xFF2A4A7A, 7)
    c.drawCircle(0, -330, 70, ln)
    tor = skia.Path(); tor.moveTo(-40, -258); tor.lineTo(-130, -220); tor.lineTo(-120, 60); tor.lineTo(-80, 90)
    tor.lineTo(-90, 430); tor.lineTo(-30, 430); tor.lineTo(0, 150); tor.lineTo(30, 430); tor.lineTo(90, 430)
    tor.lineTo(80, 90); tor.lineTo(120, 60); tor.lineTo(130, -220); tor.lineTo(40, -258); tor.close()
    c.drawPath(tor, ln)
    for sx in (-1, 1):
        c.drawLine(sx * 130, -220, sx * 200, 80, ln); c.drawLine(sx * 200, 80, sx * 190, 120, ln)
    if scan:
        sy = -420 + ((tl * 600) % 900)
        g = IL.P(0xFF4FD08A, 0.25); IL.blur(g, 20)
        c.drawRect(skia.Rect.MakeXYWH(-260, sy - 20, 520, 40), g)
        c.drawLine(-260, sy, 260, sy, IL.S(0xFF2FB070, 4))
    c.restore()
    f = font(MONO, 30)
    c.drawString("ЭКСПЕРТИЗА · 1959", 120, 150, f, IL.P(0xFF2A4A7A))


s = toma(t_fuera, "Diagrama médico limpio de una silueta humana: el escáner no encuentra marcas", grade=INTERIOR,
         cam=Cam(zoom=(1.08, 1.0), center=((0.46, 0.4), (0.46, 0.42)), ease="out"), fx_=fx(vignette=0.45, grain=0.05))
s.draw(0, 3, diagrama, space="world_back")
s.sfx(0.0, "whoosh_rev", -29)
s.sfx(0.3, "tick", -30)


def check_ok(c, tl, u=None):
    k = min(1.0, max(0.0, (tl - 0.2) / 0.2))
    for i, (x, y) in enumerate(((470, 310), (470, 560), (350, 760), (590, 760), (470, 960))):
        kk = min(1.0, max(0.0, k * 5 - i * 0.8))
        if kk <= 0:
            continue
        c.drawCircle(x, y, 34 * kk, IL.P(0xFF2FB070, 0.9))
        ck = skia.Path(); ck.moveTo(x - 16, y); ck.lineTo(x - 4, y + 14); ck.lineTo(x + 18, y - 14)
        c.drawPath(ck, IL.S(0xFFFFFFFF, 7))


s = toma(t_rasg, "Mismo diagrama, más cerca: marcas verdes de 'sin lesión' — texto SIN UN RASGUÑO", grade=INTERIOR,
         cam=Cam(zoom=(1.3, 1.4), center=((0.44, 0.38), (0.44, 0.36)), ease="linear", shake=[(0.0, 0.25, 8)]),
         fx_=fx(vignette=0.5, grain=0.05))
s.draw(0, 3, lambda c, tl, u: diagrama(c, tl, scan=False), space="world_back")
s.draw(0, 3, check_ok, space="world")
rotulo(s, 0.1, 1.6, "SIN UN", y=0.11, size=130)
rotulo(s, 0.16, 1.6, "RASGUÑO", y=0.19, size=150, col=HIELO)
s.sfx(0.1, "golpe_grave", -22)


# =================================================================== 7. INFORME CLASIFICADO Y RADIACIÓN
t_joven = v.at("A una de las jóvenes")
t_clasif = 51.60
t_prendas = 53.10
t_geiger = 54.55


def informe(c, tl, u=None):
    """Informe forense mecanografiado: las líneas se tachan con barras negras."""
    mesa_archivo(c, tl)
    c.save(); c.translate(480, 760); c.rotate(2)
    c.drawRect(skia.Rect.MakeXYWH(-370, -560, 740, 1060), IL.P(0xFFEDE8DA))
    c.drawRect(skia.Rect.MakeXYWH(-370, -560, 740, 1060), IL.S(0xFF000000, 6))
    f = font(MONO, 34)
    c.drawString("АКТ  № 4  —  1959", -300, -470, f, IL.P(0xFF2A2418))
    c.drawLine(-310, -440, 310, -440, IL.S(0xFF2A2418, 4))
    r = np.random.default_rng(8)
    fs = font(MONO, 24)
    for k in range(13):
        y = -390 + k * 64
        txt = "".join(r.choice(list("АБВГДЕЖЗИКЛМНОПРСТУФ ")) for _ in range(30))
        c.drawString(txt, -310, y, fs, IL.P(0xFF4A4436))
        kk = min(1.0, max(0.0, tl * 7 - k * 0.6))
        if k % 3 != 2 and kk > 0:
            w_ = (520 + r.uniform(-120, 60)) * kk
            c.drawRect(skia.Rect.MakeXYWH(-316, y - 26, w_, 34), IL.P(0xFF0A0A0C))
    c.restore()


s = toma(t_joven, "Informe forense con líneas tachadas en negro (el cuerpo y el rostro NO se muestran)",
         grade=INTERIOR, ambient="tension_fria",
         cam=Cam(zoom=(1.0, 1.1), center=((0.47, 0.4), (0.46, 0.38)), ease="linear"), fx_=fx(vignette=0.75))
s.draw(0, 3, informe, space="world_back")
s.sfx(0.0, "maquina_escribir", -29)


def clasificado(c, tl, u=None):
    mesa_archivo(c, tl)
    carpeta(c, 480, 700, 0.9, 4, titulo_txt="АКТ № 4")
    k = min(1.0, max(0.0, (tl - 0.25) / 0.08))
    if k > 0:
        sc = 1.0 + 0.8 * (1 - k)
        c.save(); c.translate(470, 640); c.rotate(-14); c.scale(sc, sc)
        c.drawRoundRect(skia.Rect.MakeXYWH(-380, -100, 760, 200), 20, 20, IL.S(ROJO, 14, 0.95 * k))
        fs = font(FONT_ANTON, 150)
        c.drawString("CLASIFICADO", -fs.measureText("CLASIFICADO") / 2, 62, fs, IL.P(ROJO, 0.95 * k))
        c.restore()


s = toma(t_clasif, "Sello rojo CLASIFICADO golpea el informe", grade=INTERIOR, ambient="tension_fria",
         cam=Cam(zoom=(1.15, 1.08), center=((0.46, 0.36), (0.45, 0.35)), ease="out", shake=[(0.27, 0.6, 12)]),
         fx_=fx(vignette=0.8))
s.draw(0, 3, clasificado, space="world_back")
s.sfx(0.27, "sello", -22)


def sueter(c, x, y, s, col, glow_k=0.0, tl=0.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    if glow_k > 0:
        g = IL.P(0xFF6CFF5A, 0.55 * glow_k * (0.75 + 0.25 * math.sin(tl * 9))); IL.blur(g, 50)
        c.drawRoundRect(skia.Rect.MakeXYWH(-300, -230, 600, 460), 120, 120, g)
    body = skia.Path(); body.moveTo(-150, -170); body.lineTo(-60, -190); body.quadTo(0, -150, 60, -190)
    body.lineTo(150, -170); body.lineTo(290, -40); body.lineTo(230, 20); body.lineTo(160, -40); body.lineTo(160, 190)
    body.lineTo(-160, 190); body.lineTo(-160, -40); body.lineTo(-230, 20); body.lineTo(-290, -40); body.close()
    c.drawPath(body, IL.lin(0, -190, 0, 190, [IL.mix(col, 0xFFFFFFFF, 0.15), IL.mix(col, 0xFF000000, 0.25)]))
    if glow_k > 0:
        c.drawPath(body, IL.P(0xFF6CFF5A, 0.25 * glow_k))
    c.drawPath(body, IL.S(0xFF000000, 7))
    for k in range(5):                         # dibujo de punto
        c.drawLine(-150, -100 + k * 60, 150, -100 + k * 60, IL.S(IL.mix(col, 0xFF000000, 0.35), 5))
    c.restore()


def mesa_lab(c, tl):
    c.drawRect(BIG, IL.lin(0, 0, 0, H, [0xFF1A2028, 0xFF0A0D12]))
    c.drawRect(skia.Rect.MakeLTRB(-700, 980, W + 700, H + 700), IL.lin(0, 980, 0, 1500, [0xFF3A4450, 0xFF161A20]))
    g = IL.P(0xFFDCE6F2, 0.2); IL.blur(g, 150)
    c.drawCircle(480, 760, 450, g)


s = toma(t_prendas, "Las prendas (sueter y pantalón) sobre la mesa del laboratorio bajo una lámpara fría",
         grade=INTERIOR, ambient="hum", cam=Cam(zoom=(1.08, 1.0), center=((0.45, 0.42), (0.47, 0.44)), ease="out"),
         fx_=fx(vignette=0.7))
s.draw(0, 3, lambda c, tl, u: (mesa_lab(c, tl), sueter(c, 470, 780, 1.1, 0xFF6A5E72),
                               c.drawRoundRect(skia.Rect.MakeXYWH(240, 1010, 480, 90), 20, 20, IL.P(0xFF2E3644))),
       space="world_back")
s.sfx(0.0, "papel", -30)


def geiger_fn(c, tl, u=None):
    mesa_lab(c, tl)
    gk = min(1.0, max(0.0, (tl - 0.7) / 0.5))
    sueter(c, 470, 820, 0.95, 0xFF6A5E72, glow_k=gk, tl=tl)
    # contador Geiger (caja con dial) arriba
    c.save(); c.translate(470, 380)
    c.drawRoundRect(skia.Rect.MakeXYWH(-230, -130, 460, 260), 26, 26, IL.lin(0, -130, 0, 130, [0xFF5A6A58, 0xFF2E3A2E]))
    c.drawRoundRect(skia.Rect.MakeXYWH(-230, -130, 460, 260), 26, 26, IL.S(0xFF000000, 7))
    c.drawRoundRect(skia.Rect.MakeXYWH(-170, -100, 340, 170), 14, 14, IL.P(0xFFEDE8DA))
    c.drawRoundRect(skia.Rect.MakeXYWH(-170, -100, 340, 170), 14, 14, IL.S(0xFF000000, 5))
    arc = skia.Path(); arc.addArc(skia.Rect.MakeXYWH(-130, -60, 260, 220), 200, 140)
    c.drawPath(arc, IL.S(0xFF2A2418, 4))
    c.drawPath(skia.Path().addArc(skia.Rect.MakeXYWH(-130, -60, 260, 220), 300, 40), IL.S(ROJO, 8))
    jit = math.sin(tl * 37) * 6 + math.sin(tl * 61) * 4
    ang = math.radians(-160 + (20 + 110 * gk) + jit * (0.3 + gk))
    c.drawLine(0, 50, math.cos(ang) * 120, 50 + math.sin(ang) * 120, IL.S(0xFF000000, 6))
    c.drawCircle(0, 50, 12, IL.P(0xFF000000))
    c.restore()
    # sonda que pasa sobre la ropa
    px = 340 + 260 * (0.5 + 0.5 * math.sin(tl * 2.4))
    c.drawLine(470 + 200, 500, px, 700, IL.S(0xFF000000, 8))
    c.save(); c.translate(px, 720); c.rotate(-20)
    c.drawRoundRect(skia.Rect.MakeXYWH(-30, -90, 60, 180), 22, 22, IL.P(0xFF3A4038)); c.drawRoundRect(skia.Rect.MakeXYWH(-30, -90, 60, 180), 22, 22, IL.S(0xFF000000, 5))
    c.restore()


s = toma(t_geiger, "Contador Geiger: la aguja salta con clics graves y la ropa brilla en verde — RADIACIÓN",
         grade=INTERIOR, ambient="hum", cam=Cam(zoom=(1.0, 1.12), center=((0.46, 0.4), (0.46, 0.38)), ease="in",
                                             shake=[(0.9, 1.5, 4)]), fx_=fx(vignette=0.75))
s.draw(0, 3, geiger_fn, space="world_back")
s.sfx(0.0, "geiger", -28)
s.sfx(0.7, "geiger", -27)
s.sfx(0.95, "tension_fria", -30)


# =================================================================== 8. LAS TEORÍAS: YETI · PRUEBA MILITAR · LUCES
t_teorias = v.at("Las teorías no pararon")
t_y2 = 57.10
t_y3 = 58.15
t_mil = 59.20
t_luces = v.at("luces extrañas")
YETI_PIEL, YETI_SOMBRA, YETI_CARA = 0xFFE4EAF0, 0xFF8494A8, 0xFF4A5466
OJO_YETI = 0xFFBFF4FF


def _peludo(cx, cy, rw, rh, seed, spikes=34, depth=0.14):
    """Óvalo con borde de pelo en picos (silueta peluda)."""
    r = np.random.default_rng(seed)
    pth = skia.Path()
    for i in range(spikes * 2):
        a = i / (spikes * 2) * 2 * math.pi
        k = 1.0 + (depth * r.uniform(0.6, 1.3) if i % 2 == 0 else -depth * 0.2)
        x, y = cx + math.cos(a) * rw * k, cy + math.sin(a) * rh * k
        (pth.moveTo if i == 0 else pth.lineTo)(x, y)
    pth.close()
    return pth


def yeti(c, x, y, s, tl, rugir=0.0, brazos=0.0, ojos=1.0, sombra=False):
    """Yeti enorme: pelaje blanco-grisáceo escarchado, cara gris oscura, ojos que brillan, aliento visible.
    (x, y) = pies. Alto ≈ 1100*s. rugir 0..1 abre la boca; brazos 0..1 los levanta."""
    c.save(); c.translate(x, y); c.scale(s, s)
    br = math.sin(tl * 2.2) * 6
    def piel(p_, lit=True):
        if sombra:
            c.drawPath(p_, IL.P(0xFF05070C))
            return
        c.drawPath(p_, IL.lin(-300, -1100, 300, 0, [YETI_PIEL, IL.mix(YETI_PIEL, YETI_SOMBRA, 0.6), YETI_SOMBRA]))
        c.drawPath(p_, IL.S(0xFF000000, 9))
    for sx in (-1, 1):                                   # piernas
        piel(_peludo(sx * 120, -170, 120, 190, 3 + sx, 18, 0.12))
    for sx in (-1, 1):                                   # brazos (cuelgan o se levantan)
        c.save(); c.translate(sx * 250, -760 + br); c.rotate(sx * (-10 - 140 * brazos))
        piel(_peludo(0, 260, 95, 300, 7 + sx, 20, 0.14))
        hand = _peludo(0, 560, 80, 70, 9 + sx, 12, 0.16)
        piel(hand)
        if not sombra:
            for q in range(3):
                cl = skia.Path(); cl.moveTo(-40 + q * 40, 610); cl.lineTo(-34 + q * 40, 660); cl.lineTo(-26 + q * 40, 610)
                c.drawPath(cl, IL.P(0xFF1A1E26))
        c.restore()
    piel(_peludo(0, -560 + br, 300, 400, 11, 40, 0.1))  # torso
    if not sombra:
        c.drawOval(skia.Rect.MakeXYWH(-170, -720 + br, 340, 380), IL.P(IL.mix(YETI_PIEL, YETI_SOMBRA, 0.4), 0.5))
    hy = -1000 + br
    piel(_peludo(0, hy, 170, 160, 13, 30, 0.14))         # cabeza
    if not sombra:
        face = skia.Path(); face.addOval(skia.Rect.MakeXYWH(-110, hy - 80, 220, 200))
        c.drawPath(face, IL.lin(0, hy - 80, 0, hy + 120, [IL.mix(YETI_CARA, 0xFFFFFFFF, 0.1), YETI_CARA]))
        c.drawPath(face, IL.S(0xFF000000, 7))
        c.drawLine(-100, hy - 40, -20, hy - 18, IL.S(0xFF1A1E26, 16)); c.drawLine(100, hy - 40, 20, hy - 18, IL.S(0xFF1A1E26, 16))
        mo = 20 + 90 * rugir                              # boca
        mouth = skia.Path(); mouth.addOval(skia.Rect.MakeXYWH(-60 - 20 * rugir, hy + 40, 120 + 40 * rugir, mo))
        c.drawPath(mouth, IL.P(0xFF14080C)); c.drawPath(mouth, IL.S(0xFF000000, 5))
        if rugir > 0.2:
            for q in (-1, 1):
                fg = skia.Path(); fg.moveTo(q * 40, hy + 44); fg.lineTo(q * 28, hy + 44 + 34 * rugir); fg.lineTo(q * 16, hy + 46)
                c.drawPath(fg, IL.P(0xFFF0F2EC)); c.drawPath(fg, IL.S(0xFF000000, 3))
                fb = skia.Path(); fb.moveTo(q * 40, hy + 40 + mo); fb.lineTo(q * 28, hy + 40 + mo - 30 * rugir); fb.lineTo(q * 16, hy + 38 + mo)
                c.drawPath(fb, IL.P(0xFFF0F2EC)); c.drawPath(fb, IL.S(0xFF000000, 3))
        IL.frost(c, (-300, -1200, 600, 1100), tl, n=120, seed=31, a=0.7)
    if ojos > 0:                                          # ojos que brillan en la tormenta
        for sx in (-1, 1):
            g = IL.P(OJO_YETI, 0.7 * ojos); IL.blur(g, 26)
            c.drawCircle(sx * 52, hy - 6, 44, g)
            c.drawOval(skia.Rect.MakeXYWH(sx * 52 - 22, hy - 16, 44, 22 * ojos), IL.P(0xFFFFFFFF, ojos))
    c.restore()


def aliento(c, tl, x, y, k=1.0, s=1.0, d=1):
    """Aliento visible del yeti: nube de vapor que sale a bocanadas."""
    for j in range(5):
        u = (tl * 0.8 + j / 5) % 1.0
        p = IL.P(0xFFEEF4FA, 0.45 * k * math.sin(math.pi * u)); IL.blur(p, 20 + 40 * u)
        c.drawCircle(x + d * (40 + 220 * u) * s, y - 60 * u * s + 30 * u * u * s, (30 + 110 * u) * s, p)


def yeti_sombra(c, tl, u=None):
    """Una sombra gigantesca se levanta detrás de la tienda iluminada por la linterna."""
    cielo_tormenta(c, tl, 0, top=0xFF0A1018, mid=0xFF2A3648, bot=0xFF6A7A90, y1=1150)
    bosque(c, 900, h=320, seed=151, col=0xFF0A1018, snow=0xFF3A4658, dens=1.4)
    nieve_suelo(c, 940, tilt=0.0, par=0)
    k = min(1.0, tl / 0.8)
    c.save(); c.translate(0, (1 - k) * 380)
    yeti(c, 470, 1180, 0.95, tl, ojos=min(1.0, max(0.0, (tl - 0.6) / 0.15)), sombra=True, brazos=0.15)
    c.restore()
    tienda(c, 200, 1180, 1.05, tl=tl, luz=1.0, rot=-2)


s = toma(t_teorias, "TEORÍA · YETI: una sombra gigante se levanta detrás de la tienda; dos ojos se encienden",
         ambient="viento_alto", cam=Cam(zoom=(1.0, 1.1), center=((0.5, 0.5), (0.52, 0.44)), ease="in"),
         fx_=fx(snow=0.9, wind=2.0, vignette=0.85))
s.draw(0, 3, yeti_sombra, space="world_back")
teoria(s)
s.sfx(0.0, "tension_fria", -28)
s.sfx(0.6, "whoosh_rev", -27)


def yeti_cara(c, tl, u=None):
    cielo_tormenta(c, tl, tl * 60, top=0xFF02040A, mid=0xFF0C1422, bot=0xFF2A3A52, y1=1600)
    yeti(c, 470, 1800 + math.sin(tl * 2) * 10, 1.25, tl, rugir=0.25 + 0.2 * math.sin(tl * 3), brazos=0.0)
    aliento(c, tl, 470, 620, k=1.0, s=1.4, d=1)


s = toma(t_y2, "TEORÍA · YETI: primer plano, ojos brillando en la tormenta y aliento visible",
         ambient="viento_alto", cam=Cam(zoom=(1.12, 1.25), center=((0.45, 0.38), (0.45, 0.36)), ease="linear",
                                         shake=[(0, 1.05, 3)]), fx_=fx(snow=1.0, wind=2.4, vignette=0.85))
s.draw(0, 3, yeti_cara, space="world_back")
teoria(s)
s.sfx(0.0, "golpe_grave", -22)
s.sfx(0.1, "rugido", -26)


def yeti_ruge(c, tl, u=None):
    cielo_tormenta(c, tl, tl * 80, top=0xFF02040A, mid=0xFF0E1626, bot=0xFF34465E, y1=1200)
    urales(c, tl, tl * 40, base=900, seed=161)
    nieve_suelo(c, 1180, par=tl * 30)
    k = min(1.0, tl / 0.3)
    yeti(c, 470, 1420, 0.92, tl, rugir=k, brazos=0.35 + 0.55 * k)
    aliento(c, tl, 470, 470, k=0.7, s=1.1)
    for q in range(12):                        # nieve que vuela por el rugido
        a = q / 12 * 2 * math.pi
        rr = 300 + (tl * 900 + q * 70) % 500
        p = IL.P(0xFFEEF4FA, 0.25); IL.blur(p, 14)
        c.drawCircle(470 + math.cos(a) * rr, 520 + math.sin(a) * rr * 0.6, 30, p)


s = toma(t_y3, "TEORÍA · YETI: plano completo, el yeti ruge con los brazos en alto en la tormenta de nieve",
         ambient="viento_alto", cam=Cam(zoom=(1.2, 1.02), center=((0.45, 0.45), (0.46, 0.44)), ease="out",
                                         shake=[(0.0, 1.0, 14)]), fx_=fx(snow=1.0, wind=2.8, vignette=0.8))
s.draw(0, 3, yeti_ruge, space="world_back")
teoria(s)
rotulo(s, 0.0, 1.05, "YETI", y=0.12, size=190, col=HIELO)
s.sfx(0.0, "rugido", -20)
s.sfx(0.0, "hielo", -28)


def militar(c, tl, u=None):
    """Un misil sube y estalla en el cielo: el destello naranja ilumina las montañas."""
    k_exp = max(0.0, min(1.0, (tl - 0.6) / 0.15)) * math.exp(-max(0.0, tl - 0.75) * 1.2)
    cielo_tormenta(c, tl, 0, top=IL.mix(0xFF010205, 0xFF5A3418, k_exp * 0.8), mid=IL.mix(0xFF070C16, 0xFFB0662A, k_exp * 0.6),
                   bot=IL.mix(0xFF1A2436, 0xFFE8A060, k_exp * 0.5), y1=1150, seed=23)
    if tl < 0.65:                              # estela del misil
        u = tl / 0.65
        x, y = 260 + 300 * u, 1150 - 820 * u
        c.drawLine(260, 1150, x, y, IL.S(0xFFE4EAF0, 6, 0.6))
        g = IL.P(0xFFFFE0A0, 0.9); IL.blur(g, 12); c.drawCircle(x, y, 18, g)
    if tl >= 0.6:
        r_ = 60 + 520 * min(1.0, (tl - 0.6) / 0.6)
        g = IL.P(0xFFFFB060, 0.75 * max(0.2, k_exp)); IL.blur(g, r_ * 0.4)
        c.drawCircle(560, 330, r_, g)
        c.drawCircle(560, 330, r_ * 0.3, IL.P(0xFFFFF4D8, 0.9 * k_exp))
    urales(c, tl, 0, base=1000, seed=171)
    if k_exp > 0:                              # las montañas se encienden de naranja
        c.drawRect(skia.Rect.MakeLTRB(-700, 500, W + 700, 1400), IL.P(0xFFFF9A4A, 0.28 * k_exp))
    c.drawRect(skia.Rect.MakeLTRB(-700, 1240, W + 700, H + 700), IL.lin(0, 1240, 0, 1700, [0xFF0E1420, 0xFF03050A]))


s = toma(t_mil, "TEORÍA · PRUEBA MILITAR: un misil estalla y su luz ilumina las montañas; siluetas de soldados soviéticos",
         ambient="wind", cam=Cam(zoom=(1.08, 1.0), center=((0.47, 0.45), (0.48, 0.47)), ease="out",
                                 shake=[(0.6, 1.4, 12)]), fx_=fx(snow=0.4, wind=1.0, vignette=0.75))
s.draw(0, 3, militar, space="world_back")
for i, (x, sz) in enumerate(((0.12, 0.62), (0.3, 0.66), (0.5, 0.6), (0.68, 0.64), (0.84, 0.58))):
    a_ = s.actor(f"soldado{i}", x=x, y=0.63, size=sz * 0.8, facing=1 if i % 2 else -1)
    a_.do(0, 3, "pose", name="neutral" if i % 2 else "point_up")
teoria(s)
rotulo(s, 0.2, 1.8, "PRUEBA MILITAR", y=0.13, size=116)
s.sfx(0.0, "whoosh", -27)
s.sfx(0.62, "explosion", -20)
s.sfx(0.7, "rumble", -27)


def luces_cielo(c, tl, u=None):
    """Esferas naranjas brillantes flotan sobre la montaña de noche."""
    cielo_tormenta(c, tl, 0, top=0xFF010206, mid=0xFF080E1A, bot=0xFF1C2638, y1=1100, seed=29)
    IL.stars(c, tl, n=300, bright=0.6)
    montana_muerta(c, tl, 0)
    for i, (x0, y0, r0) in enumerate(((300, 360, 46), (560, 260, 60), (760, 420, 38), (440, 520, 30))):
        x = x0 + math.sin(tl * 1.3 + i) * 40
        y = y0 + math.cos(tl * 1.1 + i * 2) * 26 - tl * 20
        pul = 0.8 + 0.2 * math.sin(tl * 6 + i)
        g = IL.P(NARANJA, 0.55 * pul); IL.blur(g, r0 * 1.4)
        c.drawCircle(x, y, r0 * 3.2, g)
        c.drawCircle(x, y, r0, IL.P(0xFFFFB46A, 0.95))
        c.drawCircle(x - r0 * 0.25, y - r0 * 0.25, r0 * 0.4, IL.P(0xFFFFF0D0, 0.9))
        c.drawRect(skia.Rect.MakeLTRB(-700, 700, W + 700, 1300), IL.P(NARANJA, 0.015 * pul))


s = toma(t_luces, "TEORÍA · LUCES EN EL CIELO: esferas naranjas brillantes flotan sobre la montaña de noche",
         ambient="tension_fria", cam=Cam(zoom=(1.0, 1.1), center=((0.48, 0.42), (0.47, 0.38)), ease="linear"),
         fx_=fx(snow=0.25, wind=0.6, vignette=0.75))
s.draw(0, 3, luces_cielo, space="world_back")
teoria(s)
rotulo(s, 0.1, 1.9, "LUCES EN EL CIELO", y=0.13, size=110, colors={"LUCES": NARANJA})
s.sfx(0.1, "riser", -29)


# =================================================================== 9. ERAN DIEZ
t_diez = 62.95
t_adios = 64.60
t_nueve = 66.30
t_solo = 68.20
DIEZ = ["dyatlov", "zina", "lyuda", "yuri", "rustem", "kolya", "yura", "sasha", "semyon", "yudin"]


def diez_fondo(c, tl, u=None):
    cielo_gris(c, tl, tl * 20)
    urales(c, tl, 20 + tl * 20, base=780, seed=181, noche=False)
    bosque(c, 860, h=200, seed=111, col=0xFF26323E, snow=0xFFE4EAF0)
    nieve_suelo(c, 900, noche=False, par=tl * 30)


s = toma(t_diez, "Los diez en fila sobre la nieve — texto ERAN 10", grade=FRIO, ambient="wind",
         cam=Cam(zoom=(1.06, 1.0), center=((0.47, 0.5), (0.5, 0.5)), ease="out"),
         fx_=fx(snow=0.3, wind=0.7, vignette=0.6))
s.draw(0, 3, diez_fondo, space="world_back")
for i, nm in enumerate(DIEZ):
    a_ = s.actor(nm, x=0.04 + i * 0.092, y=0.56 + (i % 2) * 0.012, size=0.4, facing=0)
    a_.do(0, 3, "pose", name="neutral", extra=dict(mouth="smile"))
rotulo(s, 0.0, 1.65, "ERAN 10", y=0.13, size=170, colors={"10": ROJO})
s.sfx(0.0, "golpe_grave", -24)


s = toma(t_adios, "Yuri Yudin se detiene, se despide con la mano y regresa; los demás siguen", grade=FRIO,
         ambient="wind", cam=Cam(zoom=(1.0, 1.06), center=((0.48, 0.48), (0.47, 0.46)), ease="linear"),
         fx_=fx(snow=0.4, wind=0.9, vignette=0.6))
s.draw(0, 3, lambda c, tl, u: diez_fondo(c, tl + 2), space="world_back")
for i, nm in enumerate(DIEZ[:9]):
    a_ = s.actor(nm, x=0.4 + i * 0.07, y=0.5, size=0.3, facing=1)
    a_.do(0, 3, "walk", to=(0.62 + i * 0.07) * W, y=0.48 * H)
    a_.do(0, 3, "scale_to", to=0.26)
yd = s.actor("yudin", x=0.24, y=0.7, size=0.95, facing=0)
yd.do(0, 1.0, "pose", name="wave", extra=dict(mouth="smile", brow=0.1, brow_tilt=0.5))
yd.do(1.0, 1.7, "pose", name="sad")
s.sfx(0.0, "footsteps", -30)


def tormenta_trago(c, tl, u=None):
    """La niebla y la nieve se tragan la fila de nueve."""
    k = min(1.0, max(0.0, (tl - 0.4) / 1.3))
    c.drawRect(BIG, IL.P(0xFF8C9AAC, 0.9 * k ** 1.3))
    IL.fog(c, 900, 300, 0xFFAAB6C4, 0.7 * k)


s = toma(t_nueve, "Los nueve siguen y desaparecen en la tormenta", grade=FRIO, ambient="viento_alto",
         cam=Cam(zoom=(1.0, 1.1), center=((0.5, 0.48), (0.52, 0.44)), ease="linear"),
         fx_=fx(snow=0.9, wind=2.2, vignette=0.7, fog=0.4))
s.draw(0, 3, lambda c, tl, u: (cielo_tormenta(c, tl, tl * 40, top=0xFF3C4858, mid=0xFF6E7C8E, bot=0xFF9AA8BA,
                                              y1=1000), nieve_suelo(c, 940, noche=False, par=tl * 20)),
       space="world_back")
for i, nm in enumerate(DIEZ[:9]):
    a_ = s.actor(nm, x=0.3 + i * 0.05, y=0.62 - i * 0.012, size=0.42 - i * 0.015, facing=1)
    a_.do(0, 3, "walk", to=(0.48 + i * 0.05) * W, y=(0.52 - i * 0.01) * H)
    a_.do(0, 3, "scale_to", to=0.2)
s.draw(0, 3, tormenta_trago, space="world")
s.sfx(0.0, "whoosh", -30)


def regreso(c, tl, u=None):
    cielo_tormenta(c, tl, tl * 20, top=0xFF141C28, mid=0xFF3A4658, bot=0xFF7A8A9E, y1=1000, seed=31)
    c.save(); c.translate(120, -120); c.scale(0.75, 0.75)
    montana_muerta(c, tl, 0)
    c.restore()
    c.drawRect(skia.Rect.MakeLTRB(-700, 900, W + 700, H + 700), IL.lin(0, 900, 0, 1500, [0xFFC4CED8, 0xFF7A8A9E]))
    IL.fog(c, 900, 160, 0xFF8C9AAC, 0.6)


s = toma(t_solo, "El único que volvió a casa: Yudin, solo, mira hacia atrás la montaña", grade=FRIO,
         ambient="wind", cam=Cam(zoom=(1.0, 1.08), center=((0.47, 0.46), (0.45, 0.44)), ease="linear"),
         fx_=fx(snow=0.5, wind=1.2, vignette=0.7))
s.draw(0, 3, regreso, space="world_back")
yd = s.actor("yudin", x=0.66, y=0.72, size=1.05, facing=-1)
yd.do(0, 3, "pose", name="sad", extra=dict(look_x=-0.9, look_y=-0.3, lid=0.3))
s.draw(0, 3, lambda c, tl, u: vaho(c, tl, 560, 900, -1, 0.7, 3), space="world")
rotulo(s, 0.3, 2.0, "EL ÚNICO", y=0.12, size=120, col=HIELO)
s.sfx(0.0, "wind", -30)


# =================================================================== 10. 2020: CONCLUSIÓN OFICIAL
t_2020 = 70.20
t_aval = 71.80
t_cient = 73.60
t_tablero = 75.70
t_grieta = 77.40
t_vacia = 79.40


s = toma(t_2020, "El expediente se reabre: sello 2020 sobre la carpeta", grade=INTERIOR, ambient="tension_fria",
         cam=Cam(zoom=(1.0, 1.1), center=((0.47, 0.42), (0.47, 0.4)), ease="out"), fx_=fx(vignette=0.75))
s.draw(0, 3, lambda c, tl, u: (mesa_archivo(c, tl), carpeta(c, 500, 760, 0.85, 6, titulo_txt="ДЕЛО № 1959")),
       space="world_back")
rotulo(s, 0.15, 1.6, "2020", y=0.13, size=210, col=HIELO)
s.sfx(0.15, "sello", -26)


def avalancha(c, tl, u=None):
    cielo_gris(c, tl, tl * 30)
    pth = skia.Path(); pth.moveTo(-200, 420); pth.lineTo(1300, 1200); pth.lineTo(1300, H + 200); pth.lineTo(-200, H + 200)
    pth.close()
    c.drawPath(pth, IL.lin(0, 420, 0, 1400, [0xFFE4EAF0, 0xFF8494A8])); c.drawPath(pth, IL.S(0xFF000000, 5))
    k = min(1.0, max(0.0, (tl - 0.2) / 1.3))
    tienda(c, 760, 1180, 0.55, tl=tl, rot=28, nieve=0.0)
    r = np.random.default_rng(12)
    for q in range(40):                        # placa de nieve que se desliza
        f = r.random()
        x = -100 + (f * 400) + k * 860 * (0.7 + 0.3 * r.random())
        y = 420 + (x + 200) * 0.52 - r.uniform(0, 80)
        rr = r.uniform(30, 90) * (0.6 + k)
        p = IL.P(0xFFF0F4F8, 0.85); IL.blur(p, 10)
        c.drawCircle(x, y, rr, p)
    c.drawLine(-200, 420 + 30, 200 + k * 300, 640 + k * 160, IL.S(0xFF4A5A70, 4, 0.6))


s = toma(t_aval, "Animación de avalancha: la placa de nieve se desliza hacia la tienda — CONCLUSIÓN OFICIAL: AVALANCHA",
         grade=FRIO, ambient="wind", cam=Cam(zoom=(1.0, 1.08), center=((0.48, 0.45), (0.5, 0.48)), ease="linear",
                                              shake=[(0.3, 1.8, 7)]), fx_=fx(snow=0.4, wind=1.4, vignette=0.6))
s.draw(0, 3, avalancha, space="world_back")
rotulo(s, 0.05, 1.8, "CONCLUSIÓN OFICIAL:", y=0.11, size=86)
rotulo(s, 0.15, 1.8, "AVALANCHA", y=0.18, size=150, col=HIELO)
s.sfx(0.2, "rumble", -26)
s.sfx(0.9, "thunder_low", -28)


def rueda_prensa(c, tl, u=None):
    c.drawRect(BIG, IL.lin(0, 0, 0, H, [0xFF2A3240, 0xFF12161E]))
    for k in range(6):
        c.drawRect(skia.Rect.MakeXYWH(-100 + k * 220, 200, 200, 700), IL.P(0xFF323A4A, 0.6))


def microfonos(c, tl, u=None):
    c.drawRect(skia.Rect.MakeXYWH(-200, 1120, W + 400, 300), IL.lin(0, 1120, 0, 1400, [0xFF3A2E26, 0xFF1A1410]))
    c.drawLine(-200, 1120, W + 200, 1120, IL.S(0xFF000000, 6))
    for k, (x, a) in enumerate(((380, -14), (500, 6), (600, 18))):
        c.save(); c.translate(x, 1120); c.rotate(a)
        c.drawLine(0, 0, 0, -150, IL.S(0xFF000000, 9))
        c.drawRoundRect(skia.Rect.MakeXYWH(-22, -210, 44, 70), 20, 20, IL.P(0xFF22262C)); c.drawRoundRect(skia.Rect.MakeXYWH(-22, -210, 44, 70), 20, 20, IL.S(0xFF000000, 5))
        c.restore()
    if int(tl * 5) % 4 == 0:                  # flash de cámara
        c.drawRect(BIG, IL.P(0xFFFFFFFF, 0.12))


s = toma(t_cient, "Un científico admite en rueda de prensa que el misterio no está resuelto", grade=INTERIOR,
         ambient="room", cam=Cam(zoom=(1.0, 1.07), center=((0.48, 0.44), (0.48, 0.42)), ease="linear"),
         fx_=fx(vignette=0.65))
s.draw(0, 3, rueda_prensa, space="world_back")
ci = s.actor("cientifico", x=0.46, y=0.64, size=1.0, facing=0)
ci.do(0, 3, "pose", name="shrug", extra=dict(mouth="flat"))
ci.do(0.3, 1.9, "talk")
s.draw(0, 3, microfonos, space="world")
s.sfx(0.4, "click", -30)
s.sfx(1.2, "click", -30)


def tablero(c, tl, u=None):
    """Tablero de corcho: pistas unidas con hilo rojo y signos de interrogación."""
    c.drawRect(BIG, IL.P(0xFF06080B))
    c.drawRect(skia.Rect.MakeXYWH(40, 160, 880, 1000), IL.lin(0, 160, 0, 1160, [0xFF6A5640, 0xFF4A3C2C]))
    c.drawRect(skia.Rect.MakeXYWH(40, 160, 880, 1000), IL.S(0xFF000000, 8))
    items = ((220, 330, "TIENDA"), (700, 300, "HUELLAS"), (230, 760, "RAYOS X"), (720, 720, "GEIGER"), (470, 1000, "1959"))
    k = min(1.0, tl / 1.0)
    for i, (x, y, _) in enumerate(items):
        for j, (x2, y2, _) in enumerate(items):
            if j > i and (i + j) % 2 == 1:
                c.drawLine(x, y, x + (x2 - x) * k, y + (y2 - y) * k, IL.S(ROJO, 4))
    f = font(SANS_B, 30)
    for i, (x, y, txt) in enumerate(items):
        c.save(); c.translate(x, y); c.rotate((-6, 4, 5, -3, 2)[i])
        c.drawRect(skia.Rect.MakeXYWH(-110, -80, 220, 170), IL.P(0xFFEDE8DA)); c.drawRect(skia.Rect.MakeXYWH(-110, -80, 220, 170), IL.S(0xFF000000, 5))
        c.drawRect(skia.Rect.MakeXYWH(-92, -64, 184, 100), IL.P(0xFF2A3446))
        c.drawString(txt, -f.measureText(txt) / 2, 72, f, IL.P(0xFF2A2418))
        c.drawCircle(0, -70, 10, IL.P(ROJO))
        c.restore()
    fq = font(FONT_ANTON, 150)
    for i, (x, y) in enumerate(((470, 560), (800, 1000), (140, 1060))):
        pul = 0.6 + 0.4 * math.sin(tl * 5 + i)
        c.drawString("?", x - 30, y, fq, IL.S(0xFF000000, 12))
        c.drawString("?", x - 30, y, fq, IL.P(HIELO, pul))


s = toma(t_tablero, "Tablero de pistas unido con hilo rojo y signos de interrogación: partes sin explicar",
         grade=INTERIOR, ambient="tension_fria",
         cam=Cam(zoom=(1.12, 1.0), center=((0.46, 0.4), (0.46, 0.42)), ease="out"), fx_=fx(vignette=0.75))
s.draw(0, 3, tablero, space="world_back")
s.sfx(0.0, "whoosh_rev", -30)


def palabra_grieta(c, tl, u=None):
    """La palabra AVALANCHA se agrieta y se parte."""
    c.drawRect(BIG, IL.lin(0, 0, 0, H, [0xFF0A1018, 0xFF1C2638]))
    c.save(); c.translate(0, -140); c.scale(1, 1)
    montana_muerta(c, tl, 0)
    c.restore()
    c.drawRect(BIG, IL.P(0xFF000000, 0.45))
    k = min(1.0, max(0.0, (tl - 0.6) / 0.5))
    fs = font(FONT_ANTON, 190)
    txt = "AVALANCHA"
    w_ = fs.measureText(txt)
    x0, y0 = 470 - w_ / 2, 760
    crack = [(470, 560), (450, 640), (490, 700), (455, 770), (500, 840), (470, 920)]
    for side in (-1, 1):
        c.save()
        clip = skia.Path(); clip.moveTo(470 + side * 2000, 400)
        for (x, y) in crack:
            clip.lineTo(x, y)
        clip.lineTo(470 + side * 2000, 1000); clip.close()
        c.clipPath(clip, doAntiAlias=True)
        c.translate(side * 40 * k, 30 * k * (1 if side > 0 else 0.4)); c.rotate(side * 4 * k)
        c.drawString(txt, x0, y0, fs, IL.S(0xFF000000, 16))
        c.drawString(txt, x0, y0, fs, IL.P(HIELO))
        c.restore()
    if tl > 0.45:
        kk = min(1.0, (tl - 0.45) / 0.2)
        pth = skia.Path(); pth.moveTo(*crack[0])
        for (x, y) in crack[1:1 + int(5 * kk)]:
            pth.lineTo(x, y)
        g = IL.S(0xFFFFFFFF, 10, 0.8 * (1 - k)); IL.blur(g, 6)
        c.drawPath(pth, g)


s = toma(t_grieta, "La palabra AVALANCHA se agrieta y se parte (nunca se van a explicar)", ambient="tension_fria",
         cam=Cam(zoom=(1.0, 1.06), center=((0.47, 0.4), (0.47, 0.4)), ease="linear", shake=[(0.6, 1.0, 9)]),
         fx_=fx(snow=0.3, wind=0.8, vignette=0.8))
s.draw(0, 3, palabra_grieta, space="world_back")
s.sfx(0.6, "hielo", -24)
s.sfx(0.62, "golpe_grave", -21)


def tienda_vacia(c, tl, u=None):
    cielo_tormenta(c, tl, tl * 50, top=0xFF03050A, mid=0xFF0E1624, bot=0xFF34445C, y1=1000, seed=37)
    urales(c, tl, 20 + tl * 30, base=780, seed=191)
    nieve_suelo(c, 900, tilt=-0.04, par=tl * 40)
    tienda(c, 290, 1060, 1.25, rasgada=1.0, tl=tl, nieve=0.35, rot=-2)
    for k in range(5):
        xx = (tl * 800 + k * 380) % 1800 - 400
        p = IL.P(0xFFDCE6F2, 0.3); IL.blur(p, 30)
        c.drawOval(skia.Rect.MakeXYWH(xx, 1000 + k * 60, 420, 60), p)


s = toma(t_vacia, "La tienda vacía y rasgada en la nieve; sólo el viento (nadie sobrevivió para contarlo)",
         ambient="viento_alto", cam=Cam(zoom=(1.12, 1.02), center=((0.45, 0.48), (0.47, 0.5)), ease="out"),
         fx_=fx(snow=0.8, wind=2.2, vignette=0.8))
s.draw(0, 3, tienda_vacia, space="world_back")
s.sfx(0.3, "rasgar", -30)


# =================================================================== 11. CIERRE
t_mont = 81.55
t_ojos = 83.05
t_negro = 84.50


s = toma(t_mont, "La Montaña Muerta de noche en la tormenta", ambient="viento_alto",
         cam=Cam(zoom=(1.0, 1.12), center=((0.5, 0.48), (0.47, 0.42)), ease="linear"),
         fx_=fx(snow=0.9, wind=2.2, vignette=0.85))
s.draw(0, 3, lambda c, tl, u: montana_muerta(c, tl + 5, 40 + tl * 20), space="world_back")
s.sfx(0.0, "trueno", -30)


def ojos_tormenta(c, tl, u=None):
    cielo_tormenta(c, tl, tl * 40, top=0xFF000103, mid=0xFF04070C, bot=0xFF0E1420, y1=1500, seed=41)
    bosque(c, 1250, h=700, seed=171, col=0xFF010204, snow=0xFF141A26, dens=1.2)
    o = 0.0
    if 0.35 < tl < 1.05:
        o = min(1.0, (tl - 0.35) / 0.12) * min(1.0, (1.05 - tl) / 0.1)
    for sx in (-1, 1):
        g = IL.P(OJO_YETI, 0.7 * o); IL.blur(g, 30)
        c.drawCircle(470 + sx * 60, 640, 50, g)
        c.drawOval(skia.Rect.MakeXYWH(470 + sx * 60 - 24, 630, 48, 22 * o), IL.P(0xFFFFFFFF, o))


s = toma(t_ojos, "Dos ojos brillantes se abren un instante en la tormenta y desaparecen", ambient="viento_alto",
         cam=Cam(zoom=(1.0, 1.08), center=((0.47, 0.4), (0.46, 0.36)), ease="in"),
         fx_=fx(snow=1.0, wind=2.4, vignette=0.85))
s.draw(0, 3, ojos_tormenta, space="world_back")
s.sfx(0.35, "heartbeat", -29)
s.sfx(0.4, "rugido", -30)

s = toma(t_negro, "Negro — texto ¿QUÉ PASÓ ESA NOCHE?", bg=0xFF000000, cam=Cam(zoom=(1.0, 1.04)),
         fx_=fx(vignette=0.0, grain=0.05))
rotulo(s, 0.0, 3.0, "¿QUÉ PASÓ", y=0.38, size=150)
rotulo(s, 0.08, 3.0, "ESA NOCHE?", y=0.47, size=160, col=ROJO)
s.sfx(0.0, "golpe_grave", -22)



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
