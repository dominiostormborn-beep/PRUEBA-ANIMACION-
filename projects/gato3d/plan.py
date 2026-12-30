"""Plan de tomas de "El gato que humilló al diablo" (estilo Gomitas 3D): cada toma anclada a la narración (narracion_final.mp3).
Dinamismo: primeros 10 s un corte cada 1–1.5 s; después cada ~1–2 s; >= 45 tomas distintas (video completo).

Escenarios: casa / hogar / noche / cuenta / ultimo / berrinche (interior de la cabaña, ver sets/base.js), sala (sala moderna de hoy),
bosque (pinos, niebla, luna y la cabaña por fuera).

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
    ("s09", "hogar", w("una mujer", d=-0.06), "Interior cálido: la mujer mece la cuna junto a la chimenea y el gato la acompaña"),
    ("s10", "hogar", w("su bebé", d=-0.04), "El bebé duerme en su cuna de madera, sonriendo"),
    ("s11", "hogar", w("un gato", 9.6, d=-0.06), "El gato negro acurrucado: levanta la cabeza y mira a la cámara"),
    # 3. EL ENCARGO
    ("s12", "hogar", w("una noche", d=-0.06), "La mujer se acomoda el rebozo"),
    ("s13", "hogar", w("salir al", d=-0.06), "Toma su farol y voltea hacia la puerta"),
    ("s14", "hogar", w("antes de", d=-0.06), "Besa al bebé en la frente"),
    ("s15", "hogar", w("le susurró", d=-0.04), "Se agacha y le susurra al gato"),
    ("s16", "hogar", w("cuídalo", d=-0.08), "Primer plano: el gato asiente, tranquilo"),
    ("s17", "bosque", w("que yo", 15.5, d=-0.04), "La mujer se va por el bosque con su farol; la cabaña queda atrás"),
    # 4. MEDIANOCHE
    ("s18", "noche", w("a medianoche", d=-0.08), "El reloj de péndulo marca las doce"),
    ("s19", "noche", w("las velas", d=-0.04), "Las tres velas se apagan una por una"),
    ("s20", "noche", w("solas", d=0.2), "El cuarto queda en penumbra; el gato abre los ojos"),
    ("s21", "noche", w("en la esquina", d=-0.02), "Una sombra con cuernos crece en la pared, junto a la cuna"),
    ("s22", "noche", w("apareció", d=-0.04), "En la oscuridad se abren dos ojos amarillos"),
    ("s23", "noche", w("diablo", 21.0, d=-0.06), "¡EL DIABLO! Contrapicado, garras abiertas y sombra gigante"),
    ("s24", "noche", w("vengo", d=-0.08), "Primer plano: «Vengo por el niño»"),
    ("s25", "noche", w("niño", 23.0, d=-0.06), "La garra se estira hacia la cuna (nunca toca al bebé)"),
    # 5. EL GATO
    ("s26", "noche", w("el gato saltó", d=-0.1), "CÁMARA LENTA: el gato salta por el aire"),
    ("s27", "noche", w("la cuna", 24.5, d=-0.02), "Se planta en el borde de la cuna, frente al diablo"),
    ("s28", "noche", w("sin miedo", d=-0.06), "Primerísimo plano: los ojos dorados, tranquilos"),
    ("s29", "noche", w("no puedes", d=-0.06), "El diablo frena en seco, sorprendido"),
    ("s30", "noche", w("está a mi", d=-0.06), "«Está a mi cargo»: el gato frente al diablo, el bebé dormido"),
    # 6. EL TRATO
    ("s31", "noche", w("el diablo sonrió", d=-0.06), "Al diablo le crece la sonrisa"),
    ("s32", "noche", w("a mí nadie", d=-0.06), "Se agacha hasta quedar nariz con nariz con el gato"),
    ("s33", "noche", w("qué hacer", d=-0.04), "Contrapicado: se señala a sí mismo, soberbio"),
    ("s34", "noche", w("y el gato le", 30.5, d=-0.06), "El gato ladea la cabeza, con toda calma"),
    ("s35", "noche", w("un trato", 31.5, d=-0.04), "El gato levanta una patita: hay trato"),
    ("s36", "noche", w("si cuentas", d=-0.06), "La cámara recorre su pelaje: son miles de pelos"),
    ("s37", "noche", w("de mi cuerpo", d=-0.04), "Se para en la cuna y esponja la cola"),
    ("s38", "noche", w("el niño es", d=-0.06), "El diablo se frota las garras detrás de la cuna"),
    ("s39", "noche", w("si fallas", d=-0.06), "Primer plano del gato: «Si fallas, te vas»"),
    ("s40", "noche", w("y nunca vuelves", d=-0.06), "El diablo lo piensa, con la garra en la barbilla"),
    ("s41", "noche", w("tienes tres", d=-0.08), "Tres velas se encienden solas en la mesa: las tres oportunidades"),
    # 7. PRIMER INTENTO
    ("s42", "cuenta", w("el diablo", 39.0, d=-0.06), "El diablo se truena los dedos, confiado"),
    ("s43", "cuenta", w("rechaza", d=-0.06), "Se arrodilla frente al gato, que ya lo espera en la banca"),
    ("s44", "cuenta", w("empezó", 41.5, d=-0.06), "La garra separa los pelos, uno por uno"),
    ("s45", "cuenta", w("mil", 42.3, d=-0.06), "Cara de concentración · 1000"),
    ("s46", "cuenta", w("dos mil", d=-0.06), "Cuenta la cola; el gato, aburrido · 2000"),
    ("s47", "cuenta", w("siete mil", d=-0.06), "Los dos frente a frente, números por todos lados · 7000"),
    ("s48", "cuenta", w("pero un pájaro", d=-0.06), "Un pajarito amarillo se para en la ventana y canta"),
    ("s49", "cuenta", w("en la ventana", 45.0, d=-0.06), "Desde la ventana: el diablo voltea a verlo"),
    ("s50", "cuenta", w("perdió la cuenta", d=-0.1), "Los números se le desordenan y se caen"),
    # 8. UNO
    ("s51", "cuenta", w("el gato bostezó", d=-0.06), "Primer plano: el gato bosteza"),
    ("s52", "cuenta", w("llevas uno", d=-0.06), "Se apaga la PRIMERA vela · 1 DE 3"),
    ("s53", "cuenta", w("te quedan dos", d=-0.06), "El gato, muy tranquilo; el diablo, atrás, aprieta los colmillos"),
    # 9. SEGUNDO INTENTO
    ("s54", "cuenta", w("furioso", d=-0.06), "Furioso: le sale humo de los cuernos"),
    ("s55", "cuenta", w("a empezar", d=-0.06), "La garra cuenta a toda velocidad"),
    ("s56", "cuenta", w("un millón", d=-0.06), "Los ojos le van de un lado a otro · 1,000,000"),
    ("s57", "cuenta", w("tres millones", d=-0.06), "La cámara gira alrededor de los dos · 3,000,000"),
    ("s58", "cuenta", w("y una ráfaga", d=-0.06), "La ventana tiembla con el viento"),
    ("s59", "cuenta", w("entró por", d=-0.06), "¡La ventana se abre de golpe! Entran hojas y viento"),
    ("s60", "cuenta", w("sacudió", d=-0.06), "El viento le revuelve todo el pelo al gato; los números vuelan"),
    # 10. DOS
    ("s61", "cuenta", w("llevas dos", d=-0.06), "El gato se lame la patita, presumido"),
    ("s62", "cuenta", w("dijo el gato", 59.0, d=-0.04), "El diablo, despeinado y con hojas en los cuernos"),
    ("s63", "cuenta", w("te queda uno", d=-0.06), "Se apaga la SEGUNDA vela · 2 DE 3"),
    # 11. ÚLTIMO INTENTO
    ("s64", "ultimo", w("esta vez", d=-0.06), "El diablo cierra la ventana de un golpe"),
    ("s65", "ultimo", w("juró que", d=-0.06), "La tapa con una manta"),
    ("s66", "ultimo", w("lo distraería", d=-0.06), "Se sienta en el piso, muy concentrado"),
    ("s67", "ultimo", w("contó despacio", d=-0.06), "Muy despacio, separa un solo pelo"),
    ("s68", "ultimo", w("cinco millones", d=-0.06), "Bizco y sudando · 5,000,000"),
    ("s69", "ultimo", w("ocho millones", d=-0.06), "La cámara se acerca lentamente · 8,000,000"),
    ("s70", "ultimo", w("ya casi", d=-0.06), "Le tiembla la garra: ya casi termina"),
    # 12. EL ESTORNUDO
    ("s71", "ultimo", w("pero el gato le", 68.5, d=-0.06), "El gato mira de reojo, travieso, y levanta la cola"),
    ("s72", "ultimo", w("rozó la nariz", d=-0.02), "La punta de la cola se acerca a la nariz del diablo"),
    ("s73", "ultimo", w("de su cola", d=0.0), "Le hace cosquillas: el diablo aguanta el estornudo"),
    ("s74", "ultimo", w("estornudó", d=-0.1), "¡ACHÚ! Un estornudo gigante sacude el cuarto"),
    ("s75", "ultimo", w("y todos los", 72.0, d=-0.02), "El gato queda esponjado como una bola de pelos"),
    ("s76", "ultimo", w("se revolvieron", d=-0.02), "Se apaga la TERCERA vela · 3 DE 3"),
    # 13. PERDISTE
    ("s77", "ultimo", w("el gato se estiró", d=-0.06), "El gato se estira con calma; el diablo, mareado, atrás"),
    ("s78", "ultimo", w("dijo perdiste", d=-0.0), "Primer plano: «Perdiste»"),
    ("s79", "ultimo", w("ahora vete", d=-0.06), "Señala la puerta con la patita"),
    ("s80", "ultimo", w("cierra la puerta", d=-0.06), "Por encima del gato: la puerta se abre sola; el diablo, con la boca abierta"),
    # 14. EL BERRINCHE
    ("s81", "berrinche", w("el diablo gritó", d=0.24), "¡BERRINCHE! Grito con humo saliendo de los cuernos"),
    ("s82", "berrinche", w("tan fuerte", d=-0.02), "Pataletas en el piso"),
    ("s83", "berrinche", w("tembló", d=-0.06), "Tiemblan los cuadros y se caen los platos"),
    ("s84", "bosque", w("la cabaña", 81.0, d=-0.02), "Por fuera, toda la cabaña brinca"),
    ("s85", "berrinche", w("pero no tocó", d=-0.06), "Pasa de largo junto a la cuna, con las manos atrás"),
    ("s86", "berrinche", w("al niño", 83.0, d=-0.06), "El bebé sigue dormido y sonriendo; el gato lo cuida"),
    ("s87", "berrinche", w("porque un trato", d=-0.06), "El diablo sale por la puerta echando humo"),
    ("s88", "berrinche", w("siempre se cumple", d=-0.02), "¡PORTAZO! El gato se queda mirando la puerta"),
    # 15. LA NADA
    ("s89", "sala", w("dicen que", d=-0.06), "Hoy: un gato negro sentado en el respaldo del sillón"),
    ("s90", "sala", w("se quedan", 87.2, d=-0.04), "Se queda mirando fijo a la nada"),
    ("s91", "bosque", w("por las noches", d=-0.04), "Silueta del gato en el techo, frente a la luna"),
    ("s92", "sala", w("vigilando", d=-0.06), "Por la ventana se asoman unos cuernos… y dos ojos amarillos"),
    ("s93", "sala", w("no regrese", d=-0.04), "El gato ni parpadea: el diablo se asusta y se agacha"),
    ("s94", "sala", w("tu gato", 91.0, d=-0.06), "El gato voltea despacio hacia la cámara"),
    ("s95", "sala", w("mirando a la nada", 92.0, d=-0.04), "Primerísimo plano de sus ojos dorados"),
    ("s96", "casa", VOZ, "El diablo tenebroso (empata con el cuadro 0) · SÍGUEME PARA MÁS LEYENDAS"),
]
FIN = DUR

if __name__ == "__main__":
    out = []
    for i, (sid, st, t0, desc) in enumerate(SHOTS):
        t1 = SHOTS[i + 1][2] if i + 1 < len(SHOTS) else FIN
        out.append(dict(id=sid, set=st, t0=round(round(t0 * FPS) / FPS, 4), t1=round(round(t1 * FPS) / FPS, 4), desc=desc))
    marks = dict(velas=[w("velas"), w("se apagaron"), w("solas")], medianoche=w("medianoche"), nada=w("nada", 88.0), diablo=w("diablo"), vencer=w("vencer"), duerme=w("duerme"), tucasa=w("tu casa"), casa=w("casa"), voz_fin=VOZ, fin=DUR)
    json.dump(dict(fps=FPS, duration=DUR, shots=out, marks=marks), open(os.path.join(HERE, "plan.json"), "w"), ensure_ascii=False, indent=1)
    for s in out:
        print(f'{s["id"]} {s["set"]:6s} {s["t0"]:7.3f}  {s["t1"] - s["t0"]:.2f} s  {s["desc"]}')
    print(f"{len(out)} tomas · voz {VOZ:.2f} s · video completo {DUR:.2f} s")
