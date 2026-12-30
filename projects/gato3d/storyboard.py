"""El gato que humilló al diablo — cuento popular. Empieza aterrador y termina con el diablo humillado; nada gráfico. Estilo Gomitas 3D.

  python3 projects/gato3d/plan.py                      # tomas ancladas a la narración -> plan.json
  python3 projects/gato3d/render3d.py [--t0 0 --t1 8]  # cuadros 3D
  python3 projects/gato3d/storyboard.py [--preview 8]  # montaje -> final.mp4 (o prueba_8s.mp4)
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
import numpy as np  # noqa: E402
import skia  # noqa: E402
from video import Video, Cam, ClipBG, FONT_ANTON, typeface  # noqa: E402

W, H = 1080, 1920
AMARILLO = 0xFFFFD23A
ROJO = 0xFFFF3A2A
BLANCO = 0xFFF6F1E6
CX = 0.44                       # centro horizontal de la zona segura (15 % derecho libre)
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

AMARILLAS = ["animal", "casa", "gato", "negro", "cuídalo", "cargo", "trato", "pelos", "tres", "pájaro", "viento", "estornudó", "puerta"]
ROJAS = ["diablo", "medianoche", "niño", "perdiste", "nada"]
plan = json.load(open(os.path.join(HERE, "plan.json")))
FPS = plan["fps"]
MK = plan["marks"]


class Video3D(Video):
    """Subtítulos a UNA sola altura en todo el video (0.775): abajo de las caras y arriba del 20 % inferior."""

    # Mezcla de La Llorona v2: la risa de la niña queda a su nivel; el resto de los efectos baja SFX_BAJA dB
    # y los cambios de escena sólo suenan en unas pocas tomas, muy bajos.
    VOZ_NINA = set()
    SFX_BAJA = 7.0
    TRANS_SONIDO = {"s06"}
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


v = Video3D(HERE, audio="narracion_final.mp3", lang="es", tail=plan["duration"] - plan["marks"]["voz_fin"],
            sub_style=dict(font=FONT_ANTON, size=150, y=0.775, kw_pop=0.3, x=CX, maxw=0.74, upper=True, stroke=0.3,
                           color=BLANCO, max_words=1, max_chars=40,
                           keywords={**{k: AMARILLO for k in AMARILLAS}, **{k: ROJO for k in ROJAS}},
                           phrases=[("tu casa", AMARILLO), ("gato negro", AMARILLO), ("a mi cargo", AMARILLO)]))
# subtítulos limpios: sin comas ni puntos (se conservan ¿ ?)
for _wd in v.words:
    _wd["w"] = _wd["w"].replace(",", "").replace(".", "").replace(";", "").replace(":", "")
v.mix_opts = dict(sfx_db=True, amb_db=-37.0, default_db=-28.0, max_db=-16.0)
v.default_fx = dict(grain=0.06, vignette=0.32)
NEUTRO = dict(sat=1.0, contrast=1.02, warm=0.0, bright=0.0)


class Frames3D(ClipBG):
    """Fondo = cuadros 3D ya renderizados (índice global del video)."""

    def __init__(self, folder, t0, t1):
        self.folder, self.f0, self.n, self.freeze, self.offset = folder, int(round(t0 * FPS)), 10 ** 6, False, 0
        self.f1 = int(round(t1 * FPS)) - 1               # último cuadro propio: en un fundido se congela, nunca sale otra toma ni negro
        self._cache = (None, None)

    def frame(self, i):
        g = min(self.f0 + i, self.f1)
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
    """Etiqueta pequeña (CASO REAL · PUERTO RICO 1995), arriba, centrada en la zona segura."""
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
    """Placa oscura arriba con lugar y fecha (TEXAS · 2004)."""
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


def titulo_hook(sid_ini, sid_fin, t_fin, l1, l2, y=0.128):
    """TÍTULO DEL HOOK: la frase completa, 2 líneas en el tercio superior, visible desde el cuadro 0 hasta t_fin.
    l1 / l2: listas de (texto, color). La línea se ajusta al ancho seguro (x 0.04–0.84)."""
    tf, maxw = typeface(FONT_ANTON), W * 0.80

    def linea(c, partes, yy, size):
        f = skia.Font(tf, size)
        w = sum(f.measureText(p) for p, _ in partes)
        if w > maxw:
            size *= maxw / w
            f = skia.Font(tf, size)
            w = sum(f.measureText(p) for p, _ in partes)
        for borde in (True, False):
            x = W * CX - w / 2
            for p, col in partes:
                if borde:
                    st = skia.Paint(AntiAlias=True, Color=0xFF000000, Style=skia.Paint.kStroke_Style, StrokeWidth=size * 0.2, StrokeJoin=skia.Paint.kRound_Join)
                    c.drawString(p, x, yy, f, st)
                else:
                    c.drawString(p, x, yy, f, paint(col))
                x += f.measureText(p)
        return size

    def fn(c, tl, u):
        linea(c, l1, H * (y - 0.012), 140)
        linea(c, l2, H * (y + 0.078), 140)
    for sh in plan["shots"]:
        if sid_ini <= sh["id"] <= sid_fin:
            S[sh["id"]].overlay(0.0, min(sh["t1"], t_fin) - sh["t0"], fn, space="top")


# ------------------------------------------------------------------ tomas desde plan.json
S = {}
for sh in plan["shots"]:
    s = v.shot(sh["t0"], bg=Frames3D(os.path.join(HERE, ".r3d", sh["set"]), sh["t0"], sh["t1"]), cam=Cam(zoom=(1.0, 1.035)), grade=NEUTRO, transition="cut")
    s.end = sh["t1"]
    S[sh["id"]] = s
    s.desc = sh["desc"]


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



for sh in plan["shots"]:
    S[sh["id"]].ambient = "bosque_noche" if sh["set"] == "bosque" else "cabana_noche"


def rel(sid, k):
    return m(k) - S[sid].start


def A(sid, t):
    """Tiempo absoluto de la narración -> relativo a la toma."""
    return t - S[sid].start


# 1. HOOK ----------------------------------------------------------------------------------------------------
titulo_hook("s01", "s03", 2.5, [("EL ", BLANCO), ("DIABLO", ROJO), (" LE TEME", BLANCO)], [("A ESTE ANIMAL", BLANCO)], y=0.146)
for sid in ["s01", "s02", "s03"]:
    label(S[sid], 0.0, 2.5 - S[sid].start, "CUENTO POPULAR", y=0.038, size=34)
s = cam("s01", zoom=(1.03, 1.03)); susto("s01", 0.0, -11); s.sfx(0.05, "risa_diablo", -19)
s.cam.shake = [(s.start, s.start + 0.5, 22)]
s = cam("s02", zoom=(1.03, 1.05), shake=[(0.0, 0.35, 10)]); s.sfx(0.0, "golpe_grave", -19)
s = cam("s03", zoom=(1.0, 1.0)); s.sfx(0.06, "ronroneo", -22)
s = cam("s04", zoom=(1.0, 1.02)); s.sfx(0.0, "ronroneo", -23)
s = cam("s05", zoom=(1.0, 1.0)); s.sfx(0.0, "ronroneo", -22)
# 2. LA CABAÑA -----------------------------------------------------------------------------------------------
s = cam("s06", "fade", zoom=(1.0, 1.02))
s = cam("s07", zoom=(1.0, 1.02)); s.sfx(0.1, "swish", -30)
s = cam("s08", zoom=(1.0, 1.02)); s.sfx(0.1, "chimenea", -26)
# 3. EL ENCARGO ----------------------------------------------------------------------------------------------
Z = (1.0, 1.02)
s = cam("s09", zoom=Z); s.sfx(0.05, "creak", -30)
s = cam("s10", zoom=Z)
s = cam("s11", zoom=Z); s.sfx(0.1, "ronroneo", -25)
s = cam("s12", zoom=Z); s.sfx(0.1, "ropa", -29)
s = cam("s13", zoom=(1.0, 1.0)); s.sfx(0.15, "metal", -34)
s = cam("s14", zoom=Z)
s = cam("s15", zoom=(1.0, 1.0))
s = cam("s16", zoom=Z)
s = cam("s17", zoom=(1.0, 1.0)); s.sfx(0.0, "pasos_hojas", -28)
# 4. MEDIANOCHE ----------------------------------------------------------------------------------------------
s = cam("s18", zoom=(1.0, 1.05)); s.sfx(0.0, "campana_iglesia", -25); s.sfx(0.1, "tictac", -27)
s = cam("s19", zoom=Z)
for _t in MK["velas"]:
    s.sfx(max(0.0, A("s19", _t)), "vela_apagar", -21)
s = cam("s20", zoom=Z)
s = cam("s21", zoom=(1.0, 1.04)); s.sfx(0.0, "tension", -27)
s = cam("s22", zoom=(1.0, 1.04)); s.sfx(0.1, "risa_diablo", -24)
s = cam("s23", zoom=(1.0, 1.0)); susto("s23", 0.06, -12)
s = cam("s24", zoom=(1.0, 1.0))
s = cam("s25", zoom=(1.0, 1.0)); s.sfx(0.0, "huesos", -28)
# 5. EL GATO SALTA -------------------------------------------------------------------------------------------
s = cam("s26", zoom=(1.0, 1.03)); s.sfx(0.0, "whoosh", -25)
s = cam("s27", zoom=(1.0, 1.0), shake=[(0.08, 0.3, 8)]); s.sfx(0.08, "thud", -24)
s = cam("s28", zoom=Z); s.sfx(0.0, "ronroneo", -24)
s = cam("s29", zoom=(1.0, 1.0)); s.sfx(0.05, "boing", -30)
s = cam("s30", zoom=(1.0, 1.0))
s = cam("s31", zoom=(1.0, 1.0)); s.sfx(0.15, "risa_diablo", -23)
s = cam("s32", zoom=(1.0, 1.0)); s.sfx(0.0, "creak", -30)
s = cam("s33", zoom=(1.0, 1.0)); s.sfx(0.0, "golpe_grave", -25)
s = cam("s34", zoom=Z)
# 6. EL TRATO ------------------------------------------------------------------------------------------------
s = cam("s35", zoom=Z); s.sfx(0.15, "pop", -30)
s = cam("s36", zoom=Z); s.sfx(0.0, "ronroneo", -24)
s = cam("s37", zoom=(1.0, 1.0)); s.sfx(0.1, "ropa", -28)
s = cam("s38", zoom=(1.0, 1.0)); s.sfx(0.1, "risa_diablo", -25)
s = cam("s39", zoom=Z)
s = cam("s40", zoom=(1.0, 1.0))
s = cam("s41", zoom=Z)
for _k in range(3):
    s.sfx(0.12 + 0.3 * _k, "fosforo", -28)
# 7. PRIMER INTENTO ------------------------------------------------------------------------------------------
s = cam("s42", zoom=(1.0, 1.0)); s.sfx(0.2, "huesos", -25)
s = cam("s43", zoom=(1.0, 1.0))
s = cam("s44", zoom=Z)
for _id in ("s45", "s46", "s47"):
    s = cam(_id, zoom=(1.0, 1.0)); s.sfx(0.05, "pop", -29)
s = cam("s48", zoom=Z); s.sfx(0.0, "aleteo", -31); s.sfx(0.3, "canto_pajaro", -24)
s = cam("s49", zoom=Z); s.sfx(0.05, "canto_pajaro", -29)
s = cam("s50", zoom=(1.0, 1.0)); s.sfx(0.1, "boing", -30)
# 8. UNO -----------------------------------------------------------------------------------------------------
s = cam("s51", zoom=Z)
s = cam("s52", zoom=(1.0, 1.0)); s.sfx(0.2, "vela_apagar", -20); s.sfx(0.24, "golpe_grave", -25)
big_text(s, 0.24, 9.0, ["1 DE 3"], y=0.155, size=190, cols=[AMARILLO])
s = cam("s53", zoom=(1.0, 1.0))
# 9. SEGUNDO INTENTO -----------------------------------------------------------------------------------------
s = cam("s54", zoom=(1.0, 1.0), shake=[(0.0, 1.2, 6)]); s.sfx(0.05, "gruñido", -26)
s = cam("s55", zoom=Z)
for _id in ("s56", "s57"):
    s = cam(_id, zoom=(1.0, 1.0)); s.sfx(0.05, "pop", -29)
s = cam("s58", zoom=Z); s.sfx(0.1, "creak", -28)
s = cam("s59", zoom=(1.0, 1.0)); s.sfx(0.1, "rafaga", -19); s.sfx(0.14, "thud", -23)
s.cam.shake = [(s.start + 0.14, s.start + 0.5, 12)]
s = cam("s60", zoom=(1.0, 1.0)); s.sfx(0.0, "rafaga", -22)
# 10. DOS ----------------------------------------------------------------------------------------------------
s = cam("s61", zoom=Z); s.sfx(0.0, "ronroneo", -24)
s = cam("s62", zoom=(1.0, 1.0))
s = cam("s63", zoom=(1.0, 1.0)); s.sfx(0.2, "vela_apagar", -20); s.sfx(0.24, "golpe_grave", -25)
big_text(s, 0.24, 9.0, ["2 DE 3"], y=0.155, size=190, cols=[AMARILLO])
# 11. ÚLTIMO INTENTO -----------------------------------------------------------------------------------------
s = cam("s64", zoom=(1.0, 1.0), shake=[(0.42, 0.75, 10)]); s.sfx(0.42, "thud", -22)
s = cam("s65", zoom=(1.0, 1.0)); s.sfx(0.1, "ropa", -25)
s = cam("s66", zoom=(1.0, 1.0)); s.sfx(0.3, "thud", -27)
s = cam("s67", zoom=(1.0, 1.0)); s.sfx(0.0, "tictac", -28)
for _id in ("s68", "s69"):
    s = cam(_id, zoom=(1.0, 1.0)); s.sfx(0.05, "pop", -30)
s = cam("s70", zoom=(1.0, 1.0)); s.sfx(0.0, "tictac", -27); s.sfx(0.7, "tictac", -26)
# 12. EL ESTORNUDO -------------------------------------------------------------------------------------------
s = cam("s71", zoom=(1.0, 1.0)); s.sfx(0.0, "ronroneo", -26)
s = cam("s72", zoom=(1.0, 1.0))
s = cam("s73", zoom=(1.0, 1.0)); s.sfx(max(0.0, S["s74"].start + 0.04 - 0.47 - s.start), "estornudo", -15)
s = cam("s74", zoom=(1.0, 1.0), shake=[(0.03, 0.6, 26)]); s.sfx(0.04, "golpe_grave", -21)
s = cam("s75", zoom=(1.0, 1.0)); s.sfx(0.0, "boing", -28)
s = cam("s76", zoom=(1.0, 1.0)); s.sfx(0.2, "vela_apagar", -20); s.sfx(0.24, "golpe_grave", -25)
big_text(s, 0.24, 9.0, ["3 DE 3"], y=0.155, size=190, cols=[ROJO])
# 13. PERDISTE -----------------------------------------------------------------------------------------------
s = cam("s77", zoom=(1.0, 1.0)); s.sfx(0.0, "ronroneo", -25)
s = cam("s78", zoom=Z)
s = cam("s79", zoom=Z)
s = cam("s80", zoom=(1.0, 1.0)); s.sfx(0.1, "creak", -26)
# 14. EL BERRINCHE -------------------------------------------------------------------------------------------
s = cam("s81", zoom=(1.0, 1.0), shake=[(0.0, 0.95, 14)]); s.sfx(0.45, "grito_diablo", -17)
s = cam("s82", zoom=(1.0, 1.0), shake=[(0.0, 0.7, 10)])
for _k in range(4):
    s.sfx(0.05 + 0.17 * _k, "thud", -27)
s = cam("s83", zoom=(1.0, 1.0), shake=[(0.0, 0.68, 14)]); s.sfx(0.05, "platos_caen", -23); s.sfx(0.0, "rumble", -27)
s = cam("s84", zoom=(1.0, 1.0), shake=[(0.0, 0.5, 8)]); s.sfx(0.0, "thud", -26); s.sfx(0.3, "thud", -29)
s = cam("s85", zoom=(1.0, 1.0)); s.sfx(0.0, "gruñido", -29)
s = cam("s86", zoom=Z)
s = cam("s87", zoom=(1.0, 1.0)); s.sfx(0.05, "footsteps", -29)
s = cam("s88", zoom=(1.0, 1.0), shake=[(0.42, 0.8, 18)]); s.sfx(0.42, "portazo", -15)
# 15. LA NADA ------------------------------------------------------------------------------------------------
s = cam("s89", "fade", zoom=(1.0, 1.03))
s = cam("s90", zoom=(1.0, 1.03)); s.sfx(0.3, "tension", -30)
s = cam("s91", zoom=(1.0, 1.03))
s = cam("s92", zoom=(1.0, 1.0)); s.sfx(0.05, "risa_diablo", -26)
s = cam("s93", zoom=(1.0, 1.0)); s.sfx(0.4, "boing", -30)
s = cam("s94", zoom=(1.0, 1.03))
s = cam("s95", zoom=(1.0, 1.0)); s.sfx(0.0, "ronroneo", -25)
# 16. CIERRE DEL CANAL: último cuadro = cuadro 0 (bucle) -------------------------------------------------------
s = cam("s96", zoom=(1.03, 1.03)); s.sfx(0.05, "maullido", -16)
assert not os.path.exists(os.path.join(HERE, "..", "..", "logo_canal.png")), "ya existe logo_canal.png: ponerlo en el cierre"
big_text(s, 0.0, s.end - s.start + 9, ["SÍGUEME PARA", "MÁS LEYENDAS"], y=0.105, size=140, cols=[BLANCO, ROJO])

SIN_ZOOM = {"s01", "s02", "s03", "s05"} | {x["id"] for x in plan["shots"] if x["id"] >= "s09" and S[x["id"]].cam.zoom == (1.0, 1.0)}      # orejas, cuernos y rótulos completos: sin acercamiento
# margen para el temblor: con sacudida el encuadre nunca enseña el borde del cuadro (línea negra)
for _s in v.shots:
    if _s.cam.shake:
        _s.cam.zoom = tuple(z + (0.015 if max(q[2] for q in _s.cam.shake) < 10 else 0.03) for z in _s.cam.zoom)
# acercamientos rápidos de cámara en las palabras clave (nada en las tomas que ya traen golpe propio)
for _wd in v.words:
    if _wd["w"].lower() in ROJAS + AMARILLAS:
        _s = next((x for x in v.shots if x.start <= _wd["start"] < x.end), None)
        if _s is not None and _s not in [S[k] for k in SIN_ZOOM] and not any(abs(pt - _wd["start"]) < 0.5 for pt, _ in _s.cam.punch):
            _s.cam.punch.append((_wd["start"], 0.07))

for sh in plan["shots"]:
    if sh["set"] == "sala" and sh["id"] >= "s89":
        S[sh["id"]].ambient = "room"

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
