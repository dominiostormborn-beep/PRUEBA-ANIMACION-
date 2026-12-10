"""
"La Plaga del Baile" (Estrasburgo, 1518) — Horror2D. Terror medieval inquietante, frenético y perturbador. Nada gráfico.
Audio: narracion_limpia.mp3 (silencios > 0.4 s recortados a 0.3 s) + 1 s de cola. SIN música (la agrega el usuario).
Tambores y flautas medievales sólo como SFX bajos en las escenas indicadas (se aceleran en la escena 6).

  python3 projects/baile/storyboard.py --hook        -> hook_prueba.mp4
  python3 projects/baile/storyboard.py               -> final.mp4 + final.srt + tomas.txt
  python3 projects/baile/storyboard.py --still 3.0   -> cuadro de prueba

Reglas: bailarines siempre espasmódicos (brazos rígidos, cabeza caída, giros torpes), nunca alegres. Caídos genéricos:
tendidos con ojos en X caricaturescos, sin sangre ni heridas. La mujer que empezó todo: con rostro, delantal y pañuelo,
sin vello facial y NUNCA con ojos en X. Personajes femeninos sin vello facial. San Vito sólo como estatua/vitral de un
santo (nunca monstruo ni demonio); la "maldición" son sombras que hacen bailar a la gente.
Paleta: ocres y marrones bajo un sol amarillo enfermizo; de noche antorchas naranjas y sombras largas.
Los ZAPATOS ROJOS son el único rojo intenso del video (resaltes de texto en amarillo).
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
AMARILLO = 0xFFFFD23A
ROJO_ZAP = 0xFFE01E1E           # sólo los zapatos rojos
BLANCO = 0xFFF6F1E6
ANTORCHA = 0xFFFF8A2A
CX = 0.44
BIG = skia.Rect.MakeLTRB(-700, -700, W + 700, H + 700)
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

v = Video(HERE, audio="narracion_limpia.mp3", lang="es", tail=1.0,
          sub_style=dict(font=FONT_ANTON, size=84, y=0.60, x=CX, maxw=0.72, upper=True, stroke=0.24,
                         color=BLANCO, max_words=3, max_chars=20,
                         keywords={"murieron": AMARILLO, "bailar": AMARILLO, "desplomarse": AMARILLO,
                                   "cientos": AMARILLO, "nunca": AMARILLO, "empeoró": AMARILLO,
                                   "maldición": AMARILLO},
                         phrases=[("más rápido", AMARILLO), ("zapatos rojos", ROJO_ZAP), ("nadie sabe", AMARILLO)]))
# SFX en dB (relativos al master; la voz queda en ~-14 LUFS): -26..-30 normal, impactos máx. -18. Sin música.
v.mix_opts = dict(sfx_db=True, amb_db=-31.0, default_db=-28.0, max_db=-18.0)
v.default_fx = dict(grain=0.08, vignette=0.6, fog=0.0)

SOL = dict(sat=0.92, contrast=1.1, warm=0.14, bright=0.0)          # verano sofocante, amarillo enfermizo
NOCHE = dict(sat=0.85, contrast=1.16, warm=0.06, bright=-0.05)      # antorchas
INTERIOR = dict(sat=0.85, contrast=1.14, warm=0.08, bright=-0.03)   # velas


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


# =================================================================== lista de tomas (se exporta a tomas.txt)
TOMAS = {}


def toma(t0, desc, bg=0xFF1A120A, cam=None, transition="cut", grade=None, ambient=None, fx_=None):
    TOMAS[t0] = desc
    return v.shot(t0, bg, cam or Cam(), transition=transition, grade=grade or SOL, ambient=ambient,
                  fx=fx_ if fx_ is not None else fx())


# =================================================================== Estrasburgo 1518: cielo, casas, empedrado
def cielo_sol(c, tl, par=0.0, y1=1100, sol=(760, 300), k=1.0):
    """Cielo de verano sofocante: amarillo enfermizo, sol pálido con halo que vibra."""
    IL.sky(c, 0xFFB8A050, 0xFFD8C070, 0xFFE8D8A0, y1=y1, mid_pos=0.5)
    x, y = sol[0] - par * 0.05, sol[1]
    for r_, a in ((420, 0.18), (260, 0.3), (150, 0.5)):
        g = IL.P(0xFFFFF0A0, a * k * (0.92 + 0.08 * math.sin(tl * 3))); IL.blur(g, r_ * 0.5)
        c.drawCircle(x, y, r_, g)
    c.drawCircle(x, y, 80, IL.P(0xFFFFF8D8, 0.95 * k))


def cielo_noche(c, tl, par=0.0, y1=1100):
    IL.sky(c, 0xFF07060A, 0xFF1A1218, 0xFF3A2418, y1=y1, mid_pos=0.55)
    c.save(); c.translate(-par * 0.1, 0)
    IL.stars(c, tl, n=260, bright=0.5, milky=False)
    c.restore()


MURO = (0xFFD8B888, 0xFFC8A070, 0xFFB89068, 0xFFD0B490, 0xFFC09878)
VIGA = 0xFF4A3220
TEJA = (0xFF6A3A26, 0xFF5A3424, 0xFF7A4A30)


def casa(c, x, y, w, h, seed=0, noche=False, luz=0.0, puerta=None, ventanas=True, techo=True, abierta=0.0):
    """Casa de entramado de madera de Estrasburgo (yeso ocre + vigas oscuras + tejado empinado).
    (x, y) = esquina inferior izquierda. puerta=fracción x de la puerta. abierta: 0..1 la puerta se abre."""
    r = np.random.default_rng(seed)
    col = MURO[seed % len(MURO)]
    if noche:
        col = IL.mix(col, 0xFF120C0A, 0.72)
    vig = VIGA if not noche else 0xFF140C08
    c.drawRect(skia.Rect.MakeXYWH(x, y - h, w, h), IL.lin(x, y - h, x + w, y, [IL.mix(col, 0xFFFFFFFF, 0.08), col]))
    pisos = max(2, int(h / 230))
    for i in range(pisos + 1):                              # vigas horizontales
        yy = y - h + h * i / pisos
        c.drawRect(skia.Rect.MakeXYWH(x, yy - 9, w, 18), IL.P(vig))
    nv = max(2, int(w / 120))
    for j in range(nv + 1):                                 # postes y cruces
        xx = x + w * j / nv
        c.drawRect(skia.Rect.MakeXYWH(xx - 8, y - h, 16, h), IL.P(vig))
        if j < nv:
            for i in range(pisos):
                y0 = y - h + h * i / pisos
                y1_ = y0 + h / pisos
                if (i + j + seed) % 3 == 0:
                    c.drawLine(xx, y0, xx + w / nv, y1_, IL.S(vig, 12))
                elif (i + j + seed) % 3 == 1:
                    c.drawLine(xx + w / nv, y0, xx, y1_, IL.S(vig, 12))
    wins = []
    if ventanas:
        for i in range(pisos - 1 if puerta is not None else pisos):
            for j in range(nv):
                if r.random() < 0.25:
                    continue
                wx = x + w * (j + 0.5) / nv - 34
                wy = y - h + h * (i + 0.5) / pisos - 44
                lit = luz > 0 and r.random() < 0.7
                c.drawRect(skia.Rect.MakeXYWH(wx, wy, 68, 88), IL.P(0xFFFFB050 if lit else 0xFF1A120C))
                if lit:
                    glow(c, wx + 34, wy + 44, 70, ANTORCHA, 0.35 * luz)
                c.drawLine(wx + 34, wy, wx + 34, wy + 88, IL.S(vig, 6)); c.drawLine(wx, wy + 44, wx + 68, wy + 44, IL.S(vig, 6))
                c.drawRect(skia.Rect.MakeXYWH(wx, wy, 68, 88), IL.S(0xFF000000, 5))
                wins.append((wx + 34, wy + 44))
    if puerta is not None:
        dx = x + w * puerta - 60
        c.drawRect(skia.Rect.MakeXYWH(dx, y - 210, 120, 210), IL.P(0xFF0A0604))
        if abierta < 1:
            dw = 120 * (1 - abierta)
            c.drawRect(skia.Rect.MakeXYWH(dx, y - 210, dw, 210), IL.lin(dx, 0, dx + 120, 0, [0xFF6A4628, 0xFF4A3018]))
            for q in range(3):
                c.drawLine(dx + dw * (q + 1) / 4, y - 205, dx + dw * (q + 1) / 4, y, IL.S(0xFF2A1A0E, 4))
            c.drawRect(skia.Rect.MakeXYWH(dx, y - 210, dw, 210), IL.S(0xFF000000, 5))
        c.drawRect(skia.Rect.MakeXYWH(dx - 10, y - 220, 140, 220), IL.S(vig, 10))
    c.drawRect(skia.Rect.MakeXYWH(x, y - h, w, h), IL.S(0xFF000000, 6))
    if techo:
        rh = w * 0.75
        roof = skia.Path(); roof.moveTo(x - 30, y - h + 10); roof.lineTo(x + w / 2, y - h - rh); roof.lineTo(x + w + 30, y - h + 10)
        roof.close()
        tc = TEJA[seed % 3] if not noche else 0xFF1A100C
        c.drawPath(roof, IL.lin(0, y - h - rh, 0, y - h, [IL.mix(tc, 0xFF000000, 0.2), tc]))
        for q in range(1, 6):
            yy = y - h - rh + rh * q / 6
            half = (w / 2 + 30) * q / 6
            c.drawLine(x + w / 2 - half, yy, x + w / 2 + half, yy, IL.S(IL.mix(tc, 0xFF000000, 0.35), 4))
        c.drawPath(roof, IL.S(0xFF000000, 6))
        if r.random() < 0.6:                               # buhardilla
            bx = x + w / 2 - 40
            by = y - h - rh * 0.45
            c.drawRect(skia.Rect.MakeXYWH(bx, by, 80, 70), IL.P(IL.mix(col, 0xFF000000, 0.1)))
            c.drawRect(skia.Rect.MakeXYWH(bx + 18, by + 16, 44, 44), IL.P(0xFF1A120C))
            c.drawRect(skia.Rect.MakeXYWH(bx, by, 80, 70), IL.S(0xFF000000, 5))
    return wins


def empedrado(c, y0, y1=H + 300, noche=False, par=0.0, seed=3, col=None):
    """Suelo de adoquines en perspectiva (filas que se ensanchan hacia abajo)."""
    base = col or (0xFF9A8060 if not noche else 0xFF2A1E16)
    c.drawRect(skia.Rect.MakeLTRB(-700, y0, W + 700, y1), IL.lin(0, y0, 0, y0 + 700, [IL.mix(base, 0xFFFFFFFF, 0.08), IL.mix(base, 0xFF000000, 0.35)]))
    yy = y0
    row = 0
    while yy < y1:
        hh = 10 + (yy - y0) * 0.09
        ww = hh * 2.2
        off = (row % 2) * ww * 0.5 - (par * (hh / 40)) % ww
        x = -700 + off
        while x < W + 700:
            c.drawRoundRect(skia.Rect.MakeXYWH(x + 2, yy + 2, ww - 4, hh - 3), hh * 0.3, hh * 0.3,
                            IL.S(IL.mix(base, 0xFF000000, 0.45), max(1.5, hh * 0.08)))
            x += ww
        yy += hh
        row += 1


def catedral(c, x, y, s=1.0, col=0xFFB08A6A, noche=False):
    """Silueta de la catedral de Estrasburgo: una sola aguja gótica."""
    if noche:
        col = 0xFF1A120E
    c.save(); c.translate(x, y); c.scale(s, s)
    p = skia.Path()
    p.moveTo(-220, 0); p.lineTo(-220, -520); p.lineTo(-120, -560); p.lineTo(-120, -820); p.lineTo(-60, -860)
    p.lineTo(-40, -1100); p.lineTo(0, -1420); p.lineTo(40, -1100); p.lineTo(60, -860); p.lineTo(80, -840)
    p.lineTo(80, -560); p.lineTo(220, -520); p.lineTo(220, 0); p.close()
    c.drawPath(p, IL.lin(0, -1420, 0, 0, [IL.mix(col, 0xFFFFFFFF, 0.1), IL.mix(col, 0xFF000000, 0.25)]))
    for q in range(4):
        c.drawLine(-200, -120 - q * 120, 200, -120 - q * 120, IL.S(IL.mix(col, 0xFF000000, 0.3), 4))
    c.drawCircle(-50, -380, 70, IL.S(IL.mix(col, 0xFF000000, 0.4), 8))
    for q in range(-1, 2):
        c.drawRoundRect(skia.Rect.MakeXYWH(q * 110 - 22, -300, 44, 160), 22, 22, IL.P(IL.mix(col, 0xFF000000, 0.5)))
    c.drawPath(p, IL.S(0xFF000000, 6))
    c.restore()


def calima(c, tl, a=0.18):
    """Calor que ondula (bandas de aire caliente amarillento)."""
    for k in range(6):
        y = 300 + k * 160 + math.sin(tl * 2 + k) * 20
        p = IL.P(0xFFFFE8A0, a * (0.5 + 0.5 * math.sin(tl * 3 + k * 1.7))); IL.blur(p, 40)
        c.drawRect(skia.Rect.MakeXYWH(-200, y, W + 400, 60), p)


def antorcha(c, x, y, tl, s=1.0, seed=0):
    """Antorcha de pared con llama y halo naranja."""
    c.save(); c.translate(x, y); c.scale(s, s)
    c.drawLine(0, 0, 0, 90, IL.S(0xFF000000, 16)); c.drawLine(0, 0, 0, 90, IL.S(0xFF5A3A20, 10))
    fl = 1 + 0.12 * math.sin(tl * 17 + seed) + 0.06 * math.sin(tl * 29 + seed)
    glow(c, 0, -30, 220 * fl, ANTORCHA, 0.35)
    fp = skia.Path(); fp.moveTo(-24, 0); fp.quadTo(-30, -50 * fl, 0, -90 * fl); fp.quadTo(30, -50 * fl, 24, 0); fp.close()
    c.drawPath(fp, IL.P(0xFFFF9A30));
    fi = skia.Path(); fi.moveTo(-12, 0); fi.quadTo(-14, -30 * fl, 0, -54 * fl); fi.quadTo(14, -30 * fl, 12, 0); fi.close()
    c.drawPath(fi, IL.P(0xFFFFE07A))
    c.restore()


# =================================================================== reparto (mismo estilo del canal)
v.cast("mujer", color=0xFFEBCDB0, hat="panuelo:B89A6A", hair="largo:#5A3E28", body_color=0xFF3A2A1E,
       garment="vestido:7A5A3A/E6DCC4", legs_color=0xFF3A2A1E, seed=1)          # la que empezó todo (sin vello)
CAMP = [  # (nombre, piel, sombrero, cabello, ropa, piernas)
    ("c1", 0xFFE2C2A4, "caperuza:6A4A2E", None, "camisola:8A7048", 0xFF5A4A36),
    ("c2", 0xFFF0D2B8, "cofia", "largo:#C9A36A", "vestido:5A6A4A", 0xFF3A2E22),
    ("c3", 0xFFE6C6A8, "caperuza:4A5A3A", None, "camisola:6A5A40", 0xFF4A3A28),
    ("c4", 0xFFEBCDB0, "panuelo:8A7A5A", "largo:#3A2A20", "vestido:6A4A3A/D8CCB0", 0xFF3A2A1E),
    ("c5", 0xFFD8B898, "caperuza:7A5A3A", None, "camisola:9A8060", 0xFF5A4630),
    ("c6", 0xFFF0D2B8, "cofia:D8D0B8", "largo:#6A4A30", "vestido:7A6A48", 0xFF3A2E22),
    ("c7", 0xFFE2C2A4, "caperuza:3A3A2E", None, "camisola:7A6A50", 0xFF4A3A2A),
    ("c8", 0xFFEBCDB0, "panuelo:9A8060", "largo:#2A1E18", "vestido:5A4A3A/CFC2A6", 0xFF3A2A1E),
    ("c9", 0xFFE6C6A8, "caperuza:5A4030", None, "camisola:8A6A48", 0xFF4A3828),
    ("c10", 0xFFF0D2B8, "cofia", "largo:#8A6A44", "vestido:6A5A3A", 0xFF3A2E22),
]
for i, (nm, sk, hat, hair, gar, legs) in enumerate(CAMP):
    kw = dict(hair=hair) if hair else {}
    v.cast(nm, color=sk, hat=hat, body_color=0xFF3A2A1E, garment=gar, legs_color=legs, seed=100 + i, **kw)
BAIL = [n for n, *_ in CAMP]


def bailan(s, nombres, pos, t1=3.0, cara=None, k=1.0, rate=None, seed0=0, facing=0):
    """Pone a bailar de forma espasmódica a varios personajes. pos: [(x, y, size), ...]"""
    acts = []
    caras = ("agotado", "miedo", "perdida")
    for i, (nm, (x, y, sz)) in enumerate(zip(nombres, pos)):
        a_ = s.actor(nm, x=x, y=y, size=sz, facing=facing)
        a_.do(0, t1, "bailar", seed=seed0 + i * 3 + 1, k=k, rate=rate or (4.0 + (i % 3) * 0.7),
              cara=cara or caras[i % 3])
        acts.append(a_)
    return acts


# =================================================================== 1. HOOK
T_HOOK = 0.0
t_cae = 0.95
t_estr = v.at("Estrasburgo")
t_mujer = 4.20
t_sola = 5.70
t_sinmus = v.at("sin música")
t_sindet = 8.60
T_HOOK_END = 10.10


def plaza_cerca(c, tl, u=None):
    cielo_sol(c, tl, tl * 30, y1=900, sol=(820, 210))
    catedral(c, 700 - tl * 10, 900, 0.55)
    for i, (x, w, h) in enumerate(((-260, 380, 640), (110, 300, 560), (400, 360, 600), (760, 380, 660))):
        casa(c, x - tl * 25, 960, w, h, seed=i + 3)
    empedrado(c, 960, par=tl * 40)
    calima(c, tl)


s = toma(T_HOOK, "Hook · plano cerrado y caótico: multitud bailando espasmódicamente en la plaza — texto 1518",
         cam=Cam(zoom=(1.18, 1.08), center=((0.48, 0.48), (0.5, 0.46)), ease="out", shake=[(0, 1.0, 9)]),
         ambient="multitud", fx_=fx(vignette=0.7))
s.draw(0, 3, plaza_cerca, space="world_back")
bailan(s, ["c2", "c5", "c6", "c1", "c3", "c4"],
       [(0.1, 0.62, 0.68), (0.36, 0.6, 0.66), (0.62, 0.61, 0.7), (0.86, 0.63, 0.66), (0.2, 0.7, 0.8),
        (0.62, 0.71, 0.82)], k=1.1, rate=5.5)
titulo(s, 0.0, 0.66, "1518", 0.12, size=200, anim="none", col=AMARILLO)
titulo(s, 0.66, 0.95, "MURIERON", 0.1, size=140)
titulo(s, 0.7, 0.95, "POR BAILAR", 0.18, size=140, col=AMARILLO)
s.sfx(0.0, "tambores", -29)
s.sfx(0.0, "footsteps", -29)
s.sfx(0.3, "ropa", -29)


def plaza_caida(c, tl, u=None):
    cielo_sol(c, tl + 1, 20, y1=820, sol=(200, 180))
    for i, (x, w, h) in enumerate(((-200, 420, 700), (220, 360, 620), (580, 420, 720))):
        casa(c, x + tl * 15, 860, w, h, seed=i + 7)
    empedrado(c, 860, par=-tl * 30, seed=5)
    calima(c, tl, 0.14)


s = toma(t_cae, "Hook · un bailarín cae al suelo con ojos en X; los demás siguen bailando alrededor + golpe grave",
         cam=Cam(zoom=(1.05, 1.15), center=((0.47, 0.5), (0.45, 0.52)), ease="in", shake=[(0.3, 0.6, 14)]),
         ambient="multitud", fx_=fx(vignette=0.72))
s.draw(0, 3, plaza_caida, space="world_back")
bailan(s, ["c7", "c8", "c9", "c10"], [(0.1, 0.64, 0.62), (0.8, 0.63, 0.62), (0.08, 0.78, 0.8), (0.86, 0.79, 0.82)],
       k=1.1, rate=5.0, seed0=20)
cai = s.actor("c3", x=0.46, y=0.7, size=0.78, facing=1)
cai.do(0, 0.3, "bailar", seed=9, k=1.2, rate=6, cara="agotado")
cai.do(0.3, 0.6, "caer", dir=1, xeyes=True)
titulo(s, 0.0, 0.83, "MURIERON", 0.1, size=140, anim="none")
titulo(s, 0.0, 0.83, "POR BAILAR", 0.18, size=140, col=AMARILLO, anim="none")
s.sfx(0.55, "golpe_grave", -18)
s.sfx(0.0, "tambores", -30)


def ciudad(c, tl, u=None):
    """Estrasburgo medieval bajo un sol sofocante: tejados, la aguja de la catedral, calima."""
    cielo_sol(c, tl, tl * 40, y1=1000, sol=(800, 260))
    catedral(c, 470, 1060, 0.62)
    r = np.random.default_rng(4)
    for row, (yb, sc) in enumerate(((1080, 0.55), (1240, 0.75), (1440, 1.0))):
        x = -300 - tl * (10 + row * 18)
        k = 0
        while x < W + 300:
            w = r.uniform(200, 320) * sc
            casa(c, x, yb, w, r.uniform(300, 460) * sc, seed=row * 10 + k, ventanas=row > 0)
            x += w + 6
            k += 1
    calima(c, tl, 0.22)


s = toma(t_estr, "Estrasburgo medieval bajo un sol de verano sofocante — texto ESTRASBURGO · 14 DE JULIO DE 1518",
         cam=Cam(zoom=(1.15, 1.02), center=((0.46, 0.44), (0.5, 0.48)), ease="inout2"), ambient="wind",
         fx_=fx(vignette=0.55))
s.draw(0, 3, ciudad, space="world_back")
titulo(s, 0.0, 2.42, "ESTRASBURGO", 0.11, size=126)
titulo(s, 0.9, 2.42, "14 DE JULIO DE 1518", 0.18, size=92, col=AMARILLO)
s.sfx(0.0, "campana_iglesia", -30)


def calle(c, tl, par=0.0, noche=False, abierta=0.0, luz=0.0, sol=(700, 160), vecinos=None):
    """Calle estrecha con casas de entramado a ambos lados."""
    (cielo_noche(c, tl, par, y1=700) if noche else cielo_sol(c, tl, par, y1=700, sol=sol))
    catedral(c, 520 - par * 0.1, 800, 0.4, noche=noche)
    for i, (x, w, h) in enumerate(((-320, 380, 820), (40, 300, 700), (360, 300, 720), (680, 380, 840))):
        casa(c, x - par * 0.6, 980, w, h, seed=i + 11, noche=noche, luz=luz,
             puerta=0.5 if i == 1 else None, abierta=abierta if i == 1 else 0.0)
    empedrado(c, 980, noche=noche, par=par)


s = toma(t_mujer, "La mujer (pañuelo y delantal) sale por la puerta de su casa a la calle vacía",
         cam=Cam(zoom=(1.55, 1.7), center=((0.3, 0.45), (0.31, 0.47)), ease="linear"), fx_=fx(vignette=0.62))
s.draw(0, 3, lambda c, tl, u: calle(c, tl, 10, abierta=min(1.0, tl / 0.35)), space="world_back")
mu = s.actor("mujer", x=0.255, y=0.52, size=0.42, facing=0)
mu.do(0.25, 1.5, "walk", to=0.3 * W, y=0.58 * H)
mu.do(0.25, 1.5, "scale_to", to=0.52)
s.sfx(0.0, "creak", -28)
s.sfx(0.5, "footsteps", -29)


def calle_vacia(c, tl, u=None):
    calle(c, tl + 2, 40 + tl * 30, sol=(640, 150))
    calima(c, tl, 0.15)


s = toma(t_sola, "En la calle vacía empieza a moverse sola, con sacudidas torpes (sin música)",
         cam=Cam(zoom=(1.05, 1.15), center=((0.45, 0.5), (0.44, 0.48)), ease="in"), fx_=fx(vignette=0.65))
s.draw(0, 3, calle_vacia, space="world_back")
mu = s.actor("mujer", x=0.44, y=0.72, size=0.8, facing=0)
mu.do(0, 0.45, "pose", name="paralizado", extra=dict(fear=0.6, look_y=0.6))
mu.do(0.45, 3, "bailar", seed=1, k=0.6, rate=3.0, cara="miedo", giros=False)
s.sfx(0.5, "step", -29)
s.sfx(0.9, "ropa", -30)


VENTANAS = ((0.2, 0.5), (0.56, 0.36), (0.78, 0.53), (0.3, 0.2))


def ventanas_vecinos(c, tl, u=None):
    """Fachada de enfrente: vecinos asomados por las ventanas (dibujados en vivo con el elenco)."""
    c.drawRect(BIG, IL.lin(0, 0, 0, H, [0xFFD0AA78, 0xFFA88058]))
    for k in range(-1, 12):                       # entramado de vigas de la fachada
        c.drawRect(skia.Rect.MakeXYWH(k * 230 - 20, -300, 18, H + 600), IL.P(VIGA))
    for y in (160, 640, 1200):
        c.drawRect(skia.Rect.MakeXYWH(-300, y, W + 600, 20), IL.P(VIGA))
    for x, y in VENTANAS:
        X, Y = x * W, y * H
        c.drawRect(skia.Rect.MakeXYWH(X - 120, Y - 420, 240, 300), IL.lin(0, Y - 420, 0, Y - 120, [0xFF0A0604, 0xFF2A1A10]))
        c.drawRect(skia.Rect.MakeXYWH(X - 120, Y - 420, 240, 300), IL.S(0xFF000000, 6))
    calima(c, tl, 0.1)


s = toma(t_sinmus, "Silencio total: vecinos asomados por las ventanas la miran, sólo se oyen sus pasos",
         cam=Cam(zoom=(1.0, 1.08), center=((0.46, 0.4), (0.48, 0.38)), ease="linear"), fx_=fx(vignette=0.6))
s.draw(0, 3, ventanas_vecinos, space="world_back")
for (nm, sz), (x, y) in zip((("c1", 0.62), ("c6", 0.54), ("c9", 0.62), ("c2", 0.54)), VENTANAS):
    a_ = s.actor(nm, x=x, y=y, size=sz, facing=0)
    a_.do(0, 3, "pose", name="asomarse", extra=dict(fear=0.6, look_y=0.8, look_x=0.0, lean=10, head_tilt=0))


def marcos(c, tl, u=None):
    """Alféizares delante de los vecinos (sólo se les ve el torso)."""
    for x, y in VENTANAS:
        X, Y = x * W, y * H - 120
        box = skia.Rect.MakeXYWH(X - 124, Y, 248, 330)
        c.drawRect(box, IL.lin(0, 0, 0, H, [0xFFD0AA78, 0xFFA88058]))
        c.save(); c.clipRect(box)
        for k in range(-1, 12):
            c.drawRect(skia.Rect.MakeXYWH(k * 230 - 20, -300, 18, H + 600), IL.P(VIGA))
        for yb in (160, 640, 1200):
            c.drawRect(skia.Rect.MakeXYWH(-300, yb, W + 600, 20), IL.P(VIGA))
        c.restore()
        c.drawRect(skia.Rect.MakeXYWH(X - 140, Y - 16, 280, 30), IL.P(VIGA)); c.drawRect(skia.Rect.MakeXYWH(X - 140, Y - 16, 280, 30), IL.S(0xFF000000, 5))
        for sx in (-1, 1):                         # contraventanas abiertas
            sh = skia.Rect.MakeXYWH(X + sx * 150 - 30, Y - 300, 60, 290)
            c.drawRect(sh, IL.P(0xFF5A3A22)); c.drawRect(sh, IL.S(0xFF000000, 5))
            for q in range(4):
                c.drawLine(X + sx * 150 - 26, Y - 280 + q * 70, X + sx * 150 + 26, Y - 270 + q * 70, IL.S(0xFF2A1A0E, 4))


s.draw(0, 3, marcos, space="world")
for q in range(4):
    s.sfx(0.05 + q * 0.36, "step", -27)


def mujer_cerca(c, tl, u=None):
    calle(c, tl + 4, 120 + tl * 60, sol=(600, 120))
    calima(c, tl, 0.2)


s = toma(t_sindet, "Primer plano: la mujer baila sin detenerse, rígida, con la mirada perdida y agotada",
         cam=Cam(zoom=(1.0, 1.1), center=((0.45, 0.44), (0.45, 0.42)), ease="linear", rot=(-2, 2)),
         fx_=fx(vignette=0.7))
s.draw(0, 3, mujer_cerca, space="world_back")
mu = s.actor("mujer", x=0.44, y=0.77, size=1.15, facing=0)
mu.do(0, 3, "bailar", seed=4, k=0.9, rate=4.0, cara="perdida")
s.sfx(0.0, "respiracion", -29)
s.sfx(0.2, "footsteps", -29)



# =================================================================== reparto adicional
for i, (sk, mu_) in enumerate(((0xFFEBCDB0, "#4A3A2A"), (0xFFE2C2A4, "#2A2420"))):
    v.cast(f"med{i}", color=sk, hat="birrete:1E1A22", body_color=0xFF1E1A22, garment="tunica:2A2430",
           legs_color=0xFF1E1A22, beard=mu_, seed=60 + i)                                  # médicos
v.cast("conc", color=0xFFE6C6A8, hat="birrete:2A1E16", body_color=0xFF2A1E16, garment="tunica:3A2A1E",
       legs_color=0xFF2A1E16, mustache=True, seed=62)                                      # concejal
for i, (hat, gar) in enumerate((("caperuza:5A6A3A", "camisola:7A6A3A"), ("caperuza:6A4A6A", "camisola:8A6A50"),
                                ("caperuza:4A5A6A", "camisola:6A5A4A"))):
    v.cast(f"mus{i}", color=(0xFFE6C6A8, 0xFFEBCDB0, 0xFFE2C2A4)[i], hat=hat, body_color=0xFF3A2A1E, garment=gar,
           legs_color=0xFF4A3828, seed=70 + i)                                             # músicos
for i in range(2):
    v.cast(f"sac{i}", color=(0xFFEBCDB0, 0xFFE6C6A8)[i], body_color=0xFF141016, garment="tunica:1A1418",
           legs_color=0xFF141016, seed=80 + i)                                             # sacerdotes
for i in range(3):
    v.cast(f"som{i}", silhouette=True, eyes="ninguno", height=1.7 + 0.1 * i, seed=90 + i)  # sombras en la pared
v.cast("mujer_rojos", color=0xFFEBCDB0, hat="panuelo:B89A6A", hair="largo:#5A3E28", body_color=0xFF3A2A1E,
       garment="vestido:7A5A3A/E6DCC4", legs_color=0xFF3A2A1E, shoe_color=ROJO_ZAP, seed=1)


def teoria(s, t1=3.0):
    """Etiqueta TEORÍA arriba a la izquierda (ocre, el rojo queda sólo para los zapatos)."""
    def fn(c, tl, u=None):
        k = min(1.0, tl / 0.12)
        c.save(); c.translate(40, 70); c.scale(0.8 + 0.2 * k, 0.8 + 0.2 * k)
        c.drawRoundRect(skia.Rect.MakeXYWH(0, 0, 250, 78), 14, 14, IL.P(0xFFD8A020, 0.95 * k))
        c.drawRoundRect(skia.Rect.MakeXYWH(0, 0, 250, 78), 14, 14, IL.S(0xFF000000, 5, k))
        f = font(FONT_ANTON, 58)
        c.drawString("TEORÍA", 125 - f.measureText("TEORÍA") / 2, 60, f, IL.P(0xFF1A1208, k))
        c.restore()
    s.draw(0, t1, fn, space="top")


def zapatos_rojos(c, x, y, s=1.0, tl=0.0, brillo=1.0, paso=0.0, pies=False):
    """Par de zapatos rojos medievales (punta redondeada, correa). paso: 0..1 el izquierdo se levanta y gira."""
    c.save(); c.translate(x, y); c.scale(s, s)
    pul = 0.75 + 0.25 * math.sin(tl * 4)
    if brillo > 0:
        g = IL.P(ROJO_ZAP, 0.35 * brillo * pul); IL.blur(g, 70)
        c.drawOval(skia.Rect.MakeXYWH(-260, -120, 520, 220), g)
    c.drawOval(skia.Rect.MakeXYWH(-230, 10, 460, 50), IL.P(0xFF000000, 0.4))
    for side, (dx, lift, rot_) in enumerate(((-110, paso * 70, -paso * 18), (110, 0, 0))):
        c.save(); c.translate(dx, -lift); c.rotate(rot_)
        if pies:                                      # pies cansados con medias sucias
            tb = math.sin(tl * 23 + side * 2) * 2.5          # tiemblan de cansancio
            leg = skia.Path(); leg.moveTo(-50 + tb, -330); leg.cubicTo(-58 + tb, -200, -30, -110, -34, -30)
            leg.lineTo(30, -30); leg.cubicTo(30, -110, 56 + tb, -200, 50 + tb, -330); leg.close()
            c.drawPath(leg, IL.lin(-50, 0, 50, 0, [0xFFB89878, 0xFFD8B898, 0xFFA88868], [0.0, 0.4, 1.0]))
            c.drawPath(leg, IL.S(0xFF000000, 6))
            sock = skia.Path(); sock.moveTo(-40, -120); sock.quadTo(0, -100, 36, -122)
            sock.lineTo(36, -30); sock.lineTo(-38, -30); sock.close()          # media de lana caída
            c.drawPath(sock, IL.P(0xFF6A5A44)); c.drawPath(sock, IL.S(0xFF000000, 5))
            for q in range(3):
                c.drawPath(skia.Path().addArc(skia.Rect.MakeXYWH(-38, -110 + q * 26, 74, 18), 20, 140), IL.S(0xFF3A2E22, 4))
            c.drawLine(-20, -260, -14, -200, IL.S(0xFF8A6A50, 4, 0.6))           # moretón / cansancio
        sh = skia.Path(); sh.moveTo(-70, 0); sh.cubicTo(-80, -70, -20, -90, 30, -70)
        sh.cubicTo(80, -60, 110, -30, 100, 0); sh.close()
        c.drawPath(sh, IL.lin(0, -90, 0, 0, [IL.mix(ROJO_ZAP, 0xFFFFFFFF, 0.25), ROJO_ZAP, IL.mix(ROJO_ZAP, 0xFF000000, 0.35)],
                              [0.0, 0.45, 1.0]))
        c.drawPath(sh, IL.S(0xFF000000, 6))
        c.drawLine(-30, -70, 10, -50, IL.S(IL.mix(ROJO_ZAP, 0xFF000000, 0.5), 8))
        c.drawLine(-40, -58, 40, -60, IL.S(0xFFFFFFFF, 4, 0.35 * brillo))
        c.restore()
    c.restore()


def sombra_larga(c, x, y, ang, L, w=70, a=0.45):
    """Sombra larga proyectada desde los pies (x, y) en dirección ang (grados)."""
    c.save(); c.translate(x, y); c.rotate(ang)
    p = skia.Path(); p.moveTo(-w * 0.4, 0); p.lineTo(-w * 0.6, -L); p.quadTo(0, -L - w, w * 0.6, -L); p.lineTo(w * 0.4, 0); p.close()
    c.scale(1.0, 0.35)
    c.drawPath(p, IL.P(0xFF2A1A0E, a))
    c.restore()


# =================================================================== 2 (cont). TODO EL DÍA, HASTA DESPLOMARSE
t_dia = 10.10
t_despl = 11.40


def sol_cruza(c, tl, u=None):
    k = min(1.0, tl / 1.3)
    sx = 900 - 800 * k
    sy = 360 - math.sin(math.pi * k) * 220
    IL.sky(c, IL.mix(0xFFB8A050, 0xFF9A6A3A, k), IL.mix(0xFFD8C070, 0xFFC88A48, k), 0xFFE8D0A0, y1=800)
    glow(c, sx, sy, 200, 0xFFFFF0A0, 0.45)
    c.drawCircle(sx, sy, 70, IL.P(0xFFFFF8D8))
    for i, (x, w, h) in enumerate(((-200, 420, 640), (240, 340, 560), (600, 400, 680))):
        casa(c, x, 860, w, h, seed=i + 31)
    empedrado(c, 860, seed=9)
    sombra_larga(c, 470, 1300, 180 + (sx - 470) / 500 * 70, 300 + 500 * abs(sx - 470) / 500)


s = toma(t_dia, "Bailó todo el día: el sol cruza el cielo y su sombra larga gira mientras ella sigue sacudiéndose",
         cam=Cam(zoom=(1.08, 1.0), center=((0.46, 0.5), (0.46, 0.5)), ease="linear"), fx_=fx(vignette=0.6))
s.draw(0, 3, sol_cruza, space="world_back")
mu = s.actor("mujer", x=0.44, y=0.68, size=0.72, facing=0)
mu.do(0, 3, "bailar", seed=6, k=0.8, rate=3.6, cara="agotado")
s.sfx(0.0, "footsteps", -30)
s.sfx(0.4, "respiracion", -29)


def atardecer(c, tl, u=None):
    IL.sky(c, 0xFF5A3420, 0xFF9A5A2E, 0xFFD89A58, y1=900)
    glow(c, 160, 720, 240, 0xFFFFB060, 0.4)
    for i, (x, w, h) in enumerate(((-260, 400, 700), (140, 320, 600), (460, 420, 720))):
        casa(c, x, 900, w, h, seed=i + 41)
    empedrado(c, 900, seed=11, col=0xFF8A6A48)


s = toma(t_despl, "Al atardecer cae de rodillas, exhausta (sin ojos en X) — hasta DESPLOMARSE",
         cam=Cam(zoom=(1.0, 1.12), center=((0.46, 0.53), (0.45, 0.55)), ease="out", shake=[(0.25, 0.5, 8)]),
         fx_=fx(vignette=0.75))
s.draw(0, 3, atardecer, space="world_back")
mu = s.actor("mujer", x=0.45, y=0.7, size=0.95, facing=0)
mu.do(0, 0.25, "bailar", seed=7, k=0.8, rate=4, cara="agotado")
mu.do(0.25, 3, "arrodillar", dur=0.35)
s.sfx(0.3, "thud", -24)
s.sfx(0.4, "respiracion", -28)


# =================================================================== 3. DÍA 2, NOCHE, DÍA 3
t_d2 = v.at("Al día siguiente")
t_d2n = 14.20
t_d3 = 15.40


def contador(s, txt, sub=None):
    titulo(s, 0.0, 3, txt, 0.11, size=150, col=AMARILLO)
    if sub:
        titulo(s, 0.05, 3, sub, 0.19, size=84)


s = toma(t_d2, "DÍA 2: la misma calle de día, ella vuelve a bailar", cam=Cam(zoom=(1.0, 1.06),
         center=((0.48, 0.48), (0.46, 0.47)), ease="linear"), fx_=fx(vignette=0.6))
s.draw(0, 3, lambda c, tl, u: (calle(c, tl + 6, 30 + tl * 40, sol=(820, 200)), calima(c, tl, 0.16)), space="world_back")
mu = s.actor("mujer", x=0.42, y=0.7, size=0.78, facing=0)
mu.do(0, 3, "bailar", seed=11, k=0.85, rate=4.2, cara="perdida")
contador(s, "DÍA 2")
s.sfx(0.0, "footsteps", -29)


def calle_noche(c, tl, u=None):
    calle(c, tl, 60 + tl * 30, noche=True, luz=1.0)
    for i, x in enumerate((90, 420, 760)):
        antorcha(c, x - (60 + tl * 30) * 0.6, 560, tl, 0.9, seed=i)


s = toma(t_d2n, "La misma calle de noche, entre antorchas: sigue bailando y su sombra se estira en la pared",
         grade=NOCHE, cam=Cam(zoom=(1.08, 1.0), center=((0.46, 0.46), (0.48, 0.48)), ease="linear"),
         fx_=fx(vignette=0.8))
s.draw(0, 3, calle_noche, space="world_back")
mu = s.actor("mujer", x=0.44, y=0.7, size=0.8, facing=0)
mu.cast_shadow = dict(skew=-0.6, sy=1.3, alpha=0.5, blur=6, dx=60, color=0xFF000000)
mu.do(0, 3, "bailar", seed=13, k=0.9, rate=3.8, cara="agotado")
contador(s, "NOCHE 2")
s.sfx(0.0, "fuego", -30)
s.sfx(0.2, "footsteps", -30)


s = toma(t_d3, "DÍA 3: otra vez de día, ella baila tambaleándose y un vecino se detiene a mirar",
         cam=Cam(zoom=(1.12, 1.04), center=((0.44, 0.47), (0.47, 0.48)), ease="out"), fx_=fx(vignette=0.62))
s.draw(0, 3, lambda c, tl, u: (calle(c, tl + 9, 140 + tl * 20, sol=(300, 230)), calima(c, tl, 0.2)), space="world_back")
mu = s.actor("mujer", x=0.38, y=0.7, size=0.8, facing=0)
mu.do(0, 3, "bailar", seed=15, k=1.0, rate=4.6, cara="miedo")
ve = s.actor("c7", x=0.74, y=0.66, size=0.6, facing=-1)
ve.do(0, 3, "pose", name="paralizado", extra=dict(fear=0.5, look_x=-0.8))
contador(s, "DÍA 3")
s.sfx(0.0, "footsteps", -29)


# =================================================================== 4. OTROS SE UNEN · AGOSTO
t_unen = 16.80
t_decenas = 18.70
t_agosto = v.at("Para agosto")
t_aereo = 22.40
t_dianoche = v.at("día y noche")


s = toma(t_unen, "Primero tres vecinos se unen al baile, con la mirada perdida", cam=Cam(zoom=(1.05, 1.0),
         center=((0.47, 0.47), (0.47, 0.48)), ease="linear"), ambient="multitud", fx_=fx(vignette=0.62))
s.draw(0, 3, lambda c, tl, u: (calle(c, tl + 12, 200 + tl * 30, sol=(760, 180)), calima(c, tl, 0.16)),
       space="world_back")
bailan(s, ["mujer", "c1", "c4", "c9"], [(0.42, 0.7, 0.72), (0.16, 0.66, 0.6), (0.7, 0.66, 0.6), (0.86, 0.6, 0.5)],
       k=0.9, seed0=30)
s.sfx(0.0, "footsteps", -29)
s.sfx(0.6, "ropa", -30)


def calle_llena(c, tl, n=0, seed=1, par=0.0, noche=False):
    """Fondo de gente diminuta que se sacude (multitud lejana)."""
    r = np.random.default_rng(seed)
    for k in range(n):
        x = r.uniform(-100, 1180) - par
        y = r.uniform(880, 1000)
        sc = 0.5 + (y - 880) / 240
        j = math.sin(tl * r.uniform(8, 13) + k) * 8
        col = (0xFF5A4630, 0xFF6A5A3A, 0xFF4A3A2A, 0xFF7A6A48)[k % 4] if not noche else 0xFF140C08
        c.drawRoundRect(skia.Rect.MakeXYWH(x - 16 * sc + j * 0.3, y - 70 * sc, 32 * sc, 70 * sc), 10, 10, IL.P(col))
        c.drawCircle(x + j, y - 84 * sc, 16 * sc, IL.P(0xFFD8B898 if not noche else 0xFF1A100A))
        c.drawLine(x, y - 60 * sc, x + 34 * sc * math.sin(tl * 9 + k), y - 100 * sc, IL.S(col, 7 * sc))


s = toma(t_decenas, "Luego decenas: la calle se llena de gente que se sacude sin control", ambient="multitud",
         cam=Cam(zoom=(1.0, 1.08), center=((0.48, 0.47), (0.48, 0.45)), ease="linear", shake=[(0, 2, 3)]),
         fx_=fx(vignette=0.65))
s.draw(0, 3, lambda c, tl, u: (calle(c, tl + 15, 260 + tl * 20, sol=(700, 160)), calle_llena(c, tl, 40, 3)),
       space="world_back")
bailan(s, BAIL[:7], [(0.08, 0.64, 0.55), (0.26, 0.62, 0.52), (0.44, 0.63, 0.55), (0.62, 0.62, 0.52),
                    (0.8, 0.64, 0.55), (0.18, 0.78, 0.72), (0.64, 0.79, 0.74)], k=1.0, seed0=40)
s.sfx(0.0, "footsteps", -28)


s = toma(t_agosto, "Agosto: una multitud llena la calle de punta a punta — texto AGOSTO · CIENTOS DE PERSONAS",
         ambient="multitud", cam=Cam(zoom=(1.2, 1.05), center=((0.47, 0.44), (0.48, 0.48)), ease="out"),
         fx_=fx(vignette=0.65))
s.draw(0, 3, lambda c, tl, u: (calle(c, tl + 18, 320 + tl * 10, sol=(840, 140)), calle_llena(c, tl, 140, 5),
                               calima(c, tl, 0.2)), space="world_back")
bailan(s, BAIL[3:10], [(0.06, 0.62, 0.45), (0.22, 0.6, 0.42), (0.38, 0.61, 0.44), (0.54, 0.6, 0.42),
                       (0.7, 0.61, 0.44), (0.86, 0.62, 0.45), (0.3, 0.74, 0.6)], k=1.0, seed0=50, rate=4.8)
titulo(s, 0.0, 1.82, "AGOSTO", 0.11, size=140, col=AMARILLO)
titulo(s, 1.15, 1.82, "CIENTOS DE PERSONAS", 0.19, size=96)
s.sfx(0.0, "whoosh", -29)


def mini_baile(c, x, y, s, tl, seed, noche=False):
    """Bailarín diminuto visto desde arriba-lejos: cuerpo, cabeza y brazos rígidos que se sacuden."""
    j = math.sin(tl * 13 + seed * 1.7)
    c.save(); c.translate(x + j * 3 * s, y); c.scale(s, s)
    ropa = (0xFF5A4030, 0xFF6A5A3A, 0xFF4A3A2E, 0xFF7A5A3A)[seed % 4] if not noche else 0xFF0E0806
    c.drawLine(0, 0, -8 - 6 * j, 22, IL.S(0xFF1A120A, 6)); c.drawLine(0, 0, 8 + 6 * j, 22, IL.S(0xFF1A120A, 6))
    c.drawRoundRect(skia.Rect.MakeXYWH(-11, -36, 22, 40), 8, 8, IL.P(ropa))
    a1, a2 = math.radians(-140 + 50 * j), math.radians(-40 + 50 * math.sin(tl * 9 + seed))
    c.drawLine(-8, -30, -8 + math.cos(a1) * 30, -30 + math.sin(a1) * 30, IL.S(0xFF1A120A, 6))
    c.drawLine(8, -30, 8 + math.cos(a2) * 30, -30 + math.sin(a2) * 30, IL.S(0xFF1A120A, 6))
    c.drawCircle(3 * j, -48, 12, IL.P(0xFFD8B898 if not noche else 0xFF8A5A3A)); c.drawCircle(3 * j, -48, 12, IL.S(0xFF000000, 3))
    c.restore()


AEREO_FILAS = ((520, 0.30, (300, 860)), (720, 0.40, (180, 700)), (970, 0.54, (520,)),
               (1280, 0.72, (160, 820)), (1680, 0.95, (470,)))


def aereo(c, tl, u=None, noche=False, k_zoom=0.0):
    """Vista en picado de Estrasburgo: hileras de casas que se alejan, la catedral al fondo y, en cada
    plaza que se abre entre los tejados, grupos de gente sacudiéndose a la vez."""
    if noche:
        cielo_noche(c, tl, 0, y1=560)
    else:
        cielo_sol(c, tl, 0, y1=560, sol=(820, 160), k=0.8)
    c.drawRect(skia.Rect.MakeLTRB(-700, 440, W + 700, H + 700), IL.P(0xFF8A7050 if not noche else 0xFF1E140C))
    catedral(c, 600, 470, 0.42, noche=noche)
    prev = None
    for i, (y, s_, plazas) in enumerate(AEREO_FILAS):
        if prev is not None:                       # gente en la franja de la fila anterior (visible en las plazas)
            py, ps = prev
            n = int(1500 / (44 * ps))
            for q in range(n):
                for fila in range(2):
                    x = -250 + q * 44 * ps + fila * 22 * ps
                    mini_baile(c, x, py + 40 * ps + fila * 46 * ps, ps * 1.6, tl, q * 3 + fila + i * 11, noche)
            if noche:
                for q in range(5):
                    glow(c, q * 320 - 100, py + 40 * ps, 160 * ps, ANTORCHA, 0.35)
        hw = 380                                    # casas de la fila, dejando huecos (plazas)
        x = -420
        k = 0
        while x < 1450:
            w0 = (300, 360, 280, 400)[(k + i) % 4]
            cx_ = x + w0 * s_ / 2
            if not any(abs(cx_ - p) < 300 * s_ + 90 for p in plazas):
                c.save(); c.translate(x, y); c.scale(s_, s_)
                casa(c, 0, 0, w0, (640, 720, 600, 680)[(k * 3 + i) % 4], seed=i * 7 + k, noche=noche,
                     luz=0.7 if noche and (k + i) % 3 == 0 else 0.0)
                c.restore()
            x += w0 * s_ + 6
            k += 1
        prev = (y, s_)
    if noche:
        c.drawRect(BIG, IL.P(0xFF000000, 0.15))


s = toma(t_aereo, "Plano aéreo de la ciudad: grupos bailando en varias plazas a la vez", ambient="multitud",
         cam=Cam(zoom=(1.25, 1.1), center=((0.45, 0.42), (0.5, 0.48)), ease="linear", rot=(-4, 2)),
         fx_=fx(vignette=0.6))
s.draw(0, 3, aereo, space="world_back")
s.sfx(0.0, "campana_iglesia", -30)


def dia_noche(c, tl, u=None):
    """La misma plaza pasa del día a la noche y la gente sigue bailando."""
    k = min(1.0, max(0.0, (tl - 0.4) / 0.7))
    IL.sky(c, IL.mix(0xFFB8A050, 0xFF07060A, k), IL.mix(0xFFD8C070, 0xFF1A1218, k), IL.mix(0xFFE8D8A0, 0xFF3A2418, k), y1=900)
    glow(c, 820 - 600 * k, 240 + 300 * k, 160, 0xFFFFF0A0, 0.5 * (1 - k))
    c.drawCircle(880 - 200 * k, 300 - 120 * k, 50, IL.P(0xFFEDE6CF, k))
    for i, (x, w, h) in enumerate(((-260, 400, 640), (140, 320, 560), (460, 420, 660))):
        casa(c, x, 900, w, h, seed=i + 51, noche=k > 0.5, luz=k)
    empedrado(c, 900, noche=k > 0.5, seed=13)
    if k > 0.3:
        for i, x in enumerate((60, 520, 900)):
            antorcha(c, x, 640, tl, 0.8, seed=i)
    calle_llena(c, tl, 60, 7, noche=k > 0.5)


s = toma(t_dianoche, "Día y noche: el cielo pasa del sol a la luna y la plaza sigue bailando", ambient="multitud",
         cam=Cam(zoom=(1.0, 1.08), center=((0.48, 0.46), (0.47, 0.45)), ease="linear"), fx_=fx(vignette=0.7))
s.draw(0, 3, dia_noche, space="world_back")
bailan(s, ["c2", "c6", "c8"], [(0.18, 0.68, 0.6), (0.46, 0.7, 0.64), (0.74, 0.68, 0.6)], k=1.1, seed0=60)
s.sfx(0.5, "whoosh_rev", -30)


# =================================================================== 5. CAEN INCONSCIENTES
t_caian = 25.40
t_relatos = v.at("Según los relatos")
t_nunca = v.at("otros nunca")


s = toma(t_caian, "Bailarines que se tambalean y caen uno por uno, inconscientes (ojos en X)", ambient="multitud",
         cam=Cam(zoom=(1.0, 1.1), center=((0.47, 0.48), (0.47, 0.46)), ease="linear", shake=[(0.5, 0.9, 6), (1.1, 1.4, 6)]),
         fx_=fx(vignette=0.7))
s.draw(0, 3, lambda c, tl, u: (plaza_caida(c, tl + 3), calle_llena(c, tl, 30, 9)), space="world_back")
for i, (nm, x, tc, d) in enumerate((("c1", 0.18, 0.5, -1), ("c4", 0.46, 0.95, 1), ("c9", 0.74, 1.35, 1))):
    a_ = s.actor(nm, x=x, y=0.7, size=0.66, facing=0)
    a_.do(0, tc, "bailar", seed=70 + i, k=1.0, rate=4.0, cara="agotado")
    a_.do(tc, tc + 0.3, "caer", dir=d, xeyes=True)
    s.sfx(tc + 0.28, "thud", -26)


def lejos_caidos(c, tl, u=None):
    cielo_sol(c, tl, 0, y1=700, sol=(840, 160), k=0.8)
    catedral(c, 520, 760, 0.38)
    for i, (x, w, h) in enumerate(((-260, 420, 460), (150, 360, 420), (500, 420, 480))):
        casa(c, x, 760, w, h, seed=i + 61)
    empedrado(c, 760, seed=15)
    calle_llena(c, tl, 90, 11)


s = toma(t_relatos, "Plano lejano: varios caídos con ojos en X en el suelo y la multitud sigue bailando alrededor",
         ambient="multitud", cam=Cam(zoom=(1.0, 1.06), center=((0.47, 0.47), (0.48, 0.46)), ease="linear"),
         fx_=fx(vignette=0.65))
s.draw(0, 3, lejos_caidos, space="world_back")
for i, (nm, x, y, d) in enumerate((("c3", 0.24, 0.64, 1), ("c7", 0.58, 0.67, -1), ("c5", 0.8, 0.62, 1))):
    a_ = s.actor(nm, x=x, y=y, size=0.4, facing=1)
    a_.do(-1.0, -0.7, "caer", dir=d, xeyes=True)
bailan(s, ["c2", "c6", "c8", "c10"], [(0.1, 0.58, 0.4), (0.4, 0.6, 0.42), (0.7, 0.58, 0.4), (0.5, 0.72, 0.5)],
       k=1.0, seed0=80)


def zapato_solo(c, tl, u=None):
    """Un zapato de cuero solo sobre el empedrado (nunca se levantaron)."""
    c.drawRect(BIG, IL.P(0xFF7A6448))
    empedrado(c, 200, seed=17, col=0xFF8A7050)
    c.save(); c.translate(470, 880); c.rotate(-12)
    c.drawOval(skia.Rect.MakeXYWH(-210, 30, 420, 60), IL.P(0xFF000000, 0.4))
    sh = skia.Path(); sh.moveTo(-180, 40); sh.cubicTo(-200, -80, -60, -120, 20, -90)
    sh.cubicTo(120, -70, 220, -40, 200, 40); sh.close()
    c.drawPath(sh, IL.lin(0, -120, 0, 40, [0xFF7A5A3A, 0xFF4A3020])); c.drawPath(sh, IL.S(0xFF000000, 7))
    c.drawOval(skia.Rect.MakeXYWH(-150, -100, 150, 60), IL.P(0xFF1A100A)); c.drawOval(skia.Rect.MakeXYWH(-150, -100, 150, 60), IL.S(0xFF000000, 5))
    c.drawLine(-60, -96, 40, -70, IL.S(0xFF2A1A0E, 6))
    c.restore()
    p = IL.P(0xFFE8D8A0, 0.12 + 0.05 * math.sin(tl * 2)); IL.blur(p, 120)
    c.drawCircle(470, 860, 400, p)


s = toma(t_nunca, "Otros NUNCA se levantaron: un zapato solo en el suelo empedrado", ambient="wind",
         cam=Cam(zoom=(1.0, 1.15), center=((0.45, 0.46), (0.44, 0.45)), ease="in"), fx_=fx(vignette=0.8))
s.draw(0, 3, zapato_solo, space="world_back")
s.sfx(0.0, "tension_fria", -30)


# =================================================================== 6. MÉDICOS, ESCENARIO, MÚSICA MÁS RÁPIDA
t_medicos = v.at("Los médicos dijeron")
t_sangre = 32.00
t_cura = 33.40
t_orden = 34.90
t_escen = v.at("Así que construyeron")
t_musicos = 38.00
t_sostener = 39.84
t_r1, t_r2, t_r3, t_r4 = 41.46, 42.30, 42.95, 43.50


def consultorio(c, tl, u=None):
    c.drawRect(BIG, IL.lin(0, 0, 0, H, [0xFF3A2A1C, 0xFF1A120C]))
    for k in range(-1, 6):
        c.drawRect(skia.Rect.MakeXYWH(k * 240, 0, 16, 1100), IL.P(0xFF2A1C12))
    c.drawRect(skia.Rect.MakeXYWH(560, 200, 220, 300), IL.P(0xFFE8D8A0, 0.5))      # ventana con luz
    c.drawRect(skia.Rect.MakeXYWH(560, 200, 220, 300), IL.S(0xFF000000, 6))
    glow(c, 670, 350, 260, 0xFFFFE8A0, 0.25)
    c.drawRect(skia.Rect.MakeLTRB(-700, 1080, W + 700, H + 700), IL.lin(0, 1080, 0, 1500, [0xFF5A4028, 0xFF2A1C12]))


s = toma(t_medicos, "Dos médicos de túnica y birrete examinan a un bailarín agotado que no deja de sacudirse",
         grade=INTERIOR, cam=Cam(zoom=(1.0, 1.06), center=((0.47, 0.51), (0.46, 0.5)), ease="linear"),
         fx_=fx(vignette=0.7))
s.draw(0, 3, consultorio, space="world_back")
pa = s.actor("c5", x=0.46, y=0.72, size=0.78, facing=0)
pa.do(0, 3, "bailar", seed=90, k=0.55, rate=5, cara="agotado", giros=False)
m0 = s.actor("med0", x=0.15, y=0.7, size=0.8, facing=1)
m0.do(0, 3, "pose", name="think", extra=dict(look_x=0.8))
m1 = s.actor("med1", x=0.78, y=0.7, size=0.8, facing=-1)
m1.do(0, 3, "pose", name="point", extra=dict(mouth="flat", look_x=-0.8))
m1.do(0.4, 1.3, "talk")
s.sfx(0.0, "papel", -30)


def libro(c, tl, u=None):
    """Libro antiguo abierto: ilustración de un corazón en llamas (sangre demasiado caliente)."""
    c.drawRect(BIG, IL.P(0xFF140C08))
    glow(c, 470, 760, 520, 0xFFFFB060, 0.18)
    c.save(); c.translate(470, 760); c.rotate(-3)
    for sx in (-1, 1):
        pg = skia.Path(); pg.moveTo(0, -380); pg.quadTo(sx * 200, -410, sx * 400, -380); pg.lineTo(sx * 400, 380)
        pg.quadTo(sx * 200, 350, 0, 380); pg.close()
        c.drawPath(pg, IL.lin(sx * 400, 0, 0, 0, [0xFFD8C498, 0xFFB8A070])); c.drawPath(pg, IL.S(0xFF000000, 6))
    c.drawLine(0, -380, 0, 380, IL.S(0xFF5A4028, 6))
    f = font(SERIF_B, 26)
    r = np.random.default_rng(3)
    for k in range(16):
        txt = "".join(r.choice(list("abcdefghilmnorstuv ")) for _ in range(20))
        c.drawString(txt, -370, -320 + k * 42, f, IL.P(0xFF3A2414, 0.8))
    # corazón en llamas (página derecha)
    fl = 1 + 0.1 * math.sin(tl * 12)
    for q in range(5):
        a = -0.6 + q * 0.3
        flame = skia.Path(); flame.moveTo(200 + math.sin(a) * 40, -60)
        flame.quadTo(200 + math.sin(a) * 110, -170 * fl, 200 + math.sin(a) * 60, -250 * fl - q % 2 * 30)
        flame.quadTo(200 + math.sin(a) * 10, -150, 200, -60); flame.close()
        c.drawPath(flame, IL.P(0xFFE8901E)); c.drawPath(flame, IL.S(0xFF3A1A0A, 4))
    hp = skia.Path(); hp.moveTo(200, 140); hp.cubicTo(60, 40, 80, -120, 200, -60); hp.cubicTo(320, -120, 340, 40, 200, 140)
    c.drawPath(hp, IL.lin(0, -100, 0, 140, [0xFFB85A3A, 0xFF7A2A1A])); c.drawPath(hp, IL.S(0xFF000000, 6))
    c.restore()


s = toma(t_sangre, "Libro antiguo con la ilustración de un corazón en llamas: 'sangre demasiado caliente'",
         grade=INTERIOR, cam=Cam(zoom=(1.0, 1.12), center=((0.45, 0.42), (0.5, 0.4)), ease="linear"),
         fx_=fx(vignette=0.8, flicker=0.08))
s.draw(0, 3, libro, space="world_back")
s.sfx(0.0, "papel", -28)


s = toma(t_cura, "El médico levanta el dedo y receta: la única cura es bailar más; el concejal asiente",
         grade=INTERIOR, cam=Cam(zoom=(1.12, 1.02), center=((0.45, 0.42), (0.47, 0.44)), ease="out"),
         fx_=fx(vignette=0.72))
s.draw(0, 3, lambda c, tl, u: consultorio(c, tl), space="world_back")
m0 = s.actor("med0", x=0.3, y=0.7, size=1.0, facing=1)
m0.do(0, 3, "pose", name="point_up", extra=dict(mouth="smug", brow=0.4))
m0.do(0.1, 1.2, "talk")
cc = s.actor("conc", x=0.72, y=0.72, size=0.95, facing=-1)
cc.do(0, 3, "pose", name="smug")


def decreto(c, tl, u=None):
    """Pergamino que se desenrolla: LA CURA: ¡BAILAR MÁS!"""
    c.drawRect(BIG, IL.lin(0, 0, 0, H, [0xFF2A1C12, 0xFF120C08]))
    k = min(1.0, tl / 0.5)
    h_ = 160 + 700 * k
    c.save(); c.translate(470, 260)
    c.drawRect(skia.Rect.MakeXYWH(-340, 0, 680, h_), IL.lin(0, 0, 0, 900, [0xFFE0CCA0, 0xFFC8AE7A]))
    c.drawRect(skia.Rect.MakeXYWH(-340, 0, 680, h_), IL.S(0xFF000000, 6))
    for y_ in (0, h_):
        c.drawRoundRect(skia.Rect.MakeXYWH(-370, y_ - 30, 740, 60), 30, 30, IL.lin(0, y_ - 30, 0, y_ + 30, [0xFFD8C090, 0xFF9A8058]))
        c.drawRoundRect(skia.Rect.MakeXYWH(-370, y_ - 30, 740, 60), 30, 30, IL.S(0xFF000000, 6))
    c.save(); c.clipRect(skia.Rect.MakeXYWH(-340, 30, 680, h_ - 60))
    f1 = font(SERIF_B, 64); f2 = font(FONT_ANTON, 150)
    c.drawString("LA CURA:", -f1.measureText("LA CURA:") / 2, 160, f1, IL.P(0xFF3A2414))
    c.drawString("¡BAILAR", -f2.measureText("¡BAILAR") / 2, 360, f2, IL.P(0xFF3A2414))
    c.drawString("MÁS!", -f2.measureText("MÁS!") / 2, 520, f2, IL.P(0xFF8A5A10))
    c.drawCircle(200, 700, 60, IL.P(0xFF6A3A1A)); c.drawCircle(200, 700, 60, IL.S(0xFF000000, 5))   # sello de cera
    c.restore(); c.restore()


s = toma(t_orden, "Pergamino del concejo que se desenrolla: LA CURA: ¡BAILAR MÁS!", grade=INTERIOR,
         cam=Cam(zoom=(1.0, 1.08), center=((0.45, 0.36), (0.45, 0.38)), ease="out"), fx_=fx(vignette=0.75))
s.draw(0, 3, decreto, space="world_back")
s.sfx(0.0, "papel", -27)


def plaza_escenario(c, tl, k_tabla=1.0, noche=False, gente=0, vacia=False, par=0.0):
    """Plaza con el escenario de madera (k_tabla: cuánto está construido)."""
    (cielo_noche(c, tl, par, y1=760) if noche else cielo_sol(c, tl, par, y1=760, sol=(860, 170)))
    catedral(c, 760 - par * 0.1, 840, 0.45, noche=noche)
    for i, (x, w, h) in enumerate(((-260, 380, 560), (110, 300, 520), (400, 330, 540))):
        casa(c, x - par * 0.5, 860, w, h, seed=i + 71, noche=noche, luz=1.0 if noche else 0.0)
    empedrado(c, 860, noche=noche, par=par, seed=19)
    if gente:
        calle_llena(c, tl, gente, 21, noche=noche)
    # escenario
    X0, X1, Y = 150 - par, 800 - par, 1060
    n = int(10 * k_tabla)
    for q in range(4):
        px = X0 + q * (X1 - X0) / 3
        c.drawRect(skia.Rect.MakeXYWH(px - 12, Y - 10, 24, 170), IL.P(0xFF5A3A20 if not noche else 0xFF2A1A0E))
        c.drawRect(skia.Rect.MakeXYWH(px - 12, Y - 10, 24, 170), IL.S(0xFF000000, 4))
    for q in range(n):
        w_ = (X1 - X0) / 10
        c.drawRect(skia.Rect.MakeXYWH(X0 + q * w_, Y - 30, w_ - 3, 40), IL.P(0xFF9A6A3A if not noche else 0xFF4A2E18))
        c.drawRect(skia.Rect.MakeXYWH(X0 + q * w_, Y - 30, w_ - 3, 40), IL.S(0xFF000000, 4))


s = toma(t_escen, "Carpinteros construyen un escenario de madera en la plaza (martillazos)", ambient="multitud",
         cam=Cam(zoom=(1.0, 1.06), center=((0.46, 0.47), (0.47, 0.46)), ease="linear"), fx_=fx(vignette=0.62))
s.draw(0, 3, lambda c, tl, u: plaza_escenario(c, tl, k_tabla=min(1.0, 0.2 + tl / 1.4)), space="world_back")
for i, (nm, x) in enumerate((("c1", 0.2), ("c7", 0.5), ("c9", 0.78))):
    a_ = s.actor(nm, x=x, y=0.6, size=0.58, facing=-1 if i == 2 else 1)
    a_.do(0, 3, "prop", name="martillo")
for q in range(5):
    s.sfx(0.1 + q * 0.3, "knock", -28)


def escenario_musicos(c, tl, u=None):
    plaza_escenario(c, tl, 1.0, gente=80, par=40 + tl * 30)


s = toma(t_musicos, "Músicos contratados sobre el escenario: tamboril, flauta y gaita, con sonrisas forzadas",
         ambient="multitud", cam=Cam(zoom=(1.15, 1.08), center=((0.45, 0.48), (0.45, 0.47)), ease="linear"),
         fx_=fx(vignette=0.65))
s.draw(0, 3, escenario_musicos, space="world_back")
for i, (nm, x, pr) in enumerate((("mus0", 0.18, "tamboril"), ("mus1", 0.42, "flauta"), ("mus2", 0.66, "gaita"))):
    a_ = s.actor(nm, x=x, y=0.54, size=0.62, facing=0)
    a_.do(0, 3, "pose", name="hold", prop=pr, extra=dict(mouth="grin", brow=0.6, brow_tilt=0.8, lid=0.2))
s.sfx(0.0, "tambores", -28)
s.sfx(0.0, "flauta", -29)
s.sfx(0.4, "gaita", -30)


s = toma(t_sostener, "Bailarines contratados sostienen de los brazos a los agotados para que no se detengan",
         ambient="multitud", cam=Cam(zoom=(1.0, 1.08), center=((0.47, 0.53), (0.47, 0.52)), ease="linear"),
         fx_=fx(vignette=0.68))
s.draw(0, 3, lambda c, tl, u: plaza_escenario(c, tl + 2, 1.0, gente=60, par=-60), space="world_back")
for nm, x, fc, pose in (("c3", 0.18, 1, "hold"), ("c8", 0.42, 0, None), ("c5", 0.66, -1, "hold")):
    a_ = s.actor(nm, x=x, y=0.72, size=0.8, facing=fc)
    if pose:
        a_.do(0, 3, "pose", name=pose, extra=dict(rs=95, re=-10, mouth="grin", lean=10))
        a_.do(0, 3, "bailar", seed=100 + int(x * 10), k=0.4, rate=4, giros=False, cara="perdida")
    else:
        a_.do(0, 3, "pose", name="sad", extra=dict(lid=0.7, head_tilt=22, ls=-80, rs=80, le=0, re=0))
        a_.do(0, 3, "shake", amp=5)
s.sfx(0.0, "tambores", -28)
s.sfx(0.2, "respiracion", -28)


def tambor_cerca(c, tl, u=None):
    c.drawRect(BIG, IL.lin(0, 0, 0, H, [0xFF5A3A20, 0xFF1A100A]))
    c.save(); c.translate(470, 820)
    c.drawOval(skia.Rect.MakeXYWH(-360, 40, 720, 260), IL.P(0xFF6A4020)); c.drawRect(skia.Rect.MakeXYWH(-360, 170, 720, 260), IL.P(0xFF6A4020))
    c.drawOval(skia.Rect.MakeXYWH(-360, -90, 720, 260), IL.lin(0, -90, 0, 170, [0xFFF0E0B8, 0xFFC8B088]))
    c.drawOval(skia.Rect.MakeXYWH(-360, -90, 720, 260), IL.S(0xFF000000, 8))
    for q in range(7):
        c.drawLine(-330 + q * 110, 60, -280 + q * 110, 400, IL.S(0xFFE8D8B0, 6))
    for sx in (-1, 1):
        a = math.sin(tl * 30 + (sx > 0) * math.pi)
        c.save(); c.translate(sx * 160, -40 - 120 * max(0, a)); c.rotate(sx * 20)
        c.drawLine(0, 0, sx * 60, -380, IL.S(0xFF000000, 22)); c.drawLine(0, 0, sx * 60, -380, IL.S(0xFFC8A070, 13))
        c.restore()
    c.restore()


s = toma(t_r1, "Corte rápido: el tamboril golpeado cada vez más rápido", grade=SOL,
         cam=Cam(zoom=(1.0, 1.1), center=((0.45, 0.42), (0.45, 0.42)), ease="in", shake=[(0, 0.84, 7)]),
         fx_=fx(vignette=0.75))
s.draw(0, 3, tambor_cerca, space="world_back")
s.sfx(0.0, "tambores_rapido", -27)


def flauta_cerca(c, tl, u=None):
    c.drawRect(BIG, IL.lin(0, 0, 0, H, [0xFF6A4A2A, 0xFF2A1A0E]))
    c.save(); c.translate(470, 700); c.rotate(-28)
    c.drawRoundRect(skia.Rect.MakeXYWH(-600, -36, 1200, 72), 36, 36, IL.lin(0, -36, 0, 36, [0xFFE0C090, 0xFF9A7040]))
    c.drawRoundRect(skia.Rect.MakeXYWH(-600, -36, 1200, 72), 36, 36, IL.S(0xFF000000, 8))
    for q in range(6):
        x = -260 + q * 100
        down = math.sin(tl * 26 + q * 1.3) > 0
        c.drawCircle(x, 0, 18, IL.P(0xFF1A100A))
        fy = -10 if down else -80
        c.drawRoundRect(skia.Rect.MakeXYWH(x - 36, fy - 120, 72, 140), 34, 34, IL.P(0xFFE8C8A8))
        c.drawRoundRect(skia.Rect.MakeXYWH(x - 36, fy - 120, 72, 140), 34, 34, IL.S(0xFF000000, 6))
    c.restore()


s = toma(t_r2, "Corte más rápido: dedos frenéticos sobre la flauta", cam=Cam(zoom=(1.05, 1.15),
         center=((0.45, 0.4), (0.45, 0.4)), ease="in"), fx_=fx(vignette=0.75))
s.draw(0, 3, flauta_cerca, space="world_back")
s.sfx(0.0, "flauta_rapida", -27)


def pies_cerca(c, tl, u=None):
    c.drawRect(BIG, IL.P(0xFF6A5438))
    empedrado(c, 760, seed=23, par=tl * 300)
    for i in range(4):
        ph = tl * 16 + i * 1.7
        x = 120 + i * 230
        y = 1000 - max(0, math.sin(ph)) * 160
        c.save(); c.translate(x, y)
        c.drawRoundRect(skia.Rect.MakeXYWH(-40, -600, 80, 560), 30, 30, IL.P(0xFF4A3828)); c.drawRoundRect(skia.Rect.MakeXYWH(-40, -600, 80, 560), 30, 30, IL.S(0xFF000000, 6))
        sh = skia.Path(); sh.moveTo(-50, -40); sh.lineTo(50, -40); sh.cubicTo(140, -30, 150, 20, 120, 30); sh.lineTo(-60, 30); sh.close()
        c.drawPath(sh, IL.P(0xFF3A2414)); c.drawPath(sh, IL.S(0xFF000000, 6))
        c.restore()


s = toma(t_r3, "Corte aún más rápido: pies que golpean el empedrado", cam=Cam(zoom=(1.0, 1.12),
         center=((0.45, 0.45), (0.45, 0.45)), ease="in", shake=[(0, 0.55, 10)]), fx_=fx(vignette=0.75))
s.draw(0, 3, pies_cerca, space="world_back")
s.sfx(0.0, "footsteps", -27)


s = toma(t_r4, "Frenesí: el escenario entero tiembla, los músicos tocan MÁS RÁPIDO y todos se sacuden",
         ambient="multitud", cam=Cam(zoom=(1.2, 1.35), center=((0.45, 0.44), (0.44, 0.42)), ease="in",
                                     shake=[(0, 1.06, 12)], rot=(-3, 3)), fx_=fx(vignette=0.8))
s.draw(0, 3, lambda c, tl, u: plaza_escenario(c, tl + 4, 1.0, gente=100, par=10), space="world_back")
for i, (nm, x) in enumerate((("mus0", 0.24), ("mus1", 0.5), ("mus2", 0.74))):
    a_ = s.actor(nm, x=x, y=0.54, size=0.6, facing=0)
    a_.do(0, 3, "pose", name="hold", prop=("tamboril", "flauta", "gaita")[i], extra=dict(mouth="grin", brow=0.8))
    a_.do(0, 3, "shake", amp=8)
bailan(s, ["c2", "c4", "c6"], [(0.12, 0.78, 0.7), (0.46, 0.8, 0.72), (0.8, 0.78, 0.7)], k=1.3, rate=7.5, seed0=110)
s.sfx(0.0, "tambores_rapido", -26)
s.sfx(0.0, "flauta_rapida", -28)


# =================================================================== 7. NO SE DETUVO. EMPEORÓ
t_nodet = v.at("Pero el baile no")
t_empeoro = v.at("empeoró")


def plaza_noche(c, tl, u=None, par=0.0):
    plaza_escenario(c, tl, 1.0, noche=True, gente=160, par=par)
    for i, x in enumerate((40, 330, 640, 930)):
        antorcha(c, x - par * 0.5, 600, tl, 0.9, seed=i)


s = toma(t_nodet, "De noche la plaza se desborda de gente bailando entre las antorchas", grade=NOCHE,
         ambient="multitud", cam=Cam(zoom=(1.05, 1.12), center=((0.47, 0.58), (0.47, 0.57)), ease="linear",
                                     shake=[(0, 2, 3)]), fx_=fx(vignette=0.82))
s.draw(0, 3, lambda c, tl, u: plaza_noche(c, tl, par=20 + tl * 30), space="world_back")
bailan(s, ["c1", "c3", "c5", "c7", "c9"], [(0.08, 0.74, 0.68), (0.3, 0.72, 0.66), (0.52, 0.74, 0.7),
                                           (0.74, 0.72, 0.66), (0.92, 0.75, 0.66)], k=1.2, rate=5.5, seed0=130)
s.sfx(0.0, "fuego", -30)
s.sfx(0.0, "tambores", -29)


def ciudad_noche(c, tl, u=None):
    k = min(1.0, tl / 1.1)
    k = 1 - (1 - k) ** 2
    c.save(); sc = 1.9 - 0.9 * k
    c.translate(700 * (1 - sc), 1050 * (1 - sc)); c.scale(sc, sc)
    aereo(c, tl, noche=True)
    c.restore()
    if tl > 1.12:
        c.drawRect(BIG, IL.P(0xFF000000))


s = toma(t_empeoro, "EMPEORÓ: la cámara se aleja y muestra la ciudad entera moviéndose de noche; corte seco a negro",
         grade=NOCHE, ambient="multitud", cam=Cam(zoom=(1.12, 1.0), center=((0.45, 0.45), (0.47, 0.46)), ease="out",
                                                  rot=(0, -6)), fx_=fx(vignette=0.8))
s.draw(0, 3, ciudad_noche, space="world_back")
s.sfx(0.0, "whoosh_rev", -27)
s.sfx(1.1, "golpe_grave", -20)


# =================================================================== 8. LA MALDICIÓN DE SAN VITO
t_vito = v.at("El pueblo creía")
t_rezan = 49.40
t_sombras = 50.98


def iglesia(c, tl, vitral=True, k_luz=1.0):
    """Interior gótico a la luz de velas; vitral de un santo (San Vito) con aureola y palma. Respetuoso."""
    c.drawRect(BIG, IL.lin(0, 0, 0, H, [0xFF0E0A08, 0xFF1E1510]))
    for x in (60, 880):                                    # columnas y arcos
        c.drawRect(skia.Rect.MakeXYWH(x - 50, 0, 100, 1400), IL.lin(x - 50, 0, x + 50, 0, [0xFF3A2C22, 0xFF1A120E]))
    arc = skia.Path(); arc.moveTo(110, 1400); arc.lineTo(110, 500); arc.quadTo(110, 120, 470, 60)
    arc.quadTo(830, 120, 830, 500); arc.lineTo(830, 1400)
    c.drawPath(arc, IL.S(0xFF3A2C22, 30))
    if vitral:
        win = skia.Path(); win.moveTo(300, 920); win.lineTo(300, 420); win.quadTo(300, 220, 470, 170)
        win.quadTo(640, 220, 640, 420); win.lineTo(640, 920); win.close()
        c.save(); c.clipPath(win, doAntiAlias=True)
        cols = (0xFF2A4A6A, 0xFF5A3A6A, 0xFF8A6A2A, 0xFF3A5A3A, 0xFF6A4A2A)
        for gy in range(0, 12):
            for gx in range(0, 6):
                c.drawRect(skia.Rect.MakeXYWH(300 + gx * 60, 170 + gy * 64, 60, 64), IL.P(cols[(gx * 3 + gy) % 5], 0.9 * k_luz))
        # el santo: figura serena con aureola, túnica y palma
        c.drawCircle(470, 380, 80, IL.P(0xFFE8C860, k_luz)); c.drawCircle(470, 380, 80, IL.S(0xFF000000, 8))
        c.drawCircle(470, 390, 50, IL.P(0xFFE8C8A8, k_luz)); c.drawCircle(470, 390, 50, IL.S(0xFF000000, 7))
        c.drawLine(452, 392, 462, 392, IL.S(0xFF000000, 5)); c.drawLine(478, 392, 488, 392, IL.S(0xFF000000, 5))
        rob = skia.Path(); rob.moveTo(410, 450); rob.lineTo(380, 900); rob.lineTo(560, 900); rob.lineTo(530, 450); rob.close()
        c.drawPath(rob, IL.P(0xFF7A3A3A if False else 0xFF5A4A8A, k_luz)); c.drawPath(rob, IL.S(0xFF000000, 8))
        pal = skia.Path(); pal.moveTo(560, 700); pal.quadTo(600, 560, 590, 460)
        c.drawPath(pal, IL.S(0xFF3A6A3A, 10))
        for q in range(5):
            c.drawLine(585 - q * 4, 480 + q * 40, 620, 470 + q * 40, IL.S(0xFF3A6A3A, 6))
        for q in range(1, 6):                                 # plomos del vitral
            c.drawLine(300 + q * 57, 170, 300 + q * 57, 920, IL.S(0xFF000000, 5))
        for q in range(1, 12):
            c.drawLine(300, 170 + q * 64, 640, 170 + q * 64, IL.S(0xFF000000, 4))
        c.restore()
        c.drawPath(win, IL.S(0xFF000000, 12))
        p = IL.P(0xFFE8C860, 0.18 * k_luz); IL.blur(p, 120); c.drawPath(win, p)
    c.drawRect(skia.Rect.MakeLTRB(-700, 1300, W + 700, H + 700), IL.lin(0, 1300, 0, 1700, [0xFF2A1E16, 0xFF0A0604]))


def velas(c, tl, xs=((180, 1080), (300, 1120), (640, 1110), (760, 1080)), s=1.0):
    for i, (x, y) in enumerate(xs):
        c.save(); c.translate(x, y); c.scale(s, s)
        c.drawRect(skia.Rect.MakeXYWH(-14, -90, 28, 90), IL.P(0xFFE8DCC0)); c.drawRect(skia.Rect.MakeXYWH(-14, -90, 28, 90), IL.S(0xFF000000, 4))
        fl = 1 + 0.15 * math.sin(tl * 15 + i) + 0.08 * math.sin(tl * 33 + i)
        glow(c, 0, -120, 140 * fl, ANTORCHA, 0.35)
        f_ = skia.Path(); f_.moveTo(-10, -94); f_.quadTo(-12, -120 * fl, 0, -142 * fl); f_.quadTo(12, -120 * fl, 10, -94); f_.close()
        c.drawPath(f_, IL.P(0xFFFFD070))
        c.restore()


s = toma(t_vito, "Interior de la iglesia: el vitral de San Vito a la luz de velas — texto LA MALDICIÓN DE SAN VITO",
         grade=INTERIOR, cam=Cam(zoom=(1.0, 1.1), center=((0.45, 0.32), (0.45, 0.3)), ease="linear"),
         fx_=fx(vignette=0.85, flicker=0.1))
s.draw(0, 3, lambda c, tl, u: (iglesia(c, tl), velas(c, tl)), space="world_back")
titulo(s, 0.6, 1.68, "LA MALDICIÓN", 0.09, size=124)
titulo(s, 0.66, 1.68, "DE SAN VITO", 0.17, size=124, col=AMARILLO)
s.sfx(0.0, "campana_iglesia", -27)


s = toma(t_rezan, "Gente de rodillas reza con miedo ante las velas", grade=INTERIOR,
         cam=Cam(zoom=(1.08, 1.0), center=((0.46, 0.45), (0.47, 0.47)), ease="out"), fx_=fx(vignette=0.85, flicker=0.1))
s.draw(0, 3, lambda c, tl, u: (iglesia(c, tl + 2, k_luz=0.6), velas(c, tl, ((150, 1000), (790, 1000)))),
       space="world_back")
REZAR = dict(ls=-60, le=-115, rs=60, re=115, look_y=-0.6, brow=0.6, brow_tilt=1.0, mouth="wobble", fear=0.6)
for nm, x, sz in (("c2", 0.22, 0.72), ("c3", 0.47, 0.78), ("c10", 0.72, 0.72)):
    a_ = s.actor(nm, x=x, y=0.74, size=sz, facing=0)
    a_.do(0, 3, "arrodillar", dur=0.01)
    a_.do(0, 3, "pose", name="neutral", extra=REZAR)
s.sfx(0.0, "whisper", -29)


def pared_velas(c, tl, u=None):
    c.drawRect(BIG, IL.lin(0, 0, 0, H, [0xFF3A2818, 0xFF1A120A]))
    for k in range(12):                                     # sillares de piedra
        for j in range(6):
            c.drawRect(skia.Rect.MakeXYWH(j * 200 - 60 + (k % 2) * 100, k * 120, 196, 116), IL.S(0xFF1A100A, 4, 0.5))
    glow(c, 470, 1200, 700, 0xFFFF9A40, 0.3 + 0.05 * math.sin(tl * 13))
    c.drawRect(skia.Rect.MakeLTRB(-700, 1300, W + 700, H + 700), IL.P(0xFF0E0806))
    velas(c, tl, ((470, 1320),), s=1.2)


s = toma(t_sombras, "Las sombras alargadas en la pared empiezan a bailar solas; la mujer rezando no se mueve",
         grade=INTERIOR, cam=Cam(zoom=(1.0, 1.1), center=((0.46, 0.42), (0.46, 0.4)), ease="in"),
         fx_=fx(vignette=0.88, flicker=0.12))
s.draw(0, 3, pared_velas, space="world_back")
for i, x in enumerate((0.2, 0.47, 0.74)):
    so = s.actor(f"som{i}", x=x, y=0.66, size=0.9, facing=0)
    so.do(0, 0.5, "pose", name="neutral", extra=dict(ls=-60, le=-115, rs=60, re=115))
    so.do(0.5, 3, "bailar", seed=150 + i, k=1.2, rate=4.5, giros=True)
pr = s.actor("c2", x=0.47, y=0.9, size=0.72, facing=0)
pr.do(0, 3, "arrodillar", dur=0.01)
pr.do(0, 3, "pose", name="neutral", extra=dict(REZAR, lid=0.9))
s.sfx(0.5, "whoosh_rev", -27)
s.sfx(0.6, "heartbeat", -29)


# =================================================================== 9. CARRETAS, SANTUARIO, ZAPATOS ROJOS
t_desesp = 52.94
t_carretas = v.at("subieron a los")
t_santuario = 56.74
t_rezaron = v.at("Allí rezaron")
t_rojos = 60.40


def carreta(c, x, y, s=1.0, tl=0.0, cabezas=3, frente=True):
    """Carreta de madera con ruedas que giran; cabezas de bailarines agotados asomando."""
    c.save(); c.translate(x, y); c.scale(s, s)
    if cabezas:
        for q in range(cabezas):
            hx = -140 + q * 130
            c.drawCircle(hx, -200 + (q % 2) * 10, 52, IL.P(0xFFE2C2A4)); c.drawCircle(hx, -200 + (q % 2) * 10, 52, IL.S(0xFF000000, 5))
            c.drawLine(hx - 26, -206, hx - 8, -204, IL.S(0xFF000000, 5)); c.drawLine(hx + 8, -204, hx + 26, -206, IL.S(0xFF000000, 5))
            c.drawLine(hx - 10, -176, hx + 10, -176, IL.S(0xFF000000, 4))
            c.drawPath(skia.Path().addArc(skia.Rect.MakeXYWH(hx - 54, -260, 108, 90), 190, 160),
                       IL.S((0xFF6A4A2E, 0xFF8A7A5A, 0xFF5A4030)[q % 3], 16))
    c.drawRect(skia.Rect.MakeXYWH(-260, -170, 520, 150), IL.lin(0, -170, 0, -20, [0xFF8A6038, 0xFF5A3A20]))
    for q in range(3):
        c.drawLine(-260, -130 + q * 40, 260, -130 + q * 40, IL.S(0xFF3A2414, 4))
    c.drawRect(skia.Rect.MakeXYWH(-260, -170, 520, 150), IL.S(0xFF000000, 6))
    c.drawLine(260, -60, 420, -20, IL.S(0xFF000000, 12)); c.drawLine(260, -60, 420, -20, IL.S(0xFF6A4628, 6))
    for wx in (-160, 160):
        c.save(); c.translate(wx, 0); c.rotate(tl * 120)
        c.drawCircle(0, 0, 76, IL.S(0xFF000000, 18)); c.drawCircle(0, 0, 76, IL.S(0xFF6A4628, 10))
        for q in range(6):
            a = q * math.pi / 3
            c.drawLine(0, 0, math.cos(a) * 72, math.sin(a) * 72, IL.S(0xFF3A2414, 8))
        c.drawCircle(0, 0, 16, IL.P(0xFF3A2414))
        c.restore()
    c.restore()


s = toma(t_desesp, "Desesperados, los vecinos suben a los bailarines agotados a una carreta", ambient="multitud",
         cam=Cam(zoom=(1.0, 1.06), center=((0.47, 0.54), (0.47, 0.53)), ease="linear"), fx_=fx(vignette=0.65))
s.draw(0, 3, lambda c, tl, u: (calle(c, tl + 21, 400, sol=(860, 120)), carreta(c, 560, 1180, 1.05, 0.0, 2)),
       space="world_back")
a_ = s.actor("c1", x=0.18, y=0.68, size=0.75, facing=1)
a_.do(0, 3, "pose", name="hold", extra=dict(rs=80, re=-20, mouth="frown", brow_tilt=1.0, lean=12))
b_ = s.actor("c6", x=0.3, y=0.7, size=0.72, facing=1)
b_.do(0, 3, "bailar", seed=170, k=0.35, rate=4, giros=False, cara="agotado")
s.sfx(0.0, "respiracion", -29)
s.sfx(0.4, "creak", -29)


def camino_montana(c, tl, u=None):
    """Carretas que suben por un camino de montaña (Vosgos) bajo el sol enfermizo."""
    cielo_sol(c, tl, tl * 20, y1=900, sol=(820, 180), k=0.8)
    for i, (b, col, f) in enumerate(((620, 0xFF8A7A5A, 0.1), (760, 0xFF6A5A3E, 0.3), (900, 0xFF4E4430, 0.6))):
        c.save(); c.translate(-tl * 40 * f, 0)
        p = IL.ridge(301 + i, -500, 1700, b, 260, n=8, rough=0.3, peaks=[(0.65, 1.3, 0.25)])
        IL.mountain(c, p, b + 1500, IL.mix(col, 0xFFFFFFFF, 0.1), IL.mix(col, 0xFF000000, 0.3), shade=0.25, seed=i)
        c.restore()
    road = skia.Path(); road.moveTo(-200, 1500); road.cubicTo(300, 1300, 200, 1100, 600, 980); road.cubicTo(800, 920, 760, 860, 900, 800)
    c.drawPath(road, IL.S(0xFFB89A6A, 90)); c.drawPath(road, IL.S(0xFF8A6A48, 90, 0.3))
    for i, (x, y, s_) in enumerate(((260 + tl * 30, 1300, 0.55), (560 + tl * 24, 1020, 0.4), (780 + tl * 18, 880, 0.3))):
        carreta(c, x, y, s_, tl, 3)


s = toma(t_carretas, "Carretas de madera llenas de bailarines agotados suben por un camino de montaña",
         ambient="wind", cam=Cam(zoom=(1.12, 1.0), center=((0.42, 0.55), (0.5, 0.48)), ease="linear"),
         fx_=fx(vignette=0.62))
s.draw(0, 3, camino_montana, space="world_back")
s.sfx(0.0, "carreta", -27)


def santuario(c, tl, u=None):
    """Santuario de piedra en la cima, viento de montaña."""
    cielo_sol(c, tl, 0, y1=1000, sol=(200, 240), k=0.6)
    p = IL.ridge(311, -500, 1700, 1060, 160, n=7, rough=0.3, peaks=[(0.45, 1.2, 0.3)])
    IL.mountain(c, p, 2600, 0xFF7A6A4E, 0xFF3A3020, shade=0.3, seed=3)
    c.save(); c.translate(470, 1000)
    c.drawRect(skia.Rect.MakeXYWH(-200, -300, 400, 300), IL.lin(-200, 0, 200, 0, [0xFFA89878, 0xFF6A5E48]))
    for k in range(6):
        for j in range(5):
            c.drawRect(skia.Rect.MakeXYWH(-200 + j * 80 + (k % 2) * 40, -300 + k * 50, 80, 50), IL.S(0xFF3A3020, 3, 0.6))
    roof = skia.Path(); roof.moveTo(-240, -290); roof.lineTo(0, -470); roof.lineTo(240, -290); roof.close()
    c.drawPath(roof, IL.P(0xFF5A4A36)); c.drawPath(roof, IL.S(0xFF000000, 6))
    c.drawLine(0, -470, 0, -560, IL.S(0xFF000000, 10)); c.drawLine(-36, -530, 36, -530, IL.S(0xFF000000, 10))
    arch = skia.Path(); arch.moveTo(-60, 0); arch.lineTo(-60, -140); arch.quadTo(0, -210, 60, -140); arch.lineTo(60, 0); arch.close()
    c.drawPath(arch, IL.P(0xFF1A100A)); glow(c, 0, -80, 80, ANTORCHA, 0.4)
    c.drawRect(skia.Rect.MakeXYWH(-200, -300, 400, 300), IL.S(0xFF000000, 6))
    c.restore()
    for k in range(4):
        xx = (tl * 600 + k * 400) % 1600 - 300
        pp = IL.P(0xFFE8D8B0, 0.15); IL.blur(pp, 30)
        c.drawOval(skia.Rect.MakeXYWH(xx, 700 + k * 90, 380, 50), pp)


s = toma(t_santuario, "Un santuario de piedra en la cima de la montaña, azotado por el viento", ambient="viento_alto",
         cam=Cam(zoom=(1.0, 1.12), center=((0.46, 0.42), (0.46, 0.4)), ease="linear"), fx_=fx(vignette=0.68))
s.draw(0, 3, santuario, space="world_back")
s.sfx(0.3, "campana_iglesia", -30)


s = toma(t_rezaron, "Sacerdotes rezan por los bailarines agotados dentro del santuario, a la luz de velas",
         grade=INTERIOR, cam=Cam(zoom=(1.05, 1.0), center=((0.46, 0.46), (0.47, 0.47)), ease="out"),
         fx_=fx(vignette=0.82, flicker=0.1))
s.draw(0, 3, lambda c, tl, u: (pared_velas(c, tl + 1), velas(c, tl, ((150, 1100), (800, 1100)))), space="world_back")
for nm, x, fc in (("sac0", 0.24, 1), ("sac1", 0.7, -1)):
    a_ = s.actor(nm, x=x, y=0.7, size=0.85, facing=fc)
    a_.do(0, 3, "pose", name="neutral", extra=dict(ls=-60, le=-115, rs=60, re=115, lid=0.7, mouth="talk", mouth_open=0.3))
    a_.do(0, 3, "talk", gesture=0.0)
pa = s.actor("c4", x=0.47, y=0.78, size=0.7, facing=0)
pa.do(0, 3, "arrodillar", dur=0.01)
pa.do(0, 3, "pose", name="sad", extra=dict(lid=0.6))
pa.do(0, 3, "shake", amp=4)
s.sfx(0.0, "whisper", -28)


def zapatos_pies(c, tl, u=None):
    """Primer plano: unos pies cansados con los ZAPATOS ROJOS que brillan (el momento más inquietante)."""
    c.drawRect(BIG, IL.lin(0, 0, 0, H, [0xFF0A0604, 0xFF1A100A]))
    glow(c, 470, 820, 520, ANTORCHA, 0.12)
    c.drawRect(skia.Rect.MakeLTRB(-700, 900, W + 700, H + 700), IL.P(0xFF140C08))
    k = min(1.0, max(0.0, (tl - 0.3) / 0.6))
    zapatos_rojos(c, 470, 900, 1.6, tl, brillo=k, pies=True)
    hem = skia.Path(); hem.moveTo(-200, -200); hem.lineTo(1280, -200); hem.lineTo(1280, 300)
    for q in range(16):                                    # dobladillo raído de la falda
        hem.lineTo(1280 - (q + 0.5) * 92, 330 + (q % 3) * 14); hem.lineTo(1280 - (q + 1) * 92, 300 + (q % 2) * 10)
    hem.close()
    c.drawPath(hem, IL.lin(0, 0, 0, 330, [0xFF4A3424, 0xFF6A4C30])); c.drawPath(hem, IL.S(0xFF000000, 6))
    ap = skia.Rect.MakeXYWH(300, -200, 340, 520)
    c.drawRect(ap, IL.lin(0, 0, 0, 320, [0xFF9A9080, 0xFFC8BCA4])); c.drawRect(ap, IL.S(0xFF000000, 5))


s = toma(t_rojos, "Primer plano: les ponen ZAPATOS ROJOS que brillan en unos pies cansados", grade=INTERIOR,
         cam=Cam(zoom=(1.0, 1.22), center=((0.44, 0.44), (0.44, 0.43)), ease="in"),
         fx_=fx(vignette=0.9, flicker=0.06))
s.draw(0, 3, zapatos_pies, space="world_back")
s.sfx(0.3, "riser", -28)
s.sfx(1.4, "heartbeat", -28)


# =================================================================== 10. EL BAILE SE DETUVO
t_poco = 62.40
t_detuvo = 64.40
t_repente = v.at("tan de repente")


def amanecer(c, tl, u=None):
    IL.sky(c, 0xFF6A5A6A, 0xFFC8A078, 0xFFE8D0A0, y1=820)
    glow(c, 820, 700, 260, 0xFFFFE0A0, 0.35)
    catedral(c, 660, 860, 0.45)
    for i, (x, w, h) in enumerate(((-260, 380, 560), (110, 300, 520), (400, 330, 540))):
        casa(c, x, 860, w, h, seed=i + 71)
    empedrado(c, 860, seed=19)
    X0, X1, Y = 150, 800, 1060
    for q in range(4):
        px = X0 + q * (X1 - X0) / 3
        c.drawRect(skia.Rect.MakeXYWH(px - 12, Y - 10, 24, 170), IL.P(0xFF5A3A20)); c.drawRect(skia.Rect.MakeXYWH(px - 12, Y - 10, 24, 170), IL.S(0xFF000000, 4))
    for q in range(10):
        if q in (3, 7):
            continue                                       # tablas que faltan: abandonado
        w_ = (X1 - X0) / 10
        c.save(); c.translate(X0 + q * w_, Y - 30); c.rotate((q % 3 - 1) * 2)
        c.drawRect(skia.Rect.MakeXYWH(0, 0, w_ - 3, 40), IL.P(0xFF8A6038)); c.drawRect(skia.Rect.MakeXYWH(0, 0, w_ - 3, 40), IL.S(0xFF000000, 4))
        c.restore()
    c.save(); c.translate(300, 1250); c.rotate(70)                                     # tamboril tirado
    c.drawRoundRect(skia.Rect.MakeXYWH(-70, -60, 140, 90), 20, 20, IL.P(0xFF8A5A30)); c.drawRoundRect(skia.Rect.MakeXYWH(-70, -60, 140, 90), 20, 20, IL.S(0xFF000000, 5))
    c.restore()


s = toma(t_poco, "La plaza vacía al amanecer, con el escenario abandonado", ambient="wind",
         cam=Cam(zoom=(1.12, 1.02), center=((0.47, 0.46), (0.47, 0.48)), ease="out"), fx_=fx(vignette=0.65))
s.draw(0, 3, amanecer, space="world_back")
s.sfx(0.2, "campana_iglesia", -30)


s = toma(t_detuvo, "Un último bailarín se detiene de golpe. Silencio total", cam=Cam(zoom=(1.0, 1.1),
         center=((0.47, 0.53), (0.47, 0.52)), ease="linear"), fx_=fx(vignette=0.7))
s.draw(0, 3, lambda c, tl, u: amanecer(c, tl + 2), space="world_back")
ul = s.actor("c5", x=0.46, y=0.74, size=0.95, facing=0)
ul.do(0, 0.45, "bailar", seed=190, k=1.1, rate=6, cara="agotado")
ul.do(0.45, 3, "pose", name="paralizado", fade=0.02, extra=dict(fear=0.3, look_y=0.6, lid=0.3))
s.sfx(0.0, "footsteps", -29)


s = toma(t_repente, "Tan de repente como empezó: la mujer, quieta en su calle, se mira las manos sin entender",
         cam=Cam(zoom=(1.0, 1.08), center=((0.46, 0.53), (0.45, 0.52)), ease="linear"), fx_=fx(vignette=0.68))
s.draw(0, 3, lambda c, tl, u: calle(c, tl + 25, 20, sol=(240, 300)), space="world_back")
mu = s.actor("mujer", x=0.44, y=0.76, size=1.05, facing=0)
mu.do(0, 3, "pose", name="shrug", extra=dict(look_y=0.8, brow_tilt=1.0, mouth="flat", lid=0.3))
s.sfx(0.2, "wind", -30)


# =================================================================== 11. TEORÍAS
t_teor = v.at("Hoy hay teorías")
t_pan = v.at("un hongo venenoso")
t_hambre = v.at("o una ciudad")
t_ratas = 72.40
t_500 = v.at("Pero 500 años")
t_nadie = 75.90
t_zap = 77.40


def centeno(c, tl, u=None):
    """Campo de centeno: espigas con cornezuelo (hongo oscuro) que se mecen."""
    cielo_sol(c, tl, 0, y1=800, sol=(780, 220), k=0.7)
    c.drawRect(skia.Rect.MakeLTRB(-700, 760, W + 700, H + 700), IL.lin(0, 760, 0, 1400, [0xFFB89A58, 0xFF6A5230]))
    r = np.random.default_rng(31)
    for q in range(46):
        x = r.uniform(-50, 1130)
        yb = r.uniform(1000, 1600)
        h_ = r.uniform(300, 560)
        sw = math.sin(tl * 2 + x * 0.01) * 20
        c.drawLine(x, yb, x + sw, yb - h_, IL.S(0xFF8A7038, 5))
        for k in range(6):
            yy = yb - h_ + k * 22
            c.drawOval(skia.Rect.MakeXYWH(x + sw - 10 + (k % 2) * 8, yy, 14, 26), IL.P(0xFFD8B868))
        if q % 4 == 0:                                     # cornezuelo: espolón oscuro
            c.drawRoundRect(skia.Rect.MakeXYWH(x + sw - 6, yb - h_ + 30, 14, 60), 7, 7, IL.P(0xFF2A1A2A))
            glow(c, x + sw, yb - h_ + 60, 30, 0xFF8A4AFF, 0.25 + 0.15 * math.sin(tl * 5 + q))


s = toma(t_teor, "TEORÍA: campo de centeno con espigas manchadas por un hongo oscuro (cornezuelo)",
         cam=Cam(zoom=(1.0, 1.1), center=((0.47, 0.46), (0.45, 0.42)), ease="linear"), ambient="wind",
         fx_=fx(vignette=0.65))
s.draw(0, 3, centeno, space="world_back")
teoria(s)


def pan(c, tl, u=None):
    """Pan de centeno partido: un hongo oscuro brilla y se extiende por la miga."""
    c.drawRect(BIG, IL.lin(0, 0, 0, H, [0xFF2A1C12, 0xFF120C08]))
    c.drawRect(skia.Rect.MakeLTRB(-700, 1050, W + 700, H + 700), IL.P(0xFF4A3020))
    k = min(1.0, tl / 1.4)
    for sx in (-1, 1):
        c.save(); c.translate(470 + sx * 190, 880); c.rotate(sx * 8)
        loaf = skia.Path(); loaf.moveTo(-sx * 10, -220); loaf.cubicTo(sx * 300, -230, sx * 330, 160, -sx * 10, 170); loaf.close()
        c.drawPath(loaf, IL.lin(0, -220, 0, 170, [0xFF8A5A30, 0xFF5A3A1E])); c.drawPath(loaf, IL.S(0xFF000000, 7))
        crumb = skia.Path(); crumb.addOval(skia.Rect.MakeXYWH(-sx * 10 - 140, -170, 140 * 2 * 0.9, 300))
        c.save(); c.clipPath(loaf, doAntiAlias=True)
        c.drawOval(skia.Rect.MakeXYWH(-160 if sx > 0 else -100, -180, 260, 320), IL.P(0xFFC8A878))
        r = np.random.default_rng(5 + sx)
        for q in range(40):                                # manchas del hongo que se extienden
            if r.random() > k:
                continue
            x, y = r.uniform(-140, 120), r.uniform(-150, 120)
            rr = r.uniform(6, 22) * k
            c.drawCircle(x, y, rr, IL.P(0xFF2A1A2A))
            glow(c, x, y, rr * 2, 0xFF8A4AFF, 0.25 * k)
        c.restore(); c.restore()


s = toma(t_pan, "TEORÍA: pan de centeno partido; un hongo oscuro brilla y se extiende — hongo venenoso",
         grade=INTERIOR, cam=Cam(zoom=(1.0, 1.15), center=((0.45, 0.46), (0.45, 0.45)), ease="in"),
         fx_=fx(vignette=0.82))
s.draw(0, 3, pan, space="world_back")
teoria(s)
s.sfx(0.0, "scratch", -29)
s.sfx(0.6, "tension_fria", -30)


def platos(c, tl, u=None):
    """Mesa con platos y cuencos vacíos (ciudad hambrienta)."""
    c.drawRect(BIG, IL.lin(0, 0, 0, H, [0xFF1E140C, 0xFF0E0806]))
    c.drawRect(skia.Rect.MakeLTRB(-700, 640, W + 700, H + 700), IL.lin(0, 640, 0, 1300, [0xFF6A4628, 0xFF3A2414]))
    for k in range(6):
        c.drawLine(-200, 700 + k * 110, 1300, 700 + k * 110, IL.S(0xFF2A1A0E, 4))
    for i, (x, y, r_) in enumerate(((240, 820, 150), (640, 760, 130), (420, 1050, 170))):
        c.drawOval(skia.Rect.MakeXYWH(x - r_, y - r_ * 0.45, 2 * r_, r_ * 0.9), IL.P(0xFF8A6A48))
        c.drawOval(skia.Rect.MakeXYWH(x - r_, y - r_ * 0.45, 2 * r_, r_ * 0.9), IL.S(0xFF000000, 6))
        c.drawOval(skia.Rect.MakeXYWH(x - r_ * 0.7, y - r_ * 0.3, 1.4 * r_, r_ * 0.6), IL.P(0xFF5A4028))
    velas(c, tl, ((820, 1000),), s=0.9)
    c.drawLine(560, 980, 700, 1100, IL.S(0xFF000000, 12)); c.drawLine(560, 980, 700, 1100, IL.S(0xFF9A9A9A, 6))   # cuchara


s = toma(t_hambre, "TEORÍA: una ciudad hambrienta — platos y cuencos vacíos sobre la mesa", grade=INTERIOR,
         cam=Cam(zoom=(1.1, 1.0), center=((0.46, 0.46), (0.46, 0.47)), ease="out"), fx_=fx(vignette=0.82))
s.draw(0, 3, platos, space="world_back")
teoria(s)
s.sfx(0.2, "drop", -30)


def rata(c, x, y, s=1.0, tl=0.0, d=1):
    c.save(); c.translate(x, y); c.scale(s * d, s)
    b = math.sin(tl * 30) * 4
    c.drawOval(skia.Rect.MakeXYWH(-60, -40 + b, 120, 60), IL.P(0xFF4A4038)); c.drawOval(skia.Rect.MakeXYWH(-60, -40 + b, 120, 60), IL.S(0xFF000000, 4))
    hd = skia.Path(); hd.moveTo(50, -30 + b); hd.lineTo(100, -6 + b); hd.lineTo(50, 10 + b); hd.close()
    c.drawPath(hd, IL.P(0xFF4A4038)); c.drawPath(hd, IL.S(0xFF000000, 4))
    c.drawCircle(70, -14 + b, 5, IL.P(0xFF000000)); c.drawCircle(46, -34 + b, 12, IL.P(0xFF6A5A50))
    t_ = skia.Path(); t_.moveTo(-58, -10); t_.quadTo(-120, -40, -160, 0)
    c.drawPath(t_, IL.S(0xFF6A5048, 5))
    c.restore()


def calle_hambre(c, tl, u=None):
    calle(c, tl + 30, 80, sol=(500, 200))
    c.drawRect(BIG, IL.P(0xFF3A2A1A, 0.25))
    for i in range(3):
        x = (tl * (520 + i * 90) + i * 300) % 1500 - 200
        rata(c, x, 1240 + i * 70, 0.9, tl + i, 1)


s = toma(t_ratas, "TEORÍA: gente demacrada en la calle y ratas que corren — enloquecida por el hambre y el miedo",
         cam=Cam(zoom=(1.0, 1.08), center=((0.47, 0.53), (0.46, 0.52)), ease="linear"), ambient="wind",
         fx_=fx(vignette=0.75))
s.draw(0, 3, calle_hambre, space="world_back")
for nm, x, fc in (("c7", 0.22, 1), ("c8", 0.5, 0), ("c9", 0.76, -1)):
    a_ = s.actor(nm, x=x, y=0.7, size=0.72, facing=fc)
    a_.do(0, 3, "pose", name="sad", extra=dict(lid=0.4, fear=0.6, look_y=0.5))
teoria(s)
s.sfx(0.0, "scratch", -28)


def plaza_vacia(c, tl, u=None, zap_s=0.35):
    cielo_sol(c, tl, 0, y1=820, sol=(830, 200))
    catedral(c, 470, 900, 0.5)
    for i, (x, w, h) in enumerate(((-300, 380, 600), (100, 280, 520), (660, 400, 620))):
        casa(c, x, 900, w, h, seed=i + 91)
    empedrado(c, 900, seed=29)
    calima(c, tl, 0.18)
    zapatos_rojos(c, 470, 1300, zap_s, tl, brillo=0.6)


s = toma(t_500, "La plaza hoy, vacía bajo el sol — texto 500 AÑOS DESPUÉS; un par de zapatos rojos en el suelo",
         cam=Cam(zoom=(1.0, 1.06), center=((0.46, 0.46), (0.46, 0.47)), ease="linear"), ambient="wind",
         fx_=fx(vignette=0.62))
s.draw(0, 3, plaza_vacia, space="world_back")
titulo(s, 0.15, 1.6, "500 AÑOS", 0.11, size=150, col=AMARILLO)
titulo(s, 0.2, 1.6, "DESPUÉS", 0.19, size=120)


s = toma(t_nadie, "NADIE SABE: la cámara se acerca lentamente a los zapatos rojos en el centro de la plaza",
         cam=Cam(zoom=(1.3, 2.0), center=((0.45, 0.66), (0.44, 0.70)), ease="linear"), ambient="tension_fria",
         fx_=fx(vignette=0.78))
s.draw(0, 3, lambda c, tl, u: plaza_vacia(c, tl + 2, zap_s=0.45), space="world_back")


def zapatos_suelo(c, tl, u=None, paso=0.0):
    c.drawRect(BIG, IL.P(0xFF7A6448))
    empedrado(c, 300, seed=37, col=0xFF8A7050)
    c.drawRect(BIG, IL.P(0xFF000000, 0.25))
    zapatos_rojos(c, 470, 860, 1.5, tl, brillo=1.0, paso=paso)


s = toma(t_zap, "Primer plano de los zapatos rojos solos sobre el empedrado, brillando", ambient="tension_fria",
         cam=Cam(zoom=(1.0, 1.12), center=((0.45, 0.5), (0.45, 0.5)), ease="in"), fx_=fx(vignette=0.85))
s.draw(0, 3, zapatos_suelo, space="world_back")
s.sfx(0.0, "heartbeat", -29)


# =================================================================== 12. CIERRE
t_tu = v.at("¿Tú qué crees")
t_negro = 80.90


def zapatos_bailan(c, tl, u=None):
    p = 0.0
    if 0.3 < tl < 1.3:
        p = math.sin(math.pi * (tl - 0.3) / 1.0)
    zapatos_suelo(c, tl, paso=p)


s = toma(t_tu, "Los zapatos rojos se mueven solos: un paso de baile", ambient="tension_fria",
         cam=Cam(zoom=(1.12, 1.18), center=((0.45, 0.52), (0.45, 0.52)), ease="linear"), fx_=fx(vignette=0.88))
s.draw(0, 3, zapatos_bailan, space="world_back")
s.sfx(0.35, "step", -26)
s.sfx(1.2, "step", -26)

s = toma(t_negro, "Negro — texto ¿QUÉ LES PASÓ?", bg=0xFF000000, cam=Cam(zoom=(1.0, 1.04)),
         fx_=fx(vignette=0.0, grain=0.05))
titulo(s, 0.0, 3.0, "¿QUÉ LES", 0.36, size=160)
titulo(s, 0.08, 3.0, "PASÓ?", 0.49, size=180, col=AMARILLO)
s.sfx(0.0, "golpe_grave", -22)


def escribir_tomas(path):
    v._finalize()
    rows = []
    for i, s_ in enumerate(v.shots):
        rows.append(f"{i + 1:02d}  {s_.start:6.2f} - {s_.end:6.2f} s  ({s_.end - s_.start:4.2f} s)  "
                    f"{TOMAS.get(s_.start, '')}")
    with open(path, "w", encoding="utf-8") as f:
        f.write("LA PLAGA DEL BAILE — Horror2D · lista de tomas\n")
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
