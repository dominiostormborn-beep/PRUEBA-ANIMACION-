# Análisis del video de referencia ("Eusebio y el diablo") y prueba "Gomitas 3D"

## Lo que hace el video de referencia (3:15, 576×1024)
- **Personajes 3D de verdad** (no sprites): cuerpo modelado con volumen, cara de caricatura pegada a la cabeza
  (ojos enormes, cejas, boca que cambia), sombras reales y largas en el piso. Se mueven: caminan, saludan,
  se sientan, cruzan la pierna, giran el cuerpo y la cabeza y parpadean.
- **Escenarios más realistas**: tierra con textura y relieve, pasto seco instanciado, cercas de madera,
  casas de adobe con teja, árboles secos, cerros, cielo con nubes y sol o luna, polvo flotando.
- **Luz de cine**: atardecer naranja o noche azul con luna, contraluz, bloom en el fuego y la lava,
  desenfoque de fondo, viñeta y grano.
- **Cámara**: casi siempre en movimiento continuo (push-in, dolly, arco). Tomas de 2.5 a 5 s y pocos cortes
  duros. Muchas cosas pasan DENTRO de la toma: la milpa se seca, la piedra se enciende, los ojos se ponen rojos.
- **Subtítulos**: frase en el tercio superior, la palabra actual en blanco y las demás en gris (karaoke).

## Cómo lo adaptamos a nuestro canal
- `engine3d/lib/gomita3d.js`: nuestras Gomitas (hoja_personajes.png) convertidas en modelos 3D con esqueleto:
  - cabeza de gomita brillante con contorno negro;
  - cara en canvas con expresiones (sonrisa, "o", dientes, ondulada…), parpadeo y mirada;
  - cuerpo de palitos con articulaciones, manos de bolita y zapatos;
  - sombreros 3D: vaquero, policía, copa, casco y gorro;
  - poses y ciclos: caminar, saludar, señalar, susto y "¿qué?".
- `pueblo.html`: escenario de prueba al atardecer con sombras reales.

## Puntos por decidir con el canal
- Ritmo de cortes: la referencia usa tomas de 2.5 a 5 s con movimiento continuo. Nuestra regla actual es
  de 1.5 a 2.5 s.
- Subtítulos: karaoke por frase (como la referencia) o mantener una palabra grande al centro.
