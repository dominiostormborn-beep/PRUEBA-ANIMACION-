"""El Asesino del Zodiaco — versión 3D (estilo oficial, docs/ESTILO_3D.md).

Los escenarios son three.js (projects/zodiaco3d/sets/*.html) renderizados cuadro a cuadro por render3d.py según
plan.json; aquí se montan sobre la narración con subtítulos, rótulos, grano y efectos de sonido.

  python3 projects/zodiaco3d/plan.py                      # tomas ancladas a la narración -> plan.json
  python3 projects/zodiaco3d/render3d.py [--t0 0 --t1 8]  # cuadros 3D
  python3 projects/zodiaco3d/storyboard.py [--preview 8]  # montaje -> final.mp4 (o prueba_8s.mp4)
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
ROJO = 0xFFD0161E               # sólo símbolo del Zodiaco, sello SE BUSCA y el 37
BLANCO = 0xFFF6F1E6
CX = 0.44                       # centro horizontal de la zona segura (15 % derecho libre)
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

PALABRAS = ["camisa", "nunca", "zodiaco", "capucha", "taxi", "carta", "retrato", "desapareció", "37", "abierto"]
plan = json.load(open(os.path.join(HERE, "plan.json")))
FPS = plan["fps"]

class Video3D(Video):
    """Subtítulos centrados, salvo sobre el retrato real: ahí bajan para no tapar ningún rostro."""
    SUB_Y = []                          # [(t0, t1, y)]

    def render_frame(self, t, surface):
        self.sub_style["y"] = next((y for (a, b, y) in self.SUB_Y if a <= t < b), 0.5)
        return super().render_frame(t, surface)


v = Video3D(HERE, audio="narracion_final.mp3", lang="es", tail=1.0,
          sub_style=dict(font=FONT_ANTON, size=150, y=0.5, x=CX, maxw=0.74, upper=True, stroke=0.3,
                         color=BLANCO, max_words=1, max_chars=40, keywords={k: AMARILLO for k in PALABRAS}))
v.mix_opts = dict(sfx_db=True, amb_db=-31.0, default_db=-28.0, max_db=-18.0)
v.default_fx = dict(grain=0.10, vignette=0.35)          # grano suave de película de los 70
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


def label_real(s, t0=0.0, t1=None):
    """Rótulo del retrato real + crédito (zona segura)."""
    t1 = s.dur if t1 is None else t1

    def fn(c, tl, u):
        a = 1.0 if t0 <= 0 else (min(1.0, (tl - t0) / 0.12) if tl > t0 else 0)
        f = skia.Font(typeface(SANS_B), 34)
        txt = "RETRATO REAL · 1969"
        w = f.measureText(txt)
        c.drawRoundRect(skia.Rect.MakeXYWH(52, 120, w + 44, 62), 8, 8, paint(0xCC0E0E12, a))
        c.drawString(txt, 74, 163, f, paint(0xFFF2ECDC, a))
        f2 = skia.Font(typeface(SANS), 26)
        txt2 = "SFPD, 1969 · Dominio público (EE. UU.)"
        w2 = f2.measureText(txt2)
        y = H * 0.775
        c.drawRoundRect(skia.Rect.MakeXYWH(52, y - 34, w2 + 32, 48), 6, 6, paint(0xAA0E0E12, a))
        c.drawString(txt2, 68, y, f2, paint(0xFFD8D2C4, a))
    s.overlay(t0, t1, fn, space="top")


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


# ------------------------------------------------------------------ tomas desde plan.json
S = {}
for sh in plan["shots"]:
    tr = "glitch" if sh["id"] in ("s02",) else "cut"
    s = v.shot(sh["t0"], bg=Frames3D(os.path.join(HERE, ".r3d", sh["set"]), sh["t0"]), cam=Cam(), grade=NEUTRO,
               transition=tr)
    s.end = sh["t1"]
    S[sh["id"]] = s
    s.desc = sh["desc"]

by_id = {sh["id"]: sh for sh in plan["shots"]}
for k in ("s01", "s40"):
    Video3D.SUB_Y.append((by_id[k]["t0"], by_id[k]["t1"], 0.715))
Video3D.SUB_Y.append((by_id["s31"]["t0"] + 1.0, by_id["s32"]["t1"], 0.75))   # bajo el retrato y el contador
Video3D.SUB_Y.append((by_id["s37"]["t0"], by_id["s37"]["t1"], 0.73))      # no tapar la etiqueta de la caja
Video3D.SUB_Y.append((by_id["s17"]["t0"], by_id["s17"]["t1"], 0.70))      # no tapar el símbolo de la capucha

# 1. HOOK -------------------------------------------------------------------------------------------
s = S["s01"]
label_real(s)
s.sfx(0.0, "whoosh", -27)
s.sfx(0.05, "papel", -28)
s.ambient = "room"
s = S["s02"]
s.sfx(0.0, "glitch", -24)
s.sfx(0.35, "papel", -27)
s.ambient = "room"
s = S["s03"]
s.sfx(3.2 - s.start, "thud", -18)            # el sello: golpe grave (impacto máx. -18 dB)
s.sfx(3.2 - s.start, "subboom", -22)
s.ambient = "room"
# 2. CALIFORNIA 1968 ----------------------------------------------------------------------------------
s = S["s04"]
typewriter(s, 0.15, s.dur, "CALIFORNIA · DICIEMBRE 1968")
s.sfx(5.3 - s.start, "click", -24)
s.sfx(0.0, "typing", -30)
s.ambient = "grillos"
for k in ("s05", "s06", "s07", "s08", "s09"):
    S[k].ambient = "grillos"
S["s05"].sfx(0.1, "wind", -31)
S["s04"].sfx(0.25, "motor", -29)
S["s05"].sfx(0.0, "grava_corta", -29)
S["s07"].sfx(0.0, "static", -30)                # la radio del auto
S["s07"].sfx(0.3, "hum", -32)
S["s08"].sfx(0.4, "motor", -29)                 # el otro auto se acerca
S["s09"].sfx(0.0, "motor", -27)
S["s09"].sfx(S["s09"].dur - 0.12, "golpe_grave", -21)   # corte seco, sin mostrar nada


def counter(s, t0, t1, num_fn, label_fn, y=0.64):
    """Contador de víctimas: número grande + etiqueta que siempre coincide con el número mostrado."""
    def fn(c, tl, u):
        n = num_fn(tl)
        lab = label_fn(n)
        a = min(1.0, (tl - t0) / 0.1) if tl > t0 else 0.0
        if a <= 0:
            return
        fn_ = skia.Font(typeface(FONT_ANTON), 190)
        fl = skia.Font(typeface(SANS_B), 54)
        txt = str(n)
        wn, wl = fn_.measureText(txt), (fl.measureText(lab) if lab else 0)
        tw = wn + (36 + wl if lab else 0)
        x = W * CX - tw / 2
        c.drawRoundRect(skia.Rect.MakeXYWH(x - 34, H * y - 178, tw + 68, 214), 14, 14, paint(0xB0000000, a))
        col = ROJO if n == 37 else BLANCO
        stroke = skia.Paint(AntiAlias=True, Color=0xFF000000, Style=skia.Paint.kStroke_Style, StrokeWidth=12)
        stroke.setAlphaf(a)
        c.drawString(txt, x, H * y, fn_, stroke)
        c.drawString(txt, x, H * y, fn_, paint(col, a))
        if lab:
            c.drawString(lab, x + wn + 36, H * y - 62, fl, paint(BLANCO, a))
    s.overlay(t0, t1, fn, space="top")


def big_text(s, t0, t1, txt, y=0.70, size=120):
    def fn(c, tl, u):
        a = min(1.0, (tl - t0) / 0.15) if tl > t0 else 0.0
        f = skia.Font(typeface(FONT_ANTON), size)
        w = f.measureText(txt)
        x = W * CX - w / 2
        c.drawRoundRect(skia.Rect.MakeXYWH(x - 36, H * y - size - 10, w + 72, size + 50), 14, 14, paint(0xB0000000, a))
        st = skia.Paint(AntiAlias=True, Color=0xFF000000, Style=skia.Paint.kStroke_Style, StrokeWidth=10)
        st.setAlphaf(a)
        c.drawString(txt, x, H * y, f, st)
        c.drawString(txt, x, H * y, f, paint(BLANCO, a))
    s.overlay(t0, t1, fn, space="top")


# 3. LAS CARTAS (redacción) ----------------------------------------------------------------------------
for k in ("s10", "s11", "s12", "s13", "s25", "s26", "s27"):
    S[k].ambient = "room"
S["s10"].sfx(0.0, "maquina_escribir", -28)
S["s10"].sfx(0.9, "typing", -30)
S["s10"].sfx(1.1, "telefono", -30)
S["s11"].sfx(0.25, "papel", -28)
S["s11"].sfx(0.9, "papel", -29)
S["s12"].sfx(0.2, "papel", -27)
S["s13"].sfx(0.1, "pluma", -28)
S["s14"].ambient = "tension_fria"
S["s14"].sfx(0.85, "subboom", -26)
# 4. BERRYESSA -------------------------------------------------------------------------------------------
for k in ("s15", "s16", "s17", "s18", "s19", "s20"):
    S[k].ambient = "wind"
S["s15"].sfx(0.0, "whoosh", -30)
S["s17"].sfx(0.0, "subboom", -24)
S["s18"].sfx(0.0, "viento_alto", -30)
S["s19"].sfx(0.15, "pluma", -28)
# 5. EL TAXI ----------------------------------------------------------------------------------------------
for k in ("s21", "s22", "s23", "s24", "s28", "s30"):
    S[k].ambient = "rain"
S["s21"].sfx(0.0, "motor", -27)
S["s21"].sfx(0.2, "city", -31)
S["s22"].sfx(0.1, "footsteps", -30)
S["s22"].sfx(38.75 - S["s22"].start, "creak", -29)    # la puerta trasera
S["s23"].sfx(40.47 - S["s23"].start, "destello_lejano", -24)   # sólo fuera de cuadro y lejano
S["s24"].sfx(42.0 - S["s24"].start, "rasgar", -26)
# 6. LA CARTA CON LA TELA ---------------------------------------------------------------------------------
S["s25"].sfx(0.08, "papel", -28)
S["s25"].sfx(45.5 - S["s25"].start, "papel", -28)
S["s26"].sfx(0.1, "ropa", -29)
S["s27"].sfx(0.0, "typing", -31)
# 7. TESTIGOS, RETRATO Y DESAPARICIÓN ---------------------------------------------------------------------
S["s28"].sfx(0.2, "city", -31)
S["s29"].ambient = "room"
S["s29"].sfx(0.15, "pluma", -28)
S["s30"].sfx(0.0, "footsteps", -30)
S["s30"].sfx(0.6, "bocina_niebla", -31)
# 8. LAS VÍCTIMAS ----------------------------------------------------------------------------------------
S["s31"].ambient = S["s32"].ambient = "room"
label_real(S["s31"], 1.0, S["s31"].dur)                 # cuando el retrato entra en cuadro
label_real(S["s32"])
T_CINCO, T_37 = 54.9, 56.8
s = S["s31"]
counter(s, T_CINCO - s.start, s.dur, lambda tl: 5, lambda n: "CONFIRMADAS")
s.sfx(T_CINCO - s.start, "tick", -26)
s = S["s32"]
R0, R1 = T_37 - 0.75 - s.start, T_37 - s.start


def _num(tl):
    if tl < R0:
        return 5
    return 37 if tl >= R1 else 5 + int(32 * (tl - R0) / (R1 - R0))


counter(s, 0.0, s.dur, _num, lambda n: "CONFIRMADAS" if n == 5 else ("SEGÚN ÉL" if n == 37 else ""))
for i in range(8):
    s.sfx(R0 + i * (R1 - R0) / 8, "tick", -29)
s.sfx(R1, "golpe_grave", -20)
# 9. 2020 -------------------------------------------------------------------------------------------------
for k in ("s33", "s34", "s35", "s36"):
    S[k].ambient = "hum"
S["s34"].sfx(0.1, "typing", -29)
s = S["s35"]
typewriter(s, 0.1, s.dur, "2020 · 51 AÑOS DESPUÉS")
s.sfx(0.1, "typing", -30)
S["s36"].sfx(64.75 - S["s36"].start, "glitch", -26)
# 10. CASO ABIERTO ----------------------------------------------------------------------------------------
S["s37"].ambient = "room"
S["s37"].sfx(0.2, "papel", -29)
S["s38"].ambient = S["s39"].ambient = "olas"
S["s38"].sfx(0.1, "bocina_niebla", -28)
S["s39"].sfx(70.6 - S["s39"].start, "sparkle", -32)    # el destello en los lentes
# 11. CIERRE ----------------------------------------------------------------------------------------------
s = S["s40"]
label_real(s)
s.ambient = "room"
s.sfx(0.0, "papel", -28)
s = S["s41"]
s.ambient = "room"
s.sfx(0.0, "golpe_grave", -18)
s.sfx(0.0, "subboom", -22)
big_text(s, 0.15, s.dur, "¿LO ATRAPARÁN?")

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
