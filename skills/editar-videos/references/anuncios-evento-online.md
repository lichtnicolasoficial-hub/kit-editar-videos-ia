# Anuncios de evento online (formato 17): guía detallada

La ficha corta es [17 Anuncio de evento online](../estilos/17%20Anuncio%20de%20evento%20online.md). Aquí están lo que corrigió a mano quien aprobaba, las medidas para armar y las trampas que ya costaron tiempo.

## Lo que corrigió a mano, en 13 anuncios que abrió
Se sacó comparando cada anuncio entregado con su versión final: `comparar_proyectos.py <lo que entregaste> "<proyecto>"`. Hazlo así después de cada ronda: cada diferencia es una regla.

| Qué cambió | En cuántos | La regla que quedó |
|---|---|---|
| Quitó la "Entrada deslizante" de los subtítulos | 13 de 13 | Subtítulos sin animación de entrada |
| Bajó o achicó el logo, casi siempre al pecho (y de −0,12 a −0,59, escala 0,64–0,90) | 12 | Logo bajo el mentón, ~70 % del ancho |
| Quitó el subtítulo que iba con el logo | 8 de 9 | Mientras está el logo, no hay subtítulo |
| Armó el llamado en bloque ("TOCA EL BOTÓN" + el lugar en el color de la marca) hasta el final | 11 de 14 | Bloque de dos líneas que se queda |
| Borró "y nos vemos allá" | 3 | La despedida va sin subtítulo |
| Subió los subtítulos a una altura fija | 4 | Una sola altura, nunca bajo −0,63 |
| Subió la música (de −27 a −18/−22 LUFS), con keyframes en el logo | 4 | Música a −21 LUFS, +2–3 dB con el logo |
| Subió la voz (+7 a +16 dB) | 3 | Voces parejas entre anuncios |
| Quitó un logo a 2,5 s del anterior | 1 | Dos menciones a menos de 3 s: un logo |
| Puso el logo arriba de la cabeza (tenía los brazos arriba) | 1 | Arriba si hay aire y la boca queda libre |
| Quitó tomas de relleno (0,8 y 1,2 s) | 2 | Fuera los "incluso, este, un poquito más" |
| Cortó la música al final (había 1,9 s en negro) | 1 | La música termina con el video |
| Dejó las palabras clave del tamaño del subtítulo | 4 de 14 | Duda abierta: en los otros 10 se quedaron grandes |
| Cambió la canción o el segundo desde el que entra | 2 | La canción la decide la persona: propón, no impongas |
| Partió subtítulos largos | 2 | De 1 a 4 palabras |

**Al revisar sus cambios,** las animaciones de los logos pasan de 0,35 a 0,37 s porque CapCut las ajusta a cuadros. No es una corrección.

## Medidas para armar
- **Logo:** el PNG casi siempre trae borde transparente. Escala = ancho deseado × (ancho del PNG / ancho del contenido). Por ejemplo, un PNG de 2624 px con 2444 px de contenido, al 70 % del ancho, va a escala 0,7517.
  - Centrado en x. Su tope queda 40 px bajo el mentón medido y su base a 80 px o más del borde de abajo. Si no hay medida, y −0,36.
- **Color del llamado:** en los `runs` del texto, `"color"` con el código de la marca. El bloque va en `plan["textos_animados"]`, en pistas propias, porque las dos líneas se ven juntas, con los `runs` en Bold.
- **Alto de una línea de texto** en el lienzo 3:4 = 6,19/1080 × 1440 px por (size × escala). Con eso se calcula cuánto baja una palabra clave y si choca con el mentón.

## Trampas
**Whisper:**
- Une un arranque repetido con la toma buena ("No necesitas trabajar. | No necesitas trabajar más duro…"). Oye cada mitad antes de decidir el `keep`.
- Junta palabras dobles ("Si se", "Por qué") en una sola. Corrígelas en `correcciones_texto`.
- **Inventa texto en los silencios del inicio y del final** ("Gracias por ver el video", "Listo.", "Done."). Se reconocen porque duran de 0 a 0,04 s o tienen una probabilidad menor a 0,5. No van en el `keep`.

**El corte:**
- `repeats_to_exclusions.py` también quita las repeticiones que van a propósito. Si el anuncio las tiene, deja las exclusiones vacías.
- **Empalme a mano en medio de una frase** (un gancho armado con dos tomas): dale a la voz un fundido de 30 ms al salir y 60 ms al entrar, y no dejes que la revisión de restos alargue la toma, porque mete la palabra repetida.
- **Una acción sin voz al inicio** (la persona hace algo antes de hablar): `plan_edit.py` corta todo silencio de más de 0,35 s, así que ese tramo se agrega aparte. Si el arranque queda muy bajo, entra un riser desde el cuadro 1 y la canción empieza en su subida.
- **CapCut corta los microsegundos** y deja solapes de 1 µs entre textos ("solapamiento" en `validate_draft.py`). Recorta cada final al inicio del texto siguiente.

**Los textos:**
- **Un gancho que termina en medio de un subtítulo** se parte ahí, para no mezclar MAYÚSCULAS y minúsculas en la misma línea.
- **En el gancho, ningún subtítulo de menos de 0,3 s** ("ESTÁN", "¿POR QUÉ"): se pega al anterior.
- **Un logo que cae con el llamado en bloque en pantalla** ("…nos vemos en <evento>") va arriba de la cabeza y más chico.
- Las cifras ("10.000") revísalas a mano: con `sin_puntuacion` pierden el punto.

**El encuadre:**
- **Cámara en la mano:** mide la cara en unos 6 cuadros por toma y baja el encuadre hasta que la coronilla más alta quede a 20 px o más del borde. Si la persona pide otra posición, va la suya, aunque en el gancho pegado a la cámara se corte el pelo (avísale).
- **Si rehaces el encuadre,** parte del plan nuevo y no de uno guardado antes: si no, deshaces los arreglos de cortes que ya tenía.
- **Clip del celular grabado de lado** (1920×1080 sin rotación): corrígelo sin recodificar con `ffmpeg -display_rotation -90 -i <clip> -c copy <nuevo>`.

**El sonido y la carpeta:**
- **Dos pasadas a la vez sobre la misma carpeta** dañaron una vista previa: la medida de picos salió +50 dBFS, la música se bajó 51 dB y un anuncio llegó casi mudo. Una pasada a la vez, y si una medida pide bajar la música más de 6 dB, revisa antes de escribir.
- **La voz de los proyectos vive en la carpeta de la ronda.** Armar otra vez en esa carpeta la reemplaza y desincroniza lo que la persona ya está corrigiendo. Las pruebas y las rondas nuevas van en una copia.
- **La vista previa de material HDR tarda** unas 6 veces lo que dura el video. Para medir picos no hace falta: `vista_previa_capcut.py … --solo-audio --crudo` da la misma mezcla en segundos.
