"""
Demo: "La caja fuerte de Don Plata" (voz de prueba sintética).

  python3 projects/demo/storyboard.py            -> projects/demo/final.mp4
  python3 projects/demo/storyboard.py --still 9  -> cuadro de prueba en el segundo 9
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
from video import Video, Cam  # noqa: E402

v = Video(HERE, audio="voz_prueba.mp3", lang="es")

# ---------------------------------------------------------------- reparto
v.cast("plata", color="mostaza", hat="copa", mustache=True, neckwear="moño:rojo")
v.cast("rita", color="coral", neckwear="bufanda:azul")
v.cast("p1", color="menta", hat="gorra")
v.cast("p2", color="lila", hat="vaquero")
v.cast("p3", color="cielo", hat="gorro:4FB3FF")
v.cast("p4", color="rosa", glasses="redondas")

NOCHE = dict(sat=1.05, contrast=1.15, warm=-0.09, bright=-0.09)
TINTE_NOCHE = (0xFF8FA0FF, 0.3)

# ---------------------------------------------------------------- planos
# 1. "En 1899,"
s = v.shot(0.0, "calle_tarde_general", Cam(zoom=(0.9, 1.05), center=((0.5, 0.52), (0.5, 0.5))), ambient="city",
           grade=dict(sat=1.25, warm=0.05))
s.text(0.3, 2.3, "1899", y=0.17, size=190, color=0xFFFFC23A, sfx="impact")
s.particles(0.0, 2.6, "dust", n=50)

# 2. "un pueblo entero confiaba en un solo banco"
t = v.at("un pueblo entero")
s = v.shot(t, "calle_dia_general", Cam(zoom=(1.0, 1.08)), transition="whip", ambient="city")
a = s.actor("p1", mark="lejos_izq", facing=1)
a.do(0.0, 1.6, "walk", to=s.pt(0.28, 0)[0])          # entra caminando desde la izquierda
b = s.actor("p2", mark="lejos_der", facing=-1)
b.do(0.0, 1.8, "walk", to=s.pt(0.74, 0)[0])          # entra desde la derecha
b.do(1.8, 2.3, "pose", name="wave")
c = s.actor("p3", mark="centro", facing=1)
c.do(0.4, 2.2, "pose", name="wave")
d = s.actor("p4", mark="puerta", size=0.95, facing=-1)
d.do(0.0, 2.2, "look", x=1, y=-0.6)
s.sfx(0.0, "footsteps", 0.5)

t = v.at("solo banco")
s = v.shot(t, "calle_dia_letrero", Cam(zoom=(1.0, 1.15)), transition="zoom")
s.particles(0.0, 1.2, "sparkle", n=25, area=(0.1, 0.25, 0.8, 0.3))
s.sfx(0.1, "ding", 0.8)

# 3. "Su dueño, Don Plata,"
t = v.at("Su dueño")
s = v.shot(t, "oficina_dia_contrapicado", Cam(zoom=(1.0, 1.1), center=((0.5, 0.55), (0.5, 0.5))), transition="whip",
           ambient="room")
p = s.actor("plata", mark="tras_escritorio", size=1.25, facing=0)
p.do(0.0, 0.6, "pop_in")
p.do(0.2, 2.0, "pose", name="smug", emote="$")
s.text(0.9, 2.0, "DON PLATA", y=0.16, size=110, color=0xFFFFFFFF, box=0xFFE8384F, rot=-3)

# 4. "presumía que su caja fuerte era imposible de abrir."
t = v.at("presumía")
s = v.shot(t, "oficina_dia_caja", Cam(zoom=(1.05, 1.0), center=((0.45, 0.5), (0.55, 0.5))), transition="cut",
           ambient="room")
p = s.actor("plata", x=0.32, y=0.92, size=1.15, facing=1)
p.do(0.0, 3.4, "talk")
p.do(0.3, 2.0, "pose", name="point")
p.do(2.2, 3.4, "pose", name="arms_up")
s.text(1.9, 3.4, "¡IMPOSIBLE!", y=0.2, size=104, color=0xFFFFC23A, rot=4, sfx="boing")

# 5. "Pero Rita, la cajera,"
t = v.at("Pero Rita")
s = v.shot(t, "oficina_dia_medio", Cam(zoom=(1.0, 1.06)), transition="whip", ambient="room")
r = s.actor("rita", mark="tras_escritorio", facing=0)
r.do(0.0, 0.5, "pop_in")
r.do(0.4, 1.9, "pose", name="wave")
s.text(0.8, 1.95, "RITA", y=0.18, size=110, box=0xFF4FB3FF, rot=3)

# 6. "notó algo raro."
t = v.at("notó algo raro")
s = v.shot(t, "oficina_dia_medio", Cam(zoom=(1.6, 1.85), center=((0.5, 0.48), (0.5, 0.46)), ease="out"),
           transition="zoom", ambient="room")
r = s.actor("rita", mark="tras_escritorio", facing=0)
r.do(0.0, 1.6, "pose", name="think", emote="?")
r.do(0.0, 1.6, "look", x=-0.8, y=-0.3)
s.sfx(0.2, "tension", 0.5)

# 7. "Cada noche faltaban tres monedas de oro."
t = v.at("Cada noche")
s = v.shot(t, "oficina_noche_cenital", Cam(zoom=(1.0, 1.2), rot=(-4, 2)), transition="fade", grade=NOCHE,
           ambient="room")
s.text(1.6, 3.1, "-3", y=0.22, size=200, color=0xFFFF5A5A, sfx="pop")
s.prop(0.4, 1.4, "moneda", x=0.3, y=0.62, scale=2.2, sfx="tick")
s.prop(0.7, 1.7, "moneda", x=0.5, y=0.7, scale=2.2, sfx="tick")
s.prop(1.0, 2.0, "moneda", x=0.7, y=0.62, scale=2.2, sfx="tick")
s.sfx(2.0, "whoosh_rev", 0.6)

# 8. "Nadie entraba."
t = v.at("Nadie entraba")
s = v.shot(t, "calle_noche_general", Cam(zoom=(1.12, 1.0)), transition="cut", grade=NOCHE, ambient="wind")
s.sfx(0.1, "bell", 0.4)

# 9. "Nadie salía."
t = v.at("Nadie salía")
s = v.shot(t, "oficina_noche_general", Cam(zoom=(1.0, 1.08), rot=(2, -2)), transition="cut", grade=NOCHE, ambient="room")
s.sfx(0.0, "tick", 0.8)
s.sfx(0.5, "tick", 0.8)
s.sfx(1.0, "tick", 0.8)

# 10. "Así que esa noche, Rita decidió esconderse detrás del perchero."
t = v.at("Así que esa noche")
s = v.shot(t, "oficina_noche_perchero", Cam(zoom=(1.0, 1.12), center=((0.55, 0.5), (0.42, 0.52))), transition="whip",
           grade=NOCHE, tint=TINTE_NOCHE, ambient="room")
r = s.actor("rita", mark="der", facing=-1)
s.walk_to(r, "centro", 0.3, 1.6, kind="walk")
px, py = s.pt(0.37, 0.72)          # justo detrás del poste del perchero (capa FG)
r.do(1.6, 3.0, "walk", to=px, y=py)
r.do(3.0, 5.0, "pose", name="scared", emote="sudor")
r.do(3.0, 5.0, "look", x=1.0, y=0.0)
s.sfx(0.3, "footsteps", 0.4)

# 11. "Y lo que vio, lo cambió todo."
t = v.at("Y lo que vio")
s = v.shot(t, "oficina_noche_medio", Cam(zoom=(1.7, 2.1), center=((0.5, 0.5), (0.5, 0.47)), ease="out",
           shake=[(0.9, 1.6, 14)], punch=[(0.9, 0.12)]),
           transition="flash", grade=NOCHE, tint=TINTE_NOCHE)
r = s.actor("rita", mark="tras_escritorio", facing=0)
r.do(0.0, 3.0, "pose", name="surprise", emote="!")
r.do(0.9, 1.3, "jump", height=60)
s.sfx(0.0, "riser", 0.6)
s.sfx(0.9, "scratch", 0.7)

if __name__ == "__main__":
    if "--still" in sys.argv:
        t = float(sys.argv[sys.argv.index("--still") + 1])
        print(v.still(t, os.path.join(HERE, f"still_{t:.1f}.png")))
    else:
        prev = float(sys.argv[sys.argv.index("--preview") + 1]) if "--preview" in sys.argv else None
        v.render("final.mp4", preview_sec=prev)
