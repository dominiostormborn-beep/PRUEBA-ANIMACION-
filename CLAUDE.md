# Reglas del canal (videos verticales de terror y leyendas, en español)

Responder siempre en español. Estas reglas aplican a TODOS los videos nuevos. Detalle del estilo 3D:
[docs/ESTILO_3D.md](docs/ESTILO_3D.md).

## REGLA: CERO PANTALLAS NEGRAS

- Nunca debe aparecer un cuadro negro o casi negro entre escenas.
- Antes de capturar cada escena 3D, hay que precargar todos sus modelos, texturas y luces, y renderizar 2–3 cuadros "de
  calentamiento" que NO se graban. `engine3d/render.js` ya lo hace solo: al inicio de cada tramo hace `--warm 2`
  cuadros descartados y espera las fuentes. La escena debe resolver `window.sceneReady` sólo cuando todo esté cargado.
- Las transiciones son cortes directos o fundidos cruzados entre dos escenas (crossfade).
  - **PROHIBIDO pasar por negro** (fade to black / dip to black), salvo que el guion lo pida.
  - En `engine/video.py`, `transition="fade"` ya es un fundido cruzado.
  - En `whip` y `zoom`, el hueco se rellena con el plano vecino, nunca con el fondo negro.
- Al terminar el render se revisa el video completo con ffmpeg (signalstats + blackframe + blackdetect):
  - `engine/negros.py` busca cuadros con brillo muy bajo, cuadros casi todo negros y caídas a negro entre tomas.
  - Reemplaza cada uno por el cuadro anterior (o el posterior) y vuelve a revisar.
  - `Video.render()` lo ejecuta automáticamente.
  - A mano: `python3 engine/negros.py final.mp4 --permitir 61.34-62.4 --corregir`
- Un negro pedido por el guion (p. ej. "Corte a negro" final) se declara en el storyboard:
  `v.negro_permitido = [(t0, t1)]`.
- Entregar siempre el reporte: **"frames negros encontrados: X, corregidos: X"**. Si hubo un tramo negro permitido
  por el guion, mencionarlo aparte.

## Reglas permanentes

**Estilo**
- Estilo Gomitas (personajes) sobre escenarios 3D reales. Formato 1080×1920, 30 fps.

**Contenido**
- Nada gráfico.
- Personajes femeninos sin vello facial.
- No inventar citas.
- Animales modelados con detalle reconocible.

**Audio**
- Silencios de más de 0.35 s se recortan a 0.25 s. Nunca se cortan palabras.
- Sin música.
- SFX entre −26 y −30 dB; impactos con máximo −18 dB.
- Efectos bajos y pocos sonidos de transición, muy bajos (mezcla v2 de La Llorona: SFX −7 dB, ambiente −37 dB,
  sólo algunas transiciones a −36 dB).
- Duración del video = narración + 1 s.

**Subtítulos**
- Una palabra a la vez, centrada.
- Blanco bold con contorno negro.
- Palabras clave en amarillo o rojo.
- Una sola altura fija en todo el video (y = 0.775) y pequeño rebote en las palabras clave (`kw_pop`).
- Nunca encimados con rótulos, pantallas, carteles ni caras: revisar una hoja de contacto del video final a 2 cuadros/s.

**Encuadre**
- Zonas seguras: nada importante en el 20 % inferior ni en el 15 % derecho.
- Personajes con ≥ 35–40 % de la altura del cuadro.
- El tercio inferior nunca vacío.
- Los sombreros nunca se cortan en el borde.
- Preferir planos medios y primeros planos.

**Título del hook y cierre del canal** (desde El Silbón, en todos)
- Los primeros 2.5 s llevan, además de los subtítulos, la frase completa del hook como título grande en el tercio
  superior: máximo 2 líneas, bold blanco con borde negro y la palabra clave en rojo.
- Después de la última frase, 1.5 s de cierre con `logo_canal.png` (si existe) y "SÍGUEME PARA MÁS LEYENDAS". Sin logo,
  sólo el texto sobre la última escena. En estos videos la duración es narración + 1.5 s.

**Ritmo**
- El cuadro 0 es impactante: acción y contraste, nunca un fade ni un cuadro oscuro.
- El cuadro 0 es brillante: nada sobre fondo oscuro sin luz.
- En los primeros 10 s, un corte cada 1–1.5 s.
- Mínimo 45 tomas.
- En cada toma pasa algo (corre, voltea, retrocede, se le cae algo): nadie sólo posa.
- El último cuadro empata con el cuadro 0 para que el video se repita en bucle.

## Git

- Trabajar en la rama asignada a la sesión.
- Commit y push al terminar.
- Ignorados: `*.mp4`, `projects/*/sprites/`, `projects/*/.r3d/`, `projects/*/narracion_eco.wav`.
