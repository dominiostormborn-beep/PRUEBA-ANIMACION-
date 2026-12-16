"""Personajes 2D de La Mataviejitas 3D (billboards). Genera projects/mataviejitas3d/sprites/<nombre>/NNNN.png + meta.json.

  python3 projects/mataviejitas3d/sprites_gen.py [nombre ...]

- Con rostro (estilo cartoon 2D del canal, engine/character.py vía engine3d/sprites.py): policías e inquilino.
- La asesina: mujer adulta corpulenta, SIN barba ni vello facial; siempre de espaldas o con el rostro en sombra
  (sin rasgos). Uniforme de enfermera con cofia o chaleco de trabajadora del gobierno. No se parece a nadie real.
- La luchadora: la misma figura de espaldas, con capa negra y máscara rosa con detalles negros (diseño original).
- Las víctimas (señoras mayores): sólo de espaldas.
Los cuadros se numeran con el índice global del video (round(t*fps)); la luz de contorno la pone la escena 3D.
"""
import json
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "engine"))
import numpy as np  # noqa: E402
import skia  # noqa: E402
import illus as IL  # noqa: E402

FPS = 30
CW, CH, FOOT = 640, 1152, 1110
OUT = os.path.join(HERE, "sprites")
SPEC = os.path.join(HERE, "sprites_spec")
PIEL = [0xFFF0C8A8, 0xFFE2B08A, 0xFFC8905E, 0xFFA8704A]
INK = 0xFF1C1828


# ------------------------------------------------------------------ personajes del motor 2D (con rostro)
def _p(name, extra=None, prop=None, fade=0.18):
    d = {"name": name, "fade": fade, "extra": extra or {}}
    if prop:
        d["prop"] = prop
    return d


POLI = dict(color=PIEL[2], hat="policia:1E2A48", hair="corto_h:#1A1410", body_color=0xFF24344E, legs_color=0xFF1A2232,
            garment="parka:24344E", mustache=True, seed=11)
POLI2 = dict(color=PIEL[1], hat="policia:1E2A48", hair="corto_h:#2A1A10", body_color=0xFF24344E, legs_color=0xFF1A2232, garment="parka:24344E", seed=12)
INQ = dict(color=PIEL[2], hair="corto_h:#1A1410", body_color=0xFF3A5A66, legs_color=0xFF2A3A58, garment="parka:3A5A66", seed=21)
CHARS = {
    # m02 policía de noche con linterna (busca)
    "policia_a": (2.25, 1.7, POLI, [[2.25, 3.95, "pose", _p("linterna", {"look_x": 0.8, "brow": 0.5, "brow_tilt": 0.6, "mouth": "flat"}, "linterna")]], 1),
    # m26 dos policías detienen a la figura (sin violencia)
    "policia_b": (44.8, 1.9, POLI, [[44.8, 46.7, "pose", _p("point", {"look_x": 0.9, "brow": 0.6, "brow_tilt": 0.6, "mouth": "flat"})]], 1),
    "policia_c": (44.8, 1.9, POLI2, [[44.8, 46.7, "pose", _p("hold", {"look_x": -0.8, "brow": 0.5, "brow_tilt": 0.5, "mouth": "flat"})]], -1),
    # m23 el inquilino sube la escalera
    "inquilino_a": (40.0, 1.85, INQ, [[40.0, 41.85, "pose", _p("neutral", {"look_x": 0.6, "look_y": -0.3, "mouth": "flat"})],
                                      [40.0, 41.85, "walk", {}]], 1),
    # m25 cara de sospecha; avisa por el celular
    "inquilino_b": (43.25, 1.6, INQ, [[43.25, 44.85, "pose", _p("hold", {"look_x": -0.7, "brow": 0.9, "brow_tilt": 0.9, "mouth": "flat"}, "celular")],
                                       [43.7, 44.85, "talk", {}]], -1),
}


def gen_char(name):
    t0, dur, cast, actions, facing = CHARS[name]
    os.makedirs(SPEC, exist_ok=True)
    spec = dict(name=name, facing=facing, scale=1.0, cast=cast, actions=actions)
    p = os.path.join(SPEC, name + ".json")
    json.dump(spec, open(p, "w"), indent=1)
    subprocess.run([sys.executable, os.path.join(ROOT, "engine3d", "sprites.py"), os.path.join(OUT, name), "--spec", p,
                    "--fps", str(FPS), "--t0", str(t0), "--dur", str(dur)], check=True)


