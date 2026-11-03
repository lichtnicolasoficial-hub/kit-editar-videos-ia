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

## Color del material log
- El material en **S-Log3 / S-Gamut3** necesita su LUT: el modelo usa **LUT Cine-30 al 100 %** + brillo 0,105, contraste 0,16, luces −0,194, sombras 0,311, blancos −0,119, negros −0,104, claridad 0,09, nitidez 0,094 (una capa de ajuste).
- **A contraluz:** sombras 0,45, brillo 0,18, luces −0,28.
- **En material que NO es log** ese LUT deja la piel naranja: no se usa así.
- Pregunta dónde guarda la persona sus LUTs (`"luts"` de editor.json).

## Cómo se arma
- Vacíos: `<EDICIONES>\modelos\organico\aplicar_vacios.py` (cortes en `cortes_vacios.json`).
- Subtítulos a los lados: `<EDICIONES>\modelos\organico\subs_lados.py` (escribe dentro del proyecto, con respaldo).
- Laterales que siguen la cara: `<EDICIONES>\modelos\organico\subs_sigue_cara.py` (caras detectadas en `caras.json`).
- Copia esos scripts a la carpeta de trabajo nueva y cambia sus rutas antes de usarlos.
- Si la persona termina detalles a mano (cortes extra, zooms, flashes, música), vuelca su versión con `volcar_proyecto.py` antes de tocarla.
