# 18 · VSL de evento (video de ventas de la página de registro)

**Qué es:** el video de la página de registro de un evento. La persona habla a cámara de corrido, a una sola persona, con el mismo texto de la página. Dura de 3,5 a 5 minutos y termina en "dale al botón acá abajo".

**Estado:** en prueba. Hay una versión sobria y una "full dinámica" que salió de las rondas siguientes; ninguna tiene OK. Lo marcado **(propuesta)** no lo ha visto nadie.

**Diferencia con el [17](17%20Anuncio%20de%20evento%20online.md):** el anuncio corre semanas, así que se cortan las fechas. El VSL vive en la página del evento: **la fecha se queda** (es la urgencia del cierre) y tiene un arco completo: gancho → problema → historia → qué es → por qué → qué vas a lograr → invitación. A diferencia del [12](12%20YouTube%20largo.md), se ve muchas veces sin sonido: subtítulos que se leen y sin capítulos.

**Pedir al empezar:** el archivo (puede ser uno con todas las tomas), el guion por frases, el logo, el color de la marca, la fecha, la música (licencia libre), versión sobria o dinámica, y si lleva color o lo hace la persona.

## Formato
- Lienzo del material: en 16:9, el del molde "0919 (2)", 1920×1080, escala base 1,0 con el 4K.
- Material: celular 4K HLG a 60 fps, en trípode, una cámara (13:40 de material para 3:40 de video).
- **Sin color,** salvo que lo pidan: `"sin_color": true` en el plan o `sin_color_en_proyecto.py` en un proyecto abierto. Si lleva el ajuste automático de `build_draft`, dilo en el resumen.

## El guion manda
- **Para cada frase del guion, la última toma buena completa.** Las tomas que la persona descarta en voz alta ("muy raro") no van.
- Si cambia palabras en cámara, gana lo que dijo, corregido. Si cambia un dato (un año, una cifra), se deja y se pregunta.
- El orden es el que grabó. **Las fechas se quedan.**

## Versión sobria: "movimientos fluidos sin muchos cortes"
- **Un clip por toma:** solo se corta entre tomas o en pausas de más de 0,55 s (`pausa_max` 0.55, `ritmo.max_clip` 90): un corte cada ~6 s.
- **Dos tamaños alternos,** para que el corte se lea como otra cámara: abierto 1,04 → 1,12 y cerrado 1,34 → 1,26, un 1 % por segundo.
- **Los ojos siempre al 35 % de la altura,** en la misma x, sin bordes negros. Con el 33 % el pelo tocaba el borde.
- **Énfasis:** empuje suave de +8 % en 0,7 s con curva (zoom `"pts"` de `build_draft`), nunca el golpe de 0,12 s de los reels, con un whoosh suave.
- **Subtítulos del [01](01%20Reel%20con%202%20camaras.md):** Montserrat blanca con sombra suave y "Entrada deslizante" de 0,2 s; de 1 a 4 palabras (máximo 20 letras), cortados en la puntuación y en pausas de 0,5 s; ninguno termina en que/de/y/como/pero ni dura menos de 0,4 s.
  - **En 16:9, CapCut mide el texto por el ancho del lienzo:** la escala 1,05 de los reels da letras de 115 px. Aquí va 0,70 (~75 px), en y −0,66.
- **Gancho** en MAYÚSCULAS.
- **Frases clave:** unas 18 en 3:40 (el dolor, la tesis, el evento, la fecha), solas, en Montserrat Bold escala 1,12, sin pasar del 80 % del ancho. La fecha en el color de la marca **(propuesta)**.
- **Logo solo cuando nombra el EVENTO** ("por eso creé…", "nos vemos en…"); si el nombre se usa como idea, va como texto. En 16:9, a la izquierda: x −0,56, y 0,06, escala 0,36 **(propuesta)**. Dura 0,9–1,1 s y mientras está no hay subtítulo.
- **Cierre en bloque como el 17:** "DALE AL BOTÓN" blanco (Bold 1,1) y "ACÁ ABAJO" en el color de la marca (Bold 1,45), abajo al centro hasta el final.

## Versión dinámica (si la pide)
**Pantallas que rotan** (lados → abajo → lados → bloque → abajo…), para que el texto no se quede en un solo lugar. Las frases de más de 36 letras se parten, sin romper expresiones ("piloto automático").
- **lados:** la frase a los dos lados de la cara, a la altura de la nariz (como el [10](10%20Organico%20con%20subtitulos%20a%20los%20lados.md)). **abajo:** el clásico. **bloque:** dos renglones en el espacio libre. **lista:** un renglón por cosa, en Bold.
- **tarjeta:** pantalla negra o blanca, alternadas: frase chica arriba y la clave en Montserrat Bold MAYÚSCULAS (hasta 190 px), que entra de 116 a 100 % en 4 cuadros. 1,2 s o más, con whoosh.
- **grande detrás de la cabeza:** la palabra gigante (Arial Black blanca) detrás de la persona: un video con ella recortada cuadro a cuadro (rembg, `u2net_human_seg`) en una pista arriba de la toma con mezcla "Trama". 1,2–2,5 s, hasta el 40 % del cuadro, una por idea.
- **Los modos ya vistos se guardan fijos:** si algo cambia al inicio, la rotación se corre y mueve todos los subtítulos de después.
- **Acercamientos:** +14 % en 0,35 s en cada gigante y en los arranques de sección; +6 % lento hacia las listas y bloques largos, uno cada ~25 s.