# ------------------------------------------------------------------ figuras dibujadas a mano (mismo trazo del canal)
def shade(col, k):
    a = (col >> 24) & 255
    r, g, b = (col >> 16) & 255, (col >> 8) & 255, col & 255
    f = (lambda v: int(v + (255 - v) * k)) if k > 0 else (lambda v: int(v * (1 + k)))
    return (a << 24) | (f(r) << 16) | (f(g) << 8) | f(b)


def shape(c, path, col, w=8):
    c.drawPath(path, IL.P(col))
    c.drawPath(path, IL.S(INK, w))


def oval(c, x, y, rw, rh, col, w=8):
    p = skia.Path(); p.addOval(skia.Rect.MakeXYWH(x - rw, y - rh, rw * 2, rh * 2)); shape(c, p, col, w)


def limb(c, pts, col, w=46, sleeve=None, sleeve_to=0.0):
    """Brazo/pierna gruesa: contorno + relleno; sleeve: color de la manga hasta la fracción sleeve_to del recorrido."""
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    st = IL.S(INK, w + 14); st.setStrokeJoin(skia.Paint.kRound_Join); c.drawPath(p, st)
    f = IL.S(col, w); f.setStrokeJoin(skia.Paint.kRound_Join); c.drawPath(p, f)
    if sleeve is not None and sleeve_to > 0:
        segs = list(zip(pts, pts[1:]))
        L = sum(math.dist(a, b) for a, b in segs); left = L * sleeve_to
        sp = skia.Path(); sp.moveTo(*pts[0])
        for a, b in segs:
            d = math.dist(a, b)
            if left >= d:
                sp.lineTo(*b); left -= d
            else:
                k = left / d; sp.lineTo(a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k); break
        st2 = IL.S(INK, w + 22); st2.setStrokeCap(skia.Paint.kButt_Cap); c.drawPath(sp, st2)
        f2 = IL.S(sleeve, w + 8); f2.setStrokeCap(skia.Paint.kButt_Cap); f2.setStrokeJoin(skia.Paint.kRound_Join); c.drawPath(sp, f2)


def hand(c, x, y, col, r=27):
    oval(c, x, y, r, r * 0.92, col, 7)


def legs(c, paso, col, shoe, sep=44, top=-130, lift_k=1.0):
    for s in (-1, 1):
        ph = 0.0 if paso is None else math.sin(paso + (0 if s > 0 else math.pi))
        sw = ph * 20; lift = max(0.0, ph) * 16 * lift_k
        x = s * sep
        limb(c, [(x, top), (x + sw * 0.5, -40 - lift)], col, w=34)
        oval(c, x + sw * 0.5, -22 - lift, 40, 19, shoe, 7)


def body(c, col, a=1.0, top=-470, hem=-110, dark=None):
    """Torso y falda de una mujer corpulenta (ancho a)."""
    p = skia.Path()
    p.moveTo(-60, top); p.cubicTo(-120 * a, top + 4, -150 * a, top + 30, -152 * a, top + 110)
    p.cubicTo(-158 * a, top + 220, -170 * a, hem + 80, -168 * a, hem); p.lineTo(168 * a, hem)
    p.cubicTo(170 * a, hem + 80, 158 * a, top + 220, 152 * a, top + 110); p.cubicTo(150 * a, top + 30, 120 * a, top + 4, 60, top)
    p.close(); shape(c, p, col)
    if dark is not None:                                         # sombra suave de un costado (volumen)
        c.save(); c.clipPath(p, doAntiAlias=True)
        c.drawRect(skia.Rect.MakeXYWH(60 * a, top, 140 * a, hem - top + 10), IL.P(dark, 0.35)); c.restore()
        c.drawPath(p, IL.S(INK, 8))
    return p


