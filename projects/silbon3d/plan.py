"""Plan de tomas de "El Silbón" (estilo Gomitas 3D): cada toma anclada a la narración (narracion_final.mp3).
Dinamismo: primeros 10 s un corte cada 1–1.5 s; después cada ~1–2 s; >= 45 tomas distintas.

Escenarios: casa (casa de bahareque por fuera de noche + cuarto por dentro), llano (sabana: atardecer, amanecer, noche;
río, morichal, ganado, árbol), hato (corredor de la casa del joven, hamaca, árbol y pared de las sombras).

python3 projects/silbon3d/plan.py  -> escribe plan.json (lo leen los escenarios 3D y el storyboard)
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
    ("s01", "casa", 0.0, "VERSIÓN TENEBROSA: el Silbón sentado afuera de la casa, a la luz de la lámpara, saca un hueso del saco · LEYENDA LLANERA"),
    ("s02", "casa", w("contando", d=-0.16), "Su mano cuenta huesos en el suelo"),
    ("s03", "casa", 2.5, "Adentro: la familia duerme; la sombra del sombrero pasa por la ventana"),
    ("s04", "casa", w("alguien", 3.5, d=-0.1), "Reloj de pared"),
    ("s05", "casa", w("familia", 4.0, d=0.12), "La niña abre los ojos, asustada"),
    ("s06", "casa", w("verá", d=0.1), "El amanecer entra por la ventana"),
    # 2. LOS LLANOS
    ("s07", "llano", w("dicen", d=-0.12), "Toma aérea de los llanos al atardecer: morichal, río y ganado · LLANOS DE VENEZUELA Y COLOMBIA"),
    ("s08", "llano", w("venezuela", d=-0.06), "Garzas que levantan vuelo junto al ganado, a ras del agua"),
    ("s09", "llano", w("vive", d=-0.06), "Silueta altísima del Silbón a lo lejos, contra el sol"),
    ("s10", "llano", w("que todos", 9.9, d=-0.05), "El ganado y el llanero retroceden asustados"),
    ("s11", "llano", w("silbón", d=-0.22), "El Silbón, CARA NORMAL: rostro en sombra, dos ojos pequeños"),
]
MARKS = {
    "contando": w("contando"), "huesos1": w("huesos"), "familia1": w("familia", 4.0), "amanecer1": w("amanecer"),
    "venezuela": w("venezuela"), "colombia": w("colombia"), "vive": w("vive"), "espanto": w("espanto"), "silbon": w("silbón"),
    "voz_fin": round(VOZ, 3),
}


def main():
    shots = []
    for i, (sid, st, t0, desc) in enumerate(SHOTS):
        t1 = SHOTS[i + 1][2] if i + 1 < len(SHOTS) else w("hace", 12.5, d=-0.12)
        assert t1 > t0, sid
        shots.append(dict(id=sid, set=st, t0=round(round(t0 * FPS) / FPS, 4), t1=round(round(t1 * FPS) / FPS, 4), desc=desc))
    json.dump(dict(fps=FPS, duration=DUR, shots=shots, marks=MARKS), open(os.path.join(HERE, "plan.json"), "w"), ensure_ascii=False, indent=1)
    for s in shots:
        print(f"{s['id']} {s['set']:6s} {s['t0']:6.2f}-{s['t1']:6.2f} ({s['t1'] - s['t0']:.2f}) {s['desc']}")
    print("tomas:", len(shots), "dur:", DUR)


if __name__ == "__main__":
    main()
