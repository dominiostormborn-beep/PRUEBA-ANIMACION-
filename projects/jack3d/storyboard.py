"""Jack el Destripador (Londres, 1888) — estilo 3D oficial del canal (docs/ESTILO_3D.md).

Los escenarios son three.js (projects/jack3d/sets/*.html) renderizados cuadro a cuadro por render3d.py según
plan.json; aquí se montan sobre la narración con subtítulos, rótulos, grano y efectos de sonido.

  python3 projects/jack3d/plan.py                      # tomas ancladas a la narración -> plan.json
  python3 projects/jack3d/render3d.py [--t0 0 --t1 8]  # cuadros 3D
  python3 projects/jack3d/storyboard.py [--preview 8]  # montaje -> final.mp4 (o prueba_8s.mp4)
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
ROJO = 0xFFC0141A               # sólo la firma de la carta (en el escenario 3D)
BLANCO = 0xFFF6F1E6
CX = 0.44                       # centro horizontal de la zona segura (15 % derecho libre)
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

PALABRAS = ["desvivió", "nunca", "niebla", "cinco", "nadie", "carta", "jack", "infierno", "sospechosos", "desapareció", "adn",
            "kosminski", "errores", "él"]
plan = json.load(open(os.path.join(HERE, "plan.json")))
FPS = plan["fps"]

class Video3D(Video):
    """Subtítulos centrados; en algunas tomas suben o bajan para no tapar lo importante."""
    SUB_Y = []                          # [(t0, t1, y)]

    def render_frame(self, t, surface):
        self.sub_style["y"] = next((y for (a, b, y) in self.SUB_Y if a <= t < b), 0.5)
        return super().render_frame(t, surface)


v = Video3D(HERE, audio="narracion_final.mp3", lang="es", tail=1.0,
          sub_style=dict(font=FONT_ANTON, size=150, y=0.5, x=CX, maxw=0.74, upper=True, stroke=0.3,
                         color=BLANCO, max_words=1, max_chars=40, keywords={k: AMARILLO for k in PALABRAS}))
v.mix_opts = dict(sfx_db=True, amb_db=-31.0, default_db=-28.0, max_db=-18.0)
v.default_fx = dict(grain=0.10, vignette=0.38)          # grano suave de época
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


def typewriter(s, t0, t1, txt, y=0.64, size=44, cps=26, col=0xFFF2ECDC):
    """Texto de lugar/fecha tecleado (debajo del subtítulo, nunca arriba)."""
    def fn(c, tl, u):
        n = int((tl - t0) * cps)
        if n <= 0:
            return
        f = skia.Font(typeface(MONO), size)
        shown = txt[:n]
        full_w = f.measureText(txt)
        x = W * CX - full_w / 2
        out = max(0.0, min(1.0, (t1 - tl) / 0.2))
        c.drawRect(skia.Rect.MakeXYWH(x - 22, H * y - size - 14, full_w + 44, size + 34), paint(0x99000000, out))
        c.drawString(shown, x, H * y, f, paint(col, out))
        if int(tl * 3) % 2 == 0 and n < len(txt):
            c.drawRect(skia.Rect.MakeXYWH(x + f.measureText(shown) + 4, H * y - size * 0.8, size * 0.5, size * 0.9), paint(col, out))
    s.overlay(t0, t1, fn, space="top")




def big_text(s, t0, t1, lines, y=0.30, size=118, cols=None):
    """Texto grande del gancho/cierre (Anton, blanco con borde negro; palabras clave en amarillo)."""
    cols = cols or [BLANCO] * len(lines)

    def fn(c, tl, u):
        a = 1.0 if tl >= t0 else 0.0                     # entra de golpe (el frame 0 ya lo muestra)
        out = min(1.0, max(0.0, (t1 - tl) / 0.08))
        a = min(a, out)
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


def counter(s, t0, t1, n, y=0.66):
    """Contador discreto de los cinco callejones (sólo el número, pequeño, bajo el subtítulo)."""
    def fn(c, tl, u):
        a = min(1.0, (tl - t0) / 0.12) if tl > t0 else 0.0
        f = skia.Font(typeface(FONT_ANTON), 92)
        txt = str(n)
        w = f.measureText(txt)
        x = W * CX - w / 2
        c.drawRoundRect(skia.Rect.MakeXYWH(x - 26, H * y - 92, w + 52, 112), 12, 12, paint(0x99000000, a))
        c.drawString(txt, x, H * y, f, paint(AMARILLO, a))
    s.overlay(t0, t1, fn, space="top")


# ------------------------------------------------------------------ tomas desde plan.json
S = {}
for sh in plan["shots"]:
    s = v.shot(sh["t0"], bg=Frames3D(os.path.join(HERE, ".r3d", sh["set"]), sh["t0"]), cam=Cam(), grade=NEUTRO, transition="cut")
    s.end = sh["t1"]
    S[sh["id"]] = s
    s.desc = sh["desc"]
by_id = {sh["id"]: sh for sh in plan["shots"]}

# 1. GANCHO -----------------------------------------------------------------------------------------
s = S["j01"]
big_text(s, 0.0, s.dur, ["5 MUJERES"], y=0.27, size=150, cols=[AMARILLO])
s.ambient = "tension_fria"
s.sfx(0.0, "campana_iglesia", -30)
s.sfx(0.05, "step", -29)
s = S["j02"]
big_text(s, 0.0, s.dur, ["NUNCA SUPIERON", "QUIÉN FUE"], y=0.22, size=118, cols=[AMARILLO, BLANCO])
s.ambient = "tension_fria"
s.sfx(2.6 - s.start, "footsteps", -30)                         # se aleja sobre el adoquín
s.sfx(2.76 - s.start, "golpe_grave", -18)                      # golpe grave al desaparecer
s.sfx(2.76 - s.start, "subboom", -22)
v.SUB_Y.append((s.start, s.end, 0.74))                         # subtítulo sobre las piernas, no tapa el sombrero
# 2. LONDRES 1888 -------------------------------------------------------------------------------------
s = S["j03"]
big_text(s, 0.0, s.dur, ["WHITECHAPEL", "LONDRES · 1888"], y=0.25, size=104, cols=[AMARILLO, BLANCO])
s.ambient = "wind"
s.sfx(0.0, "whoosh", -28)
s.sfx(0.3, "campana_iglesia", -31)
S["j04"].ambient = "wind"
S["j04"].sfx(0.0, "whoosh", -30)
s = S["j05"]
s.ambient = "drip"
s.sfx(0.0, "cascos", -26)
s.sfx(0.0, "carreta", -29)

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
