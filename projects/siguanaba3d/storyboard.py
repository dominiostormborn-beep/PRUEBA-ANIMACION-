"""La Siguanaba — leyenda de Centroamérica. Misteriosa y seductora al principio, aterradora al final; nada gráfico. Estilo Gomitas 3D.

  python3 projects/siguanaba3d/plan.py                      # tomas ancladas a la narración -> plan.json
  python3 projects/siguanaba3d/render3d.py [--t0 0 --t1 8]  # cuadros 3D
  python3 projects/siguanaba3d/storyboard.py [--preview 8]  # montaje -> final.mp4 (o prueba_8s.mp4)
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

AMARILLAS = ["espaldas", "hermosa", "ríos", "cabello", "blanco", "sonrió"]
ROJAS = ["cara", "engañan", "oscuro", "vuelta", "caballo", "ojos", "rojos", "razón", "asiguanados", "siguanaba"]
plan = json.load(open(os.path.join(HERE, "plan.json")))
FPS = plan["fps"]
MK = plan["marks"]


class Video3D(Video):
    """Subtítulos a UNA sola altura en todo el video (0.775): abajo de las caras y arriba del 20 % inferior."""

    # Mezcla de La Llorona v2: la risa de la niña queda a su nivel; el resto de los efectos baja SFX_BAJA dB
    # y los cambios de escena sólo suenan en unas pocas tomas, muy bajos.
    VOZ_NINA = set()
    SFX_BAJA = 7.0
    TRANS_SONIDO = {"s07"}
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
                           phrases=[("no la sigas", ROJO)]))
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
    S[sh["id"]].ambient = "rio_valle" if sh["set"] == "aereo" else "noche_monte"


def rel(sid, k):
    return m(k) - S[sid].start


def A(sid, t):
    """Tiempo absoluto de la narración -> relativo a la toma."""
    return t - S[sid].start


# 1. HOOK ----------------------------------------------------------------------------------------------------
titulo_hook("s01", "s02", 2.5, [("NUNCA LE VEAS", BLANCO)], [("LA ", BLANCO), ("CARA", ROJO)], y=0.146)
for sid in ["s01", "s02"]:
    label(S[sid], 0.0, S["s02"].end - S[sid].start + 9, "LEYENDA DE CENTROAMÉRICA", y=0.038, size=34)
s = cam("s01", zoom=(1.0, 1.0)); s.sfx(0.1, "swish", -30)
s.cam.zoom = (1.02, 1.05)
s = cam("s02", zoom=(1.0, 1.04)); s.sfx(0.15, "ropa", -28)
s = cam("s03", zoom=(1.0, 1.05)); s.sfx(0.0, "tension", -27)
s = cam("s04", zoom=(1.0, 1.02)); susto("s04", 0.0, -11); s.sfx(0.0, "relincho", -17)          # EL CAMBIO DE CARA
s.cam.shake = [(s.start, s.start + 0.6, 24)]
flash(s, 0.0, 0.12, col=0xFFFF4030, a0=0.4)
s = cam("s05", zoom=(1.0, 1.05), shake=[(0.0, 0.8, 13)], punch=[(A("s05", MK["cara"]), 0.07)]); s.sfx(0.0, "risa_caballo", -20)
s = cam("s06", zoom=(1.03, 1.05))
# 2. LOS RÍOS DE CENTROAMÉRICA ----------------------------------------------------------------------------------
s = cam("s07", "fade", zoom=(1.0, 1.03))
s = cam("s08", zoom=(1.0, 1.04)); s.sfx(0.05, "aleteo", -27)
s = cam("s09", zoom=(1.0, 1.03))
s = cam("s10", zoom=(1.0, 1.04))
s = cam("s11", zoom=(1.0, 1.04)); s.sfx(0.15, "ropa", -29)
s = cam("s12", zoom=(1.0, 1.04)); s.sfx(0.0, "swish", -29)
s = cam("s13", zoom=(1.0, 1.02)); s.sfx(A("s13", MK["blanco"]), "golpe_grave", -23)          # el reflejo es otro
s.cam.shake = [(MK["blanco"], MK["blanco"] + 0.32, 7)]
s = cam("s14", zoom=(1.0, 1.04))
# 3. LOS HOMBRES QUE ANDAN SOLOS ------------------------------------------------------------------------------
s = cam("s15", "fade", zoom=(1.0, 1.02)); s.sfx(0.1, "pasos_hojas", -27)
s = cam("s16", zoom=(1.0, 1.02)); s.sfx(0.0, "pasos_hojas", -27)
s = cam("s17", zoom=(1.0, 1.0)); s.sfx(0.0, "grava", -31)
s = cam("s18", zoom=(1.0, 1.0)); s.sfx(0.1, "ropa", -28)
s = cam("s19", zoom=(1.0, 1.0)); s.sfx(0.0, "tension", -29)
# 4. UNA NOCHE: música de fiesta que se va quedando atrás -----------------------------------------------------
s = cam("s20", "fade", zoom=(1.0, 1.02)); s.sfx(0.0, "fiesta_lejos", -24)
s = cam("s21", zoom=(1.0, 1.02)); s.sfx(0.1, "grava", -29)
s = cam("s22", zoom=(1.0, 1.0))
s = cam("s23", zoom=(1.0, 1.0))
s = cam("s24", zoom=(1.0, 1.04)); s.sfx(A("s24", MK["volteo"]), "ropa", -30)
s = cam("s25", zoom=(1.0, 1.04)); s.sfx(0.0, "tension", -29)
s = cam("s26", zoom=(1.0, 1.03)); s.sfx(0.15, "pasos_hojas", -30)
s = cam("s27", zoom=(1.0, 1.0))
# 5. LA SIGUIÓ ------------------------------------------------------------------------------------------------
s = cam("s28", zoom=(1.0, 1.0)); s.sfx(0.0, "pasos_hojas", -26)
s = cam("s29", zoom=(1.0, 1.02)); s.sfx(0.0, "pasos_hojas", -27)
s = cam("s30", zoom=(1.0, 1.03)); s.sfx(0.0, "latido_criatura", -24); s.sfx(0.85, "latido_criatura", -23)
# 6. SE DETUVO: silencio total mientras se da la vuelta ---------------------------------------------------------
s = cam("s31", zoom=(1.0, 1.03))
s = cam("s32", zoom=(1.0, 1.0))
s = cam("s33", zoom=(1.0, 1.02)); s.ambient = None
s = cam("s34", zoom=(1.0, 1.02)); s.ambient = None
# 7. LA REVELACIÓN --------------------------------------------------------------------------------------------
s = cam("s35", zoom=(1.0, 1.04)); s.sfx(0.0, "tension", -25)
s = cam("s36", zoom=(1.0, 1.0)); s.sfx(0.1, "latido_criatura", -22)
s = cam("s37", zoom=(1.0, 1.02)); susto("s37", 0.0, -11); s.sfx(0.0, "relincho", -16)          # EL MOMENTO MÁS IMPACTANTE
s.cam.shake = [(s.start, s.start + 0.76, 28)]; flash(s, 0.0, 0.13, col=0xFFFF4030, a0=0.45)
s = cam("s38", zoom=(1.0, 1.03), shake=[(0.0, 0.9, 12)]); s.sfx(A("s38", MK["cara_caballo"]), "golpe_grave", -20)
s = cam("s39", zoom=(1.0, 1.04), punch=[(A("s39", MK["rojos"]), 0.06)]); s.sfx(0.0, "golpe_grave", -21)
s = cam("s40", zoom=(1.0, 1.03), shake=[(0.0, 0.63, 15)]); s.sfx(0.0, "risa_caballo", -18)
s = cam("s41", zoom=(1.0, 1.0), shake=[(0.0, 0.6, 9)])
s = cam("s42", zoom=(1.0, 1.03)); s.sfx(0.0, "aleteo", -22)
s = cam("s43", zoom=(1.0, 1.02), shake=[(0.0, 0.9, 8)]); s.sfx(0.0, "pasos_hojas", -24)
s = cam("s44", zoom=(1.0, 1.02), shake=[(0.44, 0.7, 14)]); s.sfx(0.44, "thud", -20); s.sfx(0.42, "pasos_hojas", -27)
# 8. LOS ASIGUANADOS --------------------------------------------------------------------------------------------
s = cam("s45", "fade", zoom=(1.0, 1.03)); s.sfx(0.05, "campana_iglesia", -23)
s = cam("s46", zoom=(1.0, 1.03))
s = cam("s47", zoom=(1.0, 1.02)); s.sfx(0.05, "murmullo", -27); s.sfx(0.2, "campana_iglesia", -27)
s = cam("s48", zoom=(1.0, 1.0)); s.sfx(0.05, "ropa", -30)
s = cam("s49", zoom=(1.0, 1.02), punch=[(A("s49", MK["asig"]), 0.05)]); s.sfx(A("s49", MK["asig"]), "golpe_grave", -22)
big_text(s, max(0.0, A("s49", MK["asig"])), s.end - s.start + 9, ["ASIGUANADOS"], y=0.135, size=158, cols=[ROJO])
# 9. EL MAPA Y LA ABUELA ----------------------------------------------------------------------------------------
s = cam("s50", "fade", zoom=(1.0, 1.0)); s.sfx(A("s50", MK["gua"]), "golpe_grave", -26); s.sfx(A("s50", MK["sal"]), "golpe_grave", -26)
s = cam("s51", zoom=(1.0, 1.0)); s.sfx(A("s51", MK["hon"]), "golpe_grave", -26); s.sfx(A("s51", MK["sur"]), "golpe_grave", -26)
s = cam("s52", zoom=(1.0, 1.04)); s.sfx(A("s52", 54.04), "relincho", -29)
s = cam("s53", "fade", zoom=(1.0, 1.02)); s.sfx(0.25, "ropa", -29)
s = cam("s54", zoom=(1.0, 1.03))
s = cam("s55", zoom=(1.0, 1.02)); s.sfx(0.1, "ropa", -30)
s = cam("s56", zoom=(1.0, 1.02)); s.sfx(0.2, "tension", -28)
s = cam("s57", zoom=(1.0, 1.02)); s.sfx(A("s57", MK["sigas"]), "golpe_grave", -25)
# 10. PREGUNTA Y CIERRE DEL CANAL ---------------------------------------------------------------------------------
s = cam("s58", zoom=(1.0, 1.0)); s.sfx(0.0, "tension", -28)
big_text(s, 0.05, s.end - s.start + 9, ["¿LA SEGUIRÍAS?"], y=0.105, size=142, cols=[AMARILLO])
s = cam("s59", zoom=(1.0, 1.02)); susto("s59", 0.08, -12); s.sfx(0.06, "relincho", -18)
s.cam.shake = [(s.start + 0.08, s.start + 0.63, 22)]; flash(s, 0.07, 0.12, col=0xFFFF4030, a0=0.4)
s = cam("s60", zoom=(1.02, 1.02))
logo = os.path.join(HERE, "logo_canal.png")
assert not os.path.exists(logo), "hay logo_canal.png: colocarlo en el cierre"
big_text(s, 0.0, s.end - s.start + 9, ["SÍGUEME PARA", "MÁS LEYENDAS"], y=0.105, size=140, cols=[BLANCO, ROJO])

# ambiente del pueblo: al amanecer no hay grillos, sólo la brisa del valle
for _id in ["s45", "s46", "s47", "s48", "s49"]:
    S[_id].ambient = "rio_valle"
SIN_ZOOM = {"s17", "s18", "s19", "s22", "s23", "s27", "s28", "s32", "s36", "s41", "s48", "s50", "s51", "s60"}      # sombreros y rótulos completos: sin acercamiento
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
