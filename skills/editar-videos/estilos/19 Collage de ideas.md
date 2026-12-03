# 19 · Collage de ideas

**Qué es:** reel a cámara, de reflexión, que se ve como una sola toma. La persona habla tranquila (por ejemplo, sentada afuera, con la cámara baja) y unas fotos conceptuales (arte, grabados, diagramas, fotos en blanco y negro, esculturas) entran con cada idea en los espacios vacíos del cuadro. Debajo de la cara, sus subtítulos de siempre.

**Estado:** en prueba.

**Referencia:** un reel de reflexión con fotos de arte que entran con cada palabra. Se copia la estructura; las fotos y el texto son propios, y nada se repite de la referencia.

**Pedir al empezar:** el clip, la canción y desde dónde, si está grabado en log, y fotos suyas si quiere usarlas para alguna idea.

## Formato
- 9:16, 1080×1920, 30 fps. Una cámara (un celular en 4K HLG vertical sirve).
- Si la persona pone su propio color, va sin color de la edición (`sin_color`).

## Imagen y ritmo
- Sin zooms ni golpes. Una toma por frase (la última buena), y dentro de cada frase no se corta nada.
- Entre frases, el tamaño alterna 1,0 / 1,1: la cara casi no se mueve y el salto se disimula.
- Sin transiciones ni efectos de sonido (la referencia no tiene).

## Zona segura de Instagram
- Fotos, subtítulos y logos van entre y 270 y 1250 px y entre x 65 y 1015 px (en 1080×1920). Desde y ~1000, a la derecha, están los botones de Instagram (me gusta, comentar, compartir): ahí nada pasa de x 940.
- La referencia pone las fotos pegadas arriba (y 70–100), donde las tapa la interfaz de Instagram. Cuidar la zona segura fue la primera corrección de este formato.
- Revisa los cuadros de la vista previa con la zona marcada en rojo (`drawbox` de ffmpeg).

## Fotos (lo que hace el formato)
- **Una foto por idea, y entra en el cuadro de la palabra que muestra:** un árbol con raíces en "raíces", Sísifo en "esforzarnos", Atlas en "sostener". Una nueva cada ~1,8 s (en la referencia, ~1,5 s).
- **Ráfaga al inicio:** en el gancho (los primeros ~6–7 s), una foto por palabra clave cada ~0,55 s (unas 12), rotando arriba izquierda → arriba derecha → media altura para que no se monten; cada una dura ~1,5–2 s. Después sigue el ritmo normal. Se pidió en la primera corrección: el inicio tiene que ir mucho más rápido que el resto.
- **Grandes, en tres lugares.** "Se ven pequeñas" fue la segunda corrección: cada foto crece hasta su caja máxima sin tocar la cabeza. Con la persona a la derecha del cuadro (si está a la izquierda, los lados se invierten):
  - **arriba izquierda:** pegada al margen (x 70), desde y 280, hasta 400×380 (350 de alto si comparte pantalla con una de media altura);
  - **arriba derecha:** pegada al margen derecho (x 1010), desde y 272, hasta 420×390, y solo baja hasta ~15 px del pelo durante todo su tramo;
  - **media altura izquierda:** 25 px debajo de la de arriba a la izquierda, hasta 380×320 y hasta 25 px del subtítulo;
  - las de la izquierda llegan hasta 25 px de la cara; las manos y los brazos sí pueden quedar debajo. Si una foto de la derecha baja de y 1000, su borde no pasa de x 940.
- **Nunca tapan la cabeza:** con cajas fijas, dos fotos de arriba a la derecha le rozaban el pelo. Por eso la silueta se mide cuadro a cuadro, en el video sin fotos encima.
- Las de arriba se quedan hasta que entra otra en su lugar (casi siempre hay 2 en pantalla); la de media altura dura máximo 4 s.
- Tamaño natural, sin recortar, sin borde ni animación: entran y salen al corte.

## Qué fotos, y de dónde
- **Solo fotos de la persona o con licencia libre** (dominio público o una licencia que permita usarlas en un video publicado). Que una imagen salga en Bing o en Pinterest no la hace libre: revisa la licencia en la página de origen y anota de dónde sale cada una. Con una foto con derechos, pueden reclamar el reel o bajarlo.
- **Estilo:** pinturas y esculturas clásicas, grabados y láminas antiguas, fotos en blanco y negro, algún diagrama con texto. Muchas obras antiguas son de dominio público; el arte del siglo XX casi siempre tiene derechos todavía. La foto de una escultura también tiene autor: tiene que ser libre la foto, no solo la obra.
- **Nada repetido de la referencia.**
- **Sin marcas de agua:** se busca otra copia, nunca se borran. Una marca de agua dice, además, que esa foto no es libre.
- **Búsqueda y descarga:**
  1. `bing_imagenes.py <out.json> <queries.txt>`, una búsqueda por línea. Para encontrar fotos libres, agrega "public domain" o "wikimedia commons" a la búsqueda. El prefijo "@p " busca en Pinterest: sirve para sacar ideas, no para fotos que se puedan publicar.
  2. `buscar_imagenes.py <workdir> <out.json>` arma hojas numeradas para elegir.
  3. `elegir_imagenes.py <workdir> <picks.txt>` escribe `imagenes.json` (en `slot`, el lugar: arriba-izq, arriba-der o media).
  4. `imagenes_rostro.py <workdir>` baja cada foto entera (`"ajuste": "original"`, que `elegir_imagenes.py` ya pone) y arma `hoja_imagenes.jpg` para revisarlas. Las fotos de la persona van en `imagenes.json` con su ruta como `file:///C:/…` en `url`.