**Tomas de apoyo, sin saturar** (en pistas en silencio, debajo de los textos; mientras están, el subtítulo va abajo):
- **Inicio:** la vida real de quien mira, una toma por frase de dolor (1,7–2,5 s); en una enumeración, una por palabra (0,6–1,1 s).
- **Prueba de su trabajo:** ~10 tomas de sus eventos (~9 % del video) donde cuenta quién es.
- **Ideas abstractas:** clips en movimiento, no imágenes fijas, que dicen lo mismo que la frase (brecha → vidrio que se raja), en blanco y negro con interfaz de escáner ("SCAN %" que sube hasta un estado en el color de la marca, fuente Consolas).
- Solo stock con licencia o IA (cada creación con su sí y su costo). **Revisa cada clip cortado:** marcas de agua u objetos que se malinterpretan (un vaso que parece alcohol).

## Sonido
- **Voz:** una sola limpieza y −13 LUFS.
- **Música en tres actos** (licencia libre), cada canción con su entrada fuerte en un pico del guion (`entradas_cancion.py`): la primera llega arriba en la frase del dolor, la segunda sube en el giro ("no eres tú") y la tercera tiene su clímax desde "por eso creé este evento" hasta la fecha.
  - **Antes de elegir, mira los graves del tramo:** con 70–90 % de la energía bajo 120 Hz suena "a camión" bajo la voz.
  - EQ que deja espacio a la voz (−4 dB en 2,5 kHz, −2 dB en 1 kHz), un segmento por canción con keyframes (`volumen_kf.py`), una curva entre −26 y −19 LUFS, +4 dB en las pausas y medio segundo de silencio antes del nombre del evento y de la fecha.
  - **La voz ~10 dB sobre la música.** A 14 dB no empujaba; a 6,5 dB se comía la voz.
- **Efectos:** braam en los cambios de acto, un riser de ~9 s hasta el nombre del evento, un impacto en la fecha, whoosh grave en los logos.
- **Picos** bajo −1 dBFS, medidos en la mezcla cruda (`vista_previa_capcut.py … --solo-audio --crudo`): el nivel promedio engaña con los golpes.

## Velocidad 1,2 (si la pide)
Se diseña en tiempo original y al final todo pasa a original / 1,2 (3:41 → 3:04).
- `speed` en el segmento y en su material `speeds`, con `is_tone_modify` false (la voz no sube de tono). Las capas propias también van a 1,2.
- **Los keyframes de video van en tiempo de la fuente** y no se tocan; los de los textos se dividen por 1,2.
- **La música no se acelera:** se reubica para que su entrada caiga en la misma palabra.
- **Todo en cuadros enteros,** o CapCut cambia la velocidad de cada clip a 1,201–1,215.
- Las notas de la persona llegan en segundos del video acelerado: pásalas a tiempo original.

## Errores que ya costaron correcciones
- **Imagen estirada:** con keyframes de escala, `uniform_scale.value` va en 1,0.
- **Color automático que nadie pidió.**
- **Logo en cada mención:** era demasiado.
- **Una canción que crecía sola en todo el video:** la persona la quitó al abrir el proyecto.
- **Un plano que arranca "muy lento"** (0,4 s de respiración): mide la energía y quita esos cuadros.
- **Imágenes fijas o sin relación con la frase.**

## Cómo se arma
1. Wav de 16 kHz → `transcribe.py`. Un dato dudoso se confirma con large-v3.
2. `keep` con la última toma buena de cada frase → `plan_edit.py <carpeta>` → `verify_cut.py` → `repeats_to_exclusions.py` → `restos_en_cortes.py`.
3. **Lo propio del formato lo escribe Claude en un script de la carpeta de trabajo,** con esta receta, el formato del proyecto de [herramientas-y-capcut.md](../references/herramientas-y-capcut.md) y el patrón de `<EDICIONES>\modelos\escribir-dentro\`: ojos (MediaPipe, como `<EDICIONES>\modelos\subtitulos-mixtos\medir_cara.py`), tamaños, empujes, textos, logos, música y efectos. La versión dinámica va DENTRO de su proyecto, con respaldo, sin tocar su color.
4. `build_draft.py` (con CapCut abierto, `--fuera <carpeta>`) → `validate_draft.py` → `revisar_sync.py`; `texto_capcut.py` para el ancho de los textos.
5. Vista previa con `vista_previa_capcut.py … --ancho 1920`, en segundo plano (~20 min para 3:40 en 4K HLG). Un clip negro con "Cannot allocate memory" se vuelve a renderizar.
