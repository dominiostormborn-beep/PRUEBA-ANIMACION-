"""Plan de tomas de "La Isla de las Muñecas" (estilo Gomitas 3D): cada toma anclada a la narración (narracion_final.mp3).
Reglas de dinamismo: primeros 10 s un corte cada 1–1.5 s; después cada ~1–1.7 s; 54 tomas distintas.

python3 projects/munecas3d/plan.py  -> escribe plan.json (lo leen los escenarios 3D y el storyboard)
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
import sfx as SFX  # noqa: E402
import subtitles as SUBS  # noqa: E402

FPS = 30
AUDIO = os.path.join(HERE, "narracion_final.mp3")
WORDS = json.load(open(os.path.join(HERE, "narracion_final.words.json")))
WORDS = WORDS["words"] if isinstance(WORDS, dict) else WORDS
DUR = round(SFX.duration(AUDIO) + 1.0, 3)


def w(phrase, after=0.0, d=0.0):
    return round(SUBS.find(WORDS, phrase, after) + d, 3)


SHOTS = [
    # 1. HOOK (noche en la isla)
    ("m01", "isla", 0.0, "VERSIÓN TENEBROSA: primer plano de una muñeca vieja colgada de un ahuejote gira la cabeza hacia la cámara (golpe grave) · LEYENDA · LUGAR REAL"),
    ("m02", "isla", 1.1, "Un ahuejote lleno de muñecas colgadas, de noche con luna y niebla (la cámara sube por el tronco)"),
    ("m03", "isla", w("para que"), "Don Julián cuelga una muñeca de una rama, de noche, con su farol"),
    ("m04", "isla", 3.3, "Primer plano de Don Julián, cansado; detrás aparece la silueta blanca de la niña (golpe grave)"),
    ("m05", "isla", 4.4, "Plano abierto: la silueta blanca de la niña en la orilla, detrás de Don Julián"),
    # 2. XOCHIMILCO, AÑOS 50 (atardecer)
    ("m06", "isla", w("Xochimilco"), "Toma aérea de los canales al atardecer con trajineras · XOCHIMILCO · 1950s"),
    ("m07", "isla", 6.7, "Una trajinera de colores pasa entre ahuejotes y chinampas"),
    ("m08", "isla", w("años"), "Contraluz del atardecer entre los ahuejotes, lirios sobre el agua"),
    ("m09", "isla", w("Don Julián", d=-0.5), "Don Julián (gomita café claro, sombrero de palma) en su canoa"),
    ("m10", "isla", w("vivir", d=-0.6), "Don Julián rema solo por el canal (travelling lateral)"),
    ("m11", "isla", w("pequeña", d=-0.32), "La pequeña isla con su choza de madera se acerca"),
    ("m12", "isla", w("rodeada", d=-0.0), "Toma aérea: la isla rodeada de canales"),
    # 3. LA NIÑA EN EL AGUA (sólo la reacción)
    ("m13", "isla", w("dicen"), "Don Julián rema entre los lirios"),
    ("m14", "isla", w("una niña", 15.0, d=-0.12), "Se detiene asustado mirando el agua (no se muestra a la niña)"),
    ("m15", "isla", w("enredada"), "El agua y los lirios se mueven (nada más)"),
    ("m16", "isla", 18.4, "Don Julián se lanza al agua desde la canoa"),
    ("m17", "isla", 19.3, "Chapuzón entre los lirios; ondas en el agua"),
    ("m18", "isla", w("pero ya era", d=-0.1), "Don Julián sentado en la orilla, empapado, con la cabeza entre las manos"),
    # 4. LA PRIMERA MUÑECA
    ("m19", "isla", w("días"), "El canal en calma días después"),
    ("m20", "isla", w("una muñeca", 22.0), "Una muñeca flotando entre los lirios"),
    ("m21", "isla", w("flotando", d=0.3), "Don Julián la ve desde su canoa"),
    ("m22", "isla", w("Don Julián", 24.0, d=-0.1), "La saca del agua con cuidado"),
    ("m23", "isla", w("colgó", 26.0, d=-0.3), "La cuelga de un ahuejote"),
    ("m24", "isla", w("como ofrenda", d=-0.2), "Una vela encendida debajo de la muñeca: una ofrenda"),
    # 5. LAS NOCHES
    ("m25", "isla", w("pero en las noches"), "La choza de noche: luna, niebla sobre el agua y luciérnagas"),
    ("m26", "choza", w("empezó", d=-0.2), "Don Julián en su catre abre los ojos"),
    ("m27", "choza", w("pasos", d=-0.4), "Pisadas pequeñas aparecen en la tierra"),
    ("m28", "choza", w("risas", d=-0.3), "La puerta se mueve sola"),
    ("m29", "choza", w("una vocecita", d=-0.1), "Don Julián asustado se incorpora en su catre"),
    ("m30", "choza", w("llamaba", d=-0.3), "Una silueta blanca pequeña en la ventana"),
    # 6. OTRA Y OTRA Y OTRA
    ("m31", "isla", w("así que"), "Don Julián cuelga otra muñeca · 1950"),
    ("m32", "isla", w("muñeca", 35.5, d=-0.2), "Otra muñeca colgada en otro árbol"),
    ("m33", "isla", w("y otra", 36.5), "Otra muñeca, corte rápido"),
    ("m34", "isla", w("y otra", 37.5), "Otra muñeca, los árboles se llenan · 1970"),
    ("m35", "isla", w("la sacaba"), "Don Julián saca una muñeca del canal"),
    ("m36", "isla", w("canales", 39.0, d=-0.1), "Canoa con muñecas rescatadas"),
    ("m37", "isla", w("de la basura", d=-0.1), "Don Julián recoge una muñeca de un montón de basura"),
    ("m38", "isla", w("durante"), "Don Julián ya anciano y encorvado cuelga una muñeca · 1990"),
    ("m39", "isla", w("50 años", d=0.15), "Los árboles llenos de muñecas (toma aérea)"),
    # 7. 2001
    ("m40", "isla", w("en 2001"), "El canal en calma al amanecer con niebla · 2001"),
    ("m41", "isla", w("encontraron", d=0.25), "Su sombrero de palma flota entre los lirios"),
    ("m42", "isla", w("en el mismo canal", d=-0.1), "Las muñecas de la orilla, todas mirando hacia el agua (de espaldas)"),
    ("m43", "isla", w("aparecido", d=-0.3), "Fila de muñecas que miran el canal al amanecer"),
    # 8. HOY
    ("m44", "isla", w("hoy"), "Presente, día nublado: una trajinera con turistas llega a la isla"),
    ("m45", "isla", w("sin ojos", d=-0.4), "Primer plano: muñeca sin un ojo"),
    ("m46", "isla", w("sin brazos", d=-0.1), "Primer plano: muñeca sin un brazo"),
    ("m47", "isla", w("cubiertas"), "Primer plano: muñeca cubierta de telarañas"),
    ("m48", "isla", w("quienes", d=-0.3), "Los turistas en la trajinera, con caras de miedo"),
    ("m49", "isla", w("de noche", 54.0, d=-0.2), "La isla de noche, las muñecas colgadas en la niebla"),
    ("m50", "isla", w("susurran", d=-0.3), "Primer plano de varias muñecas juntas: susurran"),
    ("m51", "isla", w("mueven", d=-0.25), "VERSIÓN TENEBROSA: varias muñecas giran la cabeza al mismo tiempo hacia los turistas (golpe grave)"),
    ("m52", "isla", w("cabeza", d=0.35), "Los turistas aterrados en la trajinera, de noche"),
    # 9. CIERRE
    ("m53", "isla", w("¿Tú"), "La cámara avanza de noche entre los árboles llenos de muñecas"),
    ("m54", "isla", w("una noche", 59.5, d=-0.1), "Una muñeca en primer plano abre los ojos de golpe · corte a negro · ¿PASARÍAS UNA NOCHE AHÍ?"),
]

shots = []
for i, (sid, st, t0, desc) in enumerate(SHOTS):
    t1 = SHOTS[i + 1][2] if i + 1 < len(SHOTS) else DUR
    shots.append(dict(id=sid, set=st, t0=round(t0, 3), t1=round(t1, 3), desc=desc))
plan = dict(fps=FPS, duration=DUR, shots=shots, marks=dict(
    nina=w("lo dejara", d=-0.04), mueven=w("mueven"), ojos=w("ahí", 60.0, d=0.15), blackout=w("ahí", 60.0, d=0.62),
    otra1=w("otra", 35.5), otra2=w("otra", 36.8), otra3=w("otra", 37.6), pasos=w("pasos"), risas=w("risas")))
json.dump(plan, open(os.path.join(HERE, "plan.json"), "w"), indent=1, ensure_ascii=False)
for s in shots:
    print(f"{s['id']} {s['set']:6s} {s['t0']:6.2f}-{s['t1']:6.2f} ({s['t1'] - s['t0']:.2f})  {s['desc'][:60]}")
print("duración", DUR, plan["marks"], len(shots), "tomas")
