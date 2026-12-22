# PRUEBA-ANIMACIÓN — fábrica de videos verticales 2D + 3D

Videos verticales **9:16 (1080×1920, 30 fps)** con personajes stickman 2D propios
sobre escenarios 3D renderizados en Blender, efectos de sonido, movimientos de
cámara, transiciones y subtítulos sincronizados con la narración.

## Estilo de personajes: "Gomitas"

![hoja](docs/hoja_personajes.png)

- Cabeza de **gomita** (superelipse) de color, con sombreado cel y contorno grueso.
- Ojos **binoculares** (dos óvalos altos pegados), párpados y cejas gruesas expresivas.
- Brazos y piernas de **manguera** (curvas), manos-bolita del color de la cabeza, zapatos redondos.
- **Línea viva**: el contorno tiembla sutilmente como dibujo a mano.
- **Emotes** flotantes: `!`, `?`, `sudor`, `corazon`, `$`, `enojo`, `idea`, `zzz`, `chispas`.
- Accesorios: sombreros (`copa`, `gorra`, `casco`, `vaquero`, `gorro`, `corona`, `fedora`,
  `chef`, `graduado`, `policia`), gafas (`redondas`, `oscuras`), bigote,
  cuello (`corbata:color`, `moño:color`, `bufanda:color`).
- Poses: `neutral point point_up shrug arms_up think surprise sad angry smug hold hold_up scared wave facepalm count`.
- Acciones: `talk` (lip-sync con la voz), `walk`, `run`, `move`, `jump`, `shake`, `look`,
  `emote`, `prop`, `pop_in`, `turn`, `scale_to`.

## Estilo oficial de escenarios: 3D real (desde dic-2026)

![escenarios](docs/estilo_escenarios.png)

Escenarios **3D low-poly reales** (three.js, cámara que se mueve dentro del espacio) con los
personajes Gomitas como sprites 2D integrados en la luz de la escena. Reglas obligatorias,
cómo se construye una escena y cómo se verifica: **[docs/ESTILO_3D.md](docs/ESTILO_3D.md)**.
Escena de referencia aprobada: `projects/pruebas3d/sf1969/`.

## Estructura

```
engine/
  character.py     personajes Gomitas (Skia)
  props.py         sombreros y objetos 2D (bolsa de dinero, pico, moneda, dinamita...)
  blender_kit.py   kit 3D: materiales procedurales, luces, cámara, marcas proyectadas
  scenes/*.py      escenarios 3D (calle, oficina, ...) con sus planos de cámara
  render_bg.py     renderiza los planos de fondo de un escenario
  sfx.py           efectos de sonido sintetizados + mezclador
  subtitles.py     transcripción Whisper con tiempos por palabra
  video.py         compositor: cámara, transiciones, subtítulos, audio → MP4
  negros.py        revisión CERO PANTALLAS NEGRAS (ffmpeg) + corrección automática del video final
engine3d/
  lib/kit.js       kit three.js: render + DOF + bloom, cielo, casas, farolas, autos, utilería,
                   billboard de personaje con integración de luz
  render.js        renderiza una escena .html cuadro a cuadro en Chromium headless (+ qa.json)
  sprites.py       exporta la secuencia PNG de un personaje 2D para usarla como billboard
  qa.py            verifica las reglas del estilo 3D sobre los cuadros renderizados
projects/<nombre>/
  audio.mp3        narración
  storyboard.py    guion visual (planos anclados a frases del audio)
  bg/              fondos renderizados
  final.mp4        video final
```

## Flujo para un video nuevo

1. Copiar el audio a `projects/<nombre>/audio.mp3`.
2. Transcribir: `python3 engine/subtitles.py projects/<nombre>/audio.mp3 --lang es`
3. Escribir/adaptar escenarios en `engine/scenes/` según la historia.
4. Renderizar fondos: `python3 engine/render_bg.py <escenario> --variant dia --shots a,b --out projects/<nombre>/bg`
   (`--preview` para pruebas rápidas a media resolución).
5. Escribir `storyboard.py` (ver `projects/demo/storyboard.py`). Cada plano se ancla
   a la narración con `v.at("frase")`, así el video dura exactamente lo mismo que el audio.
6. Revisar cuadros: `python3 projects/<nombre>/storyboard.py --still 12.5`
7. Render final: `python3 projects/<nombre>/storyboard.py` → `projects/<nombre>/final.mp4`
   (al terminar corre `engine/negros.py`, que imprime "frames negros encontrados: X, corregidos: X").

## Instalación (sesión nueva)

```bash
bash setup.sh
```

Requiere acceso de red a `huggingface.co` y `us.aws.cdn.hf.co` para el modelo de Whisper.

## Licencias

Tipografías Lilita One y Fredoka bajo SIL OFL (ver `engine/assets/fonts/`).
Efectos de sonido generados por código (sin muestras de terceros).