## Subtítulos
- **Los de siempre de la persona** (si no tiene, los del [formato 01](01%20Reel%20con%202%20camaras.md)): Montserrat blanca, escala 1,45, centrados, 2–3 palabras, mayúscula inicial y puntuación, sombra suave. Con `subs_juntas`, para que ningún renglón termine en lo/la/tu/te/nos.
- **Ya se probó y no funcionó:** el subtítulo en bloque, alineado a la izquierda al lado de la cara, como en la referencia. Se pidió volver a "los subtítulos normales". En ese intento, la Montserrat Light se perdía sobre el cielo claro y los árboles.
- **Dónde:** centrados bajo la cara, sobre la ropa. En el primer video, con la cara a la derecha: y 1220 px (`estilo_subs` {"y": -0.2708, "x": 0.2277}). El centro de siempre (y 0) caía sobre la boca, porque con la cámara baja la barbilla llega a ~1050–1100 px: mide dónde está y ponlos debajo, sin pasar de y 1250.
- Como quedan en la franja de los botones (más abajo de y 1000), ninguna línea pasa de x 940. Las líneas largas se corren a la izquierda solo lo necesario (`"x"` en ese subtítulo del plan).

## Sonido
- Voz a −14 LUFS (`voz_lufs` -14).
- **Música:** la elige y la consigue la persona, con licencia libre verificada. Entra **desde su parte fuerte**, a −27 LUFS bajo la voz. Si la canción es más corta que el video, un empalme inaudible (`empalme_musica.py`) alarga la parte fuerte, y la canción termina con su propio final.

## Errores que ya costaron correcciones
1. Fotos fuera de la zona segura y un inicio sin ráfaga.
2. Fotos chicas: al tamaño más grande que deja la cabeza, crecieron en promedio un 13 % de lado (un 28 % de área).
3. El subtítulo al lado de la cara: se cambió por los de siempre, bajo la cara.

## Cómo se arma (carpeta de trabajo `<EDICIONES>\<marca>-collage\<clip>\`)
1. wav mono 16 kHz → `transcribe.py` → `config.json` con `"formato": "19"`, `keep`, `zoom_fijo` y `plano_cerrado` 1.1, `pausa_max` 0.6, `ritmo` {"max_clip": 60}, `subs_juntas`, `estilo_subs`, `voz_lufs` -14, la música y `sin_color` si la persona pone su color. `notas.json` {"enfasis_max": 0}. → `plan_edit.py <workdir>`.
2. **Fotos:** búsqueda, elección y descarga (arriba). En `imagenes.json`, cada foto con su nombre, su palabra, el segundo de esa palabra y su lugar.
3. Lo propio del formato lo escribe Claude en scripts de la carpeta de trabajo, siguiendo esta receta, el formato del proyecto de CapCut de [herramientas-y-capcut.md](../references/herramientas-y-capcut.md) y el patrón de `<EDICIONES>\modelos\escribir-dentro\`:
   - **La silueta:** con el primer `plan.json`, recorta a la persona cada 0,25 s con rembg (modelo `u2net_human_seg`) sobre el video original, con el corte y el tamaño de cada toma, y la guarda en `silueta.npz`. rembg no viene en el kit: si falta, se instala con `python -m pip install "rembg[cpu]"` (con el Python de editor.json).
   - **El armado:** el tamaño y el lugar de cada foto según la silueta y la zona segura (con `assert`, para que ninguna se salga ni toque la cabeza), la "x" de los subtítulos largos, y `plan["imagenes"]` (`t`, `dur`, `path`, `w`, `h`, `escala`, `x`, `y`, `nivel`) en `plan.json`.
4. Con CapCut cerrado: `build_draft.py plan.json "<nombre>"` → `validate_draft.py "<nombre>"` → `vista_previa_capcut.py "<nombre>" 0 <fin> <salida.mp4>`. Mira los cuadros con la zona segura marcada antes de mandarla.
5. Las correcciones van dentro de su proyecto, con respaldo (sección 6 de [SKILL.md](../SKILL.md)).
