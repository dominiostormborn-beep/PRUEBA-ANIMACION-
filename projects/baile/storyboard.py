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
