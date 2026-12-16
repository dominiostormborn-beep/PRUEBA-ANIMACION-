"""La Mataviejitas (Ciudad de México, 1998–2006) — estilo 3D oficial del canal (docs/ESTILO_3D.md).
Caso real: víctimas siempre de espaldas o fuera de cuadro; nada gráfico.

Los escenarios son three.js (projects/mataviejitas3d/sets/*.html) renderizados cuadro a cuadro por render3d.py según
plan.json; aquí se montan sobre la narración con subtítulos, rótulos, grano y efectos de sonido.

  python3 projects/mataviejitas3d/plan.py                      # tomas ancladas a la narración -> plan.json
  python3 projects/mataviejitas3d/render3d.py [--t0 0 --t1 8]  # cuadros 3D
  python3 projects/mataviejitas3d/storyboard.py [--preview 8]  # montaje -> final.mp4 (o prueba_8s.mp4)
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
ROJO = 0xFFE8382A
BLANCO = 0xFFF6F1E6
CX = 0.44                       # centro horizontal de la zona segura (15 % derecho libre)
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

PALABRAS = ["hombre", "enfermera", "luchadora", "solas", "confiaban", "té", "nadie", "decenas", "2006", "inquilino",
            "diecisiete", "cuarenta"]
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
                         color=BLANCO, max_words=1, max_chars=40, keywords={**{k: AMARILLO for k in PALABRAS}, "desvivió": ROJO},
                         phrases=[("dama del silencio", AMARILLO)]))
v.mix_opts = dict(sfx_db=True, amb_db=-31.0, default_db=-28.0, max_db=-18.0)
v.default_fx = dict(grain=0.08, vignette=0.36)          # grano suave de video de los 2000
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


def ticks(s, every=1.0, until=None, db=-29):
    """Tic-tac del reloj de pared dentro de la toma (hasta 'until' en tiempo global)."""
    k = 0.0
    while s.start + k < min(s.end, until or 1e9):
        s.sfx(k, "tick", db); k += every


def count_text(s, t0, t1, n0, n1, fmt, y=0.24, size=150, col=AMARILLO, dur=0.8):
    """Contador grande que sube de n0 a n1 y queda fijo (ej. +700 AÑOS)."""
    def fn(c, tl, u):
        k = min(1.0, max(0.0, (tl - t0) / dur)); k = k * k * (3 - 2 * k)
        txt = fmt.format(int(round(n0 + (n1 - n0) * k)))
        f = skia.Font(typeface(FONT_ANTON), size)
        w = f.measureText(txt); x = W * CX - w / 2
        st = skia.Paint(AntiAlias=True, Color=0xFF000000, Style=skia.Paint.kStroke_Style, StrokeWidth=size * 0.16, StrokeJoin=skia.Paint.kRound_Join)
        c.drawString(txt, x, H * y, f, st); c.drawString(txt, x, H * y, f, paint(col))
    s.overlay(t0, t1, fn, space="top")


# 1. GANCHO ------------------------------------------------------------------------------------------
s = S["m01"]                                                     # la enfermera toca la puerta
big_text(s, 0.0, s.dur, ["MÁS DE 10", "MUJERES"], y=0.2, size=150, cols=[BLANCO, AMARILLO])
s.ambient = "room"
s.sfx(0.0, "knock", -22); s.sfx(1.15, "knock", -24)
s.sfx(0.0, "trafico", -33)
v.SUB_Y.append((s.start, s.end, 0.5))
s = S["m02"]                                                     # patrulla de noche
s.ambient = "city"
s.sfx(0.0, "sirena", -27); s.sfx(0.0, "whoosh", -30)
v.SUB_Y.append((s.start, s.end, 0.36))
s = S["m03"]                                                     # el retrato hablado
s.ambient = "hum"
s.sfx(0.0, "papel", -27); s.sfx(0.05, "whoosh", -30)
v.SUB_Y.append((s.start, s.end, 0.74))
s = S["m04"]                                                     # corte duro: la máscara
big_text(s, 0.0, s.dur, ["ERA UNA", "LUCHADORA"], y=0.18, size=140, cols=[BLANCO, AMARILLO])
s.sfx(0.0, "golpe_grave", -18); s.sfx(0.0, "subboom", -22); s.sfx(0.25, "campana_ring", -28)
s.ambient = "arena_publico"
v.SUB_Y.append((s.start, s.end, 0.74))
# 2. CDMX 1998 ---------------------------------------------------------------------------------------
s = S["m05"]
big_text(s, 0.0, s.dur, ["CIUDAD DE MÉXICO", "1998"], y=0.2, size=112, cols=[BLANCO, AMARILLO])
s.ambient = "trafico"; s.sfx(0.0, "whoosh", -28)
S["m06"].ambient = "trafico"; S["m06"].sfx(0.0, "whoosh", -30)
s = S["m07"]                                                     # la señora riega sus plantas
s.ambient = "city"; s.sfx(0.2, "water_slow", -30)
v.SUB_Y.append((s.start, s.end, 0.3))
s = S["m08"]                                                     # sala vacía
s.ambient = "tension_fria"; ticks(s, 1.0, db=-29)
s = S["m09"]                                                     # cinta policial
s.ambient = "tension_fria"; s.sfx(0.1, "golpe_grave", -24); s.sfx(0.3, "creak", -31)
# 3. SIN PUERTAS FORZADAS ----------------------------------------------------------------------------
s = S["m10"]
big_text(s, 0.0, s.dur, ["SIN PUERTAS", "FORZADAS"], y=0.2, size=130, cols=[BLANCO, AMARILLO])
s.ambient = "tension_fria"; s.sfx(0.15, "click", -26)
S["m11"].ambient = "room"; S["m11"].sfx(0.0, "knock", -27); S["m11"].sfx(0.9, "metal", -27); S["m11"].sfx(1.35, "click", -28)
s = S["m12"]
s.ambient = "room"; s.sfx(0.0, "creak", -25)
v.SUB_Y.append((s.start, s.end, 0.76))
# 4. LA ENFERMERA ------------------------------------------------------------------------------------
s = S["m13"]
s.ambient = "room"; s.sfx(0.25, "ropa", -29)
v.SUB_Y.append((s.start, s.end, 0.28))
s = S["m14"]
s.ambient = "room"; s.sfx(0.1, "papel", -28)
v.SUB_Y.append((s.start, s.end, 0.28))
s = S["m15"]
s.ambient = "room"; ticks(s, 1.0); s.sfx(0.5, "porcelana", -27)
v.SUB_Y.append((s.start, s.end, 0.3))
s = S["m16"]                                                     # dos tazas
s.ambient = "room"; ticks(s, 1.0); s.sfx(0.25, "porcelana", -25); s.sfx(0.9, "porcelana", -28)
s = S["m17"]                                                     # una taza sola; el reloj se detiene
s.ambient = "tension_fria"; ticks(s, 1.0, until=29.9)
s.sfx(30.05 - s.start, "golpe_grave", -21); s.sfx(30.05 - s.start, "subboom", -25)
# 5. LOS AÑOS ----------------------------------------------------------------------------------------
s = S["m18"]
s.ambient = "hum"; s.sfx(0.0, "whoosh", -29)
for k in range(8):
    s.sfx(0.35 + k * 0.2, "click", -31)
s = S["m19"]                                                     # el calendario pasa de 1998 a 2005
s.ambient = "hum"
for k in range(7):
    s.sfx(0.06 + k * (s.dur / 8.4), "papel", -29)
s = S["m20"]
s.ambient = "city"; s.sfx(0.0, "sirena", -27)
# 6. ENERO 2006 --------------------------------------------------------------------------------------
s = S["m21"]
big_text(s, 0.0, s.dur, ["ENERO 2006"], y=0.2, size=150, cols=[AMARILLO])
s.ambient = "trafico"; s.sfx(0.0, "golpe_grave", -22)
s = S["m22"]
s.ambient = "tension_fria"; s.sfx(0.2, "creak", -28); s.sfx(0.0, "neon", -31)
s = S["m23"]
s.ambient = "room"; s.sfx(0.0, "footsteps", -27)
v.SUB_Y.append((s.start, s.end, 0.3))
s = S["m24"]
s.ambient = "tension_fria"; s.sfx(0.0, "footsteps", -31); s.sfx(1.1, "creak", -31)
v.SUB_Y.append((s.start, s.end, 0.3))
s = S["m25"]
s.ambient = "room"
for k in range(3):
    s.sfx(0.15 + k * 0.16, "click", -28)
v.SUB_Y.append((s.start, s.end, 0.74))
s = S["m26"]
s.ambient = "trafico"; s.sfx(0.0, "sirena", -24); s.sfx(0.4, "motor", -29)
v.SUB_Y.append((s.start, s.end, 0.3))
# 7. LA DAMA DEL SILENCIO ----------------------------------------------------------------------------
s = S["m27"]
s.ambient = "arena_publico"; s.sfx(0.1, "campana_ring", -26)
S["m28"].ambient = "arena_publico"; S["m28"].sfx(0.0, "footsteps", -30)
v.SUB_Y.append((S["m28"].start, S["m28"].end, 0.3))
S["m29"].ambient = "arena_publico"; S["m29"].sfx(0.2, "riser", -28)
v.SUB_Y.append((S["m29"].start, S["m29"].end, 0.74))
s = S["m30"]
s.ambient = "tension_fria"; s.sfx(0.0, "whoosh", -29)
v.SUB_Y.append((s.start, s.end, 0.76))
s = S["m31"]                                                     # la máscara cae a la lona
big_text(s, 0.0, s.dur, ["LA DAMA", "DEL SILENCIO"], y=0.18, size=140, cols=[BLANCO, AMARILLO])
s.ambient = "drone"; s.sfx(0.0, "whoosh", -28)
s.sfx(0.42 * s.dur, "thud", -20); s.sfx(0.42 * s.dur, "golpe_grave", -18)
v.SUB_Y.append((s.start, s.end, 0.5))
# 8. LA SENTENCIA ------------------------------------------------------------------------------------
s = S["m32"]
count_text(s, 0.0, s.dur, 17, 17, "{} CASOS", dur=0.01)
s.ambient = "room"; s.sfx(0.35, "mazo", -18)
s = S["m33"]
count_text(s, 0.0, s.dur, 0, 700, "+{} AÑOS", dur=1.0)
s.ambient = "room"; s.sfx(1.05, "mazo", -20)
s = S["m34"]
s.ambient = "drone"; s.sfx(0.5, "metal", -22)
s = S["m35"]
big_text(s, 1.15, s.dur, ["¿MÁS DE 40?"], y=0.2, size=150, cols=[AMARILLO])
s.ambient = "tension_fria"
for k in range(10):
    s.sfx(0.1 + k * 0.12, "click", -31)
s.sfx(1.15, "golpe_grave", -20)
# 9. CIERRE ------------------------------------------------------------------------------------------
s = S["m36"]
big_text(s, 0.0, s.dur, ["¿CONOCÍAS ESTA", "HISTORIA?"], y=0.2, size=120, cols=[BLANCO, AMARILLO])
s.ambient = "drone"
s.sfx(64.95 - s.start, "linterna_off", -22); s.sfx(65.0 - s.start, "golpe_grave", -18); s.sfx(65.0 - s.start, "subboom", -22)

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
