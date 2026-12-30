"""Plan de tomas de "El gato que humilló al diablo" (estilo Gomitas 3D): cada toma anclada a la narración (narracion_final.mp3).
Dinamismo: primeros 10 s un corte cada 1–1.5 s; después cada ~1–2 s; >= 45 tomas distintas (video completo).

Escenarios: casa (interior de la cabaña), sala (sala moderna de hoy), bosque (pinos, niebla, luna y la cabaña por fuera).

python3 projects/gato3d/plan.py  -> escribe plan.json (lo leen los escenarios 3D y el storyboard)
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
    ("s01", "casa", 0.0, "EL DIABLO TENEBROSO en primer plano: sonrisa de colmillos y luz roja desde abajo · CUENTO POPULAR"),
    ("s02", "casa", w("diablo", d=-0.02), "Desde el suelo: se yergue con las garras abiertas y su sombra gigante crece en la pared"),
    ("s03", "casa", w("vencer", d=-0.06), "En la penumbra azul se abren dos ojos dorados"),
    ("s04", "sala", w("probablemente", d=-0.1), "Hoy, una sala moderna de noche: algo negro duerme en el sillón"),
    ("s05", "sala", w("duerme", d=-0.04), "El gato negro dormido; en «tu casa» abre un ojo y mira a la cámara"),
    # 2. LA CABAÑA
    ("s06", "bosque", w("cuenta", d=-0.05), "Toma aérea: bosque de pinos con niebla y luna llena"),
    ("s07", "bosque", w("cabaña", d=-0.08), "La cámara baja entre los pinos hacia la cabaña con las ventanas encendidas"),
    ("s08", "bosque", w("bosque", d=-0.06), "A ras del sendero, frente a la cabaña: en la ventana se asoma la silueta del gato"),
    ("s09", "casa", w("una mujer", d=-0.06), "Interior cálido: la mujer mece al bebé y el gato está junto a la cuna"),
]
FIN = DUR

if __name__ == "__main__":
    out = []
    for i, (sid, st, t0, desc) in enumerate(SHOTS):
        t1 = SHOTS[i + 1][2] if i + 1 < len(SHOTS) else FIN
        out.append(dict(id=sid, set=st, t0=round(round(t0 * FPS) / FPS, 4), t1=round(round(t1 * FPS) / FPS, 4), desc=desc))
    marks = dict(diablo=w("diablo"), vencer=w("vencer"), duerme=w("duerme"), tucasa=w("tu casa"), casa=w("casa"), voz_fin=VOZ, fin=DUR)
    json.dump(dict(fps=FPS, duration=DUR, shots=out, marks=marks), open(os.path.join(HERE, "plan.json"), "w"), ensure_ascii=False, indent=1)
    for s in out:
        print(f'{s["id"]} {s["set"]:6s} {s["t0"]:7.3f}  {s["t1"] - s["t0"]:.2f} s  {s["desc"]}')
    print(f"{len(out)} tomas · voz {VOZ:.2f} s · video completo {DUR:.2f} s")
