# 02 · Imágenes sobre el rostro

**Qué es:** una persona cuenta una historia a cámara y encima de su cabeza va una imagen pequeña que cambia con cada idea, con el subtítulo justo debajo. Funciona mejor con historias reales con datos concretos (quién, cuándo, dónde, qué pasó).

**Pedir al empezar:** el clip, la canción y desde qué segundo, y el guion si lo hay (para los nombres propios y las cifras).

## Video
- 9:16. Plano completo con la cara centrada. **Sin zooms ni efectos.**

## La imagen
- **Una por idea,** aunque dure 2 s. Cambia con corte seco justo cuando empieza la frase que ilustra, cada 2–4 s.
- La primera entra cuando arranca la historia, no en el segundo 0.
- **Tamaño y lugar:** encima de la cabeza, alto ≈ 0,42 del ancho del lienzo, borde de abajo al 28–29,5 % de la altura. Si la cabeza queda más arriba o más abajo, imagen y subtítulo se mueven juntos.
- **Fotos horizontales completas,** sin recortar, con la misma altura que las cuadradas y un ancho máximo de 0,62.
- La de cierre puede ir un poco más grande (×1,12–1,15).
- Sin borde, sin esquinas redondeadas, sin sombra.

## Qué imágenes elegir
- Que digan **literalmente** la frase: "en el año 1968" → la foto real de ese momento; "consiguió la medalla de oro" → el podio con la persona arriba.
- **La persona real en la etapa de vida correcta** (adulta si habla de su vida adulta, adolescente si dice "a los 12 años").
- **Fotos reales que generen empatía** antes que caricaturas: para "se ríen de ti", un niño tapándose la cara mientras otros lo señalan.
- **Personas antes que metáforas** cuando la frase habla de personas.
- **Objetos que cuentan la historia:** el aparato vacío con los zapatos al lado dice "caminó sin él".
- **Una metáfora con sentido** solo para ideas abstractas: dos presos en la misma celda, uno dibuja barrotes y el otro un paisaje = percepción.
- En el gancho se aceptan ilustraciones artísticas que impacten.
- Memes solo si encajan exacto (Spider-Man señalando a Spider-Man para "te copian").
- Fuera: stock genérico (gente riendo, teclas), portadas de revista, ilustraciones de técnica, fan art pintado cuando la frase pide a la persona real.
- **Sin marcas de agua:** se busca otra copia, nunca se borran. Revisa el original en grande: algunos bancos (Colourbox, Storyblocks) son difíciles de ver en la hoja.
- **No adelantes el giro:** si la historia revela un nombre al final, la imagen de antes no lo muestra (una mano firmando, sin leerse la firma).

## Subtítulo
- Fuente de CapCut 7540633113777540353 (Montserrat Bold), blanca, sin contorno, sombra suave (0,4 / 0,8 / 4 / −45°).
- Escala 1,75, en y 0,37, justo debajo de la imagen. Frases de 2–3 palabras.
- **Con puntuación** y mayúscula al empezar oración. Sin "¿" ni "¡".
- **Dice lo que dice la persona,** no el guion. Si Whisper oye otra palabra que el guion, la duda va al reporte.

## Cortes y voz
- No cortar el final de las palabras del gancho.
- **El video termina justo con la última palabra** (cola 0,1 s).
- Voz igualada por clip: una toma que quede más de 4 dB por debajo de la mediana se sube sola.
- Whisper inventa "Gracias por ver el video" antes de las pausas largas: deja ese pedazo fuera del `keep`. Los números dudosos se revisan con `transcribir_tramo.py`.

## Música
- Suave o instrumental, a ≈ −25 LUFS (`musica_lufs` ≈ [-25, -25.5, -25.5]). Con voz y ritmo marcado, más baja: ≈ [-28.5, -29.5, -29.5].
- Un solo tramo y fundido de salida de 2 s.
- La entrada se elige para que el cambio de la canción caiga en el momento clave del reel (`mapa_cancion.py`).
- Antes de usarla, comprueba que el archivo siga ahí.
- Si manda varias canciones para varios videos y no dice cuál va con cuál: en el orden en que las mandó, con la duda en el reporte.

## Cómo se arma (carpeta de trabajo `<EDICIONES>\<marca>-imagenes\<clip>\`)
1. **Audio y transcripción:** wav mono 16 kHz del clip → `transcribe.py` → compárala con el guion.
2. **config.json:** copia `<EDICIONES>\modelos\configs\02 imagenes sobre el rostro.json` (es el modelo del formato): `zoom_fijo`, `plano_cerrado` 1.0, ritmo 120/60, `cola_final_s` 0.1, `estilo_subs` {"escala": 1.75, "y": 0.37, "quitar_signos": "¿¡"} con los nombres propios, `subs_juntas` para nombres de dos palabras. `keep` = la última toma buena de cada frase; `correcciones_texto` para nombres, números y puntuación ("Spider" + "-Man" → "Spider-Man."). `notas.json` {"enfasis_max": 0}.
3. `plan_edit.py <workdir>`. Si dice "voz procesada: -70 LUFS", el `<clip>_voz.wav` quedó truncado: a la Papelera y repetir.
4. **Imágenes:** una búsqueda por idea. Con el navegador integrado, Bing + `site:pinterest.com` (el JS está en el docstring de `buscar_imagenes.py`). **Sin navegador:** `bing_imagenes.py <out.json> <queries.txt>` (una búsqueda por línea; "@p " agrega "pinterest" y quita los bancos con marca de agua). Después `buscar_imagenes.py <workdir> <json>` arma hojas numeradas para elegir.
5. `imagenes.json` (layout {"ancho": 0.42, "abajo": 0.29}; por imagen `foco`, `recorte`, `ajuste`, y `escala_extra` 1.12 en la última) → `imagenes_rostro.py <workdir>` → revisa `hoja_imagenes.jpg`. Para pósters o portadas verticales: `ajuste` "original" + `recorte` de la parte de arriba (~0,62–0,66 del alto).
6. `agregar_imagenes.py <workdir>` → `preview_imagenes.py <workdir>` → mira los cuadros.
7. Con CapCut cerrado: `build_draft.py <plan.json> "Reel <marca> - <tema> (imagenes)"` → `validate_draft.py`. Si el nombre ya existe, crea "(2)": para reemplazar un borrador que nadie tocó, primero `borrar_proyectos.py`.
8. Manda la vista previa y un resumen corto de qué imagen va en cada frase.

## Después de que la persona edita en CapCut
- Antes de escribir, mira la hora de `draft_content.json`. Si cambió después de tu última escritura, vuélcalo (`volcar_proyecto.py`) y compáralo: no pises sus cortes.
- **Cambiar la canción** en un proyecto que ya editó: no lo rehagas. Si todavía hay música, cambia el archivo, el inicio y los volúmenes dentro de sus segmentos (`cargar`/`actualizar` de `copiar_proyecto.py`). Si la quitó: `poner_cancion.py "<proyecto>" <mp3> <desde_s> --vol x --fade-out 2`.
- Al cerrar CapCut a veces queda un CapCut.exe de fondo (~11 MB, sin ventana). Lo que importa es que no haya ventana del editor ni un proceso de más de 200 MB.
