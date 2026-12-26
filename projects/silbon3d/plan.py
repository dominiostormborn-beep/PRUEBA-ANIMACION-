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
    # 3. EL JOVEN Y SU PADRE
    ("s12", "hato", 12.97, "Una casa llanera de día: el joven se mece en la hamaca"),
    ("s13", "hato", 14.27, "Malcriado: patea la totuma que le acercan"),
    ("s14", "hato", 15.27, "Caprichoso: cruza los brazos y voltea la cara"),
    ("s15", "hato", 16.50, "Un día le exige a su padre, señalando el monte"),
    ("s16", "llano", 17.94, "Un venado levanta la cabeza entre el pasto"),
    ("s17", "llano", 18.95, "El padre sale con su escopeta al amanecer"),
    ("s18", "llano", 19.94, "El padre vuelve al atardecer, cansado"),
    ("s19", "hato", 21.00, "Sin nada: enseña las manos vacías; el joven se levanta"),
    # 4. LA FURIA
    ("s20", "hato", 22.40, "Rostro furioso: la gomita cambia a rojo oscuro"),
    ("s21", "hato", 23.55, "El joven avanza con los puños cerrados, contra el cielo rojo"),
    ("s22", "llano", 24.27, "Grito lejano: los pájaros salen volando del morichal"),
    ("s23", "hato", 25.10, "El sombrero del padre cae al suelo"),
    # 5. LA MALDICIÓN
    ("s24", "hato", 26.05, "El abuelo llega furioso con el látigo enrollado"),
    ("s25", "hato", 27.54, "SOMBRAS en la pared: el joven amarrado al árbol"),
    ("s26", "hato", 29.04, "SOMBRA del abuelo con el látigo en el aire; caen hojas"),
    ("s27", "hato", 30.05, "¡Lo maldijo!: el abuelo lo señala, relámpago detrás"),
    ("s28", "hato", 31.12, "Huesos blancos de caricatura giran y entran solos en el saco"),
    ("s29", "hato", 32.55, "El saco cae sobre su hombro"),
    ("s30", "hato", 33.34, "Se estira y se vuelve gris"),
    ("s31", "hato", 34.05, "TENEBROSO: ya es el Silbón"),
    # 6. LOS PERROS
    ("s32", "hato", 35.14, "El abuelo suelta a los perros"),
    ("s33", "llano", 36.10, "Los perros corren ladrando hacia la cámara"),
    ("s34", "llano", 37.04, "El Silbón huye por la sabana de noche"),
    ("s35", "llano", 37.70, "Los perros detrás de él"),
    # 7. EL SILBIDO
    ("s36", "llano", 38.52, "El Silbón camina con la luna detrás"),
    ("s37", "llano", 40.18, "Avanza entre la niebla y las luciérnagas"),
    ("s38", "llano", 40.88, "Frunce la boca y silba"),
    ("s39", "llano", 41.98, "DO: pies descalzos que pisan el pasto"),
    ("s40", "llano", 42.78, "RE: de espaldas, sombrero y saco frente a la luna"),
    ("s41", "llano", 43.38, "MI: el ganado levanta la cabeza"),
    ("s42", "llano", 44.00, "FA: los huesos chocan en el saco"),
    ("s43", "casa", 44.60, "SOL: el niño se sienta en la cama, asustado"),
    ("s44", "llano", 45.50, "LA: las garzas huyen frente a la luna"),
    ("s45", "llano", 45.97, "SI: TENEBROSO silbando"),
    # 8. CERCA / LEJOS
    ("s46", "llano", 46.43, "Un llanero camina de noche con su linterna"),
    ("s47", "llano", 48.12, "¡Silbido fuerte!: se tapa los oídos"),
    ("s48", "llano", 49.18, "...pero el Silbón está lejos, en el horizonte"),
    ("s49", "llano", 50.06, "Silbido débil: el llanero respira tranquilo; detrás aparecen dos ojos"),
    ("s50", "llano", 51.50, "El llanero voltea despacio"),
    ("s51", "llano", 51.94, "TENEBROSO junto a él"),
    # 9. LOS HUESOS
    ("s52", "casa", 52.80, "El Silbón llega frente a una casa"),
    ("s53", "casa", 54.10, "Se sienta y baja el saco"),
    ("s54", "casa", 55.36, "Saca un hueso del saco"),
    ("s55", "casa", 56.50, "Uno por uno: la fila de huesos y su cara al fondo"),
    ("s56", "casa", 57.62, "Nadie lo escucha: la familia duerme y él mira por la ventana"),
    ("s57", "casa", 58.94, "Amanece: el banco vacío y un solo hueso"),
    ("s58", "casa", 59.80, "La familia despierta y voltea"),
    ("s59", "casa", 60.72, "La cobija quieta y la luz del amanecer"),
    # 10. CIERRE
    ("s60", "casa", 62.12, "El Silbón sentado mira a la cámara · ¿LA HABÍAS ESCUCHADO?"),
    ("s61", "casa", 64.08, "Cierre del canal: SÍGUEME PARA MÁS LEYENDAS (empata con el cuadro 0)"),
]
MARKS = {
    "contando": w("contando"), "huesos1": w("huesos"), "familia1": w("familia", 4.0), "amanecer1": w("amanecer"),
    "venezuela": w("venezuela"), "colombia": w("colombia"), "vive": w("vive"), "espanto": w("espanto"), "silbon": w("silbón"),
    "voz_fin": round(VOZ, 3),
    **{k: w(q, t) for k, q, t in [("furia", "furia", 22), ("arbol", "árbol", 28), ("maldijo", "maldijo", 29.5), ("saco", "saco", 32), ("eternidad", "eternidad", 33), ("do", "do", 41.8), ("re", "re", 42.6),
                                  ("mi", "mi", 43.2), ("fa", "fa", 43.8), ("sol", "sol", 44.4), ("la", "la", 45.3), ("si", "si", 45.8), ("cerca", "cerca", 47), ("lejos", "lejos", 48.5), ("lejos2", "lejos", 50.2), ("junto", "junto", 51)]},
}


def main():
    shots = []
    for i, (sid, st, t0, desc) in enumerate(SHOTS):
        t1 = SHOTS[i + 1][2] if i + 1 < len(SHOTS) else DUR
        assert t1 > t0, sid
        shots.append(dict(id=sid, set=st, t0=round(round(t0 * FPS) / FPS, 4), t1=round(round(t1 * FPS) / FPS, 4), desc=desc))
    json.dump(dict(fps=FPS, duration=DUR, shots=shots, marks=MARKS), open(os.path.join(HERE, "plan.json"), "w"), ensure_ascii=False, indent=1)
    for s in shots:
        print(f"{s['id']} {s['set']:6s} {s['t0']:6.2f}-{s['t1']:6.2f} ({s['t1'] - s['t0']:.2f}) {s['desc']}")
    print("tomas:", len(shots), "dur:", DUR)


if __name__ == "__main__":
    main()
