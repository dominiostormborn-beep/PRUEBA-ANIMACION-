"""Plan de tomas de "La Siguanaba" (estilo Gomitas 3D): cada toma anclada a la narración (narracion_final.mp3).
Dinamismo: primeros 10 s un corte cada 1–1.5 s; después cada ~1–2 s; >= 45 tomas distintas (video completo).

Escenarios: rio (río de noche con ceibas, amates, bambú, rocas y luna), aereo (río entre montañas al atardecer).

python3 projects/siguanaba3d/plan.py  -> escribe plan.json (lo leen los escenarios 3D y el storyboard)
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
import sfx as SFX  # noqa: E402
import subtitles as SUBS  # noqa: E402

FPS = 30
CIERRE = 1.5                     # cierre del canal: 1.5 s con "SÍGUEME PARA MÁS LEYENDAS"
AUDIO = os.path.join(HERE, "narracion_final.mp3")
WORDS = json.load(open(os.path.join(HERE, "narracion_final.words.json")))["words"]
VOZ = SFX.duration(AUDIO)
DUR = round(VOZ + CIERRE, 3)


def w(phrase, after=0.0, d=0.0):
    return round(SUBS.find(WORDS, phrase, after) + d, 3)


SHOTS = [
    # 1. HOOK
    ("s01", "rio", 0.0, "De espaldas en una piedra del río, luna enorme, el viento le mueve el cabello · LEYENDA DE CENTROAMÉRICA"),
    ("s02", "rio", w("hermosa", d=-0.2), "Su mano peina el cabello larguísimo con un peine de madera"),
    ("s03", "rio", w("visto", d=0.12), "A ras del agua: de espaldas, empieza a voltear la cabeza"),
    ("s04", "rio", w("nunca", d=-0.04), "¡CARA DE CABALLO TENEBROSA! Se lanza a la cámara"),
    ("s05", "rio", w("veas", d=-0.04), "Carcajada: hocico abierto, dientes y ojos rojos"),
    ("s06", "rio", w("cara", d=0.26), "De espaldas otra vez, tranquila, como si nada"),
    # 2. LOS RÍOS DE CENTROAMÉRICA
    ("s07", "aereo", w("dicen", d=0.16), "Toma aérea: un río entre montañas al atardecer"),
    ("s08", "aereo", w("centroamérica", d=0.1), "A ras del agua entre las montañas; una bandada levanta vuelo"),
    ("s09", "rio", w("cuando cae", d=-0.06), "Cae la noche: la luna sale detrás de la ceiba y se encienden las luciérnagas"),
]
FIN = w("aparece una", d=-0.08)

if __name__ == "__main__":
    out = []
    for i, (sid, st, t0, desc) in enumerate(SHOTS):
        t1 = SHOTS[i + 1][2] if i + 1 < len(SHOTS) else FIN
        out.append(dict(id=sid, set=st, t0=round(round(t0 * FPS) / FPS, 4), t1=round(round(t1 * FPS) / FPS, 4), desc=desc))
    marks = {k: w(*a) for k, a in dict(espaldas=("espaldas",), hermosa=("hermosa",), pero=("pero",), nunca=("nunca",), veas=("veas",), cara=("cara",), dicen=("dicen",), noche=("la noche",)).items()}
    marks.update(voz_fin=VOZ, fin=DUR)
    json.dump(dict(fps=FPS, duration=DUR, shots=out, marks=marks), open(os.path.join(HERE, "plan.json"), "w"), ensure_ascii=False, indent=1)
    for s in out:
        print(f'{s["id"]} {s["set"]:6s} {s["t0"]:7.3f}  {s["t1"] - s["t0"]:.2f} s  {s["desc"]}')
    print(f"{len(out)} tomas · voz {VOZ:.2f} s · video completo {DUR:.2f} s")
