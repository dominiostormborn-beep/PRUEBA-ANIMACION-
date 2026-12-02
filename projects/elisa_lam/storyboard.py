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

# =================================================================== música de fondo (se agacha bajo la voz)
v.music(0.0, v.duration, "drone")

if __name__ == "__main__":
    if "--still" in sys.argv:
        t = float(sys.argv[sys.argv.index("--still") + 1])
        print(v.still(t, os.path.join(HERE, f"still_{t:.2f}.png")))
    elif "--hook" in sys.argv:
        # la prueba termina justo cuando empieza "Hotel Cecil"
        v.shot(T_HOOK_END, 0xFF000000, Cam())
        v.render("hook_prueba.mp4", preview_sec=T_HOOK_END + 0.3)
    else:
        v.render("final.mp4")
        print(v.write_srt("final.srt"))
