"""Plan de tomas del Zodiaco 3D: cada toma anclada a una palabra de narracion_final.mp3.

python3 projects/zodiaco3d/plan.py  -> escribe plan.json (lo leen los escenarios 3D y el storyboard)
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
WORDS = SUBS.transcribe(AUDIO, "es")["words"]
DUR = round(SFX.duration(AUDIO) + 1.0, 3)


def w(phrase, after=0.0, d=0.0):
    return round(SUBS.find(WORDS, phrase, after) + d, 3)


# (id, escenario, inicio, descripción)  — el fin de cada toma es el inicio de la siguiente
SHOTS = [
    # 1. HOOK
    ("s01", "despacho", 0.0, "Cartel WANTED real a pantalla completa, zoom rápido a los retratos, luz de lámpara"),
    ("s02", "despacho", 1.5, "Mano con guante negro mete la tela en el sobre; silueta a contraluz en la ventana"),
    ("s03", "despacho", 3.05, "Cenital del sobre: el símbolo se imprime en rojo (golpe grave)"),
    # 2. CALIFORNIA 1968
    ("s04", "lago", 4.85, "Faros de un auto de 1968 encendiéndose en primer plano · CALIFORNIA · DICIEMBRE 1968"),
    ("s05", "lago", 6.9, "Huellas de llanta en la grava hacia el lago con niebla"),
    ("s06", "lago", w("junto", 8), "Grúa: el auto estacionado junto al lago, niebla y luna"),
    ("s07", "lago", w("fueron", 9), "Interior: tablero con la radio encendida y dos siluetas jóvenes"),
    ("s08", "lago", w("ella tenía", 12), "Retrovisor: aparecen faros de otro auto detrás"),
    ("s09", "lago", 14.55, "Exterior bajo: los faros del otro auto inundan la escena · corte"),
    # 3. LAS CARTAS
    ("s10", "redaccion", w("y entonces", 15), "Redacción del Chronicle 1969: dolly entre máquinas de escribir"),
    ("s11", "redaccion", w("alguien", 17), "Las cartas caen sobre el escritorio; el periodista toma una"),
    ("s12", "redaccion", w("y firmó", 20), "El periodista abre la carta escrita a mano bajo la lámpara"),
    ("s13", "redaccion", w("un círculo", 21), "Cenital: el símbolo se dibuja solo con tinta"),
    ("s14", "redaccion", w("se hacía", 23), "Ventana de la redacción: la silueta encapuchada se refleja"),
    # 4. BERRYESSA
    ("s15", "berryessa", w("en el lago", 26), "Lago Berryessa de día: colinas doradas, grúa"),
    ("s16", "berryessa", 27.9, "Manta de picnic; la pareja de espaldas"),
    ("s17", "berryessa", w("capucha", 29) - 0.06, "Entre los árboles: la figura con CAPUCHA y el símbolo, cámara lenta"),
    ("s18", "berryessa", 31.75, "Corte: la manta vacía, el viento en el pasto"),
    ("s19", "berryessa", 33.4, "Policía dibujando en su libreta"),
    ("s20", "berryessa", 34.9, "El joven (de espaldas) describe al atacante al policía"),
    # 5. EL TAXI
    ("s21", "sfcalle", w("semanas", 36), "San Francisco de noche, lluvia: llega el taxi amarillo"),
    ("s22", "sfcalle", w("subió", 38), "Una silueta sube al asiento trasero"),
    ("s23", "sfcalle", w("le disparó", 39), "Toma exterior lejana: un destello dentro del taxi · corte"),
    ("s24", "sfcalle", w("le arrancó", 41), "Una mano arranca un trozo de tela (sin sangre)"),
    ("s25", "redaccion", w("días después", 43), "El sobre llega a la redacción"),
    ("s26", "redaccion", w("llegó", 45) - 0.1, "El periodista abre el sobre: el trozo de tela"),
    ("s27", "redaccion", w("dentro de una", 46) + 0.1, "Cenital: la carta y la tela sobre el escritorio"),
    # 6. TESTIGOS
    ("s28", "sfcalle", w("unos jóvenes", 48), "Tres adolescentes miran desde una ventana iluminada"),
    ("s29", "comisaria", w("la policía hizo", 50), "Un dibujante de la policía hace el retrato"),
    ("s30", "sfcalle", w("y aún así", 51) + 0.13, "La silueta se aleja por una calle con niebla y desaparece"),
    # 7. CIFRAS
    ("s31", "comisaria", w("la policía confirmó", 53), "Tablero de corcho: mapa, hilos, retrato real · 5 CONFIRMADAS"),
    ("s32", "comisaria", w("él aseguró", 55), "Contador: 37 SEGÚN ÉL (37 en rojo)"),
    # 8. 2020
    ("s33", "cuarto2020", w("en 2020", 57), "Habitación moderna con una computadora"),
    ("s34", "cuarto2020", w("descifraron", 59), "Pantalla: símbolos que se convierten en letras"),
    ("s35", "cuarto2020", w("51", 61), "Los aficionados frente al monitor · 2020 · 51 AÑOS DESPUÉS"),
    ("s36", "cuarto2020", w("pero su nombre", 63), "Pantalla: las letras se borran y queda ???"),
    # 9. CASO ABIERTO
    ("s37", "archivo", 66.0, "Archivo policial: caja ZODIAC · CASO ABIERTO; periódico genérico encima"),
    ("s38", "muelle", w("nunca fue", 68), "La silueta de espaldas en un muelle con niebla frente a San Francisco"),
    # 10. CIERRE
    ("s39", "muelle", 69.95, "La silueta gira un poco la cabeza: brillo en sus lentes"),
    ("s40", "despacho", 71.45, "Cartel WANTED real (1 s)"),
    ("s41", "despacho", 72.45, "Símbolo rojo · ¿LO ATRAPARÁN?"),
]

shots = []
for i, (sid, st, t0, desc) in enumerate(SHOTS):
    t1 = SHOTS[i + 1][2] if i + 1 < len(SHOTS) else DUR
    shots.append(dict(id=sid, set=st, t0=round(t0, 3), t1=round(t1, 3), desc=desc))

if __name__ == "__main__":
    bad = 0
    for s in shots:
        d = s["t1"] - s["t0"]
        flag = "" if 1.2 <= d <= 2.55 else "  <-- FUERA DE RANGO"
        bad += bool(flag)
        print(f"{s['id']} {s['set']:<11} {s['t0']:6.2f}-{s['t1']:6.2f} ({d:4.2f}s){flag}  {s['desc']}")
    print(f"{len(shots)} tomas, duración {DUR:.2f} s, fuera de rango: {bad}")
    json.dump(dict(fps=FPS, duration=DUR, shots=shots), open(os.path.join(HERE, "plan.json"), "w"), ensure_ascii=False, indent=1)
