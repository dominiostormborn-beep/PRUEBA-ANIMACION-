"""
"Tres Golpes" — video de prueba de terror (22.4 s, voz ElevenLabs).

  python3 projects/tres_golpes/storyboard.py              -> projects/tres_golpes/final.mp4
  python3 projects/tres_golpes/storyboard.py --still 13.9 -> cuadro de prueba
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
from video import Video, Cam  # noqa: E402

ROJO = 0xFFE0303A
v = Video(HERE, audio="audio.mp3", lang="es",
          sub_style=dict(color=0xFFEDE6D6, size=64, y=0.76,
                         keywords={"golpes": ROJO, "armario": ROJO, "idéntica": ROJO, "dormido": ROJO,
                                   "tres": 0xFFFFB347}))
v.default_fx = dict(grain=0.09, vignette=0.55, flicker=0.12)

# ---------------------------------------------------------------- reparto
v.cast("lucas", color="cera", style="terror")
v.cast("lucas_luz", color="cera", style="terror", light="abajo")
v.cast("ojos", silhouette=True, rim=0, height=1.0)
v.cast("doble", color="cera", eyes="vacios", style="terror", rim=0, ojeras=True)

NOCHE = dict(sat=0.85, contrast=1.18, warm=-0.08, bright=-0.04)
TINTE = (0xFF8C9CCF, 0.32)

# 1. "Todas las noches,"  — plano general, lento acercamiento
s = v.shot(0.0, "cuarto_noche_general", Cam(zoom=(0.95, 1.12), center=((0.5, 0.52), (0.45, 0.52)), ease="linear"),
           grade=NOCHE, tint=TINTE, ambient="drone", fx=dict(v.default_fx, dark=0.15))
l = s.actor("lucas", mark="cama", facing=1)
l.do(0.0, 2.0, "pose", name="neutral", extra={"lid": 0.85, "mouth": "flat"})     # "dormido"
s.text(0.15, 1.45, "TRES GOLPES", y=0.2, size=120, color=0xFFEDE6D6, stroke=0xFF000000, anim="fade", sfx="tension")

# 2. "a las tres de la mañana" — reloj 3:00
t = v.at("a las tres")
s = v.shot(t, "cuarto_noche_reloj", Cam(zoom=(1.0, 1.12), punch=[(0.25, 0.1)]), transition="zoom",
           grade=dict(NOCHE, sat=1.1), ambient="drone")
s.sfx(0.25, "tick", 1.0)
s.sfx(0.75, "tick", 0.8)

# 3. "Lucas escuchaba tres" — Lucas en la cama, despierto
t = v.at("Lucas escuchaba")
s = v.shot(t, "cuarto_noche_cama", Cam(zoom=(1.05, 1.15), center=((0.5, 0.5), (0.5, 0.46))), transition="cut",
           grade=NOCHE, tint=TINTE, ambient="drone")
l = s.actor("lucas", mark="cama", facing=0)
l.do(0.0, 0.5, "pose", name="neutral", extra={"lid": 0.7})
l.do(0.5, 1.4, "pose", name="escuchar")
l.do(0.5, 1.4, "look", x=0.9, y=-0.2)

# 4. "golpes en su puerta." — la puerta, tres golpes
t = v.at("golpes en su")
s = v.shot(t, "cuarto_noche_puerta", Cam(zoom=(1.0, 1.06), shake=[(0.05, 0.25, 9), (0.33, 0.53, 9), (0.61, 0.81, 9)]),
           transition="cut", grade=dict(NOCHE, bright=0.06), ambient="drone", fx=dict(v.default_fx, flicker=0.2))
s.sfx(0.05, "knock", 1.0)

# 5. "Nunca abría." — se tapa con la cobija, temblando
t = v.at("Nunca")
s = v.shot(t, "cuarto_noche_cama", Cam(zoom=(1.2, 1.45), center=((0.5, 0.46), (0.5, 0.44)), ease="linear"),
           transition="cut", grade=NOCHE, tint=TINTE, ambient="drone")
l = s.actor("lucas", mark="cama", facing=0)
l.do(0.0, 1.7, "pose", name="cubrirse", emote="sudor")
s.sfx(0.1, "heartbeat", 0.6)

# 6. "hasta que una noche," — plano general, la luz parpadea
t = v.at("hasta que una")
s = v.shot(t, "cuarto_noche_general", Cam(zoom=(1.15, 1.25), center=((0.42, 0.52), (0.4, 0.5))), transition="fade",
           grade=NOCHE, tint=TINTE, ambient="drone", fx=dict(v.default_fx, dark=0.25, flicker=0.45))
l = s.actor("lucas", mark="cama", facing=1)
l.do(0.0, 1.8, "pose", name="neutral", extra={"lid": 0.85, "mouth": "flat"})
s.sfx(0.3, "creak", 0.5)

# 7. "los golpes no venían de la puerta," — mira a la puerta... luego al armario
t = v.at("los golpes no")
s = v.shot(t, "cuarto_noche_cama", Cam(zoom=(1.6, 1.8), center=((0.5, 0.42), (0.5, 0.41)), ease="linear"),
           transition="cut", grade=NOCHE, tint=TINTE, ambient="drone")
l = s.actor("lucas", mark="cama", facing=0)
l.do(0.0, 1.2, "pose", name="escuchar", extra={"look_x": 0.9})
l.do(1.2, 2.8, "pose", name="paralizado", extra={"look_x": -1.0, "look_y": 0.1})
s.sfx(0.05, "knock", 0.5)

# 8. "venían de dentro de su armario," — punto de vista: la rendija... unos ojos
t = v.at("venían de dentro")
s = v.shot(t, "cuarto_noche_armario", Cam(zoom=(1.0, 1.3), center=((0.55, 0.5), (0.58, 0.45)), ease="linear"),
           transition="cut", grade=NOCHE, tint=TINTE, ambient="drone", fx=dict(v.default_fx, dark=0.2))
o = s.actor("ojos", x=0.6, y=1.0, size=2.0, facing=0)
o.show(0.95)
o.do(0.95, 2.5, "pose", name="neutral")
s.sfx(0.05, "knock", 0.7)
s.sfx(0.95, "whoosh_rev", 0.5)
s.sfx(1.0, "heartbeat", 0.8)

# 9. "y una voz idéntica a la suya," — desde dentro del armario, viendo a Lucas
t = v.at("y una voz")
s = v.shot(t, "cuarto_noche_desde_armario", Cam(zoom=(1.0, 1.1), shake=[(0, 2.0, 2)]), transition="cut",
           grade=NOCHE, tint=TINTE, ambient="drone", fx=dict(v.default_fx, dark=0.1))
l = s.actor("lucas", x=0.34, y=1.07, size=2.1, facing=-1)
l.do(0.0, 2.2, "pose", name="paralizado", extra={"look_x": 1.0})
s.sfx(0.2, "whisper", 0.9)

# 10. "susurró:" — primer plano extremo, luz desde abajo
t = v.at("suya")
s = v.shot(t, "cuarto_noche_cama", Cam(zoom=(2.3, 2.6), center=((0.5, 0.38), (0.5, 0.37)), ease="linear",
           shake=[(0, 2.4, 3)]), transition="cut", grade=NOCHE, tint=TINTE, ambient="drone",
           fx=dict(v.default_fx, linterna=(0.5, 0.42, 0.42)))
l = s.actor("lucas_luz", mark="cama", facing=0)
l.do(0.0, 2.4, "pose", name="paralizado", emote="sudor")
s.sfx(0.0, "heartbeat", 1.0)
s.sfx(0.9, "whisper", 1.0)

# 11. "Ya puedes dejar de fingir que estás dormido." — el doble se asoma del armario
t = v.at("Ya puedes")
s = v.shot(t, "cuarto_noche_armario", Cam(zoom=(1.15, 1.6), center=((0.53, 0.5), (0.54, 0.5)), ease="in"),
           transition="cut", grade=NOCHE, tint=TINTE, ambient="drone", fx=dict(v.default_fx, dark=0.15, flicker=0.25))
d = s.actor("doble", x=0.52, y=1.05, size=2.0, facing=0)
d.do(0.0, 3.0, "pose", name="acechar", extra={"mouth": "grin_evil", "head_tilt": 24})
s.sfx(0.0, "whisper", 0.6)

# 12. ¡Susto! en "dormido"
t = v.at("dormido")
s = v.shot(t + 0.35, "cuarto_noche_armario", Cam(zoom=(2.3, 2.6), center=((0.545, 0.53), (0.545, 0.52)),
           shake=[(0, 1.2, 24)], punch=[(0, 0.2)]), transition="flash", grade=NOCHE,
           fx=dict(v.default_fx, red=0.35, flicker=0.2))
d = s.actor("doble", x=0.52, y=1.05, size=2.0, facing=0)
d.do(0.0, 2.0, "pose", name="acechar", extra={"mouth": "grin_evil", "head_tilt": 16})
s.sfx(0.0, "stinger", 1.0)
s.sfx(0.6, "static", 0.6)

if __name__ == "__main__":
    if "--still" in sys.argv:
        t = float(sys.argv[sys.argv.index("--still") + 1])
        print(v.still(t, os.path.join(HERE, f"still_{t:.1f}.png")))
    else:
        v.render("final.mp4")
