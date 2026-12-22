# Estilo oficial de escenarios — 3D real

Aprobado en la prueba "San Francisco 1969" (dic-2026). **Referencia visual obligatoria para todos
los videos:** [`estilo_escenarios.png`](estilo_escenarios.png). Los personajes siguen siendo
SIEMPRE los nuestros (Gomitas, `hoja_personajes.png` / estilo de los videos anteriores).

![estilo](estilo_escenarios.png)

## Qué es el estilo

- Escenarios **3D low-poly con volumen real**: geometría modelada por código, con materiales
  mate y luz de cine. Nada de capas planas con parallax.
- **Luz cinematográfica**: crepúsculo (cielo azul profundo → horizonte cálido), farolas con cono
  de luz y halo, ventanas encendidas, faros. Sombras suaves y niebla con profundidad.
- **Cámara dentro del espacio**: baja, cerca del suelo, con dolly, grúa o travelling lento y un leve
  temblor de mano. Desenfoque de profundidad (DOF) y rack focus.
- **Ritmo**: cortes cada 1–2 s y acción desde el primer segundo.
- **Personajes 2D** como billboards dentro de la escena 3D: escala real (≈1.75 m), sombra
  proyectada en el suelo y sombra de contacto. Los objetos 3D los tapan.

## Reglas obligatorias (todos los videos con este estilo)

0. **CERO PANTALLAS NEGRAS** (regla completa en [CLAUDE.md](../CLAUDE.md)).
   - Nunca hay un cuadro negro o casi negro entre escenas.
   - Hay 2–3 cuadros de calentamiento sin grabar antes de cada escena 3D.
   - Las transiciones son corte directo o fundido cruzado, nunca un paso por negro (salvo que el guion lo pida).
   - Al final, `engine/negros.py` revisa el video, corrige y entrega el reporte
     "frames negros encontrados: X, corregidos: X".
1. **Nada de fades desde negro.** El cuadro 0 ya está iluminado y con acción. Los títulos están
   visibles desde el cuadro 0 y sólo se desvanecen al salir.
2. **Integración de luz en los personajes 2D**: `billboard()` de `engine3d/lib/kit.js` lo hace
   solo. Hay que llamar `pj.face(camera, flip, scene)` en cada cuadro.
   - El sprite **no es emisivo**: lo iluminan las luces reales de la escena. Así toma un tono
     cálido junto a farolas y ventanas, y uno más frío en la niebla, el cielo o la noche.
     La niebla también le afecta.
   - **Sombra suave en el lado opuesto a la luz**: se ilumina con una pseudo-normal redondeada
     que se saca de la silueta.
   - **Rim light** del color de la fuente principal, en el borde que mira hacia esa fuente.
   - **Nunca más brillante que el escenario**: el rim está limitado (`rimMax`) y no hay luz
     propia. Si un personaje queda demasiado oscuro, se agrega una luz práctica en la escena
     (farola, ventana, linterna). No se sube la emisión.
3. **Encuadre**: en tomas con personaje, éste ocupa **≥ 35–40 % de la altura** del cuadro.
   Evita grandes áreas vacías de pared o suelo.
   - Marca esas tomas con `char: true` en `SHOTS`.
   - La escena expone `window.frameInfo()`, que devuelve `{shot, charShot, charH}`.
4. **El tercio inferior nunca queda negro ni vacío**. Hay que poblarlo:
   - con reflejos (`wetStreak`, charcos);
   - con utilería en primer plano: `hydrant`, `mailbox`, `bench`, `trashCan`, `newsBox`, `leaves`;
   - o reencuadrando.
5. **Paleta**: crepúsculo y luces cálidas como en la prueba. Aunque la historia sea de noche,
   siempre debe haber fuentes de luz que den color: farolas, ventanas, luna o faros.

Y siguen vigentes las reglas de siempre:
- Zonas seguras: nada importante en el 20 % inferior ni en el 15 % derecho.
- Sin música. SFX entre −26 y −30 dB, impactos con máximo −18 dB.
- Subtítulos de una palabra, centrados.
- Víctimas reales sólo en silueta o de espaldas, sin violencia gráfica.
- Armas nunca en primer plano ni apuntando a cámara.
- Personajes femeninos sin vello facial.

## Cómo se construye una escena

```
projects/<video>/<escena>/escena.html       escena three.js (importa /engine3d/lib/kit.js)
projects/<video>/<escena>/sprite_*.json     acciones del personaje -> sprites PNG
```

1. Sprites del personaje (motor 2D de siempre):
   ```bash
   python3 engine3d/sprites.py projects/<v>/<e>/sprites/<pj> --spec projects/<v>/<e>/sprite_<pj>.json --fps 30 --dur 10
   ```
2. Cuadros de prueba. Revisa la hoja de contactos y corre el QA:
   ```bash
   node engine3d/render.js projects/<v>/<e>/escena.html <dir> --only 0,45,90,150
   ```
   ```bash
   python3 engine3d/qa.py <dir> --every 1
   ```
3. Render completo (≈1.7 s por cuadro en CPU) y QA:
   ```bash
   node engine3d/render.js projects/<v>/<e>/escena.html <dir>
   ```
   ```bash
   python3 engine3d/qa.py <dir> --every 10
   ```
4. Composición: grano, viñeta, títulos y SFX, sin fades (ver `projects/pruebas3d/sf1969/componer.py`).

`engine3d/qa.py` falla si:
- hay cuadros planos, porque la cámara quedó dentro de un objeto (revisa todos los cuadros);
- el cuadro 0 está oscuro o fundido;
- un personaje ocupa < 35 % en una toma con personaje;
- el tercio inferior es negro o vacío.

Avisa si no hay luces cálidas visibles.

## Limitaciones conocidas

- **Render en CPU** (WebGL por SwiftShader): ≈1.7 s por cuadro a 1080×1920, unos 75 min por
  cada 90 s de video.
- **Modelado procedural** low-poly, sin modelos descargados.
- **Personajes planos**: sólo vistas de frente o de perfil (no giran en 3D).
- **Reflejos y DOF aproximados**: env map, rayas falsas y DOF en post. No es trazado de rayos.
