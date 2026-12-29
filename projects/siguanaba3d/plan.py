"""Plan de tomas de "La Siguanaba" (estilo Gomitas 3D): cada toma anclada a la narración (narracion_final.mp3).
Dinamismo: primeros 10 s un corte cada 1–1.5 s; después cada ~1–2 s; >= 45 tomas distintas (video completo).

Escenarios: rio (río de noche con ceibas, amates, bambú, rocas y luna), aereo (río entre montañas al atardecer),
monte (veredas entre árboles, raíces y niebla), pueblo (plaza colonial y casa de la abuela), mapa (Centroamérica).

python3 projects/siguanaba3d/plan.py  -> escribe plan.json (lo leen los escenarios 3D y el storyboard)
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
    ("s01", "rio", 0.0, "De espaldas en una piedra del río, luna enorme, el viento le mueve el cabello · LEYENDA DE CENTROAMÉRICA"),
    ("s02", "rio", w("hermosa", d=-0.2), "Su mano peina el cabello larguísimo con un peine de madera"),
    ("s03", "rio", w("visto", d=0.12), "A ras del agua: de espaldas, empieza a voltear la cabeza"),
    ("s04", "rio", w("nunca", d=-0.04), "¡CARA DE CABALLO TENEBROSA! Se lanza a la cámara"),
    ("s05", "rio", w("veas", d=-0.04), "Carcajada: hocico abierto, dientes y ojos rojos"),
    ("s06", "rio", w("cara", d=0.26), "De espaldas otra vez, tranquila, como si nada"),
    # 2. LOS RÍOS DE CENTROAMÉRICA
    ("s07", "aereo", w("dicen", d=0.16), "Toma aérea: un río entre montañas al atardecer"),
    ("s08", "aereo", w("centroamérica", d=0.1), "A ras del agua entre las montañas; una bandada levanta vuelo"),
    ("s09", "rio", w("cuando cae", d=-0.06), "Cae la noche: la luna sale detrás de la ceiba y se encienden las luciérnagas"),
    ("s10", "rio", w("aparece una", d=-0.08), "Entre las rocas aparece ella, sola, de espaldas"),
    ("s11", "rio", w("peinando", d=-0.06), "Primer plano: el peine baja por el cabello larguísimo"),
    ("s12", "rio", w("negro", 10.9, d=-0.06), "El viento le levanta la melena negra frente a la luna"),
    ("s13", "rio", w("vestido", d=-0.04), "El vestido blanco y su reflejo en el agua: por un instante el reflejo es otro"),
    ("s14", "rio", w("siempre", 13.0, d=-0.06), "De pie en la orilla, siempre de espaldas"),
    # 3. LOS HOMBRES QUE ANDAN SOLOS
    ("s15", "monte", w("se les", d=-0.06), "Un hombre camina solo por la vereda, de noche"),
    ("s16", "monte", w("andan solos", d=-0.06), "Otro cruza un túnel de bambú y voltea hacia atrás"),
    ("s17", "monte", w("sobre todo", d=-0.3), "Otro con un farol oye algo y se detiene"),
    ("s18", "monte", w("engañan", d=-0.14), "Esconde la foto de su esposa en el bolsillo"),
    ("s19", "monte", w("su pareja", d=-0.06), "Mira a los lados; detrás, lejos, algo blanco entre los árboles"),
    # 4. UNA NOCHE
    ("s20", "pueblo", w("una noche", 20.5, d=-0.06), "Sale de la fiesta del pueblo despidiéndose"),
    ("s21", "rio", w("volvía", d=-0.1), "Camina tambaleándose por la orilla del río"),
    ("s22", "rio", w("la vio", d=-0.04), "Se detiene de golpe: la vio"),
    ("s23", "rio", w("orilla del río", d=-0.06), "Sobre su hombro: ella, de espaldas, en la piedra"),
    ("s24", "rio", w("ella volteó", d=-0.1), "Ella voltea apenas"),
    ("s25", "rio", w("le sonrió", d=-0.1), "Su perfil: los ojos entrecerrados y una sonrisa"),
    ("s26", "monte", w("empezó", d=-0.1), "Se levanta y camina hacia los árboles"),
    ("s27", "monte", w("monte", 28.5, d=-0.2), "Él, encantado, se quita el sombrero"),
    # 5. LA SIGUIÓ
    ("s28", "monte", w("él la siguió", d=-0.04), "Vereda iluminada por la luna: ella adelante, él detrás"),
    ("s29", "monte", w("cada vez más lejos", d=-0.08), "Las luces del pueblo se apagan detrás de él"),
    ("s30", "monte", w("cada vez más oscuro", 32.0, d=-0.08), "Casi en la oscuridad: sólo el vestido blanco brilla adelante"),
    # 6. SE DETUVO
    ("s31", "monte", w("hasta que", 33.5, d=-0.06), "Ella se detiene, de espaldas"),
    ("s32", "monte", w("y se dio", d=0.1), "Él se detiene, sonriendo"),
    ("s33", "monte", w("la vuelta", d=-0.02), "Ella empieza a darse la vuelta, muy despacio"),
    ("s34", "monte", 36.6, "Silencio total: el cabello le cubre la cara"),
    # 7. LA REVELACIÓN
    ("s35", "monte", w("no tenía", d=-0.02), "La cabeza agachada, en sombra: ese no es un rostro de mujer"),
    ("s36", "monte", w("mujer", 37.9, d=0.06), "A él se le borra la sonrisa"),
    ("s37", "monte", w("tenía cara", d=0.12), "¡CARA DE CABALLO TENEBROSA!"),
    ("s38", "monte", w("caballo", d=0.1), "La melena al viento, el hocico abierto"),
    ("s39", "monte", w("los ojos rojos", d=0.0), "Primerísimo plano: los ojos rojos"),
    ("s40", "monte", w("una risa", d=-0.12), "La carcajada, desde abajo, con luz roja"),
    ("s41", "monte", w("retumbaba", d=-0.02), "Cara de horror del hombre: se le vuela el sombrero"),
    ("s42", "monte", w("todo el monte", d=-0.06), "Los pájaros salen volando del monte"),
    ("s43", "monte", w("monte", 43.0, d=0.26), "El hombre corre; ella ríe detrás"),
    ("s44", "monte", w("los hombres", 44.0, d=-0.02), "Tropieza y cae"),
    # 8. LOS ASIGUANADOS
    ("s45", "pueblo", w("pierden", d=-0.08), "Amanece en el pueblo: suenan las campanas; él, sentado en la plaza"),
    ("s46", "pueblo", w("la razón", d=0.0), "Mirada perdida y cabello revuelto"),
    ("s47", "pueblo", w("en los pueblos", d=-0.06), "Las vecinas murmuran"),
    ("s48", "pueblo", w("les dicen", 47.5, d=-0.06), "Un vecino lo señala; el niño se esconde"),
    ("s49", "pueblo", w("asiguanados", d=-0.1), "La gente lo rodea · ASIGUANADOS"),
    # 9. EL MAPA Y LA ABUELA
    ("s50", "mapa", w("en guatemala", d=-0.06), "Mapa: se encienden Guatemala y El Salvador"),
    ("s51", "mapa", w("honduras", d=-0.06), "Mapa: Honduras y el sur de México"),
    ("s52", "rio", w("la llaman", d=-0.1), "La Siguanaba, de espaldas, entre la niebla del río"),
    ("s53", "pueblo", w("las abuelas", d=-0.24), "Puerta de la casa, de noche: la abuela detiene al joven"),
    ("s54", "pueblo", w("advierten", d=-0.06), "La abuela advierte con el dedo"),
    ("s55", "pueblo", w("si de noche", d=-0.06), "El joven voltea hacia el río"),
    ("s56", "pueblo", w("una mujer", 57.9, d=-0.06), "Al fondo, en el río, una mujer de blanco, de espaldas"),
    ("s57", "pueblo", w("no la sigas", d=-0.08), "La abuela le dice que no"),
    # 10. PREGUNTA Y CIERRE DEL CANAL
    ("s58", "rio", w("tú la", 60.5, d=-0.08), "De espaldas en el río; la cámara se acerca · ¿LA SEGUIRÍAS?"),
    ("s59", "rio", w("seguirías", d=0.42), "¡Voltea de golpe: CARA DE CABALLO!"),
    ("s60", "rio", VOZ, "Otra vez de espaldas (empata con el cuadro 0) · SÍGUEME PARA MÁS LEYENDAS"),
]
FIN = DUR

if __name__ == "__main__":
    out = []
    for i, (sid, st, t0, desc) in enumerate(SHOTS):
        t1 = SHOTS[i + 1][2] if i + 1 < len(SHOTS) else FIN
        out.append(dict(id=sid, set=st, t0=round(round(t0 * FPS) / FPS, 4), t1=round(round(t1 * FPS) / FPS, 4), desc=desc))
    marks = {k: w(*a) for k, a in dict(espaldas=("espaldas",), hermosa=("hermosa",), pero=("pero",), nunca=("nunca",), veas=("veas",), cara=("cara",), dicen=("dicen",), noche=("la noche",)).items()}
    marks.update(retumba=w("retumbaba"), detuvo=w("detuvo"), blanco=w("blanco"), cara_caballo=w("caballo"), volteo=w("volteó"), apenas=w("apenas"), rojos=w("rojos"), asig=w("asiguanados"), gua=w("guatemala"), sal=w("el salvador"), hon=w("honduras"), sur=w("sur"), mex=w("méxico"), sigas=w("no la sigas"), seguirias=w("seguirías"), voz_fin=VOZ, fin=DUR)
    json.dump(dict(fps=FPS, duration=DUR, shots=out, marks=marks), open(os.path.join(HERE, "plan.json"), "w"), ensure_ascii=False, indent=1)
    for s in out:
        print(f'{s["id"]} {s["set"]:6s} {s["t0"]:7.3f}  {s["t1"] - s["t0"]:.2f} s  {s["desc"]}')
    print(f"{len(out)} tomas · voz {VOZ:.2f} s · video completo {DUR:.2f} s")