def head_back(c, y, r, hair, skin, bun=None, cap=False):
    oval(c, -r * 0.97, y + 10, 18, 26, skin, 6); oval(c, r * 0.97, y + 10, 18, 26, skin, 6)       # orejas
    oval(c, 0, y, r, r * 1.02, hair)
    for k in range(5):                                                                             # mechones
        x = -r * 0.6 + k * r * 0.3
        p = skia.Path(); p.moveTo(x, y - r * 0.8); p.quadTo(x + 10, y, x - 4, y + r * 0.7); c.drawPath(p, IL.S(shade(hair, 0.18), 4))
    if bun:
        bx, by, br = bun
        oval(c, bx, by, br, br * 0.9, hair, 7)
        for k in (-1, 0, 1):                                                                   # mechones del chongo (sin formas de cara)
            c.drawLine(bx + k * br * 0.35 - br * 0.2, by - br * 0.6, bx + k * br * 0.35 + br * 0.2, by + br * 0.6, IL.S(shade(hair, 0.16), 4))
    if cap:                                                        # cofia de enfermera vista desde atrás
        p = skia.Path(); p.moveTo(-r * 0.62, y - r * 0.78); p.lineTo(-r * 0.5, y - r * 1.12); p.lineTo(r * 0.5, y - r * 1.12)
        p.lineTo(r * 0.62, y - r * 0.78); p.quadTo(0, y - r * 0.92, -r * 0.62, y - r * 0.78); p.close(); shape(c, p, 0xFFF4F2EC, 7)
        c.drawLine(-r * 0.46, y - r * 1.0, r * 0.46, y - r * 1.0, IL.S(0xFFC8C8C4, 4))


def head_front_shadow(c, y, r, hair, skin, cap=False, k=0.93):
    """De frente con el rostro en sombra total: sin ojos, nariz ni boca (rostro desconocido)."""
    oval(c, -r * 0.97, y + 10, 18, 26, shade(skin, -0.55), 6); oval(c, r * 0.97, y + 10, 18, 26, shade(skin, -0.55), 6)
    face = skia.Path(); face.addOval(skia.Rect.MakeXYWH(-r, y - r * 1.02, r * 2, r * 2.04))
    c.drawPath(face, IL.P(skin))
    c.save(); c.clipPath(face, doAntiAlias=True)
    sh = skia.Paint(AntiAlias=True)
    sh.setShader(skia.GradientShader.MakeLinear([(0, y - r * 0.4), (0, y + r)], [shade(0xFF1A1218, 0.0), 0xFF120C10]))
    sh.setAlphaf(k); c.drawRect(skia.Rect.MakeXYWH(-r, y - r, r * 2, r * 2.1), sh)
    c.restore()
    c.drawPath(face, IL.S(INK, 8))
    # cabello: casquete con raya al medio que cae a los lados hasta las orejas
    p = skia.Path(); p.moveTo(-r * 1.04, y + r * 0.2); p.cubicTo(-r * 1.1, y - r * 1.2, r * 1.1, y - r * 1.2, r * 1.04, y + r * 0.2)
    p.cubicTo(r * 0.9, y - r * 0.3, r * 0.4, y - r * 0.62, 0, y - r * 0.6); p.cubicTo(-r * 0.4, y - r * 0.62, -r * 0.9, y - r * 0.3, -r * 1.04, y + r * 0.2)
    p.close(); shape(c, p, hair, 7)
    if cap:
        q = skia.Path(); q.moveTo(-r * 0.7, y - r * 0.72); q.lineTo(-r * 0.56, y - r * 1.16); q.lineTo(r * 0.56, y - r * 1.16); q.lineTo(r * 0.7, y - r * 0.72)
        q.quadTo(0, y - r * 0.84, -r * 0.7, y - r * 0.72); q.close(); shape(c, q, 0xFFF4F2EC, 7)
        c.drawLine(-r * 0.6, y - r * 0.98, r * 0.6, y - r * 0.98, IL.S(0xFF4A6A9A, 8))          # franja de la cofia


ENF = 0xFFE2E0DA           # uniforme blanco
ENF_SH = 0xFFB8B8BC
PELO = 0xFF2A1C16
PIEL_F = PIEL[2]


