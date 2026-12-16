"""Personajes 2D de Jack el Destripador 3D (billboards). Genera projects/jack3d/sprites/<nombre>/NNNN.png + meta.json.

  python3 projects/jack3d/sprites_gen.py [nombre ...]

- Personajes con cara (farolero, policía, gente de la calle, empleado, detectives, científicos): engine/character.py
  vía engine3d/sprites.py.
- La figura de sombrero de copa y capa: siempre silueta a contraluz, sin rostro.
- Víctimas reales: nunca aparecen (callejones vacíos).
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
INK = 0xFF07080C

# ------------------------------------------------------------------ personajes del motor 2D
def _p(name, extra=None, prop=None, fade=0.18):
    d = {"name": name, "fade": fade, "extra": extra or {}}
    if prop:
        d["prop"] = prop
    return d


FAROLERO = dict(color=PIEL[1], hat="gorra:3A3428", hair="corto_h:#3A2A1A", body_color=0xFF4A3A2A, legs_color=0xFF2A2420,
                garment="abrigo:4A3A28", mustache=True, seed=12)
BOBBY = dict(color=PIEL[0], hat="bobby", hair="corto_h:#2A1A10", body_color=0xFF1A2236, legs_color=0xFF14161E,
             garment="abrigo:1A2236", mustache=True, seed=21)
BATA = "abrigo:E8ECEC"
CHARS = {
    # j06 el farolero enciende el farol (mira hacia arriba, a la derecha)
    "farolero_a": (8.85, 2.6, FAROLERO,
                   [[8.85, 11.45, "pose", _p("hold_up", {"look_x": 0.6, "look_y": -0.9, "mouth": "flat", "brow": 0.2}, "pertiga")]], 1),
    # j25 al amanecer apaga los faroles
    "farolero_b": (42.25, 1.9, FAROLERO,
                   [[42.25, 44.15, "pose", _p("hold_up", {"look_x": 0.6, "look_y": -0.9, "mouth": "flat", "lid": 0.3}, "pertiga_off")]], 1),
    # j12 policía victoriano corriendo con su linterna (con rostro)
    "policia": (18.95, 2.3, BOBBY,
                [[18.95, 21.25, "pose", _p("neutral", {"brow": 0.8, "brow_tilt": 0.7, "mouth": "o", "mouth_open": 0.5, "look_x": 0.8}, "farol_mano")],
                 [18.95, 21.25, "run", {}]], 1),
    # j13 multitud con periódicos
    "vecino1": (21.15, 1.75, dict(color=PIEL[1], hat="bombin", hair="corto_h:#2A1A10", body_color=0xFF3A3430, legs_color=0xFF24201C,
                                  garment="abrigo:3A3430", neckwear="corbata:negro", mustache=True, seed=31),
                [[21.15, 22.9, "pose", _p("hold", {"look_x": 0.5, "look_y": 0.7, "brow": 0.8, "brow_tilt": 0.8, "mouth": "o"}, "periodico")]], 1),
    "vecina1": (21.15, 1.75, dict(color=PIEL[0], hat="panuelo:5A4A3A", body_color=0xFF5A4A58, legs_color=0xFF3A3038,
                                  garment="vestido:5A4A58/B8B0A0", seed=32),
                [[21.15, 22.9, "pose", _p("scared", {"look_x": -0.6, "look_y": 0.3})]], -1),
    "vecino2": (21.15, 1.75, dict(color=PIEL[2], hat="gorra:4A4036", hair="corto_h:#1A1410", body_color=0xFF4A4A3A, legs_color=0xFF2A2A24, seed=33),
                [[21.15, 22.9, "pose", _p("hold", {"look_x": 0.6, "look_y": 0.6, "brow": 0.6, "brow_tilt": 0.9, "mouth": "flat"}, "periodico")]], 1),
    "vecina2": (21.15, 1.75, dict(color=PIEL[1], hair="moño:#3A2414", body_color=0xFF3A4A5A, legs_color=0xFF2A3038,
                                  garment="vestido:3A4A5A", neckwear="bufanda:negro", seed=34),
                [[21.15, 22.9, "pose", _p("cubrirse", {"look_x": 0.4})]], -1),
    # j15 empleado de la agencia de noticias lee una carta
    "empleado": (24.45, 1.8, dict(color=PIEL[0], hair="corto_h:#5A3E28", glasses="redondas", body_color=0xFFE6E0D0,
                                  legs_color=0xFF2E2A28, neckwear="corbata:negro", mustache=True, seed=41),
                 [[24.45, 26.3, "pose", _p("hold", {"look_x": 0.6, "look_y": 0.7, "brow": 0.7, "brow_tilt": 0.8, "mouth": "flat"}, "periodico")]], 1),
    # j21 dos detectives frente al tablero
    "detective_a": (35.35, 2.3, dict(color=PIEL[1], hat="bombin:2A2622", hair="corto_h:#3A2A1A", body_color=0xFF4A4238, legs_color=0xFF2A2622,
                                     garment="abrigo:4A4238", mustache=True, seed=51),
                    [[35.35, 37.7, "pose", _p("point", {"look_x": 0.9, "look_y": -0.2, "mouth": "flat", "brow": 0.3, "brow_tilt": -0.3})]], 1),
    "detective_b": (35.35, 2.3, dict(color=PIEL[0], hat="bombin:1E1C1A", hair="corto_h:#6A5A4A", body_color=0xFF2E3238, legs_color=0xFF22242A,
                                     garment="abrigo:2E3238", neckwear="corbata:negro", seed=52),
                    [[35.35, 37.7, "pose", _p("think", {"look_x": 0.8, "look_y": -0.3})]], 1),
    # j28 investigadora con bata (detrás del chal)
    "investigadora": (47.55, 1.7, dict(color=PIEL[0], hair="moño:#3A2414", glasses="redondas", body_color=0xFFE8ECEC, legs_color=0xFF3A4048,
                                       garment=BATA, seed=61),
                      [[47.55, 49.3, "pose", _p("hold", {"look_x": 0.2, "look_y": 0.9, "brow": 0.4, "mouth": "flat"})]], 1),
    # j35 dos científicos comparan resultados, dudosos
    "cientifico": (60.05, 2.0, dict(color=PIEL[2], hair="corto_h:#1A1410", glasses="redondas", body_color=0xFFE8ECEC, legs_color=0xFF2E3238,
                                    garment=BATA, seed=71),
                   [[60.05, 62.1, "pose", _p("think", {"look_x": 0.8, "look_y": 0.1})]], 1),
    "cientifica": (60.05, 2.0, dict(color=PIEL[1], hair="largo:#5A3A20", body_color=0xFFE8ECEC, legs_color=0xFF3A3038,
                                    garment=BATA, seed=72),
                   [[60.05, 62.1, "pose", _p("shrug", {"look_x": -0.8})]], -1),
}


def gen_char(name):
    t0, dur, cast, actions, facing = CHARS[name]
    os.makedirs(SPEC, exist_ok=True)
    spec = dict(name=name, facing=facing, scale=1.0, cast=cast, actions=actions)
    p = os.path.join(SPEC, name + ".json")
    json.dump(spec, open(p, "w"), indent=1)
    subprocess.run([sys.executable, os.path.join(ROOT, "engine3d", "sprites.py"), os.path.join(OUT, name), "--spec", p,
                    "--fps", str(FPS), "--t0", str(t0), "--dur", str(dur)], check=True)


# ------------------------------------------------------------------ la figura: sombrero de copa y capa (silueta)
def figura(c, tl, giro=0.0, paso=None, vista="frente"):
    """giro 0..1: frente -> perfil (0.5) -> espalda (1). paso: fase de la caminata (None = quieto)."""
    th = giro * math.pi
    sx = max(0.5, abs(math.cos(th)))                 # el cuerpo se angosta de perfil
    prof = math.sin(th)                              # 1 de perfil
    sway = math.sin(tl * 1.3) * 4
    ink = IL.P(INK)
    c.save(); c.translate(CW / 2, FOOT)
    # piernas
    for s in (-1, 1):
        sw = 0.0 if paso is None else math.sin(paso + (0 if s > 0 else math.pi)) * 26
        lift = 0.0 if paso is None else max(0.0, math.sin(paso + (0 if s > 0 else math.pi))) * 14
        x = s * 34 * sx
        leg = skia.Path(); leg.moveTo(x - 20, -250); leg.lineTo(x + 20, -250); leg.lineTo(x + 16 + sw * 0.4, -22 - lift)
        leg.lineTo(x - 16 + sw * 0.4, -22 - lift); leg.close(); c.drawPath(leg, ink)
        c.drawOval(skia.Rect.MakeXYWH(x - 30 + sw * 0.4 + prof * 12, -34 - lift, 60, 32), ink)
    # abrigo largo
    coat = skia.Path()
    coat.moveTo(-118 * sx, -600); coat.cubicTo(-128 * sx, -470, -138 * sx, -330, -136 * sx + sway, -230)
    coat.lineTo(136 * sx + sway, -230); coat.cubicTo(138 * sx, -330, 128 * sx, -470, 118 * sx, -600); coat.close()
    c.drawPath(coat, ink)
    # capa corta sobre los hombros (Inverness), ondea un poco
    w = 1.0 if paso is None else 1.04
    cape = skia.Path()
    cape.moveTo(-60 * sx, -790); cape.cubicTo(-150 * sx, -760, -205 * sx * w + sway, -650, -212 * sx * w + sway, -540)
    cape.cubicTo(-120 * sx, -520, 120 * sx, -520, 212 * sx * w + sway, -540)
    cape.cubicTo(205 * sx * w + sway, -650, 150 * sx, -760, 60 * sx, -790); cape.close()
    c.drawPath(cape, ink)
    # cuello y cabeza (perfil: asoma la nariz hacia el lado del giro)
    c.drawRect(skia.Rect.MakeXYWH(-26, -830, 52, 50), ink)
    c.drawOval(skia.Rect.MakeXYWH(-50, -930, 100, 120), ink)
    if prof > 0.25:
        nose = skia.Path(); nx = 46
        nose.moveTo(nx - 6, -888); nose.lineTo(nx + 18 * prof, -862); nose.lineTo(nx - 4, -852); nose.close()
        c.drawPath(nose, ink)
    # sombrero de copa
    c.drawOval(skia.Rect.MakeXYWH(-86 * max(0.75, sx), -930, 172 * max(0.75, sx), 26), ink)
    crown = skia.Path(); crown.moveTo(-50, -918); crown.lineTo(-56, -1080); crown.lineTo(56, -1080); crown.lineTo(50, -918); crown.close()
    c.drawPath(crown, ink)
    c.drawRect(skia.Rect.MakeXYWH(-52, -946, 104, 14), IL.P(0xFF16181E))      # cinta del sombrero
    # bastón (de frente, en la mano derecha)
    if paso is None and giro < 0.3:
        c.drawLine(150 * sx, -470, 168 * sx, -8, IL.S(INK, 9))
        c.drawCircle(150 * sx, -474, 13, ink)
    c.restore()


def jack_a(c, t):
    """Gancho: quieto de frente; 2.2–2.75 s gira; después se aleja caminando."""
    k = min(1.0, max(0.0, (t - 2.2) / 0.55))
    paso = None if t < 2.6 else (t - 2.6) * 7.5
    figura(c, t, giro=k * k * (3 - 2 * k), paso=paso)


def jack_b(c, t):
    figura(c, t, giro=1.0, paso=(t - 44.0) * 7.5)


def jack_c(c, t):
    figura(c, t, giro=0.0)


def cochero(c, t):
    """Cochero sentado en el pescante (de medio cuerpo), bombín y látigo; silueta oscura."""
    ink = IL.P(0xFF101116)
    c.save(); c.translate(CW / 2, FOOT); bob = math.sin(t * 7.0) * 4
    body = skia.Path(); body.moveTo(-150, 0); body.cubicTo(-160, -180, -150, -330, -95, -380 + bob); body.lineTo(95, -380 + bob)
    body.cubicTo(150, -330, 160, -180, 150, 0); body.close(); c.drawPath(body, ink)
    c.drawOval(skia.Rect.MakeXYWH(-52, -500 + bob, 104, 125), ink)
    c.drawOval(skia.Rect.MakeXYWH(-85, -505 + bob, 170, 26), ink)
    c.drawOval(skia.Rect.MakeXYWH(-56, -575 + bob, 112, 90), ink)                  # bombín
    c.drawLine(120, -200, 260, -760, IL.S(0xFF101116, 7))                         # látigo
    c.drawLine(260, -760, 330, -690, IL.S(0xFF101116, 3))
    c.restore()


def barbero(c, t):
    """j32: joven barbero victoriano de perfil tras la ventana (silueta), limpia una navaja cerrada; sin rasgos."""
    ink = IL.P(0xFF0A0A0E)
    c.save(); c.translate(CW / 2, FOOT); bob = math.sin(t * 2.2) * 3
    # piernas y delantal largo
    for x in (-40, 30):
        c.drawRect(skia.Rect.MakeXYWH(x - 22, -330, 44, 310), ink)
        c.drawOval(skia.Rect.MakeXYWH(x - 26, -36, 70, 32), ink)
    body = skia.Path(); body.moveTo(-30, -765 + bob); body.cubicTo(-80, -760, -112, -735, -112, -660 + bob)
    body.cubicTo(-118, -520, -108, -400, -100, -300); body.lineTo(96, -300); body.cubicTo(104, -420, 110, -540, 104, -660 + bob)
    body.cubicTo(100, -735, 70, -760, 30, -765 + bob); body.close(); c.drawPath(body, ink)
    apron = skia.Path(); apron.moveTo(-70, -560); apron.lineTo(90, -560); apron.lineTo(120, -230); apron.lineTo(-90, -230); apron.close()
    c.drawPath(apron, ink)
    # cuello, cabeza de perfil (mira a la derecha), pelo corto con raya
    c.drawRect(skia.Rect.MakeXYWH(-24, -780 + bob, 48, 70), ink)
    c.drawOval(skia.Rect.MakeXYWH(-58, -905 + bob, 116, 134), ink)
    nose = skia.Path(); nose.moveTo(52, -860 + bob); nose.lineTo(76, -828 + bob); nose.lineTo(54, -818 + bob); nose.close(); c.drawPath(nose, ink)
    hair = skia.Path(); hair.moveTo(-62, -840 + bob); hair.cubicTo(-70, -930, 40, -940, 60, -880 + bob); hair.lineTo(-62, -840 + bob); c.drawPath(hair, ink)
    # brazos delante del pecho: navaja cerrada en una mano, paño en la otra
    a = math.sin(t * 3.0) * 6
    c.drawLine(70, -690 + bob, 120, -520 + a, IL.S(0xFF0A0A0E, 38))
    c.drawLine(120, -520 + a, 185, -610 + a, IL.S(0xFF0A0A0E, 32))
    c.save(); c.translate(196, -628 + a); c.rotate(25); c.drawRoundRect(skia.Rect.MakeXYWH(-9, -58, 18, 70), 8, 8, ink); c.restore()   # navaja cerrada
    c.drawLine(-60, -690 + bob, 20, -500, IL.S(0xFF0A0A0E, 38))
    c.drawLine(20, -500, 150, -560 + a, IL.S(0xFF0A0A0E, 32))
    c.drawOval(skia.Rect.MakeXYWH(130, -590 + a, 60, 40), ink)                           # mano con el paño
    c.restore()


def _sil_cuerpo(c, ink, cx=0, hombros=150, alto=520):
    body = skia.Path(); body.moveTo(cx - hombros, 0); body.cubicTo(cx - hombros, -alto * 0.6, cx - hombros * 0.8, -alto * 0.9, cx - 50, -alto)
    body.lineTo(cx + 50, -alto); body.cubicTo(cx + hombros * 0.8, -alto * 0.9, cx + hombros, -alto * 0.6, cx + hombros, 0); body.close()
    c.drawPath(body, ink)
    c.drawRect(skia.Rect.MakeXYWH(cx - 28, -alto - 50, 56, 60), ink)
    c.drawOval(skia.Rect.MakeXYWH(cx - 70, -alto - 210, 140, 170), ink)


def sil_medico(c, t):
    """Tarjeta del tablero: silueta de un médico con maletín (sin rostro)."""
    ink = IL.P(0xFF101012); c.save(); c.translate(CW / 2, FOOT)
    _sil_cuerpo(c, ink)
    c.drawOval(skia.Rect.MakeXYWH(-110, -755, 220, 30), ink)                           # ala del bombín
    c.drawOval(skia.Rect.MakeXYWH(-72, -830, 144, 110), ink)
    c.drawRoundRect(skia.Rect.MakeXYWH(120, -230, 190, 140), 24, 24, ink)                # maletín de médico
    c.drawRoundRect(skia.Rect.MakeXYWH(175, -275, 80, 60), 20, 20, IL.S(0xFF101012, 16))
    c.restore()


def sil_barbero(c, t):
    """Tarjeta del tablero: silueta de un barbero con la navaja cerrada (sin rostro)."""
    ink = IL.P(0xFF101012); c.save(); c.translate(CW / 2, FOOT)
    _sil_cuerpo(c, ink, hombros=140)
    c.drawLine(110, -380, 230, -560, IL.S(0xFF101012, 46))                              # brazo levantado
    c.save(); c.translate(236, -600); c.rotate(-20)
    c.drawRoundRect(skia.Rect.MakeXYWH(-16, -110, 32, 120), 10, 10, ink)                # navaja cerrada
    c.restore()
    c.drawRect(skia.Rect.MakeXYWH(-70, -720, 140, 26), ink)                            # pelo con raya
    c.restore()


def sil_corona(c, t):
    """Tarjeta del tablero: silueta con corona (sin rostro)."""
    ink = IL.P(0xFF101012); c.save(); c.translate(CW / 2, FOOT)
    _sil_cuerpo(c, ink, hombros=170)
    cr = skia.Path(); cr.moveTo(-80, -715); cr.lineTo(-92, -830); cr.lineTo(-46, -770); cr.lineTo(0, -850)
    cr.lineTo(46, -770); cr.lineTo(92, -830); cr.lineTo(80, -715); cr.close(); c.drawPath(cr, ink)
    c.restore()


FIGS = {
    "barbero": (53.95, 2.35, barbero),
    "sil_medico": (0.0, 1 / FPS, sil_medico),
    "sil_barbero": (0.0, 1 / FPS, sil_barbero),
    "sil_corona": (0.0, 1 / FPS, sil_corona),
    "jack_a": (0.0, 3.6, jack_a),
    "jack_b": (44.0, 2.2, jack_b),
    "jack_c": (64.2, 2.3, jack_c),
    "cochero": (7.0, 2.0, cochero),
}


def gen_fig(name):
    t0, dur, fn = FIGS[name]
    d = os.path.join(OUT, name); os.makedirs(d, exist_ok=True)
    i0, n = int(round(t0 * FPS)), max(1, int(round(dur * FPS)))
    top = 0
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
