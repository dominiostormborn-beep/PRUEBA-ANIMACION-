"""Plan de tomas de La Mataviejitas 3D: cada toma anclada a la narración (narracion_final.mp3).

python3 projects/mataviejitas3d/plan.py  -> escribe plan.json (lo leen los escenarios 3D y el storyboard)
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
    ("m01", "edificio", 0.0, "Pasillo de un edificio de la CDMX con luz cálida de tarde; la figura de enfermera de espaldas toca una puerta · MÁS DE 10 MUJERES"),
    ("m02", "ciudad", w("la policía"), "Calle de noche: una patrulla con luces rojas y azules; un policía con linterna"),
    ("m03", "oficina", w("hombre") + 0.38, "Cartel policial con un retrato hablado genérico (dibujado) de un hombre con peluca"),
    ("m04", "arena", w("era una"), "Corte duro: máscara de luchadora rosa bajo los reflectores del ring (golpe grave) · ERA UNA LUCHADORA"),
    # 2. CDMX 1998
    ("m05", "ciudad", w("ciudad"), "Plano aéreo de la CDMX al atardecer: edificios, tinacos, antenas y cables · CIUDAD DE MÉXICO · 1998"),
    ("m06", "ciudad", w("finales") + 0.2, "La grúa baja entre azoteas con tinacos y cables hacia una fachada"),
    ("m07", "ciudad", w("mujeres", 10), "Ventana con cortinas: una señora mayor de espaldas riega sus plantas"),
    ("m08", "depa", 12.55, "Sala vacía: sillón con un tejido a medio hacer, lámpara encendida"),
    ("m09", "edificio", w("en sus casas") - 0.3, "Puerta de un departamento con cinta policial"),
    # 3. SIN PUERTAS FORZADAS
    ("m10", "edificio", w("las puertas"), "Primer plano de una cerradura intacta · SIN PUERTAS FORZADAS"),
    ("m11", "edificio", w("forzadas") - 0.05, "Desde dentro: una mano mayor quita la cadena de la puerta"),
    ("m12", "edificio", w("abrían") - 0.1, "La puerta se abre: luz cálida; afuera, la figura de enfermera a contraluz"),
    # 4. LA ENFERMERA
    ("m13", "edificio", w("alguien"), "La figura de enfermera en la puerta (rostro en sombra) muestra una credencial"),
    ("m14", "edificio", w("o como") - 0.1, "Otra puerta: la figura con chaleco de trabajadora del gobierno y una tabla"),
    ("m15", "depa", w("les ofrecía") - 0.1, "Sala: la señora (de espaldas) y la visitante (de espaldas) junto a la mesa; reloj de pared"),
    ("m16", "depa", 26.95, "Dos tazas de té humeando sobre el mantel; el reloj de pared"),
    ("m17", "depa", 28.6, "La taza queda sola, deja de humear; el reloj se detiene"),
    # 5. LOS AÑOS
    ("m18", "oficina", w("pasaron"), "Oficina policial de los 2000: mapa de la CDMX con alfileres que se multiplican"),
    ("m19", "oficina", 32.7, "Calendario de pared que pasa de 1998 a 2005"),
    ("m20", "ciudad", 34.4, "Patrulla de noche con el retrato hablado en el parabrisas, luces rojas y azules"),
    # 6. ENERO 2006
    ("m21", "ciudad", w("hasta enero"), "Edificio de departamentos de día · ENERO 2006"),
    ("m22", "edificio", w("una mujer de") , "Pasillo de día: una puerta entreabierta, una taza en el suelo del recibidor, silencio"),
    ("m23", "edificio", w("su casa") - 0.4, "Un inquilino joven sube la escalera con su bolsa del mandado"),
    ("m24", "edificio", 41.8, "Desde la escalera: alguien sale por la puerta al fondo del pasillo (de espaldas)"),
    ("m25", "edificio", 43.3, "El inquilino, con cara de sospecha, llama desde su celular"),
    ("m26", "ciudad", w("la detuvieron"), "Esquina de día: patrullas llegan con sirenas; dos policías detienen a la figura (sin violencia)"),
    # 7. LA DAMA DEL SILENCIO
    ("m27", "arena", w("se llamaba"), "Arena de lucha libre: reflectores, cuerdas y público en sombras"),
    ("m28", "arena", 48.36, "La luchadora enmascarada camina por el pasillo hacia el ring, de espaldas"),
    ("m29", "arena", 49.9, "La luchadora sube al ring entre las cuerdas, de espaldas, bajo los reflectores"),
    ("m30", "arena", w("con máscara") - 0.1, "Primer plano de la máscara rosa con detalles negros bajo el reflector"),
    ("m31", "arena", w("la dama") - 0.3, "La máscara cae a la lona del ring · LA DAMA DEL SILENCIO"),
    # 8. LA SENTENCIA
    ("m32", "tribunal", w("la sentenciaron"), "Tribunal: el mazo del juez golpea · 17 CASOS"),
    ("m33", "tribunal", 57.5, "Primer plano del mazo y el expediente · +700 AÑOS"),
    ("m34", "tribunal", 59.1, "Pasillo de una prisión: barrotes con luz fría"),
    ("m35", "oficina", 60.75, "El mapa de alfileres se llena · ¿MÁS DE 40?"),
    # 9. CIERRE
    ("m36", "arena", 62.85, "Ring vacío: un reflector sobre la máscara rosa en la lona; el reflector se apaga · ¿CONOCÍAS ESTA HISTORIA?"),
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
