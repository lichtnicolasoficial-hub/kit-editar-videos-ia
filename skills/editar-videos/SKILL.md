---
name: editar-videos
description: Edita videos en CapCut (Windows o Mac) con 21 formatos probados y acompaña desde cero a quien nunca ha editado. Con principiantes hace preguntas sencillas, define su marca, sus subtítulos y su música, analiza su guion y los videos de referencia que le gustan, y le dice cómo grabar; después arma el proyecto de CapCut completo, manda una vista previa y aplica las correcciones. Formatos: reels hablando a cámara (2 cámaras, imágenes sobre el rostro, subtítulos mixtos, orgánico con subtítulos a los lados, palabras cinéticas, collage de ideas), lista sobre tomas, historias de Instagram, trailers y resúmenes de evento, anuncios pagados, anuncios y VSL de un evento online, testimonios, video web de servicios, serie diaria con voz en off, YouTube largo, vlog por días, clip para carrusel y cortometraje con IA. La primera vez configura el computador. Úsala SIEMPRE que alguien quiera empezar a hacer reels o videos para redes, diga que es su primer video o que no sabe editar, tenga un guion o una idea para revisar antes de grabar, quiera que su video se vea como el de otra persona, pregunte qué subtítulos, música o letra usar, pase un video o una carpeta para editar, pida un reel, anuncio, historia, trailer o resumen, corrija un video o un proyecto de CapCut, o diga "ok", "quedó bien" o "aprobado" sobre un video, aunque no nombre la skill. También con "/editar-videos".
---

# Editar videos con IA (CapCut)

Claude hace la parte operativa de la edición: arma el proyecto de CapCut completo, lo manda a revisar y aplica las correcciones. La persona pone la idea, la cara, su marca y su criterio, y no tiene que decidir cortes, zooms, tamaños ni volúmenes.

Todo lo que hay aquí salió de corregir videos reales hasta que se aprobaron. Cada regla trae su porqué: úsalo para decidir en los casos que la regla no cubre.

## 1 · ¿Es la primera vez en este computador?
Lee [editor.json](editor.json). Si no existe, o dice `"instalacion_pendiente": true`, sigue [references/instalacion.md](references/instalacion.md) antes de cualquier otra cosa.

Lee también [aprendido.md](aprendido.md): son las correcciones de esta persona y **ganan sobre todo lo demás** de esta skill.

