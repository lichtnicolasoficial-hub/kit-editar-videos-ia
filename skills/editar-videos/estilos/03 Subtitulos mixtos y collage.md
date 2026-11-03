# 03 · Subtítulos mixtos, zoom suave y collage

**Qué es:** reel de una persona hablando a cámara (set de podcast, sofá, mesa), reflexivo e íntimo, con subtítulos que mezclan tres tipografías a la altura del pecho. La variante collage suma cartas de arte encima.

**Pedir al empezar:** el clip o los clips, con collage o sin, la canción y la palabra del cierre ("Sígueme" o la palabra a comentar).

## Subtítulos (lo que identifica al formato)
- **1–3 palabras a la vez,** centradas, en una línea. Cambian cada 0,3–1 s.
- **Tres estilos mezclados:**
  - **Montserrat Light** para el flujo ("en el fondo", "le pasa").
  - **Montserrat Bold** para frases clave cortas ("si crees", "30 minutos").
  - **Serif cursiva grande** (Adobe Caslon Pro cursiva, ~1,6× el tamaño) en ~1 de cada 3, para la palabra de énfasis ("casualidad", "verdad"). En mayúsculas va un poco más chica.
  - Se mezclan dentro de un subtítulo: "sin *negociar*". De vez en cuando Bebas Neue en mayúsculas ("MERECES").
- **Sin comas ni puntos** (solo en el gancho). Se conservan ¿? y comillas.
- **Gancho:** la primera frase en 2 líneas de Montserrat Bold, con la palabra clave en serif y con punto: "Tu vida no se parece a / lo que *mereces.*"
- **Tamaño chico, para que nunca tape la cara:** escala ~0,93; fuente 10 (normal), 16 (serif), 12 (serif en mayúsculas o gancho). El cierre no se achica. Más grandes, le tapaban la cara a quien habla y costó 3 rondas.
- **Altura: en el pecho, medida cuadro a cuadro, nunca a ojo.** El borde de arriba de todo texto va 2,5 % del alto debajo del punto más bajo del mentón en todo el video. Si en un texto la persona se inclina más, ese texto baja lo justo. Se mide con `modelos\subtitulos-mixtos\medir_cara.py` → `subs_pecho.py`.
- **Nada fuera de la pantalla:** lo largo va en 2 líneas, palabra chica arriba y grande abajo ("sin / distracciones").
- Sombra suave; sobre ropa clara, más firme (0,65).

## Imagen
- **Mismo plano con zoom suave continuo** 1.0 ↔ 1.12 (0,03 por segundo), alternando acercar y alejar. Sin acercamientos bruscos ni saltos en los cortes.
- Sin tomas de apoyo (salvo la variante collage).
- **Color:** el material de iPhone suele ser HDR (HLG); lleva el ajuste del formato adaptado.

## Variante collage
- Mismos subtítulos. Encima, **cartas de arte** (ilustración, grabado antiguo, surrealismo, paleta apagada con rojos) sobre las manos y la mesa: 1–3 por idea, que se van sumando.
- **Escena de película ancha** arriba de la cabeza en los momentos fuertes.
- **Máximo 2,2 s por carta y 2,6 s por escena.** Puede haber ratos sin imagen: no hace falta llenar todo.
- Las cartas que quedarían debajo de un texto bajan lo justo, hasta el 94 % del alto como máximo.

## Cierre (llamado a la acción)
- **Palabra clave grande y fija** ("Sígueme" en serif, o la palabra a comentar en Bebas) a escala 2,0, desde que la dice hasta el final. El resto del llamado va debajo en subtítulos normales.
- **Plano final de 1–1,7 s** sobre la persona en silencio limpio. Revisa que no vuelva a hablar ni mire a otro lado.
- **La música sube ×1,6** al terminar la voz y se apaga con la imagen, sin cola en negro.

## Cortes
- **Poco aire entre tomas:** ≤ ~0,15 s entre frases. Mucho silencio entre tomas fue una de las correcciones más repetidas.
- Las "s" finales largas y el tono grave con que alguien apaga una frase son voz: no se cortan.
- **Reinicios:** el corte va después de que muere el primer intento. Mira la energía cada 10 ms y escucha el arranque.

## Música
- Piano suave o instrumental emotiva; la elige la persona. Fundido final de 2 s.

## Cómo se arma
1. Transcribir y elegir la última toma buena (`config.json`, `exclusiones.json` en mínimos de energía, `correcciones_texto`).
2. `plan_edit.py` con zoom suave y subtítulos a 0,93.
3. `subtitulos.txt` (trozos con `|`, `**bold**`, `*serif*`, `##bebas##`, `GANCHO:` con `/`) → `subtitulos_mixtos.py` (mide el ancho con `texto_capcut.py`).
4. Altura en el pecho: `modelos\subtitulos-mixtos\medir_cara.py` (MediaPipe, modelo en `herramientas\modelos\face_landmarker.task`) → `subs_pecho.py` → paso `ubicar_subtitulos` de `retocar_proyecto.py`.
5. Collage: búsqueda → `buscar_imagenes.py` → `picks.txt` → `elegir_imagenes.py` → `imagenes_rostro.py` → `collage.py`.
6. Dos clips: `unir_planes.py`.
7. `preview_mixtos.py` → mirar cuadros → `build_draft.py` → `validate_draft.py`.
8. Retoques sobre su versión: `retocar_proyecto.py <workdir>\retoque.json` (subtítulos, mover o achicar textos, cambiar tomas, `recortes`, `cierre`, música) → `plan_desde_draft.py` → `preview_mixtos.py`. Para mover o achicar todos los textos: paso `mover_subtitulos` {"dy", "factor"}.
9. Aire entre tomas en un proyecto ya hecho: `apretar_pausas.py "<proyecto>" --json recortes.json` → `recortes` de `retocar_proyecto.py` → `restos_en_cortes.py`.

Los dos scripts de `modelos\subtitulos-mixtos\` son modelos: cópialos a la carpeta de trabajo y cambia su NOMBRE y rutas.
