# 14 · Cortometraje con IA

**Qué es:** un corto narrado, hecho con imágenes y videos generados con IA (Higgsfield) y montado en CapCut. Por ejemplo, la apertura de un evento: personajes, un objeto simbólico y una historia corta.

**Pedir al empezar:** el guion, el estilo visual (con referencias) y el presupuesto de créditos. **Cada creación lleva su sí, con el costo cotizado** ([ia-en-videos.md](../references/ia-en-videos.md)).

## Estilo visual
- **Se decide al principio y no cambia:** por ejemplo, animación 3D de largometraje y no hiperrealista. Se describe el estilo en el prompt; no se nombran películas.
- **Una "biblia" del corto** (un .md en su carpeta): estilo, personajes, frases fijas para los prompts y voces. Todos los prompts salen de ahí, para que cada plano se vea del mismo mundo.
- **Personajes siempre como renders del mismo estilo,** con una hoja de referencia oficial de cada uno.
- **Lo mágico, contenido:** si algo se "enciende", que sea sutil y creíble dentro del mundo (luz por dentro, un aura suave), no efectos exagerados de anime (flotar, rayos, ojos que brillan).
- Los lugares tienen sentido en la historia (una ciudad cotidiana, no un fondo negro), salvo que la persona apruebe otra cosa.

## Orden de trabajo
1. **Primero todas las imágenes aprobadas; los videos al final y juntos.** Un video cuesta mucho más que una imagen: hasta no tener las imágenes bien bajadas a tierra, no se anima nada.
2. Plano por plano, con un storyboard que se va actualizando.
3. **Cada creación pide su sí.** Si la persona aprueba una bolsa para reintentos, es solo para fallas técnicas o un defecto claro en algo ya aprobado.

## Videos
- **En la resolución que la persona pida para la pantalla final** (por ejemplo 2K para proyectar).
- **Siempre 5 s o más:** los trabajos de 4 s fallaron.
- Con imagen de inicio y de final, algunos modelos frenan en el último segundo: se arregla en la edición repartiendo el movimiento, sin generar de nuevo.
- **Clips con diálogo:** el audio de referencia lleva silencios antes, entre y después de las frases, y el video se alarga en proporción (8 s en vez de 5). El prompt dice qué hacen los personajes en esos silencios, con la boca cerrada. Así quedan márgenes para cortar.

## Voces y sonido
- **Voces fijas por personaje:** el mismo modelo, la misma referencia (la cara del personaje) y los mismos parámetros en todas sus líneas. Niveladas a ~−16 LUFS con limitador y 0,4 s de aire al inicio, revisadas con Whisper. Sin puntos suspensivos en el texto: dejan pausas de 2,5 s.
- **Narración:** unos 10 dB por debajo de los personajes si es una voz de fondo.
- **Ambientes y efectos no exagerados,** reales o generados con su sí; nunca sintetizados con código. Se presentan en contexto (el pedazo del corto con el efecto puesto) y la persona elige.

## Montaje
- **Un solo proyecto** para todo el corto: cada cosa nueva se agrega ahí con respaldo. Una versión nueva solo si algo no se puede corregir sobre la misma.
- **La toma de corrido gana a la sincronía exacta:** si no caben las dos, va la continua (el último cuadro de un clip es el primero del siguiente) y se ajusta la velocidad por tramos. La acción clave puede quedar ~1 s después de la palabra.
- **Subtítulos chicos** (size 5, escala 1,2, y −0,517), con el texto exacto del guion, para que no tapen la imagen (`subtitulos_guion.py`).

## Herramientas
- `agregar_clips.py` (clips y voces en el mismo proyecto), `correr_proyecto.py` (correr todo, por ejemplo para un negro inicial), `cambiar_audio.py`, `quitar_audios.py`, `subtitulos_guion.py` y `arreglar_ids_duplicados.py`. Detalle en [herramientas-y-capcut.md](../references/herramientas-y-capcut.md).
