"""Plan de tomas de "La Llorona" (estilo Gomitas 3D): cada toma anclada a la narración (narracion_final.mp3).
Reglas de dinamismo: primeros 10 s un corte cada 1–1.5 s; después cada ~1.2–1.8 s; 46 tomas distintas.

python3 projects/llorona3d/plan.py  -> escribe plan.json (lo leen los escenarios 3D y el storyboard)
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


SHOTS = [
    # 1. HOOK (noche)
    ("l01", "rio", 0.0, "CARA TENEBROSA de la Llorona en primer plano gritando sobre el río de noche (temblor + golpe grave) · LEYENDA MEXICANA"),
    ("l02", "rio", 1.0, "Barrido rápido: el río de noche con niebla, carrizos y la luna reflejada en el agua"),
    ("l03", "rio", 2.0, "El hombre (gomita naranja) camina de noche por la orilla con su farol; se detiene al oír algo"),
    ("l04", "rio", 3.0, "Detrás del hombre, en «está muy cerca», aparece la Llorona (golpe grave)"),
    # 2. MARÍA (pasado, atardecer)
    ("l05", "rio", w("dicen"), "Toma aérea del pueblo colonial junto al río al atardecer: iglesia, puente de piedra, casas de adobe"),
    ("l06", "rio", 5.65, "Travelling junto al puente de piedra y los carrizos; las casas de adobe al fondo"),
    ("l07", "rio", w("vivía", d=-0.2), "María (gomita rosada, cara dulce) lava ropa en una piedra a la orilla del río"),
    ("l08", "rio", w("hermosa", d=-0.07), "Primer plano de María sonriendo, luz dorada del atardecer"),
    ("l09", "rio", w("María", 8.5), "Contrapicado desde el agua: María exprime la ropa y sonríe"),
    # 3. EL HOMBRE RICO
    ("l10", "rio", w("se enamoró"), "María y el hombre rico (bombín, traje de época) en el puente de piedra; él se quita el sombrero"),
    ("l11", "rio", w("rico", d=0.47), "Los dos hijos (gomitas pequeñas) juegan y corren en la orilla"),
    ("l12", "rio", w("con él", d=-0.26), "María abraza a sus hijos, alegres; el hombre rico mira hacia otro lado"),
    ("l13", "rio", w("pero un día"), "El hombre rico se aleja hacia el carruaje con la otra mujer (vestido elegante)"),
    ("l14", "rio", 15.0, "El carruaje tirado por un caballo café se va por el camino"),
    ("l15", "rio", w("llena", d=-0.1), "Primer plano de María con lágrimas, llena de rabia y dolor"),
    # 4. EL RÍO (sólo antes y después)
    ("l16", "rio", w("María llevó", d=-0.1), "Plano lejano: María camina hacia el río al anochecer con los niños de la mano, de espaldas"),
    ("l17", "rio", 19.8, "El río vacío con niebla"),
    ("l18", "rio", 20.95, "María regresa sola por el camino, cabizbaja"),
    # 5. DEMASIADO TARDE
    ("l19", "rio", 22.4, "Primer plano: María se detiene y entiende lo que pasó"),
    ("l20", "rio", w("ya era", d=0.29), "María de rodillas en la orilla, gritando"),
    ("l21", "rio", 24.6, "El reloj de la torre de la iglesia; la campana se mueve"),
    ("l22", "rio", 25.75, "Transformación: el color cálido de María se vuelve blanco-azulado translúcido"),
    # 6. EL FANTASMA
    ("l23", "rio", 27.3, "La Llorona flota sobre el río con el vestido ondeando, luna llena y niebla"),
    ("l24", "rio", 28.4, "El vestido blanco flota sobre el agua: no toca el suelo"),
    ("l25", "rio", 29.4, "Travelling: la Llorona busca a sus hijos entre los carrizos"),
    ("l26", "rio", 30.95, "Calle del pueblo de noche con velas en las ventanas"),
    ("l27", "rio", w("¡Ay", d=-0.08), "CARA TENEBROSA en primer plano: «¡Ay, mis hijos!» (golpe grave, temblor)"),
    ("l28", "rio", 33.5, "Las velas del pueblo se apagan una tras otra (humo)"),
    # 7. CERCA / LEJOS
    ("l29", "rio", 34.9, "Un hombre en el camino oye un llanto fuerte; ella está lejos, sobre el río"),
    ("l30", "rio", 36.2, "Teleobjetivo: la Llorona pequeña, lejos sobre el río"),
    ("l31", "rio", 37.2, "Primer plano del hombre: el llanto se oye débil y lejano"),
    ("l32", "rio", 38.6, "La cámara gira: la Llorona está JUNTO a él (cara tenebrosa, golpe grave)"),
    ("l33", "rio", 40.1, "El hombre aterrado, con la luz azul de ella en la cara"),
    # 8. TENOCHTITLAN
    ("l34", "tenoch", 41.2, "Toma aérea de Tenochtitlan de noche: templos, canales y antorchas"),
    ("l35", "tenoch", w("antes"), "El Templo Mayor con antorchas · ANTES DE LA CONQUISTA"),
    ("l36", "tenoch", 43.95, "Canal con canoas y antorchas; mexicas remando"),
    ("l37", "tenoch", 45.2, "Mexicas asustados en la calzada miran hacia el lago"),
    ("l38", "tenoch", 46.55, "Sobre el lago flota una figura blanca"),
    ("l39", "tenoch", 47.85, "Primer plano de los mexicas, con miedo"),
    ("l40", "tenoch", 49.0, "Un guerrero con penacho señala el lago; las antorchas tiemblan: un mal presagio"),
    # 9. LAS ABUELAS
    ("l41", "rio", w("hoy"), "El pueblo hoy, de noche, con niebla"),
    ("l42", "casa", 51.6, "La abuela en la puerta de su casa advierte a un niño con el dedo levantado"),
    ("l43", "casa", 52.9, "Primer plano del niño, asustado"),
    ("l44", "casa", w("no salgas"), "Detrás de la abuela, por la ventana, una figura blanca pasa flotando"),
    ("l45", "casa", 55.4, "La abuela voltea hacia la ventana: «o te lleva la Llorona»"),
    # 10. CIERRE
    ("l46", "rio", w("¿Tú"), "CARA TENEBROSA se acerca muy rápido a la cámara; corte a negro con grito de eco · ¿TÚ LA HAS ESCUCHADO?"),
]

shots = []
for i, (sid, st, t0, desc) in enumerate(SHOTS):
    t1 = SHOTS[i + 1][2] if i + 1 < len(SHOTS) else DUR
    shots.append(dict(id=sid, set=st, t0=round(t0, 3), t1=round(t1, 3), desc=desc))
plan = dict(fps=FPS, duration=DUR, shots=shots, marks=dict(
    cerca=w("cerca"), ay=w("¡Ay"), lado=w("está a tu", 38.0), blackout=w("escuchado", d=0.95), velas=w("hijos", 32.5, d=0.25)))
json.dump(plan, open(os.path.join(HERE, "plan.json"), "w"), indent=1, ensure_ascii=False)
for s in shots:
    print(f"{s['id']} {s['set']:7s} {s['t0']:6.2f}-{s['t1']:6.2f} ({s['t1'] - s['t0']:.2f})  {s['desc'][:60]}")
print("duración", DUR, plan["marks"], len(shots), "tomas")