def enfermera(c, t, vista="espalda", paso=None, brazo=None, cap=True, chaleco=None, prop=None):
    """vista 'espalda' | 'frente' (rostro en sombra). brazo: 'toca' | 'credencial' | 'tabla' | None. chaleco: color del chaleco."""
    c.save(); c.translate(CW / 2, FOOT)
    bob = 0 if paso is None else abs(math.sin(paso)) * -6
    ropa = ENF if chaleco is None else 0xFFD6CCB4
    legs(c, paso, 0xFFE6E2DA if chaleco is None else 0xFF2E2A30, 0xFFDAD6CE if chaleco is None else 0xFF1E1A1C)
    c.translate(0, bob)
    sw = 0 if paso is None else math.sin(paso) * 14
    # brazos detrás del cuerpo (de frente, el izquierdo cuelga)
    sh_y = -430
    if vista == "espalda":
        body(c, ropa, 1.0, dark=ENF_SH)
        c.drawLine(0, -440, 0, -130, IL.S(shade(ropa, -0.18), 4))                                  # costura
        if chaleco is None:
            c.drawLine(-150, -300, 150, -300, IL.S(shade(ropa, -0.12), 10))                         # cinto del uniforme
        if brazo == "toca":
            k = t * 9.0; knock = max(0.0, math.sin(k)) * 16 if (t % 1.1) < 0.75 else 0
            limb(c, [(-128, sh_y), (-150 - sw, -290), (-140 - sw, -175)], PIEL_F, sleeve=ropa, sleeve_to=0.32)
            hand(c, -140 - sw, -165, PIEL_F)
            limb(c, [(128, sh_y), (176, -560), (134 - knock * 0.3, -650 - knock)], PIEL_F, sleeve=ropa, sleeve_to=0.32)
            hand(c, 132 - knock * 0.3, -662 - knock, PIEL_F)
        elif brazo == "atras":                                           # manos juntas a la espalda (detenida, sin violencia)
            limb(c, [(-128, sh_y), (-150, -320), (-40, -250)], PIEL_F, sleeve=ropa, sleeve_to=0.32)
            limb(c, [(128, sh_y), (150, -320), (40, -250)], PIEL_F, sleeve=ropa, sleeve_to=0.32)
            hand(c, -24, -246, PIEL_F); hand(c, 24, -246, PIEL_F)
        else:
            for s in (-1, 1):
                limb(c, [(s * 128, sh_y), (s * (150 + sw * s * 0.6), -290), (s * 140 + sw * s, -175)], PIEL_F, sleeve=ropa, sleeve_to=0.32)
                hand(c, s * 140 + sw * s, -165, PIEL_F)
        if chaleco is not None:
            p = skia.Path(); p.moveTo(-60, -470); p.cubicTo(-120, -466, -146, -440, -148, -360); p.lineTo(-156, -220); p.lineTo(156, -220)
            p.lineTo(148, -360); p.cubicTo(146, -440, 120, -466, 60, -470); p.close(); shape(c, p, chaleco)
        head_back(c, -600, 118, PELO, PIEL_F, bun=(0, -520, 50), cap=cap)
    else:
        body(c, ropa, 1.0, dark=ENF_SH)
        if chaleco is None:
            v = skia.Path(); v.moveTo(-60, -468); v.lineTo(0, -400); v.lineTo(60, -468); c.drawPath(v, IL.S(INK, 6))       # cuello en V
            for yb in (-380, -320, -260, -200):
                oval(c, 0, yb, 8, 8, 0xFFD8D8DC, 4)
            c.drawLine(-150, -300, 150, -300, IL.S(shade(ropa, -0.12), 10))
        else:
            p = skia.Path(); p.moveTo(-60, -470); p.lineTo(-10, -380); p.lineTo(-14, -220); p.lineTo(-156, -220); p.lineTo(-148, -360)
            p.cubicTo(-146, -440, -120, -466, -60, -470); p.close(); shape(c, p, chaleco)
            p2 = skia.Path(); p2.moveTo(60, -470); p2.lineTo(10, -380); p2.lineTo(14, -220); p2.lineTo(156, -220); p2.lineTo(148, -360)
            p2.cubicTo(146, -440, 120, -466, 60, -470); p2.close(); shape(c, p2, chaleco)
            for s in (-1, 1):
                c.drawRect(skia.Rect.MakeXYWH(s * 90 - 30, -300, 60, 46), IL.S(INK, 5))                  # bolsillos
                c.drawLine(s * 150, -250, s * 20, -250, IL.S(0xFFC8C8B0, 8))                            # franja clara
        sw2 = math.sin(t * 2.0) * 3
        if brazo == "credencial":                                     # muestra una credencial genérica (sin texto)
            limb(c, [(-128, sh_y), (-150, -290), (-140, -175)], PIEL_F, sleeve=ropa if chaleco is None else 0xFFD6CCB4, sleeve_to=0.32 if chaleco is None else 0.9)
            hand(c, -140, -165, PIEL_F)
            limb(c, [(128, sh_y), (190, -300), (70 + sw2, -330)], PIEL_F, sleeve=ropa, sleeve_to=0.32)
            c.save(); c.translate(56 + sw2, -400); c.rotate(-6)
            card = skia.Rect.MakeXYWH(-62, -80, 124, 160)
            c.drawRoundRect(card, 10, 10, IL.P(0xFFF6F4EE)); c.drawRoundRect(card, 10, 10, IL.S(INK, 6))
            c.drawRect(skia.Rect.MakeXYWH(-56, -74, 112, 30), IL.P(0xFF3A6AA8))
            c.drawRect(skia.Rect.MakeXYWH(-44, -32, 46, 56), IL.P(0xFFB8BCC4)); c.drawRect(skia.Rect.MakeXYWH(-44, -32, 46, 56), IL.S(INK, 3))
            for k in range(3):
                c.drawLine(12, -22 + k * 18, 48, -22 + k * 18, IL.S(0xFF6A6E78, 5))
            c.drawLine(-44, 46, 48, 46, IL.S(0xFF6A6E78, 5)); c.drawLine(-44, 60, 20, 60, IL.S(0xFF6A6E78, 5))
            c.restore()
            hand(c, 70 + sw2, -322, PIEL_F)
        elif brazo == "tabla":                                        # tabla con hojas contra el pecho
            mg = 0xFFD6CCB4
            limb(c, [(128, sh_y), (162, -300), (60, -280)], PIEL_F, sleeve=mg, sleeve_to=0.85)
            c.save(); c.translate(40, -330); c.rotate(-8)
            c.drawRoundRect(skia.Rect.MakeXYWH(-70, -95, 140, 190), 8, 8, IL.P(0xFF8A5A30)); c.drawRoundRect(skia.Rect.MakeXYWH(-70, -95, 140, 190), 8, 8, IL.S(INK, 6))
            c.drawRect(skia.Rect.MakeXYWH(-58, -78, 116, 164), IL.P(0xFFF2F0E8))
            for k in range(6):
                c.drawLine(-46, -50 + k * 22, 44, -50 + k * 22, IL.S(0xFF8A8E98, 4))
            c.drawRoundRect(skia.Rect.MakeXYWH(-28, -104, 56, 22), 5, 5, IL.P(0xFF9A9EA8)); c.restore()
            hand(c, 60, -280, PIEL_F)
            limb(c, [(-128, sh_y), (-150, -290), (-140, -175)], PIEL_F, sleeve=mg, sleeve_to=0.9)
            hand(c, -140, -165, PIEL_F)
        else:
            for s in (-1, 1):
                limb(c, [(s * 128, sh_y), (s * 150, -300), (s * 60, -250)], PIEL_F, sleeve=ropa, sleeve_to=0.32)
            hand(c, -48, -248, PIEL_F); hand(c, 48, -248, PIEL_F)
        head_front_shadow(c, -600, 118, PELO, PIEL_F, cap=cap)
    c.restore()


