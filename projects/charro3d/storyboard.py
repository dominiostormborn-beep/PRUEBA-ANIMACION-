"""El Charro Negro — leyenda mexicana. Estilo oficial Gomitas 3D (docs/estilo_gomitas.png).

Los escenarios son three.js (projects/charro3d/sets/*.html) renderizados cuadro a cuadro por render3d.py según plan.json;
aquí se montan sobre la narración con subtítulos de una palabra, rótulos, grano y efectos de sonido bajos.

  python3 projects/charro3d/plan.py                      # tomas ancladas a la narración -> plan.json
  python3 projects/charro3d/render3d.py [--t0 0 --t1 8]  # cuadros 3D
  python3 projects/charro3d/storyboard.py [--preview 8]  # montaje -> final.mp4 (o prueba_8s.mp4)
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
import skia  # noqa: E402
from video import Video, Cam, ClipBG, FONT_ANTON, typeface  # noqa: E402

W, H = 1080, 1920
AMARILLO = 0xFFFFD23A
ROJO = 0xFFFF3A2A
BLANCO = 0xFFF6F1E6
CX = 0.44                       # centro horizontal de la zona segura (15 % derecho libre)
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

AMARILLAS = ["oro", "noche", "dinero", "abuela", "corrió", "sí"]
ROJAS = ["negro", "nunca", "carcajada"]
plan = json.load(open(os.path.join(HERE, "plan.json")))
FPS = plan["fps"]
MK = plan["marks"]


class Video3D(Video):
    """Subtítulos centrados; en algunas tomas suben o bajan para no tapar las caras."""
    SUB_Y = []                          # [(t0, t1, y)]

    def render_frame(self, t, surface):
        self.sub_style["y"] = next((y for (a, b, y) in self.SUB_Y if a <= t < b), 0.5)
        return super().render_frame(t, surface)


v = Video3D(HERE, audio="narracion_final.mp3", lang="es", tail=1.0,
            sub_style=dict(font=FONT_ANTON, size=150, y=0.5, x=CX, maxw=0.74, upper=True, stroke=0.3,
                           color=BLANCO, max_words=1, max_chars=40,
                           keywords={**{k: AMARILLO for k in AMARILLAS}, **{k: ROJO for k in ROJAS}},
                           phrases=[("ojos rojos", ROJO)]))
v.mix_opts = dict(sfx_db=True, amb_db=-30.0, default_db=-28.0, max_db=-18.0)
v.default_fx = dict(grain=0.06, vignette=0.32)
NEUTRO = dict(sat=1.0, contrast=1.02, warm=0.0, bright=0.0)


class Frames3D(ClipBG):
    """Fondo = cuadros 3D ya renderizados (índice global del video)."""

    def __init__(self, folder, t0):
        self.folder, self.f0, self.n, self.freeze, self.offset = folder, int(round(t0 * FPS)), 10 ** 6, False, 0
        self._cache = (None, None)

    def frame(self, i):
        g = self.f0 + i
        if self._cache[0] != g:
            p = os.path.join(self.folder, f"{g:04d}.png")
            if not os.path.exists(p):
                p = os.path.join(self.folder, f"{g - 1:04d}.png")
            self._cache = (g, skia.Image.open(p))
        return self._cache[1]


def paint(col, a=1.0):
    p = skia.Paint(AntiAlias=True, Color=col)
    p.setAlphaf(max(0.0, min(1.0, a)) * ((col >> 24) & 255) / 255)
    return p


def label(s, t0, t1, txt, y=0.085, size=40):
    """Etiqueta pequeña (p. ej. LEYENDA MEXICANA), arriba a la izquierda de la zona segura."""
    def fn(c, tl, u):
        out = max(0.0, min(1.0, (t1 - tl) / 0.25))
        f = skia.Font(typeface(SANS_B), size)
        w = f.measureText(txt)
        x = W * CX - w / 2
        c.drawRoundRect(skia.Rect.MakeXYWH(x - 24, H * y - size - 12, w + 48, size + 30), 10, 10, paint(0xB0120A16, out))
        c.drawRect(skia.Rect.MakeXYWH(x - 24, H * y - size - 12, 8, size + 30), paint(ROJO, out))
        c.drawString(txt, x, H * y, f, paint(0xFFF2ECDC, out))
    s.overlay(t0, t1, fn, space="top")


def big_text(s, t0, t1, lines, y=0.30, size=118, cols=None):
    """Texto grande (Anton, borde negro; palabras clave en color)."""
    cols = cols or [BLANCO] * len(lines)

    def fn(c, tl, u):
        a = 1.0 if tl >= t0 else 0.0
        a = min(a, max(0.0, min(1.0, (t1 - tl) / 0.08)))
        if a <= 0:
            return
        f = skia.Font(typeface(FONT_ANTON), size)
        for i, (ln, col) in enumerate(zip(lines, cols)):
            w = f.measureText(ln)
            x, yy = W * CX - w / 2, H * y + i * size * 1.08
            st = skia.Paint(AntiAlias=True, Color=0xFF000000, Style=skia.Paint.kStroke_Style, StrokeWidth=size * 0.16,
                            StrokeJoin=skia.Paint.kRound_Join)
            st.setAlphaf(a)
            c.drawString(ln, x, yy, f, st)
            c.drawString(ln, x, yy, f, paint(col, a))
    s.overlay(t0, t1, fn, space="top")


def flash(s, t0, dur=0.22, col=0xFFFFF4E0, a0=0.75):
    """Destello breve para entrar o salir del recuerdo."""
    def fn(c, tl, u):
        k = 1.0 - (tl - t0) / dur
        if 0 < k <= 1:
            c.drawRect(skia.Rect.MakeWH(W, H), paint(col, a0 * k * k))
    s.overlay(t0, t0 + dur, fn, space="top")


# ------------------------------------------------------------------ tomas desde plan.json
S = {}
for sh in plan["shots"]:
    s = v.shot(sh["t0"], bg=Frames3D(os.path.join(HERE, ".r3d", sh["set"]), sh["t0"]), cam=Cam(), grade=NEUTRO, transition="cut")
    s.end = sh["t1"]
    S[sh["id"]] = s
    s.desc = sh["desc"]


def sub_y(sid, y):
    v.SUB_Y.append((S[sid].start, S[sid].end, y))


# 1. HOOK -----------------------------------------------------------------------------------------
s = S["c01"]
label(s, 0.0, S["c02"].end - s.start, "LEYENDA MEXICANA")
s.ambient = "wind"; s.sfx(0.0, "coins", -27); s.sfx(1.2, "coins", -30)
sub_y("c01", 0.62)
s = S["c02"]
s.ambient = "wind"
s.sfx(MK["terror1"] - s.start, "golpe_grave", -18); s.sfx(MK["terror1"] - s.start, "subboom", -22)
sub_y("c02", 0.68)
# 2. LA LEYENDA -----------------------------------------------------------------------------------
s = S["c03"]; s.ambient = "wind"; s.sfx(0.0, "whoosh", -29)
s = S["c04"]; s.ambient = "wind"; s.sfx(0.3, "riser", -30); s.sfx(1.4, "grillos", -30)
sub_y("c04", 0.7)
s = S["c05"]; s.ambient = "grillos"; s.sfx(0.15, "sparkle", -29); s.sfx(1.0, "coins", -31)
sub_y("c05", 0.3)
s = S["c06"]; s.ambient = "grillos"; s.sfx(MK["ojos"] - s.start - 0.05, "golpe_grave", -21); s.sfx(0.2, "respiracion", -30)
sub_y("c06", 0.72)
# 3. EL ENCUENTRO ---------------------------------------------------------------------------------
s = S["c07"]; s.ambient = "grillos"; s.sfx(0.0, "perros", -31)
for k in range(5):
    s.sfx(0.1 + k * 0.61, "step", -28)
sub_y("c07", 0.64)
s = S["c08"]; s.ambient = "grillos"; s.sfx(0.0, "step", -28); s.sfx(MK["vio"] - s.start, "stinger", -24)
sub_y("c08", 0.74)
s = S["c09"]; s.ambient = "grillos"; s.sfx(0.0, "wind", -30)
sub_y("c09", 0.7)
s = S["c10"]; s.ambient = "grillos"; s.sfx(0.6, "coins", -28)
sub_y("c10", 0.74)
# 4. EL ORO ---------------------------------------------------------------------------------------
s = S["c11"]; s.ambient = "grillos"
s.sfx(MK["oro"] - s.start, "coins", -24); s.sfx(MK["oro"] - s.start, "sparkle", -27)
s.sfx(MK["terror2"] - s.start, "golpe_grave", -18)
sub_y("c11", 0.74)
s = S["c12"]; s.ambient = "grillos"; s.sfx(0.3, "coins", -27); s.sfx(1.2, "tension", -28)
sub_y("c12", 0.3)
# 5. LA ABUELA ------------------------------------------------------------------------------------
s = S["c13"]; s.ambient = "fuego"; s.sfx(0.0, "whoosh_rev", -27); flash(s, 0.0)
sub_y("c13", 0.72)
s = S["c14"]; s.ambient = "fuego"
sub_y("c14", 0.15)
s = S["c15"]; s.ambient = "grillos"; s.sfx(0.0, "whoosh", -27); flash(s, 0.0, 0.18); s.sfx(0.2, "coins", -30)
sub_y("c15", 0.74)
# 6. LA HUIDA -------------------------------------------------------------------------------------
s = S["c16"]; s.ambient = "grillos"; s.sfx(0.0, "footsteps", -26); s.sfx(0.9, "footsteps", -26); s.sfx(0.0, "respiracion", -28)
sub_y("c16", 0.64)
s = S["c17"]; s.ambient = "wind"; s.sfx(MK["carcajada"] - s.start - 0.1, "carcajada", -24); s.sfx(0.0, "golpe_grave", -21)
sub_y("c17", 0.76)
s = S["c18"]; s.ambient = "wind"; s.sfx(0.0, "galope", -26); s.sfx(0.0, "footsteps", -27)
sub_y("c18", 0.7)
# 7. TODAVÍA --------------------------------------------------------------------------------------
s = S["c19"]; s.ambient = "wind"; s.sfx(0.0, "galope", -29)
sub_y("c19", 0.62)
s = S["c20"]; s.ambient = "grillos"; s.sfx(0.4, "perros", -31)
sub_y("c20", 0.74)
# 8. CIERRE ---------------------------------------------------------------------------------------
s = S["c21"]; s.ambient = "wind"
s.sfx(0.0, "golpe_grave", -20); s.sfx(0.2, "coins", -27)
s.sfx(MK["blackout"] - s.start, "subboom", -20)
big_text(s, MK["blackout"] - s.start, s.dur, ["¿TÚ LO", "ACEPTARÍAS?"], y=0.25, size=140, cols=[BLANCO, AMARILLO])
sub_y("c21", 0.76)

if __name__ == "__main__":
    args = sys.argv[1:]
    if "--still" in args:
        t = float(args[args.index("--still") + 1])
        print(v.still(t, os.path.join(HERE, f"still_{t:05.2f}.png")))
    elif "--preview" in args:
        sec = float(args[args.index("--preview") + 1])
        v.render(f"prueba_{int(sec)}s.mp4", preview_sec=sec, workers=4)
    else:
        v.render("final.mp4", workers=4)
        v.write_srt("final.srt")
