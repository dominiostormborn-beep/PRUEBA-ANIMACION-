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
CHARS = {}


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


FIGS = {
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
