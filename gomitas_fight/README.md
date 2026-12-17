# Gomitas 3D – Peleas para TikTok

Videos verticales (1080x1920, 30 fps) de peleas entre personajes "gomita":
cabeza 3D brillante tipo caramelo, ojos cartoon, cuerpo de palitos negros,
manos y pies de bolita, bufanda roja y sombreros. El escenario es un camino
rural al atardecer con cielo morado.

Todo se genera con código, sin assets externos (solo la fuente *Luckiest Guy*, con licencia OFL):

| Archivo | Qué hace |
|---|---|
| `fight.py` | Escena 3D en Blender (`bpy`): escenario, personajes, coreografía, cámara, efectos 3D y render con Cycles |
| `post.py` | Postproducción 2D: líneas de velocidad, estelas, destellos, impact frames tipo anime, bloom, aberración cromática, viñeta, onomatopeyas y textos |
| `audio.py` | Música trap a 150 BPM y efectos de sonido sintetizados (golpes, whoosh, explosión, madera, carga de poder, pajaritos) |
| `make_video.sh` | Corre todo y arma el mp4 final en `output/` |

## Video 01 – "Vaquero vs Policía" (8 s)

1. **0.0–0.9 s**: los dos en guardia, rebotando. Aparecen "ROUND 1" y "FIGHT!".
2. **0.9–1.5 s**: primer plano del vaquero, que se enoja y le brilla el ojo.
3. **1.5–2.0 s**: el vaquero embiste y golpea ("POW!"). El policía bloquea y patina hacia atrás.
4. **2.0–3.2 s**: patada giratoria del policía en cámara lenta ("BAM!"). El sombrero sale volando y la cabeza rebota como gomita.
5. **3.2–4.0 s**: el vaquero cae, se arrastra por el suelo y se levanta de un salto.
6. **4.0–5.1 s**: carga de poder con aura de fuego, rocas que levitan, ojos brillando y temblor de cámara. El policía se asusta y le sale una gota de sudor.
7. **5.1–6.9 s**: dash con estelas, súper golpe con impact frame ("BOOM!!") y cámara lenta orbitando.
8. **6.9–8.0 s**: el policía rompe la cerca ("CRASH!") y queda K.O. con ojos de X y estrellitas. Al vaquero le cae el sombrero del cielo y sonríe. "K.O.!"

## Cómo generar

Requisitos: Python 3.13, `pip install bpy scipy numpy pillow` y `ffmpeg`.

```bash
./make_video.sh                       # calidad final (~1.5 h en 4 núcleos de CPU)
./make_video.sh /tmp/prueba 0.3 12    # vista previa rápida
```

Para revisar solo algunos cuadros:

```bash
python3 fight.py --out test --res 0.4 --samples 24 --frames 20,85,160
```

`--save-blend escena.blend` guarda la escena para abrirla en Blender.

## Cómo hacer los siguientes videos

- **Personajes nuevos**: `Char('nombre', (R, G, B), 'cowboy' | 'cap')`. El color define la gomita.
  Para un sombrero nuevo, se agrega una función como `cowboy_hat()` o `police_cap()`.
- **Coreografía**: con `personaje.key(tiempo, ease, **pose)` se definen poses clave: posición, giro,
  agachado, inclinación, manos (`hR`, `hL`), pies (`fR`, `fL`) y cara (`brow`, `eye`, `mouth`,
  `look`, `xeyes`). `align()` ajusta la posición para que un golpe conecte exactamente.
- **Cámara lenta y congelados**: se ajustan en `TIMELINE`. **Tomas de cámara**: en `SHOTS` y `camera_at()`.
- **Escenario**: todo está en `build_environment()` y `build_world()` (casas, cercas, postes, árbol,
  pasto y colores del cielo). Para cambiar de escenario se cambian esas dos funciones.
