"""Plan de tomas de "El Charro Negro" (estilo Gomitas 3D): cada toma anclada a la narración (narracion_final.mp3).

python3 projects/charro3d/plan.py  -> escribe plan.json (lo leen los escenarios 3D y el storyboard)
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
    # 1. HOOK
    ("c01", "camino", 0.0, "Atardecer morado-naranja: el Charro (cara NORMAL) de pie en el camino extiende hacia la cámara una bolsa de oro que brilla · LEYENDA MEXICANA"),
    ("c02", "camino", 2.1, "Contrapicado 3/4 del Charro con la bolsa; en «no lo aceptes» cambia de golpe a la cara TENEBROSA (pupilas rojas, sonrisa de dientes, luz roja desde abajo)"),
    # 2. LA LEYENDA
    ("c03", "camino", w("dicen"), "Vuelo aéreo sobre el camino de terracería al atardecer: magueyes, nopales, cruces, casitas de adobe y postes"),
    ("c04", "camino", w("hay un charro"), "El Charro junto a una cruz a la orilla del camino; el cielo pasa del atardecer a la noche y sale la luna llena"),
    ("c05", "camino", w("traje"), "Primer plano: la botonadura de plata brilla; la cámara sube hasta el ala ancha del sombrero"),
    ("c06", "camino", w("un caballo"), "Primer plano del caballo negro de gomita bajo la luna; en «ojos» se le encienden los ojos rojos"),
    # 3. EL ENCUENTRO
    ("c07", "camino", w("una noche"), "El hombre (sombrero de palma, paliacate) camina de noche con su farol; atrás, las luces del pueblo"),
    ("c08", "camino", w("lo vio"), "El hombre se detiene, levanta el farol y se sorprende"),
    ("c09", "camino", w("necesitas"), "Sobre el hombro del hombre: el Charro bajo un árbol seco, cara NORMAL: «¿Necesitas dinero, amigo?»"),
    ("c10", "camino", w("le dijo"), "Contrapicado del Charro con sonrisa de vendedor; levanta la bolsa cerrada"),
    # 4. EL ORO
    ("c11", "camino", w("mostró", d=-0.12), "La bolsa se abre: la luz dorada ilumina la cara del hombre, que mira el oro; el Charro cambia 1 s a la cara TENEBROSA sin que él lo note"),
    ("c12", "camino", w("el hombre estiró", d=-0.02), "Entre el Charro y el hombre: la bolsa abierta ilumina de dorado la cara del hombre; su mano se acerca al oro"),
    # 5. LA ABUELA
    ("c13", "cocina", w("pero recordó", d=-0.04), "Recuerdo en sepia: la abuela en una cocina de adobe junto al fogón se voltea"),
    ("c14", "cocina", w("al charro negro", d=-0.06), "Recuerdo en sepia: la abuela, seria, levanta el dedo: «Al Charro Negro nunca le aceptes nada»"),
    ("c15", "camino", w("nada", 31.0, d=0.06), "Vuelta a la noche: la mano del hombre se detiene y se retira; él se da la vuelta"),
    # 6. LA HUIDA
    ("c16", "camino", w("corrió", d=-0.04), "El hombre corre por el camino con el farol; polvo y luciérnagas; al fondo, el árbol seco"),
    ("c17", "camino", w("escuchó"), "Primer plano del Charro TENEBROSO riéndose a carcajadas, luz roja desde abajo"),
    ("c18", "camino", w("unos cascos", d=-0.05), "El hombre corre hacia la cámara; al fondo, contra la luna, la silueta del Charro montado en su caballo de ojos rojos"),
    # 7. TODAVÍA
    ("c19", "camino", w("dicen que todavía", d=-0.04), "Toma aérea del camino con niebla baja; el Charro a caballo, pequeño en la distancia"),
    ("c20", "camino", w("esperando", d=-0.09), "Cruce de caminos con cruces: el Charro a caballo espera bajo la luna llena"),
    # 8. CIERRE
    ("c21", "camino", w("aceptarías", d=-0.06), "Primer plano: el Charro TENEBROSO mira a la cámara y extiende la bolsa de oro; corte a negro con sus ojos rojos · ¿TÚ LO ACEPTARÍAS?"),
]

shots = []
for i, (sid, st, t0, desc) in enumerate(SHOTS):
    t1 = SHOTS[i + 1][2] if i + 1 < len(SHOTS) else DUR
    shots.append(dict(id=sid, set=st, t0=round(t0, 3), t1=round(t1, 3), desc=desc))
plan = dict(fps=FPS, duration=DUR, shots=shots, marks=dict(
    terror1=w("no lo aceptes"), oro=w("bolsa"), terror2=w("oro", 24.0, d=-0.95), ojos=w("ojos rojos"), vio=w("vio"),
    carcajada=w("carcajada"), blackout=w("oro", 44.5, d=0.62)))
json.dump(plan, open(os.path.join(HERE, "plan.json"), "w"), indent=1, ensure_ascii=False)
for s in shots:
    print(f"{s['id']} {s['set']:7s} {s['t0']:6.2f}-{s['t1']:6.2f} ({s['t1'] - s['t0']:.2f})  {s['desc'][:70]}")
print("duración", DUR, plan["marks"])