def viejita(c, t, regar=False, sentada=False):
    """Señora mayor de espaldas: cabello cano con chongo, suéter de lana; regando sus plantas."""
    CAN = 0xFF5A6A88; FALDA = 0xFF6A5A4A; CANAS = 0xFFC4C0BA; PV = PIEL[0]
    c.save(); c.translate(CW / 2 - (120 if regar else 0), FOOT)
    legs(c, None, 0xFFC8A890, 0xFF5A4A40, sep=34, top=-150)
    sk = skia.Path(); sk.moveTo(-112, -330); sk.lineTo(112, -330); sk.lineTo(124, -120); sk.lineTo(-124, -120); sk.close(); shape(c, sk, FALDA)
    p = body(c, CAN, 0.74, top=-500, hem=-300, dark=0xFF2A3044)
    for k in range(4):
        c.drawLine(-100 + k * 66, -470, -104 + k * 68, -310, IL.S(shade(CAN, -0.15), 3))                        # tejido del suéter
    if regar:
        tl = t * 1.6
        limb(c, [(-92, -470), (-112, -360), (-98, -260)], PV, sleeve=CAN, sleeve_to=0.85); hand(c, -98, -250, PV)
        limb(c, [(92, -470), (170, -420), (236, -432)], PV, sleeve=CAN, sleeve_to=0.8)
        c.save(); c.translate(250, -440); c.rotate(14 + math.sin(tl) * 3)                                      # regadera de plástico
        rg = skia.Path(); rg.moveTo(-40, -50); rg.lineTo(42, -50); rg.lineTo(52, 50); rg.lineTo(-48, 50); rg.close(); shape(c, rg, 0xFF3A8A5A, 6)
        c.drawLine(40, 20, 118, -24, IL.S(INK, 18)); c.drawLine(40, 20, 118, -24, IL.S(0xFF3A8A5A, 10))
        c.drawArc(skia.Rect.MakeXYWH(-34, -92, 68, 70), 180, 180, False, IL.S(INK, 9))
        c.restore()
        for k in range(7):                                                                                     # chorrito de agua
            ph = (t * 2.4 + k / 7) % 1.0
            x = 250 + 122 + ph * 26; y = -432 + ph * ph * 220
            c.drawLine(x, y, x + 4, y + 18, IL.S(0xCCBEE4F4, 5))
        hand(c, 236, -432, PV)
    else:
        for s in (-1, 1):
            limb(c, [(s * 92, -470), (s * 112, -360), (s * 98, -260)], PV, sleeve=CAN, sleeve_to=0.85); hand(c, s * 98, -250, PV)
    head_back(c, -610, 104, CANAS, PV, bun=(0, -680, 40))
    c.restore()


