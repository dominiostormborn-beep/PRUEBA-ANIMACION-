"""
"Elisa Lam — Hotel Cecil" (Horror2D). Narración: narracion.mp3 (69.9 s) + 1 s de cola.

  python3 projects/elisa_lam/storyboard.py --hook        -> hook_prueba.mp4 (primeros ~10 s)
  python3 projects/elisa_lam/storyboard.py               -> final.mp4 + final.srt
  python3 projects/elisa_lam/storyboard.py --still 3.0   -> cuadro de prueba

Zonas seguras: nada importante en el 20% inferior ni en el 15% derecho
  -> textos centrados en x=0.44 con ancho máx. 0.74; subtítulos en el tercio medio (y=0.60).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
from video import Video, Cam, FONT_ANTON  # noqa: E402
import water as WT  # noqa: E402

ROJO = 0xFFE0222E          # rojo sangre
AMARILLO = 0xFFFFD23F
BLANCO = 0xFFF2F2EE
CX = 0.44                  # centro horizontal de textos (deja libre el 15% derecho)

v = Video(HERE, audio="narracion.mp3", lang="es", tail=1.0,
          sub_style=dict(font=FONT_ANTON, size=84, y=0.60, x=CX, maxw=0.72, upper=True, stroke=0.24,
                         color=BLANCO, max_words=3, max_chars=20,
                         keywords={"agua": AMARILLO, "ella": ROJO, "elisa": ROJO, "elevador": AMARILLO,
                                   "nadie": ROJO, "lamelisa": ROJO}))
v.default_fx = dict(grain=0.11, vignette=0.72, flicker=0.14)

# paleta: negro, verde enfermizo, azul frío, acentos rojo sangre
VERDE = dict(sat=0.7, contrast=1.25, warm=-0.04, bright=-0.1)
FRIO = dict(sat=0.65, contrast=1.22, warm=-0.16, bright=-0.08)
TINTE = (0xFF8FA3B8, 0.3)

# ---------------------------------------------------------------- reparto
ELISA = dict(color=0xFFE6D3BE, style="terror", hair="largo:#141117", body_color=0xFFB3242C, legs_color=0xFF1E1B24)
v.cast("elisa", **ELISA)
v.cast("elisa_espalda", espalda=True, **ELISA)
v.cast("sombra", silhouette=True, hair="largo", height=1.12, arms=1.3, rim=0)


def titulo(s, t0, t1, txt, y, size=118, colors=None, anim="slam", sfx=None, fade_in=0.0, fade_out=0.12):
    return s.text(t0, t1, txt, x=CX, y=y, size=size, color=BLANCO, stroke=0xFF000000, anim=anim, font=FONT_ANTON,
                  colors=colors, maxw=0.8, stroke_w=0.2, sfx=sfx, fade_in=fade_in, fade_out=fade_out)


def marca(s, name):
    """px, py y píxeles por metro (con la marca auxiliar <name>_e a 10 cm, si existe)."""
    m = s.mark(name)
    e = s.info["marks"].get(name + "_e")
    ppm = ((m["x"] - e["x"]) ** 2 + (m["y"] - e["y"]) ** 2) ** 0.5 / 0.1 if e else m["h"] / 1.7
    return m["x"], m["y"], ppm


# =================================================================== 1. HOOK
# Frame 0: clip real (Elisa se asoma al pasillo y vuelve a entrar), sin intro.
CLIP, CONGELADO = v.clip("ref/elevador_real.mp4", 0.25, 2.75, key="elevador")
T_FREEZE = 2.5
T_2D = 2.8
T_BANO = v.at("se bañaron")

s = v.shot(0.0, CLIP, Cam(), raw=True)
s.text(0.0, T_FREEZE, "VIDEO REAL · LAPD 2013", x=0.06, y=0.045, size=38, color=BLANCO, stroke=None,
       font=FONT_ANTON, align="left", box=0xB0000000, anim="none", sfx=None, fade_in=0)
titulo(s, 0.0, T_FREEZE, "SU ÚLTIMO VIDEO", 0.13, fade_in=0)
titulo(s, 0.0, T_FREEZE, "CON VIDA", 0.205, colors={"VIDA": ROJO}, fade_in=0)
s.sfx(0.0, "subboom", 1.4)
s.sfx(0.0, "hum", 0.25)

# congelar + glitch fuerte
s = v.shot(T_FREEZE, CONGELADO, Cam(zoom=(1.0, 1.06)), raw=True, fx=dict(glitch=lambda tl: 0.35 + 2.0 * tl))
titulo(s, 0.0, T_2D - T_FREEZE, "SU ÚLTIMO VIDEO", 0.13, anim="glitch", fade_in=0, fade_out=0)
titulo(s, 0.0, T_2D - T_FREEZE, "CON VIDA", 0.205, colors={"VIDA": ROJO}, anim="glitch", fade_in=0, fade_out=0)
s.sfx(0.0, "glitch", 1.2)

# versión 2D con el mismo encuadre; una silueta aparece detrás de ella 7 cuadros
s = v.shot(T_2D, "elevador_noche_cctv", Cam(zoom=(1.0, 1.07), center=((0.5, 0.5), (0.49, 0.5)), ease="linear"),
           transition="glitch", grade=VERDE, tint=TINTE, fx=dict(v.default_fx, flicker=0.3))
e = s.actor("elisa_espalda", mark="elisa", facing=-1, size=0.72)
e.do(0.0, 1.0, "pose", name="paralizado")
sil = s.actor("sombra", mark="pasillo", facing=0, size=0.8)
T_SIL = 0.22
sil.show(T_SIL, T_SIL + 7 / 30)
sil.do(0.0, 1.0, "pose", name="acechar", extra={"head_tilt": 12})
s.sfx(T_SIL + 7 / 30, "impact", 1.1)
s.sfx(T_SIL, "whisper", 0.25)
titulo(s, 0.0, T_BANO - T_2D, "SU ÚLTIMO VIDEO", 0.13, anim="none", fade_in=0)
titulo(s, 0.0, T_BANO - T_2D, "CON VIDA", 0.205, colors={"VIDA": ROJO}, anim="none", fade_in=0)

# "se bañaron" — regadera con agua turbia
s = v.shot(T_BANO, "bano_noche_ducha", Cam(zoom=(1.05, 1.2), center=((0.5, 0.5), (0.5, 0.46)), shake=[(0, 1.2, 3)]),
           transition="cut", grade=VERDE, fx=dict(v.default_fx, flicker=0.2))


def regadera(c, tl, u, s=s):
    x, y, ppm = marca(s, "regadera")
    WT.shower(c, x, y + 0.02 * ppm, 30, 1.6 * ppm, tl, n=70, color=0xFF4A4426, width=0.0035 * ppm)
s.draw(0, 2, regadera)
s.sfx(0.0, "water", 0.8)

# "se cepillaron los dientes" — lavabo: el grifo escupe agua oscura
t = v.at("se cepillaron")
s = v.shot(t, "bano_noche_lavabo", Cam(zoom=(1.1, 1.25), center=((0.62, 0.5), (0.64, 0.5)), shake=[(0, 1.2, 2)]),
           transition="cut", grade=VERDE, fx=dict(v.default_fx, flicker=0.2))


def lavabo(c, tl, u, s=s):
    x, y, ppm = marca(s, "grifo")
    _, yb, _ = marca(s, "desague")
    WT.stream(c, x, y, yb - y, 0.014 * ppm, tl, slow=1.0, color=0xFF20240F, hi=0xFF525A32)
    WT.splash(c, x, yb, tl, 0.05 * ppm, color=0xFF20240F)
    WT.ripples(c, x, yb, tl, 0.08 * ppm, 0.025 * ppm, period=0.9, n=3, color=0xFF7E8860)
s.draw(0, 2, lavabo)
s.sfx(0.0, "water", 0.8)

# "y" — vaso de agua turbia
t = v.at("y bebieron") if v.at("y bebieron") else v.at("dientes") + 0.5
s = v.shot(t, "bano_noche_vaso", Cam(zoom=(1.0, 1.15), center=((0.5, 0.52), (0.5, 0.5)), ease="linear"),
           transition="cut", grade=VERDE, fx=dict(v.default_fx, flicker=0.15))


def vaso(c, tl, u, s=s):
    x, y, ppm = marca(s, "vaso")
    WT.sediment(c, (x - 0.045 * ppm, y + 0.01 * ppm, 0.09 * ppm, 0.12 * ppm), tl, n=70)
    WT.ripples(c, x, y, tl, 0.027 * ppm, 0.006 * ppm, period=1.1, n=2, color=0xFF7E8860)
s.draw(0, 2, vaso)
s.sfx(0.55, "drop", 0.9)

# "bebieron el agua" — primer plano del grifo, agua oscura en cámara lenta
t = v.at("bebieron el agua")
t_donde = v.at("donde estaba ella")
s = v.shot(t, "bano_noche_grifo", Cam(zoom=(1.0, 1.12), center=((0.5, 0.45), (0.5, 0.42)), ease="linear"),
           transition="cut", grade=VERDE, fx=dict(v.default_fx, flicker=0.1, dark=0.15))


def grifo(c, tl, u, s=s):
    x, y, ppm = marca(s, "grifo")
    WT.stream(c, x, y, 0.2 * ppm, 0.016 * ppm, tl, slow=0.22, alpha=0.97, color=0xFF161A0B, hi=0xFF434B2A)
s.draw(0, 3, grifo, space="world")
titulo(s, 0.1, t_donde - t, "BEBIERON EL AGUA", 0.27, colors={"AGUA": AMARILLO}, sfx="thud")
s.sfx(0.0, "water_slow", 1.0)

# "donde estaba ella" — el agua se va por el desagüe, oscura
s = v.shot(t_donde, "bano_noche_desague", Cam(zoom=(1.15, 1.45), center=((0.5, 0.5), (0.5, 0.5)), rot=(0, 18),
           ease="linear"), transition="cut", grade=dict(VERDE, bright=-0.16), fx=dict(v.default_fx, dark=0.2, red=0.12))


def desague(c, tl, u, s=s):
    x, y, ppm = marca(s, "desague")
    WT.swirl(c, x, y, 0.09 * ppm, tl, ry=0.85, hi=0xFF8E9A68)
    WT.ripples(c, x, y, tl, 0.13 * ppm, 0.11 * ppm, period=1.6, n=3, color=0xFF7E8860)
s.draw(0, 3, desague)
titulo(s, 0.0, 1.6, "BEBIERON EL AGUA", 0.27, colors={"AGUA": AMARILLO}, anim="none")
titulo(s, 0.05, 1.6, "DONDE ESTABA ELLA", 0.35, colors={"ELLA": ROJO}, sfx="impact")
s.sfx(0.0, "drop_slow", 1.0)

T_HOOK_END = v.at("Hotel Cecil")

import math  # noqa: E402
import numpy as np  # noqa: E402
import skia  # noqa: E402
from character import paint_fill, paint_stroke, INK  # noqa: E402
from video import typeface  # noqa: E402

MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
MONO_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
BN = dict(sat=0.0, contrast=1.35, bright=-0.06, warm=0.0)          # cámara de seguridad
v.cast("empleado", color=0xFFC9A98A, style="terror", hat="gorra:2B3A55", body_color=0xFF2B3A55,
       legs_color=0xFF1F2A40, espalda=True)


def parpadeo(seed, prob=0.2, rate=11):
    """fn(tl) -> True cuando el neón está APAGADO."""
    def fn(tl):
        k = int(tl * rate)
        r = np.random.default_rng(seed * 1000 + k).random()
        return r < prob or (0.55 < (tl % 1.7) < 0.62)
    return fn


def etiqueta(s, t0, t1, txt):
    s.text(t0, t1, txt, x=0.06, y=0.045, size=38, color=BLANCO, stroke=None, font=FONT_ANTON, align="left",
           box=0xB0000000, anim="none", sfx=None, fade_in=0.1)


def cctv(s, base_sec):
    """Capa de cámara de seguridad: hora corriendo, CAM 03, REC, líneas de barrido y ruido."""
    def fn(c, tl, u):
        f = skia.Font(typeface(MONO_B), 34)
        sec = base_sec + tl
        hh, mm, ss = 0, 20 + int(sec // 60), int(sec % 60)
        fr = int((tl * 30) % 30)
        sh = paint_fill(0xFF000000)
        for txt, x, y in (("CAM 03", 60, 120), (f"01-31-2013  {hh:02d}:{mm:02d}:{ss:02d}:{fr:02d}", 60, 165)):
            c.drawString(txt, x + 2, y + 2, f, sh)
            c.drawString(txt, x, y, f, paint_fill(0xFFE8E8E8))
        if int(tl * 2) % 2 == 0:
            c.drawCircle(70, 205, 11, paint_fill(0xFFE0222E))
            c.drawString("REC", 92, 217, f, paint_fill(0xFFE8E8E8))
        lp = paint_fill(0x26000000)
        for yy in range(0, 1920, 5):
            c.drawRect(skia.Rect.MakeXYWH(0, yy, 1080, 2), lp)
        r = np.random.default_rng(int(tl * 30) + 5)
        for _ in range(2):
            y0 = r.integers(0, 1920)
            c.drawRect(skia.Rect.MakeXYWH(0, y0, 1080, r.integers(2, 7)), paint_fill(0x30FFFFFF))
    s.draw(0, 60, fn, space="screen")


def brazo(s, mark, t0, t1, reach=None):
    """Brazo del empleado (manga azul, estilo Gomitas) que entra desde abajo a la izquierda hasta una marca."""
    def fn(c, tl, u):
        x, y = s.mark(mark)["x"], s.mark(mark)["y"]
        k = 1.0 if reach is None else min(1.0, max(0.0, (tl - reach[0]) / (reach[1] - reach[0])))
        k = 1 - (1 - k) ** 3
        sx, sy = -120, s.info["h"] * 1.05
        ex, ey = sx + (x - sx) * k, sy + (y - sy) * k
        jx, jy = (sx + ex) / 2 + 90, (sy + ey) / 2 + 60
        p = skia.Path()
        p.moveTo(sx, sy)
        p.quadTo(jx, jy, ex, ey)
        c.drawPath(p, paint_stroke(0xFF000000, 112))
        c.drawPath(p, paint_stroke(0xFF2B3A55, 92))
        c.drawCircle(ex, ey, 52, paint_fill(0xFFC9A98A))
        c.drawCircle(ex, ey, 52, paint_stroke(0xFF000000, 10))
    s.draw(t0, t1, fn)


def tarjeta(c, x, y, w, user, txt, col, scale=1.0):
    c.save()
    c.translate(x, y)
    c.scale(scale, scale)
    fu = skia.Font(typeface(SANS_B), 30)
    ft = skia.Font(typeface(SANS), 38)
    words = txt.split()
    lines, cur = [], ""
    for wd in words:
        if ft.measureText(cur + " " + wd) > w - 60 and cur:
            lines.append(cur)
            cur = wd
        else:
            cur = (cur + " " + wd).strip()
    lines.append(cur)
    h = 110 + 50 * len(lines)
    sh = paint_fill(0x99000000)
    sh.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 18))
    c.drawRoundRect(skia.Rect.MakeXYWH(8, 14, w, h), 22, 22, sh)
    c.drawRoundRect(skia.Rect.MakeXYWH(0, 0, w, h), 22, 22, paint_fill(0xFF14171C))
    c.drawRoundRect(skia.Rect.MakeXYWH(0, 0, w, h), 22, 22, paint_stroke(0xFF2A2F38, 3))
    c.drawCircle(52, 52, 26, paint_fill(col))
    c.drawString(user, 92, 62, fu, paint_fill(0xFF9AA3B2))
    c.drawString("hace 3 h", w - 150, 62, skia.Font(typeface(SANS), 26), paint_fill(0xFF5C6470))
    for i, ln in enumerate(lines):
        c.drawString(ln, 30, 128 + i * 50, ft, paint_fill(0xFFE6E8EC))
    c.restore()


def foro(s, cards, seed):
    def fn(c, tl, u):
        r = np.random.default_rng(seed)
        g = skia.Paint()
        g.setShader(skia.GradientShader.MakeRadial((540, 900), 1300, [0xFF0E1420, 0xFF020306], [0.0, 1.0]))
        c.drawRect(skia.Rect.MakeXYWH(-200, -200, 1480, 2320), g)
        for i, (user, txt, col, x, y) in enumerate(cards):
            k = min(1.0, max(0.0, (tl - i * 0.12) / 0.18))
            tarjeta(c, x + (1 - k) * 600 * (1 if i % 2 else -1), y, 760, user, txt, col, 1.1)
    s.draw(0, 5, fn, space="world_back")


def palabra(s, t0, t1, txt, y=0.47, size=190):
    s.text(t0, t1, txt, x=CX, y=y, size=size, color=ROJO, stroke=0xFF000000, anim="glitch", font=FONT_ANTON,
           maxw=0.8, stroke_w=0.14, sfx=None, fade_in=0.0, fade_out=0.0)


DOC_REVEAL = [None]


def documento(s, focus=None, reveal_at=None):
    """Documento médico ilustrado (2D). reveal_at: segundo local en que LAM-ELISA se enciende en rojo."""
    def fn(c, tl, u):
        c.drawRect(skia.Rect.MakeXYWH(-400, -400, 1880, 2720), paint_fill(0xFF040506))
        lamp = skia.Paint()
        lamp.setShader(skia.GradientShader.MakeRadial((520, 820), 1000, [0x40B9D8B0, 0x00000000], [0.0, 1.0]))
        c.drawRect(skia.Rect.MakeXYWH(-400, -400, 1880, 2720), lamp)
        c.save()
        c.translate(540, 960)
        c.rotate(-2.5)
        c.translate(-540, -960)
        px, py, pw, ph = 130, 360, 820, 1180
        sh = paint_fill(0xAA000000)
        sh.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 30))
        c.drawRect(skia.Rect.MakeXYWH(px + 20, py + 30, pw, ph), sh)
        c.drawRect(skia.Rect.MakeXYWH(px, py, pw, ph), paint_fill(0xFFD9D4C3))
        ring = paint_stroke(0x305A3A1A, 14)
        c.drawCircle(px + pw - 160, py + ph - 170, 95, ring)
        ink = 0xFF22201C
        fh = skia.Font(typeface(FONT_ANTON), 62)
        fm = skia.Font(typeface(MONO), 31)
        fb = skia.Font(typeface(MONO_B), 36)
        x0 = px + 60
        c.drawString("INFORME DE LABORATORIO", x0, py + 120, fh, paint_fill(ink))
        c.drawString("Los Ángeles, California · 2013", x0, py + 175, fm, paint_fill(0xFF4A463E))
        c.drawRect(skia.Rect.MakeXYWH(x0, py + 205, pw - 120, 4), paint_fill(ink))
        c.drawString("ALERTA SANITARIA", x0, py + 280, fm, paint_fill(0xFF4A463E))
        tb = paint_fill(ink)
        c.drawString("BROTE DE TUBERCULOSIS", x0, py + 335, fb, tb)
        c.drawString("Zona: centro de la ciudad", x0, py + 390, fm, paint_fill(0xFF4A463E))
        c.drawString("Periodo: enero - febrero", x0, py + 435, fm, paint_fill(0xFF4A463E))
        if focus == "tb":
            hl = paint_fill(0x55E0222E)
            c.drawRect(skia.Rect.MakeXYWH(x0 - 10, py + 300, fb.measureText("BROTE DE TUBERCULOSIS") + 20, 50), hl)
        c.drawRect(skia.Rect.MakeXYWH(x0, py + 480, pw - 120, 2), paint_fill(0xFF8A8478))
        c.drawString("PRUEBA DE DETECCIÓN:", x0, py + 560, fb, paint_fill(ink))
        # nombre de la prueba
        fl = skia.Font(typeface(FONT_ANTON), 150)
        name = "LAM-ELISA"
        nx, ny = x0, py + 760
        on = reveal_at is not None and tl >= reveal_at
        if on:
            a = tl - reveal_at
            r = np.random.default_rng(int(tl * 30))
            glow = paint_fill(0xFFFF2A35)
            glow.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 28 + 10 * math.sin(a * 9)))
            c.drawString(name, nx, ny, fl, glow)
            for off, col in ((-9, 0xC0FF0040), (9, 0xA000E5FF)):
                if r.random() < 0.6:
                    c.drawString(name, nx + off * (1 + r.random()), ny, fl, paint_fill(col))
            c.drawString(name, nx + (r.random() - 0.5) * 8 * max(0, 1 - a), ny, fl, paint_fill(0xFFE0222E))
        else:
            c.drawString(name, nx, ny, fl, paint_fill(ink))
        c.drawString("(ensayo ELISA · lipoarabinomannan)", x0, py + 830, fm, paint_fill(0xFF4A463E))
        for k in range(5):
            c.drawRect(skia.Rect.MakeXYWH(x0, py + 900 + k * 46, (pw - 160) * (0.9 - 0.12 * (k % 3)), 14),
                       paint_fill(0x38222018))
        c.restore()
    s.draw(0, 6, fn, space="world_back")


# =================================================================== 2. HOTEL CECIL
t = v.at("Hotel Cecil")
s = v.shot(t, "hotel_noche_fachada", Cam(zoom=(1.0, 1.12), center=((0.5, 0.55), (0.48, 0.48)), ease="linear"),
           transition="cut", grade=dict(sat=0.85, contrast=1.2, warm=-0.05, bright=-0.08), ambient="city")
s.alt_bg = ("hotel_apagado_letrero", lambda tl: False)
etiqueta(s, 0.0, 2.5, "HOTEL CECIL · LOS ÁNGELES · 2013")
s.sfx(0.0, "neon", 0.6)
s.sfx(0.0, "thud", 0.6)

t = v.at("Ángeles")
s = v.shot(t, "hotel_noche_letrero", Cam(zoom=(1.05, 1.2), center=((0.5, 0.5), (0.5, 0.44)), ease="linear",
           shake=[(0, 2, 2)]), transition="cut", grade=dict(sat=0.9, contrast=1.25, warm=-0.04, bright=-0.08),
           ambient="city")
s.alt_bg = ("hotel_apagado_letrero", parpadeo(3))
s.sfx(0.0, "neon", 0.9)

# "El agua salía oscura..." — agua oscura del grifo
t = v.at("El agua salía")
s = v.shot(t, "bano_noche_lavabo", Cam(zoom=(1.3, 1.5), center=((0.6, 0.48), (0.6, 0.46)), ease="linear"),
           transition="cut", grade=VERDE, fx=dict(v.default_fx, flicker=0.2))


def lavabo2(c, tl, u, s=s):
    x, y, ppm = marca(s, "grifo")
    _, yb, _ = marca(s, "desague")
    WT.stream(c, x, y, yb - y, 0.016 * ppm, tl, slow=0.8, color=0xFF161A0B, hi=0xFF434B2A)
    WT.splash(c, x, yb, tl, 0.05 * ppm, color=0xFF161A0B)
    WT.ripples(c, x, yb, tl, 0.09 * ppm, 0.03 * ppm, period=0.9, n=3, color=0xFF5E6844)
s.draw(0, 3, lavabo2)
s.sfx(0.0, "water", 0.9)

t = v.at("un sabor")
s = v.shot(t, "bano_noche_vaso", Cam(zoom=(0.98, 1.1), center=((0.5, 0.5), (0.5, 0.52)), ease="linear"),
           transition="cut", grade=VERDE, fx=dict(v.default_fx, flicker=0.15))


def vaso2(c, tl, u, s=s):
    x, y, ppm = marca(s, "vaso")
    WT.sediment(c, (x - 0.045 * ppm, y + 0.01 * ppm, 0.09 * ppm, 0.12 * ppm), tl * 1.4, n=90, seed=8)
    WT.ripples(c, x, y, tl, 0.027 * ppm, 0.006 * ppm, period=0.8, n=2, color=0xFF7E8860)
s.draw(0, 3, vaso2)
s.sfx(0.2, "drop_slow", 0.8)

# "Un empleado subió a la azotea" — escalera hacia la azotea
t = v.at("Un empleado")
s = v.shot(t, "azotea_noche_escalera", Cam(zoom=(1.0, 1.14), center=((0.5, 0.5), (0.5, 0.45)), ease="linear"),
           transition="cut", grade=FRIO, tint=TINTE, fx=dict(v.default_fx, flicker=0.25))
emp = s.actor("empleado", mark="escalon_medio", facing=0)
s.walk_to(emp, "escalon_alto", 0.0, 1.0)
s.sfx(0.0, "footsteps", 0.6)

t = v.at("azotea")
s = v.shot(t, "azotea_noche_tanques", Cam(zoom=(1.0, 1.1), center=((0.5, 0.52), (0.52, 0.5)), ease="linear"),
           transition="cut", grade=dict(FRIO, bright=0.1), ambient="wind", fx=dict(v.default_fx, vignette=0.55))
s.sfx(0.0, "creak", 0.5)

# "abrió el tanque" — la mano levanta la tapa
t = v.at("abrió el tanque")
t_tq = v.at("tanque", after=t)
s = v.shot(t, "azotea_noche_tapa", Cam(zoom=(1.0, 1.08), center=((0.5, 0.5), (0.5, 0.48))), transition="cut",
           grade=dict(FRIO, bright=0.22, contrast=1.1), ambient="wind", fx=dict(v.default_fx, vignette=0.5))
brazo(s, "tapa_jaladera", 0.0, 2.0, reach=(0.0, 0.3))
s.sfx(0.1, "metal_scrape", 0.9)
s = v.shot(t_tq, "azotea_abierta_tapa", Cam(zoom=(1.0, 1.3), center=((0.52, 0.47), (0.56, 0.5)), ease="in",
           shake=[(0, 0.4, 7)]), transition="cut", grade=dict(FRIO, bright=0.22, contrast=1.1), ambient="wind",
           fx=dict(v.default_fx, vignette=0.5))
s.sfx(0.0, "metal", 1.0)

# "...y encontró a Elisa Lam, de 21 años" — negro con sonido metálico
t = v.at("encontró")
s = v.shot(t, 0xFF000000, Cam(zoom=(1.0, 1.08), ease="linear"), transition="cut", fx=dict(grain=0.12, vignette=0.6))


def agua_negra(c, tl, u):
    WT.ripples(c, 540, 1180, tl, 420, 90, period=2.2, n=3, color=0xFF3C4A40, width=3)
s.draw(0, 3, agua_negra, space="world")
t_el = v.at("Elisa Lam")
s.text(t_el - t, 3.0, "ELISA LAM · 21 AÑOS", x=CX, y=0.4, size=104, color=BLANCO, stroke=0xFF000000, anim="fade",
       font=FONT_ANTON, colors={"ELISA": ROJO, "LAM": ROJO}, maxw=0.82, sfx=None, fade_in=0.35)
s.sfx(0.0, "metal", 0.8)
s.sfx(0.0, "subboom", 0.7)

# =================================================================== 3. EL VIDEO DEL ELEVADOR (recreación 2D CCTV)
t = v.at("Su último video")
s = v.shot(t, "elevador_noche_cctv", Cam(zoom=(1.0, 1.06), ease="linear"), transition="glitch", grade=BN,
           ambient="hum", fx=dict(grain=0.16, vignette=0.6))
cctv(s, 0)
el = s.actor("elisa", mark="centro", facing=-1, size=0.95)
el.do(0.0, 1.2, "pose", name="neutral", extra={"look_x": -0.8})
el.do(1.2, 3.0, "pose", name="escuchar")
s.sfx(0.0, "static", 0.5)
s.sfx(v.at("un elevador") - t, "elevator_ding", 0.8)

t = v.at("presiona")
s = v.shot(t, "elevador_noche_cctv", Cam(zoom=(1.12, 1.2), center=((0.55, 0.55), (0.57, 0.55)), ease="linear"),
           transition="cut", grade=BN, ambient="hum", fx=dict(grain=0.16, vignette=0.6))
cctv(s, t - v.at("Su último video"))
el = s.actor("elisa", mark="elisa", facing=1, size=0.95)
el.do(0.0, 1.6, "pose", name="point", extra={"rs": 70, "re": 10})
for k in range(3):
    s.sfx(0.15 + k * 0.32, "click", 0.9)

t = v.at("se esconde")
s = v.shot(t, "elevador_noche_cctv", Cam(zoom=(1.25, 1.35), center=((0.6, 0.42), (0.61, 0.43)), ease="linear"),
           transition="cut", grade=BN, ambient="hum", fx=dict(grain=0.16, vignette=0.6))
cctv(s, t - v.at("Su último video"))
el = s.actor("elisa", mark="esquina", facing=0, size=0.95)
el.do(0.0, 1.2, "pose", name="cubrirse")
s.sfx(0.0, "whoosh", 0.3)
s.sfx(0.2, "whisper", 0.15)

t = v.at("se asoma")
s = v.shot(t, "elevador_noche_cctv", Cam(zoom=(1.4, 1.5), center=((0.45, 0.5), (0.43, 0.5)), ease="linear"),
           transition="cut", grade=BN, ambient="hum", fx=dict(grain=0.16, vignette=0.6))
cctv(s, t - v.at("Su último video"))
el = s.actor("elisa", mark="elisa", facing=-1, size=0.95)
el.do(0.0, 1.8, "pose", name="asomarse")
s.sfx(0.3, "whisper", 0.15)

t = v.at("mueve las manos")
s = v.shot(t, "elevador_noche_cctv", Cam(zoom=(1.6, 1.85), center=((0.5, 0.5), (0.5, 0.48)), ease="linear"),
           transition="cut", grade=BN, ambient="hum", fx=dict(grain=0.18, vignette=0.65, flicker=0.15))
cctv(s, t - v.at("Su último video"))
el = s.actor("elisa", mark="elisa", facing=0, size=0.95)
for k, pz in enumerate(("arms_up", "shrug", "wave", "arms_up", "count", "shrug")):
    el.do(k * 0.27, k * 0.27 + 0.27, "pose", name=pz)
s.sfx(0.2, "whisper", 0.18)

# "alguien que no vemos" — pasillo vacío distorsionado; la música se corta, sólo zumbido
t = v.at("alguien que no vemos")
s = v.shot(t, "elevador_noche_pasillo", Cam(zoom=(1.0, 1.15), ease="linear"), transition="glitch",
           grade=dict(BN, contrast=1.45), ambient="hum",
           fx=dict(grain=0.2, vignette=0.75, flicker=0.3, warp=lambda tl: 10 + 22 * tl))
cctv(s, t - v.at("Su último video"))
s.sfx(0.0, "glitch", 0.7)
T_CORTE = t

# =================================================================== 4. INTERNET
t_int = v.at("Internet")
COM = [("nocturno_99", "¿Vieron sus manos? Le hablaba a ALGUIEN.", 0xFF6A4CFF),
       ("ana.m", "Ese hotel está maldito desde hace décadas.", 0xFF23B58A),
       ("jx_files", "Las puertas no cerraban... algo las detenía.", 0xFFE0A030),
       ("luz_de_gas", "Fue un asesinato y nadie dijo nada.", 0xFFE0222E),
       ("user_8812", "Miren el segundo 2:10. Ahí hay alguien.", 0xFF3BA0E6),
       ("misterio.mx", "Es una maldición. No es la primera.", 0xFFB04CFF)]
cuts = [(t_int, None), (v.at("fantasmas"), "FANTASMA"), (v.at("asesinos"), "ASESINO"), (v.at("asesinos") + 0.6, "MALDICIÓN")]
for i, (tc, word) in enumerate(cuts):
    s = v.shot(tc, 0xFF020306, Cam(zoom=(1.0 + 0.04 * i, 1.12 + 0.04 * i), rot=((-2, 1) if i % 2 else (2, -1)),
               shake=[(0, 0.3, 6)]), transition="glitch", grade=dict(sat=1.0, contrast=1.1),
               fx=dict(grain=0.14, vignette=0.7, flicker=0.2))
    cards = [(COM[(2 * i + k) % len(COM)][0], COM[(2 * i + k) % len(COM)][1], COM[(2 * i + k) % len(COM)][2],
              50 + (k % 2) * 30, 300 + k * 340) for k in range(3)]
    foro(s, cards, i)
    if word:
        palabra(s, 0.0, 1.0, word)
    s.sfx(0.0, "glitch", 0.8)
    if word:
        s.sfx(0.0, "impact", 0.7)

# =================================================================== 5. LA VERDAD (fría, lenta, piano)
t_ver = v.at("pero la verdad")
s = v.shot(t_ver, "habitacion_noche_general", Cam(zoom=(1.0, 1.1), center=((0.5, 0.5), (0.47, 0.5)), ease="linear"),
           transition="fade", grade=FRIO, ambient="rain", fx=dict(grain=0.09, vignette=0.6))
s.sfx(0.0, "whoosh_rev", 0.3)


def lluvia(s):
    def fn(c, tl, u):
        a, b = s.mark("vidrio_a"), s.mark("vidrio_b")
        WT.rain_glass(c, (a["x"], a["y"], b["x"] - a["x"], b["y"] - a["y"]), tl, n=90)
    return fn
s.draw(0, 5, lluvia(s))

t = v.at("cualquier fantasma")
s = v.shot(t, "habitacion_noche_ventana", Cam(zoom=(1.05, 1.15), center=((0.5, 0.48), (0.5, 0.46)), ease="linear"),
           transition="cut", grade=FRIO, ambient="rain", fx=dict(grain=0.09, vignette=0.6))
s.draw(0, 5, lluvia(s))

t = v.at("Elisa vivía")
s = v.shot(t, "habitacion_noche_ventana", Cam(zoom=(1.0, 1.08), center=((0.5, 0.52), (0.5, 0.5)), ease="linear"),
           transition="cut", grade=FRIO, tint=(0xFF8FA3C8, 0.35), ambient="rain", fx=dict(grain=0.09, vignette=0.6))
s.draw(0, 5, lluvia(s), space="world_back")
el = s.actor("elisa_espalda", x=0.44, y=1.1, facing=0, size=1.75)
el.do(0.0, 2.0, "pose", name="neutral", extra={"head_tilt": -6})

t = v.at("y todo indica")
s = v.shot(t, "habitacion_noche_frascos", Cam(zoom=(1.0, 1.12), center=((0.5, 0.5), (0.48, 0.52)), ease="linear"),
           transition="cut", grade=FRIO, ambient="rain", fx=dict(grain=0.09, vignette=0.6))
t = v.at("tomando su medicación")
s = v.shot(t, "habitacion_noche_frascos", Cam(zoom=(1.3, 1.45), center=((0.42, 0.6), (0.44, 0.62)), ease="linear"),
           transition="cut", grade=FRIO, ambient="rain", fx=dict(grain=0.09, vignette=0.6))
t = v.at("como debía")
s = v.shot(t, "habitacion_noche_general", Cam(zoom=(1.35, 1.25), center=((0.3, 0.55), (0.33, 0.55)), ease="linear"),
           transition="cut", grade=dict(FRIO, bright=-0.06), ambient="rain", fx=dict(grain=0.09, vignette=0.6))
s.draw(0, 5, lluvia(s))

t = v.at("El forense")
s = v.shot(t, "habitacion_noche_general", Cam(zoom=(1.2, 1.3), center=((0.42, 0.55), (0.4, 0.55)), ease="linear"),
           transition="fade", grade=dict(FRIO, bright=-0.12), ambient="rain", fx=dict(grain=0.09, vignette=0.65))
s.draw(0, 5, lluvia(s))
t = v.at("ahogamiento")
s = v.shot(t, "habitacion_noche_ventana", Cam(zoom=(1.15, 1.3), center=((0.5, 0.45), (0.5, 0.43)), ease="linear"),
           transition="cut", grade=dict(FRIO, bright=-0.1), ambient="rain", fx=dict(grain=0.09, vignette=0.65))
s.draw(0, 5, lluvia(s))
s.text(0.0, 1.75, "AHOGAMIENTO", x=CX, y=0.3, size=130, color=BLANCO, stroke=0xFF000000, anim="fade",
       font=FONT_ANTON, maxw=0.8, sfx=None, fade_in=0.3)
s.text(0.15, 1.75, "ACCIDENTAL", x=CX, y=0.38, size=130, color=0xFF9FB8E0, stroke=0xFF000000, anim="fade",
       font=FONT_ANTON, maxw=0.8, sfx=None, fade_in=0.3)

t = v.at("una crisis")
s = v.shot(t, "azotea_noche_tanques", Cam(zoom=(1.12, 1.0), center=((0.52, 0.5), (0.5, 0.5)), ease="linear"),
           transition="fade", grade=dict(FRIO, bright=-0.1), ambient="wind", fx=dict(grain=0.09, vignette=0.6))

# "y nadie estuvo ahí para ayudarla" — azotea vacía, plano abierto, silencio
t_nadie = v.at("y nadie")
s = v.shot(t_nadie, "azotea_noche_general", Cam(zoom=(1.1, 1.0), ease="linear"), transition="cut",
           grade=dict(FRIO, bright=-0.08), fx=dict(grain=0.08, vignette=0.65))

# =================================================================== 6. EL DETALLE: LAM-ELISA
t_aun = v.at("Aunque hay")
s = v.shot(t_aun, 0xFF040506, Cam(zoom=(0.85, 0.95), center=((0.5, 0.5), (0.5, 0.48)), ease="linear"),
           transition="fade", grade=dict(sat=0.75, contrast=1.15, warm=-0.04), fx=dict(v.default_fx, flicker=0.12))
documento(s)
s.sfx(0.0, "impact", 0.5)
t = v.at("eriza")
s = v.shot(t, 0xFF040506, Cam(zoom=(1.0, 1.08), center=((0.48, 0.42), (0.47, 0.42)), ease="linear"),
           transition="cut", grade=dict(sat=0.75, contrast=1.15, warm=-0.04), fx=dict(v.default_fx, flicker=0.12))
documento(s)
s.sfx(0.1, "whisper", 0.2)
t = v.at("Esos mismos")
s = v.shot(t, 0xFF040506, Cam(zoom=(1.25, 1.35), center=((0.42, 0.37), (0.43, 0.37)), ease="linear"),
           transition="cut", grade=dict(sat=0.75, contrast=1.15, warm=-0.04), fx=dict(v.default_fx, flicker=0.12))
documento(s)
t = v.at("tuberculosis")
s = v.shot(t, 0xFF040506, Cam(zoom=(1.55, 1.7), center=((0.4, 0.37), (0.41, 0.37)), ease="linear",
           punch=[(0.0, 0.05)]), transition="cut", grade=dict(sat=0.75, contrast=1.15, warm=-0.04),
           fx=dict(v.default_fx, flicker=0.12))
documento(s, focus="tb")
s.sfx(0.0, "thud", 0.6)
t = v.at("la prueba para")
t_lam = v.at("LAM-ELISA")
s = v.shot(t, 0xFF040506, Cam(zoom=(1.15, 1.42), center=((0.46, 0.52), (0.47, 0.57)), ease="in",
           shake=[(1.6, 2.4, 4)]), transition="cut", grade=dict(sat=0.75, contrast=1.15, warm=-0.04),
           fx=dict(v.default_fx, flicker=0.12))
documento(s)
s.sfx(0.0, "riser_largo", 1.0)
s = v.shot(t_lam, 0xFF040506, Cam(zoom=(1.42, 1.5), center=((0.47, 0.57), (0.47, 0.57)), shake=[(0, 0.8, 16)],
           punch=[(0.0, 0.12)]), transition="flash", grade=dict(sat=1.0, contrast=1.2),
           fx=dict(v.default_fx, flicker=0.2, glitch=lambda tl: max(0.0, 0.9 - tl * 1.6)))
documento(s, reveal_at=0.0)
s.sfx(0.0, "impact", 1.2)
s.sfx(0.0, "glitch", 1.0)
s.sfx(0.05, "subboom", 0.8)

# =================================================================== 7. CIERRE
t = v.at("¿Tú qué crees")
s = v.shot(t, "elevador_noche_vacio", Cam(zoom=(1.0, 1.12), center=((0.5, 0.5), (0.5, 0.47)), ease="linear"),
           transition="glitch", grade=VERDE, ambient="hum", fx=dict(v.default_fx, flicker=0.25))
s.sfx(0.0, "elevator_ding", 0.9)
titulo(s, 0.15, 3.0, "¿QUÉ VIO EN", 0.24, anim="slam", sfx="thud")
titulo(s, 0.3, 3.0, "ESE ELEVADOR?", 0.32, colors={"ELEVADOR?": AMARILLO}, anim="slam")
t = v.at("Te leo")
s = v.shot(t, "elevador_noche_cctv", Cam(zoom=(1.08, 1.0), ease="linear"), transition="glitch", grade=BN,
           ambient="hum", fx=dict(grain=0.16, vignette=0.6, flicker=0.2))
cctv(s, 60.0)
titulo(s, 0.0, 3.0, "¿QUÉ VIO EN", 0.24, anim="none")
titulo(s, 0.0, 3.0, "ESE ELEVADOR?", 0.32, colors={"ELEVADOR?": AMARILLO}, anim="none")

# =================================================================== música (se agacha bajo la voz)
v.music(0.0, T_CORTE, "drone")
v.music(t_int, t_ver, "drone", 1.25)
v.music(t_ver, t_nadie, "piano")
v.music(t_aun, v.duration, "drone")

if __name__ == "__main__":
    if "--still" in sys.argv:
        t = float(sys.argv[sys.argv.index("--still") + 1])
        print(v.still(t, os.path.join(HERE, f"still_{t:.2f}.png")))
    elif "--srt" in sys.argv:
        print(v.write_srt("final.srt"))
    else:
        v.render("final.mp4")
        print(v.write_srt("final.srt"))
