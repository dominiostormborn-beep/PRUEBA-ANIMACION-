"""Plan de tomas de "El Chupacabras" (estilo Gomitas 3D): cada toma anclada a la narración (narracion_final.mp3).
Reglas de dinamismo: primeros 10 s un corte cada 1–1.5 s (o menos); después cada ~1–2 s; ≥ 45 tomas distintas.

Escenarios: pr (Puerto Rico rural: cañaveral, corral, casas de madera con techo de zinc), lab (laboratorio moderno),
mesa (escritorio: libreta con el dibujo, periódico, mapa animado, póster genérico), texas (rancho, molino, llanura),
rancho (rancho mexicano de noche en el presente, magueyes, cielo estrellado y la pantalla final).

python3 projects/chupacabras3d/plan.py  -> escribe plan.json (lo leen los escenarios 3D y el storyboard)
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
    # 1. HOOK (noche, cañaveral)
    ("c01", "pr", 0.0, "VERSIÓN TENEBROSA: el Chupacabras sale del cañaveral en primer plano (golpe grave + temblor) · CASO REAL · PUERTO RICO 1995"),
    ("c02", "pr", 1.1, "Ojos rojos entre la maleza del cañaveral"),
    ("c03", "pr", w("pero"), "Una cabra gomita tirada con ojos en X"),
    ("c04", "lab", w("tenían"), "Un tubo de laboratorio lleno de sangre"),
    ("c05", "lab", w("sangre", d=-0.12), "Un sello cae sobre la etiqueta del tubo: NORMAL"),
    # 2. PUERTO RICO · MARZO 1995 (amanecer en el corral)
    ("c06", "pr", w("Puerto Rico"), "Toma aérea al amanecer: corral, palmas y casa de madera con techo de zinc · PUERTO RICO · MARZO 1995"),
    ("c07", "pr", 5.25, "El corral de madera al amanecer, gallo y niebla baja"),
    ("c08", "pr", 6.55, "El granjero (gomita café, sombrero de paja, camisa de cuadros) camina hacia el corral"),
    ("c09", "pr", w("un granjero"), "El granjero se detiene asustado frente al corral"),
    ("c10", "pr", w("ocho"), "Las ocho ovejas gomita tiradas con ojos en X"),
    ("c11", "pr", w("muertas", d=0.08), "Otro ángulo: el granjero entre las ovejas"),
    ("c12", "pr", w("cada una"), "Primer plano de una oveja con ojos en X"),
    ("c13", "pr", w("pequeños", d=-0.1), "Primer plano de los tres puntitos en el pecho (sin sangre)"),
    ("c14", "pr", w("y dijeron", d=-0.1), "El granjero de rodillas, la mano en el sombrero"),
    ("c15", "pr", w("ni una"), "Primer plano del granjero, aterrado"),
    # 3. LAS MUERTES SE MULTIPLICAN · MADELYNE
    ("c16", "pr", w("las muertes"), "De noche: la silueta del Chupacabras pasa detrás de la cerca (ojos rojos)"),
    ("c17", "pr", w("cabras"), "Una cabra con ojos en X"),
    ("c18", "pr", w("gallinas"), "Una gallina con ojos en X"),
    ("c19", "pr", w("conejos"), "Un conejo con ojos en X"),
    ("c20", "pr", w("y en agosto"), "La casa de Madelyne de día: madera de colores, techo de zinc, palmas"),
    ("c21", "pr", w("aseguró"), "Madelyne en la puerta de su casa mira asustada"),
    ("c22", "pr", w("frente"), "La criatura cruza al fondo, entre las sombras de los árboles"),
    ("c23", "pr", w("caminaba", d=-0.04), "La silueta camina en dos patas (travelling lateral)"),
    ("c24", "mesa", w("tenía espinas", d=-0.06), "Un dibujo a mano de la criatura se traza sobre una libreta"),
    ("c25", "mesa", w("y unos", 28.0, d=-0.1), "Primer plano del dibujo: los enormes ojos oscuros"),
    # 4. EL NOMBRE
    ("c26", "mesa", w("el pueblo"), "Periódico de 1995: ¿EL CHUPACABRAS?"),
    ("c27", "pr", w("el chupacabras", 31.5), "Vecinos con linternas y machetes de noche · EL CHUPACABRAS"),
    # 5. EL MIEDO CRUZA EL MAR
    ("c28", "mesa", w("en pocos"), "Mapa animado: Puerto Rico se enciende"),
    ("c29", "mesa", w("el miedo"), "Mapa: una línea roja cruza el mar"),
    ("c30", "mesa", w("méxico"), "Mapa: México se llena de puntos rojos"),
    ("c31", "mesa", w("centroamérica"), "Mapa: Centroamérica"),
    ("c32", "mesa", w("estados unidos"), "Mapa: Estados Unidos"),
    ("c33", "rancho", w("todos"), "Gomitas en un pueblo señalan hacia la oscuridad"),
    ("c34", "pr", w("haberlo", 40.0, d=0.1), "Otras gomitas señalan hacia el cañaveral oscuro"),
    # 6. TEXAS
    ("c35", "texas", w("años"), "Rancho de Texas al atardecer: cercas, molino de viento, llanura seca · TEXAS · 2004"),
    ("c36", "texas", w("en texas"), "Silueta de una criatura junto a la cerca"),
    ("c37", "texas", w("por fin", d=-0.18), "El ranchero levanta la escopeta (de perfil)"),
    ("c38", "texas", w("dispararon", d=-0.04), "DISPARO: fogonazo, temblor y una bandada sale volando del árbol (el impacto no se ve)"),
    ("c39", "texas", w("no tenía"), "El ranchero se acerca con linterna; la criatura en el suelo · TEXAS · 2004"),
    ("c40", "texas", w("la piel"), "Primer plano: piel arrugada, sin pelo (sin heridas)"),
    ("c41", "texas", w("colmillos", d=-0.35), "Primer plano: los colmillos"),
    # 7. EL ADN
    ("c42", "lab", w("pero el"), "Hélice de ADN girando en el laboratorio"),
    ("c43", "lab", w("reveló"), "La pantalla muestra el resultado: COYOTE"),
    ("c44", "texas", w("era un"), "El coyote con sarna, triste y temblando · ERA UN COYOTE"),
    ("c45", "texas", w("enfermo"), "Primer plano del coyote con sarna"),
    # 8. LA SANGRE
    ("c46", "lab", w("y cuando"), "El científico (bata blanca y lentes) con la oveja gomita en la mesa"),
    ("c47", "lab", w("de puerto", 55.0), "El científico revisa la oveja con una lupa"),
    ("c48", "lab", w("tenían", 56.0), "Gráfico en la pantalla: SANGRE: NORMAL"),
    # 9. LA PELÍCULA
    ("c49", "mesa", w("un investigador"), "Un investigador gomita con dos papeles en su escritorio"),
    ("c50", "mesa", w("la descripción"), "El dibujo de la testigo"),
    ("c51", "mesa", w("idéntica"), "Un póster de cine genérico: silueta de alien · PELÍCULA DE 1995"),
    ("c52", "mesa", w("película", 63.5, d=-0.1), "Las dos imágenes se superponen"),
    ("c53", "mesa", w("estrenada"), "El investigador sorprendido · VERANO 1995"),
    # 10. HOY
    ("c54", "rancho", w("aún así"), "Rancho mexicano de noche: un ranchero con linterna entre los magueyes"),
    ("c55", "rancho", w("todavía"), "La linterna encuentra una gallina con ojos en X"),
    ("c56", "rancho", w("marcas", d=-0.1), "Entre los magueyes, dos ojos rojos"),
    ("c57", "rancho", w("dice que"), "El ranchero voltea, asustado"),
    # 11. CIERRE
    ("c58", "rancho", w("crees"), "La cámara sube de los magueyes al cielo estrellado: luces extrañas se mueven y desaparecen"),
    ("c59", "rancho", w("de este mundo", 75.0, d=-0.06), "VERSIÓN TENEBROSA: el Chupacabras aparece de golpe frente a la cámara (golpe grave + temblor)"),
    ("c60", "rancho", w("mundo", 75.5, d=0.42), "Corte directo a la pantalla final: ¿ES DE ESTE MUNDO? (cielo con las luces)"),
]

shots = []
for i, (sid, st, t0, desc) in enumerate(SHOTS):
    t1 = SHOTS[i + 1][2] if i + 1 < len(SHOTS) else DUR
    shots.append(dict(id=sid, set=st, t0=round(t0, 3), t1=round(t1, 3), desc=desc))
plan = dict(fps=FPS, duration=DUR, shots=shots, marks=dict(
    tenebroso=0.0, sangre1=w("sangre"), disparo=w("dispararon"), mundo=w("de este mundo", 75.0),
    cabras=w("cabras"), gallinas=w("gallinas"), conejos=w("conejos"), mexico=w("méxico"), centro=w("centroamérica"),
    eeuu=w("estados unidos"), coyote=w("coyote"), espinas=w("espinas"), ojos=w("ojos", 28.0), final=w("mundo", 75.5, d=0.42)))
json.dump(plan, open(os.path.join(HERE, "plan.json"), "w"), indent=1, ensure_ascii=False)
for s in shots:
    print(f"{s['id']} {s['set']:6s} {s['t0']:6.2f}-{s['t1']:6.2f} ({s['t1'] - s['t0']:.2f})  {s['desc'][:60]}")
print("duración", DUR, plan["marks"], len(shots), "tomas")
