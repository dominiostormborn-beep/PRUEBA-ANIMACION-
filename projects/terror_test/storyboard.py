"""
Prueba de estilo TERROR (10 s, sin narración). Reutiliza los fondos nocturnos del demo.

  python3 projects/terror_test/storyboard.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
from video import Video, Cam  # noqa: E402

v = Video(HERE, duration=10.0, subtitles=False, bg_dir="../demo/bg")

v.cast("ana", color="palido", style="terror", neckwear="bufanda:negro")
v.cast("ana_luz", color="palido", style="terror", neckwear="bufanda:negro", light="abajo")
v.cast("sombra", silhouette=True, height=1.4, head_size=0.9)
v.cast("ente", color="hueso", eyes="vacios", height=1.45, arms=1.45, head_size=0.85)

FRIO = dict(sat=0.75, contrast=1.2, warm=-0.12, bright=-0.12)
TINTE = (0xFF7F95C8, 0.35)
FX = dict(flicker=0.35, grain=0.10, vignette=0.6)

# 1. Ana camina con linterna; la luz la sigue
s = v.shot(0.0, "oficina_noche_general", Cam(zoom=(1.0, 1.08)), grade=FRIO, tint=TINTE, ambient="drone",
           fx=dict(FX, linterna=lambda t: (0.42 + 0.2 * t / 3.5, 0.63, 0.4)))
a = s.actor("ana", mark="izq", facing=1)
a.do(0.0, 3.2, "walk", to=s.mark("centro")["x"], y=s.mark("centro")["y"])
a.do(0.0, 3.5, "scale_to", to=s.mark("centro")["h"] / 590)
a.do(0.0, 3.5, "prop", name="linterna")
s.sfx(0.2, "footsteps", 0.35)
s.sfx(1.6, "creak", 0.7)

# 2. Algo detrás del escritorio...
s = v.shot(3.5, "oficina_noche_medio", Cam(zoom=(1.15, 1.35), center=((0.5, 0.5), (0.5, 0.46)), ease="linear"),
           grade=FRIO, tint=TINTE, ambient="drone", fx=dict(FX, dark=0.55, flicker=0.6))
o = s.actor("sombra", mark="tras_escritorio", facing=0)
o.do(0.0, 3.0, "pose", name="acechar", extra={"head_tilt": 14})
s.sfx(0.3, "whisper", 0.8)
s.sfx(0.0, "heartbeat", 0.9)

# 3. Primer plano de Ana: pánico (luz desde abajo)
s = v.shot(6.5, "oficina_noche_medio", Cam(zoom=(1.9, 2.15), center=((0.5, 0.42), (0.5, 0.4)), shake=[(0, 2.0, 5)]),
           transition="cut", grade=FRIO, tint=TINTE, ambient="drone", fx=dict(FX, linterna=(0.5, 0.6, 0.36)))
a = s.actor("ana_luz", mark="tras_escritorio", facing=0)
a.do(0.0, 2.0, "pose", name="paralizado", emote="sudor")
s.sfx(0.0, "heartbeat", 1.0)

# 4. ¡Susto!
s = v.shot(8.5, "oficina_noche_medio", Cam(zoom=(2.0, 2.3), center=((0.5, 0.4), (0.5, 0.38)), shake=[(0, 1.2, 22)],
           punch=[(0.0, 0.18)]), transition="flash", grade=FRIO, ambient=None,
           fx=dict(FX, red=0.35, flicker=0.2))
e = s.actor("ente", mark="tras_escritorio", facing=0, size=1.0)
e.do(0.0, 1.5, "pose", name="acechar", extra={"mouth": "grin_evil", "head_tilt": 22})
s.sfx(0.0, "stinger", 1.0)
s.sfx(1.25, "static", 0.8)

if __name__ == "__main__":
    if "--still" in sys.argv:
        t = float(sys.argv[sys.argv.index("--still") + 1])
        print(v.still(t, os.path.join(HERE, f"still_{t:.1f}.png")))
    else:
        v.render("terror_test.mp4")
