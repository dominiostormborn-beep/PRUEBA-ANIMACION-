"""Plan de tomas de Jack el Destripador 3D: cada toma anclada a la narración (narracion_final.mp3).

python3 projects/jack3d/plan.py  -> escribe plan.json (lo leen los escenarios 3D y el storyboard)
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


# (id, escenario, inicio, descripción) — el fin de cada toma es el inicio de la siguiente
SHOTS = [
    # 1. HOOK
    ("j01", "whitechapel", 0.0, "Callejón de Whitechapel con niebla y faroles de gas; la figura de sombrero de copa y capa al fondo, a contraluz; la cámara avanza · 5 MUJERES"),
    ("j02", "whitechapel", w("nunca"), "Más cerca: la figura gira y se disuelve en la niebla (golpe grave) · NUNCA SUPIERON QUIÉN FUE"),
    # 2. LONDRES 1888
    ("j03", "whitechapel", w("londres"), "Plano aéreo de Londres victoriano: tejados, chimeneas, humo y niebla · WHITECHAPEL · LONDRES · 1888"),
    ("j04", "whitechapel", 5.3, "La grúa baja de los tejados a las calles"),
    ("j05", "whitechapel", w("calles"), "Calle estrecha: pasa un carruaje de caballo sobre los adoquines mojados"),
    ("j06", "whitechapel", w("faroles", 8) - 0.44, "Un farolero enciende un farol de gas"),
    # 3. CINCO MUJERES — cinco callejones vacíos distintos + contador 1…5
    ("j07", "whitechapel", w("ese otoño"), "Callejón 1: arco de ladrillo con niebla · 1"),
    ("j08", "whitechapel", 12.9, "Callejón 2: patio interior con ropa tendida · 2"),
    ("j09", "whitechapel", 14.4, "Callejón 3: escalera de piedra hacia un pasaje · 3"),
    ("j10", "whitechapel", 15.95, "Callejón 4: esquina con farol · 4"),
    ("j11", "whitechapel", w("todas en", 17), "Callejón 5: puerta entreabierta con luz cálida · 5"),
    ("j12", "whitechapel", 19.0, "Un policía victoriano corre con su linterna; silbato lejano"),
    # 4. PÁNICO Y LA CARTA
    ("j13", "whitechapel", w("la ciudad", 20), "Multitud victoriana con periódicos: WHITECHAPEL MURDERS"),
    ("j14", "agencia", w("entonces", 22), "Agencia de noticias: un sobre cae sobre el escritorio"),
    ("j15", "agencia", 24.5, "Agencia de noticias: escritorios, lámparas, un empleado lee"),
    ("j16", "agencia", 26.2, "Una mano abre la carta escrita con tinta roja oscura"),
    ("j17", "agencia", 27.7, "Primer plano de la escritura a mano"),
    ("j18", "agencia", w("jack", 28) + 0.04, "La firma aparece en rojo · JACK EL DESTRIPADOR"),
    # 5. DESDE EL INFIERNO
    ("j19", "agencia", w("otra carta", 30), "Otro sobre sobre una mesa con una vela"),
    ("j20", "agencia", 33.0, "Zoom a la frase escrita a mano: «Desde el infierno»; la vela se apaga"),
    # 6. LOS SOSPECHOSOS
    ("j21", "yard", w("la policía", 35), "Scotland Yard: detectives frente al tablero de sospechosos"),
    ("j22", "yard", 37.6, "Silueta de un médico con maletín"),
    ("j23", "yard", w("a barberos", 38) - 0.08, "Silueta de un barbero con la navaja cerrada"),
    ("j24", "yard", 40.75, "Silueta con corona"),
    ("j25", "whitechapel", w("pero los", 41) + 0.4, "Amanecer: la calle vacía, el farolero apaga los faroles"),
    ("j26", "whitechapel", w("él desapareció", 43), "La figura de sombrero de copa camina hacia la niebla y se disuelve"),
    # 7. EL CHAL Y EL ADN
    ("j27", "lab", w("más de", 45), "Laboratorio moderno: luces frías, mesas, el chal bajo una lámpara"),
    ("j28", "lab", 47.6, "Un investigador con guantes desenvuelve el chal antiguo"),
    ("j29", "lab", 49.2, "El chal bajo una luz ultravioleta"),
    ("j30", "lab", 50.8, "Una pipeta toma una muestra"),
    ("j31", "lab", 52.4, "Pantalla con cadenas de ADN · UN CHAL · ADN"),
    ("j32", "whitechapel", 54.0, "Silueta de un joven barbero victoriano en la ventana de una barbería"),
    ("j33", "manicomio", w("que murió", 55), "Manicomio victoriano de piedra con rejas en las ventanas, de noche"),
    # 8. ERRORES
    ("j34", "lab", w("pero otros", 57), "La pantalla de ADN: ERROR con glitch"),
    ("j35", "lab", 60.1, "Dos científicos comparan los resultados, dudosos"),
    ("j36", "lab", 62.0, "Caja de archivo: WHITECHAPEL 1888 · SIN RESOLVER"),
    # 9. CIERRE
    ("j37", "whitechapel", w("tú crees", 63), "Callejón: la figura bajo un farol a contraluz; el farol parpadea y ya no está · ¿FUE ÉL?"),
]

shots = []
for i, (sid, st, t0, desc) in enumerate(SHOTS):
    t1 = SHOTS[i + 1][2] if i + 1 < len(SHOTS) else DUR
    shots.append(dict(id=sid, set=st, t0=round(t0, 3), t1=round(t1, 3), desc=desc))
bad = [(s["id"], round(s["t1"] - s["t0"], 2)) for s in shots if not 1.4 <= s["t1"] - s["t0"] <= 2.6]
json.dump(dict(fps=FPS, dur=DUR, shots=shots), open(os.path.join(HERE, "plan.json"), "w"), indent=1, ensure_ascii=False)
for s in shots:
    print(f"{s['id']} {s['set']:12s} {s['t0']:6.2f}-{s['t1']:6.2f} ({s['t1'] - s['t0']:.2f}) {s['desc'][:70]}")
print(len(shots), "tomas; duración", DUR, "; fuera de 1.5–2.5 s:", bad)