def luchadora(c, t, paso=None, brazos_arriba=0.0):
    """De espaldas, corpulenta: capa negra con ribete plateado, botas, máscara rosa con agujetas y flamas negras."""
    ROSA = 0xFFE8489A; NEGRO = 0xFF15131A; PLATA = 0xFFB8BCC8; PL = PIEL[2]
    c.save(); c.translate(CW / 2, FOOT)
    legs(c, paso, NEGRO, NEGRO, sep=48)
    for s in (-1, 1):                                                         # agujetas plateadas de las botas
        c.drawLine(s * 48 - 10, -110, s * 48 + 10, -70, IL.S(PLATA, 4))
    bob = 0 if paso is None else abs(math.sin(paso)) * -6
    c.translate(0, bob)
    k = brazos_arriba
    if k > 0:                                                                 # brazos en alto (saluda al público)
        for s in (-1, 1):
            ex, ey = s * (170 + 40 * k), -480 - 150 * k
            hx, hy = s * (180 + 60 * k), -520 - 300 * k
            limb(c, [(s * 120, -440), (ex, ey), (hx, hy)], PL)
            c.drawLine(ex + (hx - ex) * 0.75, ey + (hy - ey) * 0.75, ex + (hx - ex) * 0.92, ey + (hy - ey) * 0.92, IL.S(NEGRO, 52))   # muñequera
            hand(c, hx, hy - 10, PL)
    cape = skia.Path()
    w = 1.0 if paso is None else 1.0 + math.sin(paso * 0.5) * 0.02
    cape.moveTo(-70, -490); cape.cubicTo(-150, -480, -175, -430, -178 * w, -360); cape.cubicTo(-196 * w, -250, -210 * w, -140, -206 * w, -70)
    cape.lineTo(206 * w, -70); cape.cubicTo(210 * w, -140, 196 * w, -250, 178 * w, -360); cape.cubicTo(175, -430, 150, -480, 70, -490); cape.close()
    shape(c, cape, NEGRO)
    c.save(); c.clipPath(cape, doAntiAlias=True)
    for x in (-110, -40, 40, 110):                                           # pliegues
        c.drawLine(x * 0.6, -470, x, -70, IL.S(0xFF2A2834, 6))
    c.restore()
    trim = skia.Path(); trim.moveTo(-206 * w, -84); trim.lineTo(206 * w, -84); c.drawPath(trim, IL.S(PLATA, 12))
    c.drawPath(cape, IL.S(INK, 8))
    # cabeza con máscara (de espaldas): rosa, agujetas negras al centro y flamas negras a los lados
    y, r = -600, 116
    oval(c, 0, y, r, r * 1.02, ROSA)
    m = skia.Path(); m.addOval(skia.Rect.MakeXYWH(-r, y - r * 1.02, r * 2, r * 2.04))
    c.save(); c.clipPath(m, doAntiAlias=True)
    for s in (-1, 1):
        f = skia.Path(); f.moveTo(s * r * 1.05, y + r * 0.6)
        f.cubicTo(s * r * 0.55, y + r * 0.3, s * r * 0.75, y - r * 0.1, s * r * 0.42, y - r * 0.55)
        f.cubicTo(s * r * 0.62, y - r * 0.25, s * r * 0.7, y - r * 0.4, s * r * 0.66, y - r * 0.85)
        f.cubicTo(s * r * 0.9, y - r * 0.5, s * r * 1.0, y - r * 0.2, s * r * 1.05, y - r * 0.1); f.close()
        c.drawPath(f, IL.P(NEGRO))
    c.drawRect(skia.Rect.MakeXYWH(-16, y - r * 1.05, 32, r * 2.1), IL.P(NEGRO))                       # franja central
    c.drawRect(skia.Rect.MakeXYWH(-r, y + r * 0.74, r * 2, r * 0.4), IL.P(NEGRO))                     # borde del cuello
    c.restore()
    for k2 in range(6):                                                                                 # agujetas cruzadas
        yy = y - r * 0.55 + k2 * r * 0.22
        c.drawLine(-26, yy, 26, yy + r * 0.13, IL.S(ROSA, 5)); c.drawLine(26, yy, -26, yy + r * 0.13, IL.S(ROSA, 5))
    c.drawPath(m, IL.S(INK, 8))
    c.restore()