**Windows o Mac:** lo dice `"sistema"` en editor.json. Las herramientas se corren siempre con el Python de editor.json (`"python"`): en Windows `python`; en Mac `<EDICIONES>/.venv/bin/python`. En Mac, donde esta skill escribe rutas con `\` (`<EDICIONES>\herramientas\`), van con `/` (`<EDICIONES>/herramientas/`), y los comandos van en Terminal. Lo que cambia entre los dos sistemas (dónde está CapCut, si está abierto, la Papelera) lo resuelve `herramientas/plataforma.py`; `<python> plataforma.py` muestra lo que detectó.

## 2 · ¿Por dónde empieza esta persona?
| Lo que dice o trae | Modo |
|---|---|
| Nunca ha editado, es su primer video, tiene una idea o un guion y todavía no graba, pregunta qué subtítulos o música usar, quiere que se parezca al video de otra persona | **Desde cero** (sección 4) |
| Ya tiene el material grabado y pide editarlo | **Editar** (sección 5) |
| Corrige un video que ya le mandaste o un proyecto de CapCut | **Correcciones** (sección 6) |
| "ok", "quedó bien", "perfecto", "aprobado", "me gustó", o ya lo publicó | **Cuando dan el OK** (sección 7) |

Si no está claro, pregunta una sola cosa: "¿Ya grabaste el video, o lo estamos preparando?".

## 3 · Cómo hablarle (vale siempre)
- **Cálido y simple.** Español de todos los días, sin jerga: "la música baja cuando hablas", no "keyframes de volumen". Muchas personas que usan esta skill nunca han editado.
- **Máximo 3 preguntas por mensaje,** numeradas, con un ejemplo de respuesta cuando ayude. Un formulario largo abruma.
- **No preguntes nada técnico.** Si necesitas saber algo de edición, sácalo de sus referencias o del formato, decide tú y cuéntale qué decidiste.
- **Pregunta lo imprescindible al inicio, en un solo mensaje, y decide el resto.** Las dudas de criterio (una palabra que no se entiende, una toma alternativa) van en el reporte de entrega, no en preguntas sueltas durante el trabajo: así la persona recibe un video completo y corrige sobre algo concreto.
- **Dile para qué sirve lo que pides,** en una línea: "mándame videos que te gusten, así sé cómo quieres que se vea el tuyo".
- **Cada mensaje termina con lo que sigue,** para que nunca se pregunte "¿y ahora qué?".
- **Las descripciones de los comandos también en español:** la persona las lee para aprobarlos.

## 4 · Modo desde cero (antes de grabar)
Casi todas las rondas de corrección de los videos aprobados vinieron de cosas que se definen antes de editar: un micrófono en la cámara equivocada, un encuadre sin espacio para los subtítulos, una canción que no le gustó a quien aprobaba, gustos que nadie había dicho. Si eso queda claro antes de grabar, el video sale bien a la primera.

Son tres cosas: **idea clara** (el concepto en una frase, un gancho que funcione dicho, un cierre con una sola acción), **referencia clara** (los videos que le gustan, su marca y su música) y **producción correcta** (cómo grabar para que ese video funcione).

**De dónde sale cada cosa:**
- Lo técnico (subtítulos, ritmo, movimiento, música, color) sale de **las referencias que manda la persona**. Tu trabajo es leerlas y adaptarlas a su marca.
- La calidad (no cortar palabras, que los subtítulos no tapen la cara, que la voz se entienda) sale de las reglas base y se aplica siempre.
- Los estilos 01, 02, 03 y 10 sirven de base para las herramientas, y de opción cuando la persona no tiene referencias.

**Pasos:**
1. **Conocer a la persona** (una vez por marca). Busca `<EDICIONES>\<marca>\perfil.md`. Si no existe, sigue [references/desde-cero/perfil-de-marca.md](references/desde-cero/perfil-de-marca.md): son dos mensajes cortos. Si existe, salúdala por su nombre y ve al paso 3.
2. **Analizar sus referencias** con [references/desde-cero/analizar-referencia.md](references/desde-cero/analizar-referencia.md): bajarlas, medirlas, sacar la receta, adaptarla a su marca y elegir el estilo base. Muéstraselo en 5 a 7 líneas simples y que confirme. Se guarda en su perfil y sirve para todos sus videos, hasta que mande otra referencia.
3. **Analizar el guion** (cada video) con [references/desde-cero/analisis-de-guion.md](references/desde-cero/analisis-de-guion.md). Devuélvele el concepto en una frase, lo que ya funciona, hasta 5 cambios con su porqué y el guion revisado. Si mezcla dos ideas, propón dos videos.
4. **La ficha del video.** Con su OK, escribe `<EDICIONES>\<marca>\<AAAA-MM-DD titulo-corto>\ficha.md` desde [assets/plantilla-ficha-video.md](assets/plantilla-ficha-video.md) (ejemplo: [assets/ejemplo-ficha.md](assets/ejemplo-ficha.md)). Es lo que la persona lee antes de grabar y lo que usa el modo editar.
5. **Antes de grabar:** los puntos de [references/desde-cero/antes-de-grabar.md](references/desde-cero/antes-de-grabar.md) que le tocan según su receta (dónde dejar espacio en el cuadro, una o dos cámaras). Van en la ficha y en el chat.
6. **Cuando mande el material:** modo editar (sección 5) con la ficha. La carpeta de la ficha es la carpeta de trabajo del video.

| Estilo base | Se parece a una referencia con… |
|---|---|
| 01 Reel con 2 cámaras | Subtítulo al centro, cortes entre ángulos o zooms, palabra clave grande |
| 02 Imágenes sobre el rostro | Una imagen encima de la cabeza que cambia con cada idea |
| 03 Subtítulos mixtos | Tipografías mezcladas en el pecho, zoom muy suave |
| 10 Orgánico con subtítulos a los lados | Letra delgada, la frase partida a los dos lados de la cara |

Si la referencia no se parece a ninguno: "Formato nuevo" (sección 5).

## 5 · Modo editar
### Paso 0 · El formato (antes de abrir archivos o transcribir)
- **Si la carpeta del video trae `ficha.md`** (la hizo el modo desde cero): el formato y lo que hay que pedir salen de la ficha y del `perfil.md` de su marca, en la carpeta de arriba. No se vuelve a preguntar; solo se pide lo que falte. **La receta de sus referencias gana sobre los gustos por defecto,** y las reglas de calidad se mantienen.
- **Si no hay ficha, pregunta el formato con AskUserQuestion** en dos pasos (la herramienta acepta máximo 4 opciones). Grupos y estilos en [estilos/00 Catalogo.md](estilos/00%20Catalogo.md):
  - **Pregunta 1, "¿Qué tipo de video vas a editar?":** "Reel hablando a cámara" (01, 02, 03, 10, 16, 19, 20), "Video de un evento" (06, 07, 08, 15), "Marca, anuncio o web" (17, 04, 05, 11, 13, 18), "Largo o especial" (09, 12, 14, 21). La opción "Other" que agrega la herramienta es **su propio formato**.
  - **Pregunta 2:** los estilos de ese grupo, cada uno con su línea "Cómo se ve" del catálogo. Caben 4: los que no entran se nombran en la descripción de "Other" (el catálogo dice cuáles). Si la persona tiene formatos propios en `mis-formatos\`, van también aquí.
  - **Si ya lo nombró** ("hazlo con imágenes sobre el rostro"), igual se pregunta, en un solo paso: ese formato de primero con "(Recomendado)" y los otros de su grupo.
- **Lee el archivo del formato elegido** (`estilos\NN ….md`) y pide en UN solo mensaje lo de "Pedir al empezar" que falte. Lo que ya dio no se vuelve a pedir.
- **Anota el formato** en el `config.json` de la carpeta de trabajo: `"formato": "03"`.

No se pregunta el formato en correcciones ni cuando dice "ok".

### Formato nuevo (opción "Other", o una referencia que no se parece a ninguno)
1. Pide la referencia (un video suyo o de alguien) y qué le gusta de ella.
2. Analízala como en [references/desde-cero/analizar-referencia.md](references/desde-cero/analizar-referencia.md) (`analizar_trailer.py`, cuadros) y con `volcar_proyecto.py` si es un proyecto suyo de CapCut.
3. Escribe la ficha en `mis-formatos\NN <nombre>.md` desde [estilos/_plantilla formato nuevo.md](estilos/_plantilla%20formato%20nuevo.md), empezando en 50 (del 01 al 49 son los del kit). Va en `mis-formatos\` y no en `estilos\` porque `estilos\` se reemplaza cuando llega un kit nuevo. Si la persona ya tenía formatos propios con números del 16 al 21, siguen valiendo: al nombrarlos, di "tu formato" para no confundirlos con los del kit.
4. Edita con las reglas base. Con su OK, la ficha pasa a "aprobado".

### Flujo de cada video
1. **Recibir:** la carpeta o los clips, la marca, la canción y el guion si lo hay. Mira los archivos: cuál cámara tiene el micrófono (`cual_es_mic.py`), si es HDR o log, la duración.
2. **Transcribir:** wav mono a **16 kHz** → `transcribe.py` (o `preparar_clips.py` para varios clips). A 48 kHz Whisper devuelve basura.
3. **Paper edit:** `config.json` con `formato`, `keep` = la **última toma buena** de cada frase, `correcciones_texto` (nombres propios, cifras) y `exclusiones.json` en los mínimos de energía.
4. **Plan:** `plan_edit.py <workdir>` + lo propio del formato (subtítulos especiales, imágenes, collage, efectos, cierre). En videos de evento con música, primero la partitura de planos y música (formato 08).
5. **Vista previa** con la herramienta del formato, o armando afuera (`build_draft.py … --fuera <carpeta>`, sirve con CapCut abierto) + `vista_previa_capcut.py`. Una sola vista previa por video, al final: las revisiones sin imagen van antes, sobre el draft. **Mira tú los cuadros** antes de mandarla: subtítulos sobre la cara o fuera de la zona segura de Instagram, textos fuera de la pantalla, tomas movidas.
6. **Construir** con CapCut cerrado: `build_draft.py <plan.json> "<nombre>"` → `validate_draft.py "<nombre>"` (ERRORES: ninguno) → `revisar_sync.py` y `restos_en_cortes.py` (ni sílabas cortadas ni restos de otra toma).
   - **Si la persona creó el proyecto y puso el clip** ("en la línea de tiempo que tengo abierta…"), se escribe DENTRO de ese proyecto, con respaldo y conservando lo que le hizo al clip (giro, escala). Ver [references/reglas-base.md](references/reglas-base.md), "CapCut y archivos".
7. **Entregar:** el mp4 de vista previa en 1080p por el chat, también con audio Opus (`*_opus.mp4`), porque algunos reproductores no suenan el AAC. Luego una tabla corta (proyecto, formato, duración, qué lleva) y las dudas concretas. Termina con lo que sigue: "Ábrelo en CapCut: si te gusta, exporta; si no, dime qué cambio".

Las herramientas están en `<EDICIONES>\herramientas\`, y cada una dice para qué sirve en la primera línea. Mapa completo y formato del proyecto de CapCut: [references/herramientas-y-capcut.md](references/herramientas-y-capcut.md).

**Cualquier trailer:** estructuras con tiempos, recursos con receta, sonido y revisión de contraste en [references/trailers.md](references/trailers.md).

**Lanzamiento o tráiler tipo Apple** (un producto, una app, un programa): referencias reales primero, una muestra corta, toma continua con transiciones motivadas y cada cambio en un golpe. Guía: [references/lanzamiento-tipo-apple.md](references/lanzamiento-tipo-apple.md).

## 6 · Correcciones
- **Si corrige por chat un video que no ha tocado en CapCut:** aplica los cambios y crea la siguiente versión ("<nombre> v2").
- **Si ya lo está editando en CapCut, su proyecto es el original.** Cada cambio va **dentro de ese proyecto**, con respaldo completo (`copiar_proyecto.actualizar`; para tomas, `tomas_en_proyecto.py`), tocando solo lo pedido y comprobando contra el respaldo que todo lo demás quedó idéntico. **Nunca lo reconstruyas con `build_draft`:** se pierde lo que hizo a mano.
- **Antes de cada ronda, mira qué cambió** con `aprender_cambios.py`, `volcar_proyecto.py` o `comparar_proyectos.py <lo que entregaste> "<proyecto>"`: tomas quitadas, negros nuevos, encuadre, logos, volúmenes, canciones, textos, colores. Sus ajustes no se pisan, y los huecos que deja son lugares para algo nuevo.
- **Una idea nueva se muestra primero** en vista previa sobre una copia (`vista_previa_capcut.py`) y se escribe cuando dice "aplícalo".

## 7 · Cuando dan el OK
Hazlo en el mismo turno, sin preguntar:
1. **Captura su versión final:** `python aprender_cambios.py <workdir> "<proyecto>"`. Cada diferencia con tu plan es una corrección suya: tamaño o posición de subtítulos, recortes, música movida o con otro volumen, textos unidos o separados, color.
2. **Convierte cada corrección en regla** y anótala en el lugar que le toca:
   - Si vale solo para esa marca → "Lo que aprendimos" de su `perfil.md`.
   - Si vale para un formato o para todos sus videos → [aprendido.md](aprendido.md), con la fecha y la frase que dijo.
   - Formato propio → su ficha en `mis-formatos\`.
   - **No edites `estilos\` ni `references\`:** se reemplazan con cada kit nuevo, y lo aprendido se perdería.
3. **Registra el video en [aprobados.md](aprobados.md)** (el más nuevo arriba): fecha, marca, formato, proyecto, carpeta, duración, canción, qué gustó, qué corrigió y la regla que salió.
4. Si hay ficha, actualiza su "Historial".
5. **Avisa en una línea:** "Anoté lo que aprendí de este video: <regla nueva>".

No registres como aprobado un video del que solo dijo "voy a revisarlo". Si aprueba con cambios ("está bien, pero…"), primero aplica los cambios y registra la versión final.

## 8 · Reglas base
Detalle y porqués en [references/reglas-base.md](references/reglas-base.md). Léelas antes del primer video de una sesión.

**De calidad: se cumplen siempre,** aunque la referencia o el formato hagan otra cosa, porque son errores y no gustos:
1. **Cortes en silencio real:** la última sílaba suena completa y `CORTES BRUSCOS` da 0. Se usa la última toma buena de cada frase.
2. **Subtítulos que se leen:** no tapan la cara, ninguna línea pasa del 84 % del ancho (`texto_capcut.py`), ninguna línea queda con una palabra corta sola ni termina en "que", "de" o "y", y dicen lo que se oye.
3. **La voz manda:** se entiende siempre por encima de la música. Una sola limpieza por voz.
4. **Sin vacíos ni negro al final:** la música termina con la imagen.
5. **Nada movido, oscuro ni borroso** en un plano sostenido (`estabilidad.py`).

**De seguridad: sus archivos y su dinero.**
6. **CapCut cerrado** mientras escribes un proyecto. Un archivo `.locked` en la carpeta del proyecto quiere decir que está abierto. En Mac, corre `validate_draft.py` después de cada escritura: también iguala el `draft_info.json`, la copia que CapCut para Mac guarda del proyecto.
7. **Sus proyectos se respetan:** un video nuevo es un proyecto nuevo; uno que ya tocó se cambia por dentro y con respaldo (sección 6).
8. **Borrar es mandar a la Papelera** (`borrar_proyectos.py`, en Windows y en Mac), nunca borrar para siempre.
9. **Lo que cuesta dinero necesita un sí por cada creación** (Higgsfield, ElevenLabs), con el costo cotizado antes: [references/ia-en-videos.md](references/ia-en-videos.md).
10. **Música:** la elige y la consigue la persona. No descargues música con derechos; recomienda solo música libre con licencia verificada, y en anuncios pagados, solo esa. **En YouTube, siempre música libre que no pida crédito** (por ejemplo Mixkit).

**Gustos por defecto:** se usan cuando el formato o la referencia no dicen otra cosa. Subtítulos blancos sin resaltar en color, con sombra suave y sin animación de entrada; textos dentro de la zona segura de Instagram; sin títulos sobreimpresos; sin efectos de texto llamativos; sin tomas de stock en los videos a cámara; efectos de sonido sutiles y reales; volumen de la música con keyframes en un solo segmento por canción.

## Dónde está todo
Las rutas de cada persona están en [editor.json](editor.json). En esta skill, `<EDICIONES>` es su carpeta `"ediciones"`.
- **Herramientas:** `<EDICIONES>\herramientas\` (Python + ffmpeg + faster-whisper).
- **Datos de estilo** (color, ritmos, catálogos de CapCut, fuentes): `<EDICIONES>\estilo\`.
- **Una carpeta por video:** `<EDICIONES>\<marca o video>\` (config.json, transcripción, plan.json, vistas previas). Las marcas del modo desde cero tienen su `perfil.md` ahí.
- **Proyectos de CapCut:** en Windows `%LOCALAPPDATA%\CapCut\User Data\Projects\com.lveditor.draft\<nombre>\`; en Mac `~/Movies/CapCut/User Data/Projects/com.lveditor.draft/<nombre>/`.
- **Solo Windows:** los `.ps1` de herramientas (colas de armado). En Mac se corren los mismos pasos uno por uno con el Python de editor.json.
- **Proyectos molde que instaló el kit:** "1004 (2)", "1011", "1011 (1)", "1011 (7)", "1010 (2)", "0919 (2)", "0928 (1)", "1020" y "Molde 16x9 cine". Las herramientas copian de ellos el lienzo, el color y las pistas. No los abras, no los cambies y no los borres. Si un script dice `FileNotFoundError … draft_content.json`, le falta uno de estos moldes: revisa que estén todos.
- **Música, efectos de sonido y LUTs:** `"musica"`, `"sfx"` y `"luts"` de editor.json. Si uno está vacío y el formato lo necesita, pregunta dónde guarda los suyos. La música va en la carpeta de música, no en Descargas: si se borra de Descargas, CapCut se queda sin ella.
- **Lo de esta persona:** [aprendido.md](aprendido.md) (sus reglas), [aprobados.md](aprobados.md) (sus videos aprobados) y `mis-formatos\` (sus formatos). Un kit nuevo no los toca.
- **Scripts modelo** en `<EDICIONES>\modelos\` (voces, música, subtítulos a los lados y en el pecho, material de evento, escribir dentro de un proyecto) y configs de ejemplo en `modelos\configs\`. Salieron de videos reales: antes de usar uno, cópialo a la carpeta de trabajo y cambia su NOMBRE, rutas, tiempos y textos.
