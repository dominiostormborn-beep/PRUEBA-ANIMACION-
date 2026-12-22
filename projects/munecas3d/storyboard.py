"""La Isla de las Muñecas — leyenda mexicana basada en un lugar real. Estilo oficial Gomitas 3D.

Los escenarios son three.js (projects/munecas3d/sets/*.html) renderizados cuadro a cuadro por render3d.py según plan.json;
aquí se montan sobre la narración con subtítulos de una palabra, rótulos, grano y efectos de sonido bajos
(mismas reglas de mezcla que La Llorona v2: efectos bajos y pocos sonidos de cambio de escena).

  python3 projects/munecas3d/plan.py                      # tomas ancladas a la narración -> plan.json
  python3 projects/munecas3d/render3d.py [--t0 0 --t1 8]  # cuadros 3D
  python3 projects/munecas3d/storyboard.py [--preview 8]  # montaje -> final.mp4 (o prueba_8s.mp4)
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

AMARILLAS = ["mil", "muñecas", "flotando", "otra", "2001", "xochimilco"]
ROJAS = ["espíritu", "niña", "tarde", "pasos", "risas", "susurran", "noche"]
plan = json.load(open(os.path.join(HERE, "plan.json")))
FPS = plan["fps"]
MK = plan["marks"]


class Video3D(Video):
    """Subtítulos centrados; en algunas tomas suben o bajan para no tapar las caras."""
    SUB_Y = []                          # [(t0, t1, y)]

    def render_frame(self, t, surface):
        self.sub_style["y"] = next((y for (a, b, y) in self.SUB_Y if a <= t < b), 0.5)
        return super().render_frame(t, surface)

    # Mezcla de La Llorona v2: la risa de la niña queda a su nivel; el resto de los efectos baja SFX_BAJA dB
    # y los cambios de escena sólo suenan en unas pocas tomas, muy bajos.
    VOZ_NINA = {"risa_eco"}
    SFX_BAJA = 7.0
    TRANS_SONIDO = {"m06", "m19", "m31", "m44"}
    TRANS_DB = -36.0

    def _auto_sfx(self):
        ev = []
        for sid in self.TRANS_SONIDO:
            st = S[sid]
            ev.append((st.start - (0.2 if st.transition == "whip" else 0.1), "whoosh" if st.transition == "whip" else "swish", self.TRANS_DB))
        for st in self.shots:
            for (t, n, vol) in st.events:
                db = vol if vol < 0 else self.mix_opts["default_db"]
                if n not in self.VOZ_NINA:
                    db -= self.SFX_BAJA
                ev.append((st.start + t, n, db))
        return ev + self.global_events


v = Video3D(HERE, audio="narracion_final.mp3", lang="es", tail=1.0,
            sub_style=dict(font=FONT_ANTON, size=150, y=0.5, x=CX, maxw=0.74, upper=True, stroke=0.3,
                           color=BLANCO, max_words=1, max_chars=40,
                           keywords={**{k: AMARILLO for k in AMARILLAS}, **{k: ROJO for k in ROJAS}},
                           phrases=[("mismo canal", ROJO)]))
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
    """Etiqueta pequeña (LEYENDA · LUGAR REAL), arriba, centrada en la zona segura."""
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


def anio(s, txt, y=0.115, size=96):
    """Calendario: año en una placa oscura arriba (1950 → 1970 → 1990 → 2001)."""
    def fn(c, tl, u):
        a = min(1.0, tl / 0.08)
        f = skia.Font(typeface(FONT_ANTON), size)
        w = f.measureText(txt)
        x = W * CX - w / 2
        c.drawRoundRect(skia.Rect.MakeXYWH(x - 34, H * y - size - 6, w + 68, size + 34), 14, 14, paint(0xC0100C10, a))
        c.drawRect(skia.Rect.MakeXYWH(x - 34, H * y + 20, w + 68, 8), paint(AMARILLO, a))
        c.drawString(txt, x, H * y, f, paint(BLANCO, a))
    s.overlay(0.0, s.end - s.start, fn, space="top")


def flash(s, t0, dur=0.22, col=0xFFFFF4E0, a0=0.75):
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


def cam(sid, transition=None, zoom=(1.0, 1.035), center=None, shake=None, punch=None, rot=(0.0, 0.0), amb=None):
    """Cámara 2D encima del cuadro 3D: zoom continuo, temblor y golpes (tiempos relativos a la toma)."""
    s = S[sid]
    s.cam = Cam(zoom=zoom, center=center, rot=rot, shake=[(s.start + a, s.start + b, px) for (a, b, px) in (shake or [])],
                punch=[(s.start + a, k) for (a, k) in (punch or [])])
    if transition:
        s.transition = transition
    if amb:
        s.ambient = amb
    return s


def susto(sid, t_rel, db=-18):
    """VERSIÓN TENEBROSA: golpe grave + sub + pequeño temblor y golpe de zoom."""
    s = S[sid]
    s.sfx(max(0.0, t_rel - 0.02), "golpe_grave", db)
    s.sfx(max(0.0, t_rel), "subboom", db - 5)
    s.cam.shake.append((s.start + t_rel, s.start + t_rel + 0.45, 16))
    s.cam.punch.append((s.start + t_rel, 0.07))


def m(k):
    return MK[k]


NOCHE, TARDE, GRIS = "canal_noche", "canal_tarde", "canal_gris"

# 1. HOOK ----------------------------------------------------------------------------------------
s = cam("m01", zoom=(1.0, 1.06), amb=NOCHE)              # la muñeca gira la cabeza: ya iluminada desde el cuadro 0
susto("m01", 0.0)
s.sfx(0.0, "plastico", -26)
sub_y("m01", 0.74)
s = cam("m02", "whip", zoom=(1.0, 1.05), amb=NOCHE); s.sfx(0.1, "wind", -30)
sub_y("m02", 0.62)
s = cam("m03", zoom=(1.0, 1.02), amb=NOCHE); s.sfx(0.3, "ropa", -30)
sub_y("m03", 0.74)
s = cam("m04", zoom=(1.0, 1.02), amb=NOCHE)
susto("m04", m("nina") - s.start)
sub_y("m04", 0.74)
s = cam("m05", "whip", zoom=(1.0, 1.04), amb=NOCHE); s.sfx(0.2, "susurro_nina", -27)
sub_y("m05", 0.2)
for sid in ["m01", "m02", "m03", "m04", "m05"]:       # etiqueta en todo el gancho (sale al final de m05)
    label(S[sid], 0.0, S["m05"].end - S[sid].start, "LEYENDA · LUGAR REAL")
# 2. XOCHIMILCO · AÑOS 50 -------------------------------------------------------------------------
s = cam("m06", "zoom", zoom=(1.0, 1.08), amb=TARDE); flash(s, 0.0, 0.3, 0xFFFFE6C0, 0.7)
big_text(s, 0.05, s.end - s.start, ["XOCHIMILCO", "· 1950s ·"], y=0.15, size=110, cols=[AMARILLO, BLANCO])
sub_y("m06", 0.62)
s = cam("m07", "whip", zoom=(1.0, 1.05), amb=TARDE); s.sfx(0.3, "water_slow", -31)
big_text(s, 0.0, s.end - s.start, ["XOCHIMILCO", "· 1950s ·"], y=0.15, size=110, cols=[AMARILLO, BLANCO])
sub_y("m07", 0.62)
s = cam("m08", zoom=(1.0, 1.06), amb=TARDE)
sub_y("m08", 0.6)
s = cam("m09", "whip", zoom=(1.0, 1.05), amb=TARDE); s.sfx(0.2, "remo", -29); s.sfx(1.0, "remo", -30)
sub_y("m09", 0.76)
s = cam("m10", zoom=(1.02, 1.0), amb=TARDE); s.sfx(0.1, "remo", -29); s.sfx(0.9, "remo", -30)
sub_y("m10", 0.74)
s = cam("m11", "zoom", zoom=(1.0, 1.07), amb=TARDE); s.sfx(0.2, "remo", -31)
sub_y("m11", 0.6)
s = cam("m12", "whip", zoom=(1.0, 1.05), amb=TARDE)
sub_y("m12", 0.6)
# 3. LA NIÑA EN EL AGUA (nunca se muestra) ----------------------------------------------------------
s = cam("m13", "whip", zoom=(1.0, 1.05), amb=TARDE); s.sfx(0.0, "remo", -29); s.sfx(0.6, "remo", -30)
sub_y("m13", 0.74)
s = cam("m14", zoom=(1.0, 1.09), amb=TARDE); s.sfx(0.3, "tension", -28)
sub_y("m14", 0.74)
s = cam("m15", zoom=(1.0, 1.05), amb=TARDE); s.sfx(0.0, "water_slow", -29)
sub_y("m15", 0.5)
s = cam("m16", "whip", zoom=(1.0, 1.06), amb=TARDE); s.sfx(0.45, "water", -26)
sub_y("m16", 0.2)
s = cam("m17", zoom=(1.0, 1.08), shake=[(0.0, 0.5, 6)], amb=TARDE); s.sfx(0.0, "drop", -26); s.sfx(0.05, "water", -27)
sub_y("m17", 0.5)
s = cam("m18", "zoom", zoom=(1.0, 1.06), amb=TARDE); s.sfx(0.7, "golpe_grave", -24); s.sfx(0.2, "drip", -31)
sub_y("m18", 0.2)
# 4. LA MUÑECA FLOTANDO · OFRENDA ------------------------------------------------------------------
s = cam("m19", "flash", zoom=(1.0, 1.05), amb=TARDE)
sub_y("m19", 0.5)
s = cam("m20", zoom=(1.0, 1.08), amb=TARDE); s.sfx(0.3, "water_slow", -30); s.sfx(0.9, "plastico", -30)
sub_y("m20", 0.2)
s = cam("m21", "whip", zoom=(1.0, 1.05), amb=TARDE); s.sfx(0.2, "remo", -30)
sub_y("m21", 0.74)
s = cam("m22", zoom=(1.0, 1.06), amb=TARDE); s.sfx(0.4, "water", -29); s.sfx(0.9, "drip", -31)
sub_y("m22", 0.76)
s = cam("m23", "whip", zoom=(1.0, 1.05), amb=TARDE); s.sfx(0.3, "ropa", -30)
sub_y("m23", 0.74)
s = cam("m24", "zoom", zoom=(1.0, 1.07), amb=TARDE); s.sfx(0.2, "fosforo", -28)
sub_y("m24", 0.2)
# 5. LAS NOCHES: PASOS, RISAS, LA VOCECITA ---------------------------------------------------------
s = cam("m25", "whip", zoom=(1.0, 1.06), amb=NOCHE)
sub_y("m25", 0.6)
s = cam("m26", zoom=(1.0, 1.06), amb="grillos"); s.sfx(0.5, "respiracion", -30)
sub_y("m26", 0.2)
s = cam("m27", "whip", zoom=(1.0, 1.05), amb="grillos"); s.sfx(m("pasos") - s.start - 0.1, "pasitos", -26)
sub_y("m27", 0.2)
s = cam("m28", zoom=(1.0, 1.07), amb="grillos"); s.sfx(0.0, "creak", -27); s.sfx(m("risas") - s.start + 0.05, "risa_eco", -27)
sub_y("m28", 0.2)
s = cam("m29", "whip", zoom=(1.0, 1.06), shake=[(0.0, 0.7, 5)], amb="grillos"); s.sfx(0.0, "respiracion", -28)
sub_y("m29", 0.74)
s = cam("m30", zoom=(1.0, 1.08), amb="grillos")
susto("m30", 0.25, -20)
s.sfx(0.1, "susurro_nina", -26)
sub_y("m30", 0.2)
# 6. Y OTRA. Y OTRA. Y OTRA... (casi cincuenta años) -----------------------------------------------
s = cam("m31", "flash", zoom=(1.0, 1.06), amb=TARDE); anio(s, "1950"); s.sfx(0.1, "ropa", -30)
sub_y("m31", 0.76)
s = cam("m32", zoom=(1.0, 1.05), punch=[(0.0, 0.04)], amb=TARDE); s.sfx(0.0, "plastico", -29)
sub_y("m32", 0.6)
s = cam("m33", zoom=(1.0, 1.05), punch=[(0.08, 0.04)], amb=TARDE); s.sfx(0.08, "plastico", -29)
sub_y("m33", 0.6)
s = cam("m34", zoom=(1.0, 1.05), punch=[(0.12, 0.04)], amb=TARDE); anio(s, "1970"); s.sfx(0.12, "plastico", -29)
sub_y("m34", 0.6)
s = cam("m35", "whip", zoom=(1.0, 1.05), amb=TARDE); s.sfx(0.2, "water", -29)
sub_y("m35", 0.78)
s = cam("m36", zoom=(1.0, 1.05), amb=TARDE); s.sfx(0.1, "remo", -30)
sub_y("m36", 0.6)
s = cam("m37", "whip", zoom=(1.0, 1.06), amb=TARDE); s.sfx(0.3, "papel", -30)
sub_y("m37", 0.78)
s = cam("m38", zoom=(1.0, 1.06), amb=TARDE); anio(s, "1990")
sub_y("m38", 0.76)
s = cam("m39", "zoom", zoom=(1.0, 1.08), amb=TARDE); s.sfx(0.2, "wind", -30)
sub_y("m39", 0.6)
# 7. 2001: EL MISMO CANAL ---------------------------------------------------------------------------
s = cam("m40", "flash", zoom=(1.0, 1.05), amb=GRIS); anio(s, "2001"); s.sfx(0.3, "golpe_grave", -25)
sub_y("m40", 0.55)
s = cam("m41", zoom=(1.0, 1.07), amb=GRIS); s.sfx(0.2, "water_slow", -30)
sub_y("m41", 0.2)
s = cam("m42", "whip", zoom=(1.0, 1.05), amb=GRIS); s.sfx(0.2, "tension_fria", -29)
sub_y("m42", 0.2)
s = cam("m43", zoom=(1.0, 1.06), amb=GRIS); s.sfx(0.4, "plastico", -31)
sub_y("m43", 0.2)
# 8. HOY: LOS TURISTAS · LAS MUÑECAS SUSURRAN Y MUEVEN LA CABEZA ------------------------------------
s = cam("m44", "flash", zoom=(1.0, 1.05), amb=GRIS); s.sfx(0.0, "mariachi_lejos", -31); s.sfx(0.4, "remo", -30)
sub_y("m44", 0.2)
s = cam("m45", "whip", zoom=(1.0, 1.08), amb=GRIS); s.sfx(0.3, "plastico", -30)
sub_y("m45", 0.74)
s = cam("m46", "whip", zoom=(1.0, 1.08), amb=GRIS); s.sfx(0.0, "mariachi_lejos", -33)
sub_y("m46", 0.74)
s = cam("m47", "whip", zoom=(1.0, 1.08), amb=GRIS); s.sfx(0.4, "wind", -30)
sub_y("m47", 0.74)
s = cam("m48", zoom=(1.0, 1.05), amb=GRIS); s.sfx(0.2, "tension", -29)
sub_y("m48", 0.2)
s = cam("m49", "flash", zoom=(1.0, 1.06), amb=NOCHE)
sub_y("m49", 0.6)
s = cam("m50", zoom=(1.0, 1.08), amb=NOCHE); s.sfx(0.2, "susurros", -25)
sub_y("m50", 0.74)
s = cam("m51", "whip", zoom=(1.0, 1.05), amb=NOCHE)
susto("m51", m("mueven") - s.start)
s.sfx(m("mueven") - s.start, "plastico", -25)
sub_y("m51", 0.74)
s = cam("m52", "whip", zoom=(1.0, 1.06), shake=[(0.0, 0.7, 5)], amb=NOCHE); s.sfx(0.1, "respiracion", -28)
sub_y("m52", 0.2)
# 9. CIERRE: ¿PASARÍAS UNA NOCHE AHÍ? --------------------------------------------------------------
s = cam("m53", zoom=(1.0, 1.1), amb=NOCHE); s.sfx(0.0, "susurros", -28); s.sfx(0.2, "riser", -28)
sub_y("m53", 0.6)
s = cam("m54", zoom=(1.0, 1.08), amb=NOCHE)
susto("m54", m("ojos") - s.start)
s.sfx(m("ojos") - s.start, "plastico", -24)
bo = m("blackout") - s.start
s.sfx(bo, "subboom", -22)


def negro(c, tl, u):
    c.drawRect(skia.Rect.MakeWH(W, H), paint(0xFF000000))


s.overlay(bo, s.end - s.start + 0.2, negro, space="top")
big_text(s, bo + 0.12, s.end - s.start + 0.2, ["¿PASARÍAS", "UNA NOCHE", "AHÍ?"], y=0.40, size=122, cols=[BLANCO, ROJO, BLANCO])
sub_y("m54", 0.74)
v.SUB_Y.insert(0, (m("blackout"), 99, 2.0))          # tras el corte a negro sólo queda el texto final
v.negro_permitido = [(m("blackout"), 99.0)]          # "Corte a negro" final: lo pide el guion (regla CERO PANTALLAS NEGRAS)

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
