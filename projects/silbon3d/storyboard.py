"""El Silbón — leyenda llanera (Venezuela y Colombia). Terror oscuro y misterioso, nada gráfico. Estilo Gomitas 3D.

  python3 projects/silbon3d/plan.py                      # tomas ancladas a la narración -> plan.json
  python3 projects/silbon3d/render3d.py [--t0 0 --t1 8]  # cuadros 3D
  python3 projects/silbon3d/storyboard.py [--preview 8]  # montaje -> final.mp4 (o prueba_8s.mp4)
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

AMARILLAS = ["venezuela", "colombia", "joven", "padre", "abuelo", "venado", "perros", "llanos", "silbando", "saco", "lejos", "escuchado"]
ROJAS = ["huesos", "amanecer", "espanto", "silbón", "furia", "vida", "maldijo", "eternidad", "silbido", "cerca", "junto", "despierta"]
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
                           phrases=[("do re mi fa sol la si", AMARILLO), ("sin nada", AMARILLO), ("uno por uno", AMARILLO)]))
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
        linea(c, l1, H * (y - 0.012), 150)
        linea(c, l2, H * (y + 0.085), 150)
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
    S[sh["id"]].ambient = "llano_noche" if sh["set"] == "casa" or sh["t0"] > 35 or sh["id"] == "s11" else "llano_tarde"


def rel(sid, k):
    return m(k) - S[sid].start


def A(sid, t):
    """Tiempo absoluto de la narración -> relativo a la toma."""
    return t - S[sid].start


def nota(s, t0, i):
    """Nota musical luminosa que sube por la pantalla (cada una más alta y de otro tono)."""
    col = [0xFF9CFFB0, 0xFFB8FF8A, 0xFFE6FF7A, 0xFFFFE86A, 0xFFFFD24A, 0xFFFFB04A, 0xFFFF6A4A][i]
    x0 = W * [0.16, 0.74, 0.18, 0.76, 0.17, 0.74, 0.15][i]

    def fn(c, tl, u):
        q = tl - t0
        if q < 0:
            return
        a = min(1.0, q / 0.06)
        k = min(1.0, q / 0.12)
        esc = 1.5 * (0.6 + 0.4 * k + 0.25 * np.sin(np.pi * k))
        x = x0 + 26 * np.sin(q * 6 + i)
        y = H * (0.47 - 0.02 * i) - 330 * q
        p = skia.Path()
        p.addOval(skia.Rect.MakeXYWH(-46, -32, 78, 58))
        p.addRect(skia.Rect.MakeXYWH(20, -190, 13, 190))
        p.moveTo(33, -190); p.cubicTo(44, -140, 96, -128, 78, -62); p.cubicTo(78, -104, 50, -118, 33, -122); p.close()
        c.save(); c.translate(x, y); c.rotate(8 * np.sin(q * 5 + i)); c.scale(esc, esc)
        for sig, al in ((34, 0.75), (14, 0.8)):
            g = paint(col, a * al); g.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, sig)); c.drawPath(p, g)
        st = skia.Paint(AntiAlias=True, Color=0xFF10140C, Style=skia.Paint.kStroke_Style, StrokeWidth=9, StrokeJoin=skia.Paint.kRound_Join); st.setAlphaf(a)
        c.drawPath(p, st); c.drawPath(p, paint(col, a)); c.restore()
    s.overlay(0.0, s.end - s.start, fn, space="top")


def ondas(s, t0, t1):
    """Ondas de sonido que entran por los lados (silbido cerca)."""
    def fn(c, tl, u):
        for k in range(5):
            q = (tl - t0) * 1.6 - k * 0.22
            if not 0 < q < 1:
                continue
            for lado in (-1, 1):
                cx, r = W * (0.5 - lado * 0.62), 120 + 520 * q
                p = skia.Paint(AntiAlias=True, Color=0xFFD8FFE0, Style=skia.Paint.kStroke_Style, StrokeWidth=11 * (1 - q) + 2)
                p.setAlphaf(0.75 * (1 - q))
                c.drawArc(skia.Rect.MakeXYWH(cx - r, H * 0.36 - r, 2 * r, 2 * r), -38 if lado > 0 else 142, 76, False, p)
    s.overlay(t0, t1, fn, space="top")


# 1. HOOK -----------------------------------------------------------------------------------------------------
s = cam("s01", zoom=(1.0, 1.0))                        # el Silbón TENEBROSO ya iluminado en el cuadro 0
susto("s01", 0.0, -18)
s.sfx(0.14, "huesos", -22)
s = cam("s02", zoom=(1.0, 1.05), punch=[(0.0, 0.04)])
for k in range(4):                                      # un golpecito por cada hueso que pone en el suelo
    s.sfx(max(0.0, 1.2 + (k - 0.55) * 0.41 + 0.2 - s.start), "huesos", -23)
titulo_hook("s01", "s02", 2.5, [("SI ESCUCHAS CONTAR HUESOS…", BLANCO)], [("ALGUIEN ", BLANCO), ("MORIRÁ", ROJO)])
for sid in ["s01", "s02"]:
    label(S[sid], 0.0, S["s02"].end - S[sid].start + 9, "LEYENDA LLANERA", y=0.052, size=34)
s = cam("s03", zoom=(1.0, 1.06)); s.sfx(0.45, "tension", -28)
s = cam("s04", zoom=(1.0, 1.05), punch=[(0.0, 0.05)]); s.sfx(0.0, "tictac", -23)
s = cam("s05", zoom=(1.0, 1.06)); s.sfx(0.15, "golpe_grave", -24); s.sfx(0.4, "ropa", -28)
s = cam("s06", "fade", zoom=(1.0, 1.05)); s.sfx(0.1, "gallo", -30)
# 2. LOS LLANOS -----------------------------------------------------------------------------------------------
s = cam("s07", "flash", zoom=(1.0, 1.04)); s.sfx(0.35, "mugido", -28)
big_text(s, 0.0, S["s08"].end - s.start, ["LLANOS DE VENEZUELA", "Y COLOMBIA"], y=0.105, size=104, cols=[AMARILLO, BLANCO])
s = cam("s08", zoom=(1.0, 1.05)); s.sfx(0.05, "aleteo", -26)
big_text(s, 0.0, s.end - s.start, ["LLANOS DE VENEZUELA", "Y COLOMBIA"], y=0.105, size=104, cols=[AMARILLO, BLANCO])

s = cam("s09", zoom=(1.0, 1.03)); s.sfx(0.75, "golpe_grave", -24)
s = cam("s10", zoom=(1.0, 1.04)); s.sfx(0.0, "mugido", -26); s.sfx(0.2, "ropa", -27)
s = cam("s11", zoom=(1.0, 1.04)); s.sfx(0.1, "tension", -26)
# 3. EL JOVEN Y SU PADRE --------------------------------------------------------------------------------------
s = cam("s12", "fade", zoom=(1.0, 1.03)); s.sfx(0.2, "creak", -28)
s = cam("s13"); s.sfx(A("s13", 14.6), "thud", -24); s.sfx(A("s13", 14.7), "drop", -26)
s = cam("s14", zoom=(1.0, 1.05)); s.sfx(0.2, "ropa", -27)
s = cam("s15"); s.sfx(0.1, "swish", -28)
s = cam("s16", zoom=(1.0, 1.04)); s.sfx(0.25, "ropa", -30)
s = cam("s17"); s.sfx(0.05, "grava", -28)
s = cam("s18"); s.sfx(0.1, "grava", -29)
s = cam("s19"); s.sfx(A("s19", 21.62), "creak", -28)
# 4. LA FURIA (nada se ve: grito lejano, pájaros y el sombrero que cae) ----------------------------------------
s = cam("s20", zoom=(1.0, 1.06), shake=[(0.35, 1.1, 5)]); s.sfx(0.1, "tension", -24)
s = cam("s21", zoom=(1.0, 1.05)); s.sfx(0.05, "golpe_grave", -23)
s = cam("s22", zoom=(1.0, 1.04)); s.sfx(0.0, "grito_lejano", -22); s.sfx(0.05, "aleteo", -24)
s = cam("s23", zoom=(1.0, 1.05)); s.sfx(A("s23", 25.42), "thud", -22)
# 5. LA MALDICIÓN ---------------------------------------------------------------------------------------------
s = cam("s24", zoom=(1.0, 1.04)); s.sfx(0.05, "grava", -27)
s = cam("s25", zoom=(1.0, 1.05)); s.sfx(0.1, "creak", -26); s.sfx(0.7, "creak", -28)
s = cam("s26", zoom=(1.0, 1.05)); s.sfx(A("s26", 29.42), "latigo_lejos", -24)
s = cam("s27", zoom=(1.0, 1.04), shake=[(0.12, 0.5, 9)]); s.sfx(0.1, "trueno", -20)
flash(s, A("s27", 30.2), 0.16, a0=0.45); flash(s, A("s27", 30.66), 0.14, a0=0.3)
s = cam("s28", zoom=(1.0, 1.03))
for k in range(5):
    s.sfx(0.3 + k * 0.2, "huesos", -25)
flash(s, A("s28", 32.1), 0.14, a0=0.25)
s = cam("s29", shake=[(A("s29", 32.8), A("s29", 33.1), 9)]); s.sfx(A("s29", 32.8), "thud", -20); s.sfx(A("s29", 32.82), "huesos", -23)
s = cam("s30", zoom=(1.0, 1.05), shake=[(0.0, 0.7, 6)]); s.sfx(0.0, "riser", -27)
flash(s, A("s30", 33.88), 0.2, a0=0.5)
s = cam("s31", zoom=(1.0, 1.05)); susto("s31", 0.0, -18); flash(s, 0.0, 0.16, a0=0.45)
# 6. LOS PERROS -----------------------------------------------------------------------------------------------
s = cam("s32"); s.sfx(0.25, "perros", -20)
s = cam("s33", zoom=(1.0, 1.05)); s.sfx(0.1, "perros", -21)
s = cam("s34"); s.sfx(0.0, "huesos", -24); s.sfx(0.3, "huesos", -25)
s = cam("s35"); s.sfx(0.0, "perros", -24); s.sfx(0.4, "huesos", -25)
# 7. EL SILBIDO: una toma y una nota musical luminosa por cada nota --------------------------------------------
s = cam("s36", "fade", zoom=(1.0, 1.03)); s.sfx(0.2, "grava", -30)
s = cam("s37", zoom=(1.0, 1.04)); s.sfx(0.2, "huesos", -28)
s = cam("s38", zoom=(1.0, 1.04)); s.sfx(A("s38", 41.15), "silbido_lejos", -26)
for i, (sid, n) in enumerate([("s39", "do"), ("s40", "re"), ("s41", "mi"), ("s42", "fa"), ("s43", "sol"), ("s44", "la"), ("s45", "si")]):
    s = cam(sid, zoom=(1.0, 1.05), punch=[(0.0, 0.05)])
    k0 = max(0.0, m(n) - s.start - 0.02)
    s.sfx(k0, "silbido_" + n, -19)
    nota(s, k0, i)
S["s42"].sfx(0.05, "huesos", -25)
S["s45"].sfx(0.0, "golpe_grave", -22)
# 8. CERCA / LEJOS --------------------------------------------------------------------------------------------
s = cam("s46", zoom=(1.0, 1.03)); s.sfx(0.1, "grava", -28)
s = cam("s47", zoom=(1.0, 1.05), shake=[(0.0, 0.7, 7)]); s.sfx(0.0, "silbido_cerca", -16)
ondas(s, 0.0, 0.95)
s = cam("s48", zoom=(1.0, 1.05)); s.sfx(0.0, "golpe_grave", -26)
s = cam("s49", zoom=(1.0, 1.05)); s.sfx(A("s49", 50.5), "silbido_lejos", -29)
s = cam("s50", zoom=(1.0, 1.05)); s.sfx(0.0, "latido_criatura", -22)
s = cam("s51", zoom=(1.0, 1.05)); susto("s51", 0.0, -16)
# 9. LOS HUESOS -----------------------------------------------------------------------------------------------
s = cam("s52", "fade", zoom=(1.0, 1.03)); s.sfx(0.1, "grava", -28)
s = cam("s53"); s.sfx(A("s53", 54.95), "thud", -23); s.sfx(A("s53", 54.97), "huesos", -23)
s = cam("s54", zoom=(1.0, 1.05)); s.sfx(A("s54", 55.7), "huesos", -22)
s = cam("s55", zoom=(1.0, 1.05), punch=[(0.0, 0.05)]); s.sfx(0.0, "golpe_grave", -22)
for k in range(4):
    s.sfx(max(0.0, A("s55", 55.9 + (k + 2) * 0.27 + 0.15)), "huesos", -23)
s = cam("s56", zoom=(1.0, 1.05)); s.sfx(0.2, "tension", -26)
s = cam("s57", "fade", zoom=(1.0, 1.04)); s.sfx(0.05, "gallo", -27)
s = cam("s58", zoom=(1.0, 1.04)); s.sfx(0.1, "ropa", -27)
s = cam("s59", zoom=(1.0, 1.05)); s.sfx(0.05, "golpe_grave", -25)
# 10. PREGUNTA Y CIERRE DEL CANAL -------------------------------------------------------------------------------
s = cam("s60", zoom=(1.0, 1.0)); s.sfx(0.0, "golpe_grave", -23); s.sfx(0.4, "huesos", -25)
s.cam.zoom = (1.03, 1.03)
big_text(s, 0.08, s.end - s.start + 9, ["¿LA HABÍAS", "ESCUCHADO?"], y=0.105, size=140, cols=[BLANCO, AMARILLO])
s = cam("s61", zoom=(1.0, 1.0)); s.sfx(0.05, "swish", -29)
s.cam.zoom = (1.03, 1.03)
logo = os.path.join(HERE, "logo_canal.png")
assert not os.path.exists(logo), "hay logo_canal.png: colocarlo en el cierre"
big_text(s, 0.0, s.end - s.start + 9, ["SÍGUEME PARA", "MÁS LEYENDAS"], y=0.105, size=140, cols=[BLANCO, ROJO])

# margen para el temblor: con sacudida el encuadre nunca enseña el borde del cuadro (línea negra)
for _s in v.shots:
    if _s.cam.shake:
        _s.cam.zoom = tuple(z + 0.03 for z in _s.cam.zoom)
# acercamientos rápidos de cámara en las palabras clave (nada en las tomas que ya traen golpe propio)
for _wd in v.words:
    if _wd["w"].lower() in ROJAS + AMARILLAS:
        _s = next((x for x in v.shots if x.start <= _wd["start"] < x.end), None)
        if _s is not None and not any(abs(pt - _wd["start"]) < 0.5 for pt, _ in _s.cam.punch):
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
