# Herramientas y CapCut

Todo está en `<EDICIONES>\herramientas\` (la carpeta `"ediciones"` de [editor.json](../editor.json)). Cada script dice para qué sirve en la primera línea de su docstring: si dudas, léelo. Se corren con el Python de editor.json (`"python"`: en Windows `python`, en Mac `<EDICIONES>/.venv/bin/python`), sin `-I` (con `-I` no encuentran `copiar_proyecto`). Funcionan en Windows y en Mac: lo que cambia entre los dos (dónde está CapCut, si está abierto, la Papelera, la fuente de las hojas, la tarjeta NVIDIA) está en `plataforma.py`.

## Lo que tiene que estar instalado
- Python 3.12 con faster-whisper (modelo large-v3-turbo), numpy y pillow.
- ffmpeg 7 o más nuevo (Windows: winget `Gyan.FFmpeg`; Mac: `brew install ffmpeg`). Si una terminal nueva no lo encuentra, abre otra para que tome el PATH.
- En Mac, Python y los paquetes van en el entorno `<EDICIONES>/.venv` ([instalacion.md](instalacion.md)). Sin tarjeta NVIDIA (siempre en Mac), la transcripción y el análisis de video van por la CPU: más lentos, el resultado es el mismo.
- En ffmpeg nuevo los filtros largos se pasan como `-/filter_complex <archivo>`; `-filter_complex_script` ya no existe. La línea de comandos de Windows tiene un límite de 32K.
- No abras muchos decodificadores 4K HEVC a la vez: se queda sin memoria. Renderiza por clip y luego concatena.

## Herramientas por paso
| Paso | Scripts |
|---|---|
| Audio → texto | wav mono **16 kHz** → `transcribe.py` (a 48 kHz sale basura). `preparar_clips.py` para varios clips; `transcribir_tramo.py` para un tramo; `transcribir_clips.py` para muchos clips de un evento (reanudable) |
| Cámaras | `sync.py` / `sync_video.py` (`offset_b` = −k), `check_sync_visual.py`, `cual_es_mic.py` |
| Plan | `plan_edit.py <workdir> [corta]` lee config.json, notas.json y exclusiones.json, y escribe plan.json |
| Repeticiones y colas | `verify_cut.py`, `repeats_to_exclusions.py`, `revisar_corte.py`, `gaps.py`, `show_heard.py` |
| Aire entre tomas | `apretar_pausas.py "<proyecto>" [--json recortes.json] [--png uniones.png]`: silencios y respiraciones en las uniones → `recortes` para `retocar_proyecto.py`. Un "mmm" de muletilla no lo detecta: va a mano |
| Subtítulos | `subtitulos_mixtos.py` (formato 03), `subtitulos_guion.py` (texto exacto de un guion, varias voces), `subtitulos_pistas.py` (varias voces dentro de un proyecto), `subtitulos_voz.py` (de trabajo, para ubicarse). `texto_capcut.py` mide el ancho real |
| Imágenes | `buscar_imagenes.py`, `recibir_busqueda.py`, `bing_imagenes.py` (sin navegador), `elegir_imagenes.py`, `imagenes_rostro.py`, `agregar_imagenes.py`, `collage.py` |
| Música | `musica_tempo.py`, `golpes_musica.py`, `mapa_cancion.py`, `pulso_cancion.py`, `empalme_musica.py`, `fin_musica.py`, `volumen_kf.py` (keyframes de volumen) |
| Voces | En `<EDICIONES>\modelos\voces\`: `voz_natural.py` (la voz natural, la de casi todo), `mejorar_voces.py` (voces de sala o celular), `limpiar_voces.py` (RNNoise), `arreglar_saturacion.py` (ganancia dentro del archivo con limitador) y `quien_habla.py` (¿cuál de dos oradores habla?). Son modelos: cópialos a la carpeta de trabajo y cambia NOMBRE y rutas |
| Color | `color_adaptativo.py` (automático en build_draft; `--referencia` toma un ajuste nuevo) |
| Vistas previas | `planilla.py`, `preview_mixtos.py`, `preview_imagenes.py`, `preview_historia.py`, `preview_vertical.py`; `vista_previa_capcut.py` (un proyecto como se ve en CapCut, con textos, keyframes y volúmenes); `render_tramo.py` (un tramo de un proyecto, sin textos ni color) |
| Construir | `build_draft.py <plan.json> "<nombre>"`: clona los moldes "1004 (2)" y "1011 (1)" y registra el proyecto en root_meta_info con respaldo |
| Verificar | `validate_draft.py "<nombre>"`, `revisar_sync.py "<nombre>"`, `check_sync.py "<nombre>" <workdir>`, `texto_capcut.py "<nombre>"`, `restos_en_cortes.py "<nombre>"`, `revisar_subs_voz.py "<nombre>"` |
| Aprender de la persona | `aprender_cambios.py <workdir> "<nombre>"`, `volcar_proyecto.py "<nombre>"`, `diff_timeline.py`, `plan_desde_draft.py` |
| Cambiar DENTRO de su proyecto | `tomas_en_proyecto.py <spec.json> [--prueba \| --simular out.json]` (reemplazar tomas, llenar huecos con `hasta`, rangos), `musica_en_proyecto.py`, `poner_cancion.py`, `llenar_hueco_musica.py`, `cambiar_audio.py` (otro archivo, mismos cortes), `quitar_audios.py`, `agregar_clips.py`, `agregar_cortes.py`, `correr_proyecto.py` (correr todo en el tiempo), `retocar_proyecto.py <retoque.json> [--simular <carpeta>]` |
| Proyectos nuevos desde clips | `proyecto_clips.py "<origen>" "<nuevo>" <lista.json>` (lienzo de otro proyecto, como "1020" para 16:9), `vertical_evento.py` (9:16 desde horizontal), `historias.py` + `ritmos.py`, `unir_planes.py` (video grabado en varios clips), `cortar_voz.py` (voz sola) |
| Material de un evento | `hojas_rapidas.py`, `hoja_contactos.py`, `analisis_cortes.py` → `hoja_cortes.py` → `verificar_decisiones.py` → `aplicar_cortes.py` (el mejor momento de cada clip), `estabilidad.py` (¿sirve este tramo para un plano sostenido?), `renombrar_evento.py plan\|aplicar\|deshacer` + `reconectar_rutas.py` |
| Reparar | `arreglar_ids_duplicados.py`, `efectos_ajenos.py` ("Mejorar voz" que toca la copia de otro clip), `fix_timeline_id.py` |
| Ordenar | `borrar_proyectos.py` (a la Papelera, en Windows y en Mac) |
| Windows o Mac | `plataforma.py`: qué sistema es, dónde están los proyectos de CapCut, si CapCut está abierto. Los `.ps1` (colas de armado) son solo de Windows: en Mac se corren sus pasos uno por uno |
| Analizar una referencia | `analizar_trailer.py "<video>" "<carpeta>"`: cortes, largo de cada plano, una hoja con un cuadro por plano y el volumen por segundo |

## Formato del proyecto de CapCut
- **Dónde:** `<proyectos>\<nombre>\draft_content.json` (JSON plano). `<proyectos>` es `%LOCALAPPDATA%\CapCut\User Data\Projects\com.lveditor.draft` en Windows y `~/Movies/CapCut/User Data/Projects/com.lveditor.draft` en Mac (`plataforma.DRAFTS`). Tiempos en microsegundos. Las herramientas se hicieron con CapCut 9.6 en Windows: con otra versión o en Mac, revisa el primer proyecto con `validate_draft.py` y abriéndolo.
- **En Mac** CapCut guarda también `draft_info.json`, una copia del proyecto. `validate_draft.py` la iguala con `draft_content.json` (`plataforma.espejo_mac`), así que va después de cada escritura. Si una versión nueva de CapCut guarda el proyecto cifrado (no es JSON), las herramientas no pueden escribir en ella.
- **Estructura:** las pistas apuntan a `materials` por id.
- **Copias:** hay otra copia en `Timelines/<main_timeline_id>/`, y **`draft_content.id` tiene que ser igual a `main_timeline_id`**; si no, el proyecto no abre.
- **Transformaciones:** en mitades del lienzo, con y hacia arriba. Una foto se ajusta al lienzo y luego se escala.
- **Keyframes de escala** (`common_keyframes` KFTypeScaleX) y **de volumen** (KFTypeVolume): los dos con `time_offset` en el tiempo de la fuente, es decir, en el segundo de la canción o del clip. Contados desde el inicio del segmento caen antes de la entrada y no hacen nada.
- **Al clonar un audio de la persona, no copies su "Mejorar voz"** (`vocal_beautifys`): guarda una copia procesada del clip original, y CapCut toca esa copia en lugar del archivo nuevo. `efectos_ajenos.py "<proyecto>" [--escribir]` lo arregla.
- **Texto:** `content` es un JSON con `text` y `styles[range, font{path,id}, size, italic]`. El tamaño en pantalla depende del alto de línea de la fuente: 6,19 px por (tamaño × escala) en un lienzo de 1080 de ancho (`texto_capcut.py`). La cursiva por rango sí se ve.
- **Archivos de estado:** `.locked` = proyecto abierto; `draft.extra` = caché, se borra en las copias y CapCut la rehace; `root_meta_info.json` = la lista de proyectos, siempre con respaldo antes de tocarla.

## Escribir dentro de su proyecto: el patrón que funciona
Cuando no hay una herramienta general para el cambio, va un script propio en la carpeta de trabajo, `poner_<cosa>.py` o `aplicar_<cosa>.py`. Modelos en `<EDICIONES>\modelos\escribir-dentro\`: `poner_clip_en_negro.py` (un clip nuevo en un negro) y `poner_ia.py` (cambiar el archivo de una toma y su velocidad). Para correr todo lo que sigue a un punto, `correr_proyecto.py`.
1. **Lee el proyecto justo antes de cambiarlo** y ubica las cosas por contenido (el archivo de la toma, el texto de una palabra), nunca por posición: la persona agrega y quita pistas.
2. **Comprueba que el lugar sigue como lo dejó** con `assert` (el negro sigue negro, la palabra empieza donde termina la toma anterior, el clip alcanza).
3. **Clona el segmento vecino** para heredar su color y sus ajustes: material nuevo con id nuevo, `local_material_id` y `unique_id` vacíos, duración y tamaño reales del archivo; cada `extra_material_refs` con su propia copia e id nuevo; `common_keyframes` vacío, velocidad 1,0 (o la nueva, también en su material de `speeds`), y nunca su "Mejorar voz".
4. **Sin `--escribir` solo imprime** lo que haría y termina con `sys.exit("prueba ok, el proyecto no se toco")`. Eso da código 1: no encadenes la prueba y la escritura con `&&`.
5. **Con `--escribir`:** `capcut_cerrado()` → `actualizar(NOMBRE, d)` (respaldo completo en `<EDICIONES>\backups\`) → el archivo nuevo en el panel de medios (`draft_meta_info.json`) → `validate_draft.py`.
6. **Compara con el respaldo:** solo cambió lo pedido.
7. **Vista previa del tramo cambiado** con `vista_previa_capcut.py`, mirada por ti antes de entregar.

## Exportar (solo si lo pide)
Lo normal es que la persona exporte desde CapCut. Si pide que lo hagas tú y hay control de pantalla:
- CapCut no exporta con menos de **5 GB libres** (Windows: `Get-PSDrive C`; Mac: `df -h ~`). Liberar espacio lo decide la persona.
- Inicio → abrir el proyecto → "Exportar" (arriba a la derecha) o **Ctrl+E** (en Mac, **Cmd+E**). Nombre de máximo 50 caracteres, sin el "vN". Ajustes: 1080P, tasa "Más alto", H.264, mp4, 30 fps.
- Al terminar: **"Cerrar"** (nunca "Compartir") → Menú → "Volver a la página de inicio".
- Pregunta dónde guardarlo; por defecto, en la carpeta de los crudos.

Si no se puede exportar desde CapCut y pide "guárdalo": un render con ffmpeg sin color, avisando que la versión con color sale de CapCut.

## Trucos y trampas
- **Medios perdidos al mover carpetas:** CapCut guarda rutas absolutas con `/`. Con CapCut cerrado, respalda el proyecto en `<EDICIONES>\backups\` y reemplaza la ruta vieja por la nueva en todos los archivos de su carpeta (`draft_content.json`, `Timelines\*`, `draft_meta_info.json`, `.tmp`, `.bak`). Después, `validate_draft.py`.
- **Rutas de Windows dentro de strings de Python:** `"\a"`, `"\v"`, `"\t"`, `"\r"` y `"\b"` se vuelven caracteres de control. Usa raw strings (`r"..."`), `/` o `chr(92)`.
- **Voz truncada** (−70 LUFS): el `<clip>_voz.wav` quedó a medias. A la Papelera y repetir `plan_edit`.
- **RNNoise puede devolver NaN en el último cuadro** y dejar la voz muda en CapCut: `limpiar_voces.py` rellena con silencio al final.
- **afftdn atrasa la voz 25 ms:** hay que corregirlo al limpiar (`voz_natural.py` lo hace).
- **Un clip re-renderizado tiene que durar al menos lo que usa el segmento;** si queda unos ms corto, `validate_draft` lo marca "fuera del archivo".
- **Medir picos a 16 kHz mono da picos falsos:** mide los picos en el archivo original.
- **Varias sesiones sobre el mismo proyecto:** un script que carga, trabaja un rato y escribe al final pisa lo que otra sesión escribió en el medio. Carga justo antes de escribir y verifica leyendo al terminar.
- **Al cerrar CapCut a veces queda un CapCut.exe de fondo** (~11 MB, sin ventana): lo que importa es que no haya ventana del editor ni un proceso de más de 200 MB.
