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
| `gomi.py` | **Motor v2** (desde el episodio 2): movimiento fluido con interpolación suave, física secundaria, accesorios, efectos y cámara reutilizables |
| `ep02_montana.py` | Episodio 2: escenario, personajes, coreografía y cámaras |
| `post_fx.py` | Postproducción 2D genérica: lee la lista de efectos `fx` que escribe cada episodio en `post.json` |
| `sfx.py` | Música y efectos de sonido genéricos: lee la lista de `cues` que escribe cada episodio |
| `make_episode.sh` | Pipeline completo para los episodios del motor v2 |

## Video 01 – "Vaquero vs Policía" (8 s)

1. **0.0–0.9 s**: los dos en guardia, rebotando. Aparecen "ROUND 1" y "FIGHT!".
2. **0.9–1.5 s**: primer plano del vaquero, que se enoja y le brilla el ojo.
3. **1.5–2.0 s**: el vaquero embiste y golpea ("POW!"). El policía bloquea y patina hacia atrás.
4. **2.0–3.2 s**: patada giratoria del policía en cámara lenta ("BAM!"). El sombrero sale volando y la cabeza rebota como gomita.
5. **3.2–4.0 s**: el vaquero cae, se arrastra por el suelo y se levanta de un salto.
6. **4.0–5.1 s**: carga de poder con aura de fuego, rocas que levitan, ojos brillando y temblor de cámara. El policía se asusta y le sale una gota de sudor.
7. **5.1–6.9 s**: dash con estelas, súper golpe con impact frame ("BOOM!!") y cámara lenta orbitando.
8. **6.9–8.0 s**: el policía rompe la cerca ("CRASH!") y queda K.O. con ojos de X y estrellitas. Al vaquero le cae el sombrero del cielo y sonríe. "K.O.!"

## Video 02 – "Duelo en la cima" (10 s)

En la cima de una montaña rodeada de rocas gigantes, sobre un mar de nubes al atardecer.
**Azul** es una gomita azul con bufanda roja y muñequeras. **Lima** es un ninja verde con banda en la frente, cuyas colas ondean con el viento.

1. Toma de dron que baja hasta la arena, con "READY?" y "FIGHT!". Los dos se lanzan y chocan puño contra puño ("BOOM!").
2. Ráfaga de golpes con cámara orbitando: jab, esquiva, gancho, uppercut, patada bloqueada, revés giratorio y segundo choque.
3. Barrida de Lima, mortal hacia atrás de Azul y patada voladora. Lima se teletransporta detrás de Azul y lo lanza al aire ("POW!").
4. Combo aéreo: puño, rodilla y patada de hacha ("WHAM!"). Azul se estrella y hace un cráter ("CRASH!").
5. Azul se levanta y carga poder: aura azul, rayos y rocas que levitan.
6. Dash con estelas y mega golpe con impact frame ("BOOM!!"). Lima atraviesa una roca gigante ("KRAK!").
7. Los dos cargan aura y chocan sus puños en cámara lenta ("KA-BOOM!"). Azul empuja, Lima sale volando al cielo y se ve un brillito.
8. Azul sonríe de lado. "K.O.!"

### Motor v2 (`gomi.py`), para movimientos más fluidos tipo anime o stickman

- Las poses clave se interpolan con curvas suaves (PCHIP, sin rebotes falsos). Cada clave hereda la pose anterior, así que solo se escribe lo que cambia.
- La cabeza es un resorte que se estira y rebota como gomita.
- Bufanda y colas de la banda usan física de cadena (verlet), con viento y gravedad.
- Los puños se estiran en el sentido del movimiento (smear de animación).
- Efectos: aura de fuego, rayos, ondas de choque con borde brillante, anillos, polvo, escombros, cráter, roca que se rompe y teletransporte.

## Cómo generar

Requisitos: Python 3.13, `pip install bpy scipy numpy pillow` y `ffmpeg`.

```bash
./make_video.sh                       # calidad final (~1.5 h en 4 núcleos de CPU)
./make_video.sh /tmp/prueba 0.3 12    # vista previa rápida
```

Episodios del motor v2:

```bash
./make_episode.sh ep02_montana.py pelea_gomitas_02                    # calidad final (~3 h)
./make_episode.sh ep02_montana.py prueba /tmp/prueba 0.25 6           # vista previa rápida
```

Para revisar solo algunos cuadros:

```bash
python3 fight.py --out test --res 0.4 --samples 24 --frames 20,85,160
```

`--save-blend escena.blend` guarda la escena para abrirla en Blender.

## Cómo hacer los siguientes videos

Para episodios nuevos conviene copiar `ep02_montana.py` y usar el motor v2:
`Char.key(t, ease, **pose)`, accesorios (`add_scarf`, `add_headband`, `add_wristbands`), efectos (`Burst`,
`Puffs`, `Aura`, `Bolts`, `Shockwave`...) y la lista `SHOTS` + `camera_at()` para las cámaras.
Los efectos 2D y el sonido se piden desde el episodio con `fx.append(...)` y `cue(...)`.

Notas del episodio 1 (`fight.py`):

- **Personajes nuevos**: `Char('nombre', (R, G, B), 'cowboy' | 'cap')`. El color define la gomita.
  Para un sombrero nuevo, se agrega una función como `cowboy_hat()` o `police_cap()`.
- **Coreografía**: con `personaje.key(tiempo, ease, **pose)` se definen poses clave: posición, giro,
  agachado, inclinación, manos (`hR`, `hL`), pies (`fR`, `fL`) y cara (`brow`, `eye`, `mouth`,
  `look`, `xeyes`). `align()` ajusta la posición para que un golpe conecte exactamente.
- **Cámara lenta y congelados**: se ajustan en `TIMELINE`. **Tomas de cámara**: en `SHOTS` y `camera_at()`.
- **Escenario**: todo está en `build_environment()` y `build_world()` (casas, cercas, postes, árbol,
  pasto y colores del cielo). Para cambiar de escenario se cambian esas dos funciones.