def enf_toca(c, t):
    enfermera(c, t, "espalda", brazo="toca")


def enf_sale(c, t):
    enfermera(c, t, "espalda", paso=(t - 41.8) * 7.0)


def enf_detenida(c, t):
    enfermera(c, t, "espalda", brazo="atras")


def enf_puerta(c, t):
    enfermera(c, t, "frente")


def enf_credencial(c, t):
    enfermera(c, t, "frente", brazo="credencial")


def trabajadora(c, t):
    enfermera(c, t, "frente", brazo="tabla", cap=False, chaleco=0xFF5E6248)


def viejita_riega(c, t):
    viejita(c, t, regar=True)


def viejita_quieta(c, t):
    viejita(c, t)


def luch_camina(c, t):
    luchadora(c, t, paso=(t - 48.36) * 6.0)


def luch_ring(c, t):
    k = min(1.0, max(0.0, (t - 50.2) / 0.6))
    luchadora(c, t, brazos_arriba=k * k * (3 - 2 * k))


FIGS = {
    "enf_toca": (0.0, 2.3, enf_toca),
    "enf_puerta": (19.36, 1 / FPS, enf_puerta),
    "enf_credencial": (21.42, 1.75, enf_credencial),
    "trabajadora": (23.16, 2.25, trabajadora),
    "enf_sentada": (25.4, 1 / FPS, enf_puerta),
    "enf_sale": (41.8, 1.55, enf_sale),
    "enf_detenida": (44.82, 1 / FPS, enf_detenida),
    "viejita_riega": (10.48, 2.1, viejita_riega),
    "viejita_sentada": (25.4, 1 / FPS, viejita_quieta),
    "luch_camina": (48.36, 1.6, luch_camina),
    "luch_ring": (49.9, 1.65, luch_ring),
}


def gen_fig(name):
    t0, dur, fn = FIGS[name]
    d = os.path.join(OUT, name); os.makedirs(d, exist_ok=True)
    i0, n = int(round(t0 * FPS)), max(1, int(round(dur * FPS)))
    top = 10 ** 6
    for i in range(i0, i0 + n):
        s = skia.Surface(CW, CH); c = s.getCanvas(); c.clear(0)
        fn(c, i / FPS)
        img = s.makeImageSnapshot()
        if i == i0:
            ys = np.where(img.toarray()[:, :, 3] > 10)[0]
            top = int(ys.min()) if len(ys) else 0
        img.save(os.path.join(d, f"{i:04d}.png"), skia.kPNG)
    json.dump(dict(w=CW, h=CH, foot=FOOT, top=top, n=n, i0=i0, fps=FPS), open(os.path.join(d, "meta.json"), "w"))
    print(d, n, "sprites; altura px", FOOT - top)


if __name__ == "__main__":
    names = sys.argv[1:] or list(CHARS) + list(FIGS)
    for nm in names:
        (gen_char if nm in CHARS else gen_fig)(nm)
