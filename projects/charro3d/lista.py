"""Genera lista_tomas.md desde plan.json."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
p = json.load(open(os.path.join(HERE, "plan.json")))
L = ["# El Charro Negro — lista de tomas", "",
     "- Estilo: Gomitas 3D oficial (`docs/estilo_gomitas.png`, `hoja_personajes.png`)",
     "- Narración: `narracion_final.mp3` 45,74 s (original 51,67 s; 16 silencios recortados a 0,25 s, sin acelerar)",
     f"- Video final: {p['duration']:.2f} s · 1080×1920 · 30 fps · H.264 · `final.mp4` + `final.srt`",
     f"- {len(p['shots'])} tomas, todas en motor 3D (three.js): escenarios `camino` y `cocina` (recuerdo en sepia)", "",
     "| # | Toma | Escenario | Inicio | Fin | Dur | Descripción |", "|---|---|---|---|---|---|---|"]
for i, s in enumerate(p["shots"], 1):
    L.append(f"| {i} | {s['id']} | {s['set']} | {s['t0']:.2f} | {s['t1']:.2f} | {s['t1'] - s['t0']:.2f} | {s['desc']} |")
open(os.path.join(HERE, "lista_tomas.md"), "w").write("\n".join(L) + "\n")
print("ok")
