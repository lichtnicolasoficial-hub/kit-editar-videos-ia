# 10 · Orgánico con subtítulos a los lados

**Qué es:** video orgánico, casi siempre sin guion: la persona habla suelta en un lugar real (gimnasio, calle, oficina). La frase se parte en dos y cada mitad va a un lado de la cara, en letra delgada y chica, para que se vea a la persona.

**Estado:** los subtítulos están aprobados; el seguimiento de la cara y el color, en prueba.

**Pedir al empezar:** el clip, si está grabado en log (S-Log3 u otro) y la canción si lleva.

## Cortes (sin guion)
- Primero se transcribe todo, se cortan los espacios vacíos y se queda la última toma buena. Después se edita.

## Subtítulos
- **Montserrat Light** (fuente delgada; id 7483037248988990775 en la caché de CapCut), escala 1,25.
- **Espacio doble entre palabras.**
- **La frase partida en dos trozos, uno a cada lado de la cara,** a la altura del cuello (y 0,22): "yo siento" | persona | "que el problema".
- Sin negritas ni énfasis en los laterales.
- **Ya se probó y no funcionó:** palabra por palabra en una línea abajo, y textos desordenados alrededor del torso.
- **Si la persona se mueve,** los laterales **siguen la cara** cuadro a cuadro. 2–3 frases fuertes pueden ir grandes al centro.
- La herramienta sigue los tramos de audio del proyecto: si la persona recorta después, hay que volver a correrla.

## Énfasis (opcional)
- **Flash blanco** al entrar y salir de un acercamiento de 1,4 con la frase grande al centro. Es la base del énfasis del formato 12.

## La versión publicada que sirve de referencia
Lo que llevaba el reel aprobado que se usa como modelo de este formato:
- Subtítulos a los lados con la animación **"Deslizar hacia arriba"** (este formato sí la lleva), Montserrat Light tamaño 7 × 1,25, a altura fija (y 0,22).
- Tres frases al centro: escala 1,63, y 1,32 cuando van en dos líneas.
- Dos acercamientos (× 1,49 y × 1,36) con "Flash blanco" (0,13 s) al entrar y al salir.
- Música bajo la voz, con keyframes.
- Efectos: un riser hacia el primer acercamiento, un obturador al salir, un impacto cinemático en la frase del centro, riser + reverse riser hacia el segundo acercamiento, y un impacto al cierre.
- El tamaño de letra se midió en el reel publicado: CapCut dibuja la letra según el ANCHO del lienzo.

## Selfie con celular
- Una sola toma de corrido y **sin acercamientos ni flashes**: con la cámara en la mano, el zoom se siente como un salto y suele sobrar.
- Si la cara llena el cuadro, **sin frases al centro**: los laterales van entre la nariz y la boca, siguiendo la cara por trozo, y la letra baja un poco (hasta 1,1) si no cabe.
- Voz original del celular (ver [reglas-base.md](../references/reglas-base.md), "Sonido y música"), con la música bien por debajo.
- Material de celular en HDR: sin LUT de log.

## Color del material log
- El material en **S-Log3 / S-Gamut3** (y otros log) necesita su LUT de conversión. Para que se vea orgánico y no filtrado, sigue las tres capas de [reglas-base.md](../references/reglas-base.md), "Imagen y tomas": conversión técnica, balance y exposición por video medidos en la piel, y el mismo estilo suave en una capa de ajuste.
- Ejemplo de capa de estilo aprobada (sobre la conversión): brillo −0,18, contraste +0,27, saturación +0,10, luces −0,27, blancos +0,11, temperatura −0,19, tono +0,17, claridad 0,20, nitidez 0,08.
- **A contraluz:** más sombras (≈ 0,45), brillo ≈ 0,18 y luces ≈ −0,28.
- **En material que NO es log,** un LUT de log deja la piel naranja: no se usa así.
- Pregunta dónde guarda la persona sus LUTs (`"luts"` de editor.json).

## Cómo se arma
- Vacíos: `<EDICIONES>\modelos\organico\aplicar_vacios.py` (cortes en `cortes_vacios.json`).
- Subtítulos a los lados: `<EDICIONES>\modelos\organico\subs_lados.py` (escribe dentro del proyecto, con respaldo).
- Laterales que siguen la cara: `<EDICIONES>\modelos\organico\subs_sigue_cara.py` (caras detectadas en `caras.json`).
- Copia esos scripts a la carpeta de trabajo nueva y cambia sus rutas antes de usarlos.
- Si la persona termina detalles a mano (cortes extra, zooms, flashes, música), vuelca su versión con `volcar_proyecto.py` antes de tocarla.
