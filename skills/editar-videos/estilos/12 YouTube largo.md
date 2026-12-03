# 12 · Video largo de YouTube

**Qué es:** un video largo de YouTube grabado en una sola toma (~20 min), con un gancho con poder de reel y el resto con subtítulos chicos, capítulos y énfasis.

**Estado:** en prueba.

**Pedir al empezar:** el archivo, los puntos o capítulos (o los saco de la transcripción), la música de fondo (libre) y si lleva color.

## Formato
- 16:9, 1080p, a los fps del material.
- **Color:** solo si el material lo necesita. Un LUT de log sobre material que no es log deja la piel naranja.

## Cortes
- Pausas cortadas por energía (−45 dB, con bordes extendidos a −55 si la persona apaga los finales muy bajo).
- Fuera los reinicios.

## Gancho (primeros ~30 s)
- Con poder de reel: subtítulos a los lados de la cara (formato 10), efectos y música.
- **En la parte larga la música va muy baja,** casi de fondo.

## Resto del video
- **Subtítulos abajo, chicos,** en y −0,62: que no dominen. Espacio simple y letter spacing −0,05.
- **Énfasis sin acercamiento:** pantallas negras y blancas intercaladas, con la frase apilada en diagonal en Montserrat Bold 11 (los textos del formato 09).
- **Capítulos:** pantalla negra con "PUNTO N" + el título en Montserrat Bold, en la frase donde anuncia cada punto.
- **Música por bloques, muy baja** (volumen ~0,14, unos 17 dB bajo la voz). La que sale se apaga en la pantalla del capítulo.
- **Toda la música libre y SIN crédito, gancho incluido** (por ejemplo Mixkit), sin repetir canciones entre videos del canal. Nada de CC BY, que obliga a poner el crédito en la descripción. Detalle en [reglas-base.md](../references/reglas-base.md), "Sonido y música".
- **Niveles de una mezcla aprobada:** gancho ≈ −22 LUFS (8 dB bajo la voz, con keyframes), primer bloque ≈ −24, bloques de explicación más bajos (−29 a −34). Donde la persona explica con una pizarra, sin música.
- Menos es más: de cinco ideas propuestas, el aprobado se quedó con capítulos y música por bloques (sin tomas de apoyo ni imágenes).

## Voz
- Voz natural (ver reglas-base) a −14 LUFS.

## Detalles técnicos
- En CapCut, los textos de tipo "subtitle" se mueven todos juntos con "aplicar a todos": los laterales y los énfasis van como "text" para que no se muevan con los de abajo.
- Si la persona ya lo tocó en CapCut: vuelca su versión antes de cualquier cambio. Nunca reconstruir.

## Cómo se arma
- Cortes por energía con `gaps.py` y `exclusiones.json`; voz con `modelos\voces\voz_natural.py`; los laterales del gancho con `modelos\organico\subs_lados.py`; capítulos y énfasis como textos de tipo "text"; vista con `vista_previa_capcut.py`. El kit no trae el guion de armado del video original (era de un cliente).
