"""La Llorona — leyenda mexicana. Estilo oficial Gomitas 3D (docs/estilo_gomitas.png).

Los escenarios son three.js (projects/llorona3d/sets/*.html) renderizados cuadro a cuadro por render3d.py según plan.json;
aquí se montan sobre la narración con subtítulos de una palabra, rótulos, grano y efectos de sonido bajos.

  python3 projects/llorona3d/plan.py                      # tomas ancladas a la narración -> plan.json
  python3 projects/llorona3d/render3d.py [--t0 0 --t1 8]  # cuadros 3D
  python3 projects/llorona3d/storyboard.py [--preview 8]  # montaje -> final.mp4 (o prueba_8s.mp4)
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

AMARILLAS = ["río", "sola", "blanco", "lejos", "mexicas"]
ROJAS = ["llanto", "cerca", "abandonó", "tarde", "llorona"]
plan = json.load(open(os.path.join(HERE, "plan.json")))
FPS = plan["fps"]
MK = plan["marks"]


class Video3D(Video):
    """Subtítulos centrados; en algunas tomas suben o bajan para no tapar las caras."""
    SUB_Y = []                          # [(t0, t1, y)]

    def render_frame(self, t, surface):
        self.sub_style["y"] = next((y for (a, b, y) in self.SUB_Y if a <= t < b), 0.5)
        return super().render_frame(t, surface)

    # Mezcla más suave (revisión del usuario): los gritos y llantos de la Llorona quedan igual;
    # el resto de los efectos baja SFX_BAJA dB y los cambios de escena sólo suenan en unas pocas tomas, más bajos.
    VOZ_LLORONA = {"llanto", "llanto_cerca", "grito_eco"}
    SFX_BAJA = 7.0
    TRANS_SONIDO = {"l05", "l23", "l34", "l41", "l46"}
    TRANS_DB = -36.0

    def _auto_sfx(self):
        ev = []
        for sid in self.TRANS_SONIDO:
            st = S[sid]
            ev.append((st.start - (0.2 if st.transition == "whip" else 0.1), "whoosh" if st.transition == "whip" else "swish", self.TRANS_DB))
        for st in self.shots:
            for (t, n, vol) in st.events:
                db = vol if vol < 0 else self.mix_opts["default_db"]
                if n not in self.VOZ_LLORONA:
                    db -= self.SFX_BAJA
                ev.append((st.start + t, n, db))
        return ev + self.global_events


v = Video3D(HERE, audio="narracion_eco.wav", lang="es", tail=1.0,
            sub_style=dict(font=FONT_ANTON, size=150, y=0.5, x=CX, maxw=0.74, upper=True, stroke=0.3,
                           color=BLANCO, max_words=1, max_chars=40,
                           keywords={**{k: AMARILLO for k in AMARILLAS}, **{k: ROJO for k in ROJAS}},
                           phrases=[("¡ay mis hijos", ROJO)]))
v.mix_opts = dict(sfx_db=True, amb_db=-37.0, default_db=-28.0, max_db=-18.0)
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
    s = v.shot(sh["t0"], bg=Frames3D(os.path.join(HERE, ".r3d", sh["set"]), sh["t0"]), cam=Cam(zoom=(1.0, 1.035)), grade=NEUTRO, transition="cut")
    s.end = sh["t1"]
    S[sh["id"]] = s
    s.desc = sh["desc"]


def sub_y(sid, y):
    v.SUB_Y.append((S[sid].start, S[sid].end, y))


def cam(sid, transition=None, zoom=(1.0, 1.035), center=None, shake=None, punch=None, rot=(0.0, 0.0)):
    """Cámara 2D encima del cuadro 3D: zoom continuo, temblor y golpes (tiempos relativos a la toma)."""
    s = S[sid]
    s.cam = Cam(zoom=zoom, center=center, rot=rot, shake=[(s.start + a, s.start + b, px) for (a, b, px) in (shake or [])],
                punch=[(s.start + a, k) for (a, k) in (punch or [])])
    if transition:
        s.transition = transition
    return s


def susto(sid, t_rel, db=-18):
    """Aparición de la CARA TENEBROSA: golpe grave + sub + pequeño temblor y golpe de zoom."""
    s = S[sid]
    s.sfx(max(0.0, t_rel - 0.02), "golpe_grave", db)
    s.sfx(max(0.0, t_rel), "subboom", db - 5)
    s.cam.shake.append((s.start + t_rel, s.start + t_rel + 0.45, 16))
    s.cam.punch.append((s.start + t_rel, 0.07))


def m(k):
    return MK[k]


# 1. HOOK ----------------------------------------------------------------------------------------
s = cam("l01", zoom=(1.0, 1.06))                   # cara tenebrosa: ya iluminada desde el cuadro 0
susto("l01", 0.0)
s.ambient = "rio_noche"; s.sfx(0.25, "llanto", -27)
label(s, 0.0, S["l04"].end - s.start, "LEYENDA MEXICANA")
sub_y("l01", 0.74)
s = cam("l02", "whip", zoom=(1.0, 1.06)); s.ambient = "rio_noche"
s = cam("l03", "whip", zoom=(1.0, 1.05)); s.ambient = "rio_noche"
for k in range(4):
    s.sfx(0.05 + k * 0.42, "step", -29)
s.sfx(0.75, "tension", -29)
sub_y("l03", 0.6)
s = cam("l04", zoom=(1.0, 1.03)); s.ambient = "rio_noche"
susto("l04", m("cerca") - s.start)
sub_y("l04", 0.17)
# 2. MARÍA (pasado, atardecer) ---------------------------------------------------------------------
s = cam("l05", "zoom", zoom=(1.0, 1.1)); s.ambient = "rio_tarde"; flash(s, 0.0, 0.3, 0xFFFFE6C0, 0.8)
s.sfx(0.35, "campana_iglesia", -29)
s = cam("l06", "whip", zoom=(1.02, 1.0)); s.ambient = "rio_tarde"
sub_y("l06", 0.42)
s = cam("l07", zoom=(1.0, 1.07)); s.ambient = "rio_tarde"; s.sfx(0.2, "water", -31); s.sfx(0.75, "water", -32)
sub_y("l07", 0.72)
s = cam("l08", "zoom", zoom=(1.0, 1.06)); s.ambient = "rio_tarde"; s.sfx(0.1, "sparkle", -30)
sub_y("l08", 0.77)
s = cam("l09", zoom=(1.0, 1.05)); s.ambient = "rio_tarde"; s.sfx(0.3, "water", -31)
sub_y("l09", 0.22)
# 3. EL HOMBRE RICO, LOS HIJOS, EL ABANDONO ----------------------------------------------------------
s = cam("l10", "whip", zoom=(1.0, 1.06)); s.ambient = "rio_tarde"; s.sfx(0.4, "sparkle", -31)
sub_y("l10", 0.62)
s = cam("l11", "whip", zoom=(1.04, 1.0)); s.ambient = "rio_tarde"
for k in range(3):
    s.sfx(0.1 + k * 0.3, "step", -31)
sub_y("l11", 0.74)
s = cam("l12", "zoom", zoom=(1.0, 1.07)); s.ambient = "rio_tarde"
sub_y("l12", 0.17)
s = cam("l13", "whip", zoom=(1.0, 1.05)); s.ambient = "rio_tarde"; s.sfx(0.5, "carreta", -29); s.sfx(0.85, "tension", -30)
sub_y("l13", 0.62)
s = cam("l14", "whip", zoom=(1.0, 1.08)); s.ambient = "rio_tarde"; s.sfx(0.0, "carreta", -27); s.sfx(0.2, "cascos", -29)
sub_y("l14", 0.17)
s = cam("l15", "zoom", zoom=(1.0, 1.1), shake=[(0.6, 1.66, 3)]); s.ambient = "rio_tarde"; s.sfx(0.2, "tension", -28)
sub_y("l15", 0.74)
# 4. EL ANTES Y EL DESPUÉS (nada se muestra) ---------------------------------------------------------
s = cam("l16", zoom=(1.08, 1.0)); s.ambient = "rio"; s.sfx(0.3, "grillos", -31)
sub_y("l16", 0.25)
s = cam("l17", "zoom", zoom=(1.0, 1.05)); s.ambient = "viento_carrizos"; s.sfx(0.0, "subboom", -26)
sub_y("l17", 0.42)
s = cam("l18", "whip", zoom=(1.0, 1.04)); s.ambient = "rio"
for k in range(3):
    s.sfx(0.1 + k * 0.48, "step", -30)
sub_y("l18", 0.6)
s = cam("l19", "zoom", zoom=(1.0, 1.09), punch=[(0.5, 0.05)]); s.ambient = "rio"; s.sfx(0.45, "golpe_grave", -24)
sub_y("l19", 0.74)
# 5. DEMASIADO TARDE: el reloj y la transformación --------------------------------------------------
s = cam("l20", "whip", zoom=(1.0, 1.05), shake=[(0.0, 1.05, 7)]); s.ambient = "rio"; s.sfx(0.2, "tension", -27)
sub_y("l20", 0.2)
s = cam("l21", "whip", zoom=(1.0, 1.08)); s.ambient = "rio"; s.sfx(0.05, "campana_iglesia", -26); s.sfx(0.0, "tick", -30)
sub_y("l21", 0.17)
s = cam("l22", "zoom", zoom=(1.0, 1.07)); s.ambient = "rio_noche"; s.sfx(0.3, "riser", -28); s.sfx(1.15, "sparkle", -29)
flash(s, 1.2, 0.35, 0xFFC8DCFF, 0.6)
sub_y("l22", 0.68)
# 6. LA LLORONA SOBRE EL RÍO · ¡AY, MIS HIJOS! ------------------------------------------------------
s = cam("l23", "flash", zoom=(1.0, 1.06)); s.ambient = "rio_noche"; s.sfx(0.2, "llanto", -29); s.sfx(0.0, "viento_carrizos", -30)
sub_y("l23", 0.2)
s = cam("l24", "whip", zoom=(1.05, 1.0)); s.ambient = "rio_noche"; s.sfx(0.0, "wind", -30)
sub_y("l24", 0.42)
s = cam("l25", zoom=(1.0, 1.05)); s.ambient = "rio_noche"; s.sfx(0.1, "llanto", -27)
sub_y("l25", 0.68)
s = cam("l26", "whip", zoom=(1.0, 1.06)); s.ambient = "rio_noche"; s.sfx(0.0, "grillos", -30); s.sfx(0.6, "tension", -28)
sub_y("l26", 0.45)
s = cam("l27", zoom=(1.0, 1.08)); s.ambient = "rio_noche"
susto("l27", m("ay") - s.start)
s.cam.shake.append((s.start + 0.5, s.end, 6))
sub_y("l27", 0.74)
s = cam("l28", "whip", zoom=(1.0, 1.05)); s.ambient = "rio_noche"
for k in range(5):
    s.sfx(m("velas") + 0.15 - s.start + k * 0.24, "vela_apagar", -27 - (k % 2))
sub_y("l28", 0.4)
# 7. SI LO OYES CERCA ESTÁ LEJOS... -----------------------------------------------------------------
s = cam("l29", "whip", zoom=(1.0, 1.05)); s.ambient = "rio_noche"; s.sfx(0.0, "llanto_cerca", -26)
sub_y("l29", 0.2)
s = cam("l30", "zoom", zoom=(1.0, 1.1)); s.ambient = "rio_noche"; s.sfx(0.0, "llanto", -29)
sub_y("l30", 0.2)
s = cam("l31", "whip", zoom=(1.0, 1.06), shake=[(0.3, 1.4, 4)]); s.ambient = "rio_noche"
s.sfx(0.2, "llanto", -34); s.sfx(0.0, "tension_fria", -29); s.sfx(0.5, "respiracion", -30)
sub_y("l31", 0.74)
s = cam("l32", "whip", zoom=(1.0, 1.05)); s.ambient = "rio_noche"
susto("l32", m("lado") - s.start)
sub_y("l32", 0.17)
s = cam("l33", zoom=(1.0, 1.07), shake=[(0.0, 1.1, 8)]); s.ambient = "rio_noche"; s.sfx(0.1, "respiracion", -28)
sub_y("l33", 0.74)
# 8. TENOCHTITLAN · ANTES DE LA CONQUISTA -----------------------------------------------------------
s = cam("l34", "flash", zoom=(1.0, 1.08)); s.ambient = "wind"; s.sfx(0.1, "tambor_eco", -29)
sub_y("l34", 0.5)
s = cam("l35", "whip", zoom=(1.0, 1.05)); s.ambient = "fuego"; s.sfx(0.0, "tambor_eco", -28)
big_text(s, 0.05, s.end - s.start, ["ANTES DE LA", "CONQUISTA"], y=0.13, size=104, cols=[BLANCO, AMARILLO])
sub_y("l35", 0.62)
s = cam("l36", "whip", zoom=(1.0, 1.05)); s.ambient = "fuego"; s.sfx(0.2, "water_slow", -29); s.sfx(0.75, "water", -31)
sub_y("l36", 0.68)
s = cam("l37", zoom=(1.0, 1.06)); s.ambient = "fuego"; s.sfx(0.3, "llanto", -30); s.sfx(0.2, "tension", -29)
sub_y("l37", 0.2)
s = cam("l38", "zoom", zoom=(1.0, 1.1)); s.ambient = "wind"; s.sfx(0.0, "llanto", -28)
sub_y("l38", 0.24)
s = cam("l39", "whip", zoom=(1.0, 1.06), shake=[(0.0, 1.15, 5)]); s.ambient = "fuego"; s.sfx(0.1, "respiracion", -30)
sub_y("l39", 0.6)
s = cam("l40", zoom=(1.0, 1.07), punch=[(0.2, 0.05)]); s.ambient = "fuego"; s.sfx(0.15, "stinger", -24); s.sfx(0.4, "tambor_eco", -28)
sub_y("l40", 0.17)
# 9. HOY: LA ABUELA ADVIERTE ------------------------------------------------------------------------
s = cam("l41", "whip", zoom=(1.0, 1.06)); s.ambient = "rio_noche"; s.sfx(0.1, "campana_iglesia", -29); s.sfx(0.3, "perros", -31)
sub_y("l41", 0.42)
s = cam("l42", "whip", zoom=(1.0, 1.05)); s.ambient = "fuego"; s.sfx(0.0, "grillos", -31)
sub_y("l42", 0.13)
s = cam("l43", "zoom", zoom=(1.0, 1.08)); s.ambient = "fuego"; s.sfx(0.3, "tension", -29)
sub_y("l43", 0.17)
s = cam("l44", zoom=(1.0, 1.05)); s.ambient = "fuego"; s.sfx(0.2, "whoosh_rev", -28); s.sfx(0.3, "llanto", -31)
sub_y("l44", 0.72)
s = cam("l45", "whip", zoom=(1.0, 1.07), punch=[(0.75, 0.05)]); s.ambient = "fuego"; s.sfx(0.7, "golpe_grave", -22)
sub_y("l45", 0.68)
# 10. CIERRE: ¿TÚ LA HAS ESCUCHADO? -----------------------------------------------------------------
s = cam("l46", "flash", zoom=(1.0, 1.12), shake=[(0.6, m("blackout") - S["l46"].start, 10)]); s.ambient = "rio_noche"
susto("l46", 0.0)
s.sfx(0.3, "llanto", -28); s.sfx(0.4, "riser", -27)
bo = m("blackout") - s.start
s.sfx(bo - 0.03, "grito_eco", -18); s.sfx(bo, "subboom", -22)


def negro(c, tl, u):
    c.drawRect(skia.Rect.MakeWH(W, H), paint(0xFF000000))


s.overlay(bo, s.end - s.start + 0.2, negro, space="top")
big_text(s, bo + 0.12, s.end - s.start + 0.2, ["¿TÚ LA HAS", "ESCUCHADO?"], y=0.44, size=122, cols=[BLANCO, ROJO])
sub_y("l46", 0.2)
v.SUB_Y.insert(0, (m("blackout"), 99, 2.0))          # tras el corte a negro sólo queda el texto final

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
