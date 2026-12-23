"""El Chupacabras — caso real (Puerto Rico 1995 → Texas 2004). Misterio rural con giro investigativo. Estilo Gomitas 3D.

Los escenarios son three.js (projects/chupacabras3d/sets/*.html) renderizados cuadro a cuadro por render3d.py según plan.json;
aquí se montan sobre la narración con subtítulos de una palabra, rótulos, grano y efectos de sonido bajos
(mismas reglas de mezcla que La Llorona v2: efectos bajos y pocos sonidos de cambio de escena).

  python3 projects/chupacabras3d/plan.py                      # tomas ancladas a la narración -> plan.json
  python3 projects/chupacabras3d/render3d.py [--t0 0 --t1 8]  # cuadros 3D
  python3 projects/chupacabras3d/storyboard.py [--preview 8]  # montaje -> final.mp4 (o prueba_8s.mp4)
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

AMARILLAS = ["ocho", "espinas", "méxico", "centroamérica", "texas", "coyote", "sarna", "película", "verano", "adn", "normal"]
ROJAS = ["chupacabras", "sangre", "agujeros", "gota", "ojos", "colmillos", "dispararon", "criatura", "mundo"]
plan = json.load(open(os.path.join(HERE, "plan.json")))
FPS = plan["fps"]
MK = plan["marks"]


class Video3D(Video):
    """Subtítulos a UNA sola altura en todo el video (0.775): abajo de las caras y arriba del 20 % inferior."""

    # Mezcla de La Llorona v2: la risa de la niña queda a su nivel; el resto de los efectos baja SFX_BAJA dB
    # y los cambios de escena sólo suenan en unas pocas tomas, muy bajos.
    VOZ_NINA = {"escopeta", "gruñido"}          # disparo (−16 dB, único más fuerte) y gruñido (máx −20 dB) quedan a su nivel
    SFX_BAJA = 7.0
    TRANS_SONIDO = {"c06", "c20", "c35", "c42", "c54"}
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
            sub_style=dict(font=FONT_ANTON, size=150, y=0.775, kw_pop=0.3, x=CX, maxw=0.74, upper=True, stroke=0.3,
                           color=BLANCO, max_words=1, max_chars=40,
                           keywords={**{k: AMARILLO for k in AMARILLAS}, **{k: ROJO for k in ROJAS}},
                           phrases=[("dos patas", AMARILLO), ("estados unidos", AMARILLO)]))
# subtítulos limpios: sin comas ni puntos (se conservan ¿ ?)
for _wd in v.words:
    _wd["w"] = _wd["w"].replace(",", "").replace(".", "").replace(";", "").replace(":", "")
v.mix_opts = dict(sfx_db=True, amb_db=-37.0, default_db=-28.0, max_db=-16.0)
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


def acecho(s):
    """Vista desde los ojos de la criatura: bordes rojos que laten."""
    def fn(c, tl, u):
        k = 0.5 + 0.12 * abs(np.sin(tl * 9))
        p = skia.Paint(AntiAlias=True)
        p.setShader(skia.GradientShader.MakeRadial((W / 2, H * 0.46), H * 0.62, [0x00000000, 0x00000000, skia.Color(150, 10, 0, int(255 * k))], [0.0, 0.5, 1.0]))
        c.drawRect(skia.Rect.MakeWH(W, H), p)
    s.overlay(0.0, s.end - s.start, fn, space="top")


# ------------------------------------------------------------------ tomas desde plan.json
S = {}
for sh in plan["shots"]:
    s = v.shot(sh["t0"], bg=Frames3D(os.path.join(HERE, ".r3d", sh["set"]), sh["t0"]), cam=Cam(zoom=(1.0, 1.035)), grade=NEUTRO, transition="cut")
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



NOCHE, AMANECER, DIA, LAB, MESA, TEXAS, RANCHO = "pr_noche", "pr_amanecer", "pr_dia", "lab", "room", "texas_tarde", "rancho_noche"


def amb_default():
    """Ambiente por escenario / hora (el del Puerto Rico depende de la toma)."""
    noche = {"c01", "c02", "c03", "c16", "c27", "c34"}
    dia = {"c20", "c21", "c22", "c23"}
    for sh in plan["shots"]:
        st, sid = sh["set"], sh["id"]
        S[sid].ambient = {"lab": LAB, "mesa": MESA, "texas": TEXAS, "rancho": RANCHO}.get(st) or (
            NOCHE if sid in noche else DIA if sid in dia else AMANECER)


amb_default()


def rel(sid, k):
    return m(k) - S[sid].start


def apar(sid, t_rel, db=-18, gru=True):
    """Aparición del Chupacabras: golpe grave + temblor (y gruñido bajo, máx −20 dB)."""
    susto(sid, t_rel, db)
    if gru:
        S[sid].sfx(t_rel + 0.05, "gruñido", -22)


# 1. HOOK · "Lo llamaron Chupacabras... pero sus víctimas tenían toda su sangre" ------------------------------
s = cam("c01", zoom=(1.0, 1.02))                       # el tenebroso ya iluminado en el cuadro 0
apar("c01", 0.0, -18)
s.sfx(0.0, "latido_criatura", -30)
s = cam("c02", zoom=(1.0, 1.06), shake=[(0.0, 0.3, 4)]); s.sfx(0.05, "wind", -30)
s = cam("c03", zoom=(1.0, 1.05), punch=[(0.0, 0.04)]); s.sfx(0.05, "golpe_grave", -24)
s = cam("c04", zoom=(1.0, 1.05)); s.sfx(0.1, "pitidos", -31)
s = cam("c05", zoom=(1.0, 1.04)); s.sfx(rel("c05", "sangre1") + 0.1, "sello", -24)
for sid in ["c01", "c02", "c03", "c04", "c05"]:
    label(S[sid], 0.0, S["c05"].end - S[sid].start, "CASO REAL · PUERTO RICO 1995")
# 2. PUERTO RICO · MARZO 1995 · las ocho ovejas -------------------------------------------------------------
s = cam("c06", "flash", zoom=(1.0, 1.06)); s.sfx(0.2, "gallo", -30)
big_text(s, 0.05, S["c07"].end - s.start, ["PUERTO RICO", "· MARZO 1995 ·"], y=0.105, size=104, cols=[AMARILLO, BLANCO])
s = cam("c07", zoom=(1.0, 1.05)); s.sfx(0.2, "balido", -32)
big_text(s, 0.0, s.end - s.start, ["PUERTO RICO", "· MARZO 1995 ·"], y=0.105, size=104, cols=[AMARILLO, BLANCO])
s = cam("c08", zoom=(1.0, 1.04)); s.sfx(0.0, "grava", -31)
s = cam("c09", "whip", zoom=(1.0, 1.08)); s.sfx(0.6, "tension", -30)
s = cam("c10", zoom=(1.0, 1.05), punch=[(0.0, 0.05)]); s.sfx(0.0, "golpe_grave", -25)
s = cam("c11", zoom=(1.0, 1.05))
s = cam("c12", "whip", zoom=(1.0, 1.06))
s = cam("c13", zoom=(1.0, 1.1)); s.sfx(0.2, "tension_fria", -30)
s = cam("c14", zoom=(1.0, 1.05)); s.sfx(0.1, "ropa", -31)
s = cam("c15", zoom=(1.0, 1.08))
# 3. LAS MUERTES SE MULTIPLICARON · MADELYNE ----------------------------------------------------------------
s = cam("c16", "fade", zoom=(1.0, 1.05))
apar("c16", 0.4, -20)
for sid in ["c17", "c18", "c19"]:
    s = cam(sid, zoom=(1.0, 1.05), punch=[(0.0, 0.05)]); s.sfx(0.0, "thud", -28)
s = cam("c20", "flash", zoom=(1.0, 1.05))
s = cam("c21", zoom=(1.0, 1.06)); s.sfx(0.3, "tension", -30)
s = cam("c22", "whip", zoom=(1.0, 1.06))
apar("c22", 0.3, -21, gru=False)
s = cam("c23", zoom=(1.0, 1.04)); s.sfx(0.1, "pasitos", -32)
apar("c23", 1.25, -21)                                    # voltea hacia la cámara
s = cam("c24", "fade", zoom=(1.0, 1.04)); s.sfx(0.0, "pluma", -29)
s = cam("c25", zoom=(1.0, 1.1)); s.sfx(rel("c25", "ojos"), "golpe_grave", -24)
# 4. EL CHUPACABRAS --------------------------------------------------------------------------------------------
s = cam("c26", "whip", zoom=(1.0, 1.015)); s.sfx(0.1, "papel", -29)
s = cam("c27", "flash", zoom=(1.0, 1.05)); s.sfx(0.3, "perros", -31)
big_text(s, 0.05, s.end - s.start, ["EL CHUPACABRAS"], y=0.105, size=124, cols=[ROJO])
# 5. EL MIEDO CRUZÓ EL MAR (mapa) ------------------------------------------------------------------------------
s = cam("c28", "zoom", zoom=(1.0, 1.04)); s.sfx(0.2, "pop", -30)
s = cam("c29", zoom=(1.0, 1.05)); s.sfx(0.2, "whoosh", -32)
for sid in ["c30", "c31", "c32"]:
    s = cam(sid, zoom=(1.0, 1.04), punch=[(0.0, 0.03)]); s.sfx(0.0, "pop", -30)
s = cam("c33", "whip", zoom=(1.0, 1.05)); s.sfx(0.2, "perros", -31)
s = cam("c34", zoom=(1.0, 1.05))
apar("c34", 0.55, -22, gru=False)
# 6. TEXAS · 2004: EL DISPARO --------------------------------------------------------------------------------
s = cam("c35", "flash", zoom=(1.0, 1.05)); anio(s, "TEXAS · 2004")
s = cam("c36", zoom=(1.0, 1.06)); s.sfx(0.1, "tension", -30)
s = cam("c37", zoom=(1.0, 1.05)); s.sfx(0.2, "click", -28)
s = cam("c38", zoom=(1.0, 1.04))
td = rel("c38", "disparo")
s.sfx(td, "escopeta", -16)                              # ÚNICO sonido más fuerte: escopeta con eco de campo
s.sfx(td + 0.08, "aleteo", -27)
s.cam.shake.append((s.start + td, s.start + td + 0.35, 12))
s.cam.punch.append((s.start + td, 0.05))
flash(s, td, 0.12, 0xFFFFF0D0, 0.35)
s = cam("c39", "fade", zoom=(1.0, 1.05)); s.sfx(0.1, "linterna_off", -31); s.sfx(0.3, "grava", -31)
s = cam("c40", zoom=(1.0, 1.07))
s = cam("c41", zoom=(1.0, 1.08)); s.sfx(rel("c41", "disparo") + 4.2, "golpe_grave", -25)  # en "colmillos"
# 7. EL ADN: ERA UN COYOTE -------------------------------------------------------------------------------------
s = cam("c42", "glitch", zoom=(1.0, 1.05)); s.sfx(0.2, "pitidos", -30)
s = cam("c43", zoom=(1.0, 1.02)); s.sfx(0.1, "typing", -31); s.sfx(0.75, "ding", -30)
s = cam("c44", "flash", zoom=(1.0, 1.05))
big_text(s, 0.05, S["c45"].end - s.start, ["ERA UN COYOTE"], y=0.105, size=124, cols=[AMARILLO])
s = cam("c45", zoom=(1.0, 1.08))
big_text(s, 0.0, s.end - s.start, ["ERA UN COYOTE"], y=0.105, size=124, cols=[AMARILLO])
# 8. TENÍAN TODA SU SANGRE --------------------------------------------------------------------------------------
s = cam("c46", "whip", zoom=(1.0, 1.04))
s = cam("c47", zoom=(1.0, 1.06))
s = cam("c48", zoom=(1.0, 1.02)); s.sfx(0.2, "pitidos", -30); s.sfx(1.1, "ding", -30)
# 9. LA PELÍCULA DE ESE VERANO ------------------------------------------------------------------------------
s = cam("c49", "flash", zoom=(1.0, 1.04)); s.sfx(0.2, "papel", -30)
s = cam("c50", zoom=(1.0, 1.06))
s = cam("c51", "whip", zoom=(1.0, 1.015)); s.sfx(0.1, "papel", -30)
s = cam("c52", zoom=(1.0, 1.015)); s.sfx(0.6, "golpe_grave", -25)
s = cam("c53", zoom=(1.0, 1.06))
big_text(s, 0.05, s.end - s.start, ["VERANO 1995"], y=0.105, size=124, cols=[AMARILLO])
# 10. TODAVÍA APARECEN ANIMALES CON MARCAS -------------------------------------------------------------------
s = cam("c54", "fade", zoom=(1.0, 1.02)); s.sfx(0.2, "grava", -31); s.sfx(0.1, "latido_criatura", -29)
acecho(s)
s = cam("c55", zoom=(1.0, 1.07)); s.sfx(0.5, "golpe_grave", -25)
s = cam("c56", "whip", zoom=(1.0, 1.08))
apar("c56", 0.3, -20)
s = cam("c57", zoom=(1.0, 1.05)); s.sfx(0.1, "respiracion", -29); s.sfx(0.75, "thud", -28)
# 11. CIERRE: ¿DE ESTE MUNDO? --------------------------------------------------------------------------------
s = cam("c58", zoom=(1.0, 1.04)); s.sfx(0.3, "riser", -29)
s = cam("c59", zoom=(1.0, 1.05))
apar("c59", max(0.0, rel("c59", "mundo")), -18)
# la criatura se asoma detrás de la pregunta y se lanza: el último cuadro empata con el cuadro 0 (bucle)
s = cam("c60", zoom=(1.0, 1.0)); s.sfx(0.0, "subboom", -24); s.sfx(0.3, "latido_criatura", -28)
big_text(s, 0.1, 1.24, ["¿ES DE ESTE", "MUNDO?"], y=0.27, size=150, cols=[BLANCO, ROJO])

# margen para el temblor: con sacudida el encuadre nunca enseña el borde del cuadro (línea negra)
for _s in v.shots:
    if _s.cam.shake:
        _s.cam.zoom = tuple(z + 0.03 for z in _s.cam.zoom)
# acercamientos rápidos de cámara en las palabras clave (nada en las tomas que ya traen golpe propio)
for _wd in v.words:
    if _wd["w"].lower() in ROJAS + AMARILLAS:
        _s = next((x for x in v.shots if x.start <= _wd["start"] < x.end), None)
        if _s is not None and _s not in (S["c60"], S["c48"], S["c43"], S["c51"], S["c52"], S["c53"]) and not any(abs(pt - _wd["start"]) < 0.5 for pt, _ in _s.cam.punch):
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
