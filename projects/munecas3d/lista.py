"""Genera lista_tomas.md desde plan.json."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
p = json.load(open(os.path.join(HERE, "plan.json")))
L = ["# La Isla de las Muñecas — lista de tomas", "",
     "- Estilo: Gomitas 3D oficial (`hoja_personajes.png`); las muñecas son plástico viejo y opaco (no gomitas) para que contrasten",
     "- Narración: `narracion_final.mp3` 61,39 s (original 69,62 s; 25 silencios de más de 0,35 s recortados a 0,25 s, sin cortar palabras; sin música)",
     f"- Video final: {p['duration']:.2f} s · 1080×1920 · 30 fps · H.264 · `final.mp4` + `final.srt`",
     f"- {len(p['shots'])} tomas, todas en motor 3D (three.js): escenarios `isla` (canales de Xochimilco: atardecer, ocaso, noche, amanecer 2001, día nublado) y `choza` (interior de noche)",
     "- Efectos bajos (mezcla de La Llorona v2): canal, ranas y grillos, remo, viento, crujido de plástico, risa infantil con eco, pasos pequeños, susurros; mariachi lejano sólo en la escena 8; sólo 4 sonidos de cambio de escena", "",
     "| # | Toma | Escenario | Inicio | Fin | Dur | Descripción |", "|---|---|---|---|---|---|---|"]
for i, s in enumerate(p["shots"], 1):
    L.append(f"| {i} | {s['id']} | {s['set']} | {s['t0']:.2f} | {s['t1']:.2f} | {s['t1'] - s['t0']:.2f} | {s['desc']} |")
open(os.path.join(HERE, "lista_tomas.md"), "w").write("\n".join(L) + "\n")
print("ok")
