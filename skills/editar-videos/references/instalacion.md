# Primera vez en un computador

Se hace cuando no hay `editor.json`, o cuando dice `"instalacion_pendiente": true`. Va antes que todo lo demás y en este orden.

**Es el computador de la persona:** pide permiso antes de instalar cualquier programa y muéstrale primero lo que falta. Explícale cada paso en una línea simple ("voy a instalar Python, el programa que corre las herramientas de edición").

1. **¿Corrió el kit?** Busca `Documents\Ediciones\herramientas\build_draft.py`.
   - Si no está, pídele el zip del kit: lo descomprime en el Escritorio o en Descargas (rutas cortas: Windows no acepta rutas de más de 260 caracteres) y abre `instalar.bat` con doble clic. También puedes correrlo tú: `powershell -ExecutionPolicy Bypass -File "<kit>\instalar.ps1"`.
   - Si las herramientas están en otra carpeta, pregúntale cuál es.
2. **editor.json:** lo crea `instalar.ps1`. Si falta, cópialo de [../editor.ejemplo.json](../editor.ejemplo.json) con sus rutas. Pregunta en un solo mensaje dónde guarda su música, sus efectos de sonido y sus LUTs; lo que no tenga queda vacío (la carpeta de música se crea sola en `Ediciones\musica`).
3. **Programas** (revisa y muestra lo que falta antes de instalar):
   - Python 3.12: `python --version`. Si falta: `winget install Python.Python.3.12`.
   - ffmpeg 7 o más nuevo: `ffmpeg -version`. Si falta: `winget install Gyan.FFmpeg`, y abrir una terminal nueva para que tome el PATH.
   - Paquetes: `python -m pip install faster-whisper numpy pillow yt-dlp`. El modelo de transcripción (large-v3-turbo, ~1,6 GB) se baja solo la primera vez que se transcribe: avísale que esa primera vez se demora.
4. **CapCut de escritorio:** que exista `%LOCALAPPDATA%\CapCut\User Data\Projects\com.lveditor.draft\root_meta_info.json`. Si no, que abra CapCut, cree un proyecto vacío y lo cierre.
   - Las herramientas se hicieron con CapCut 9.6. Con otra versión, el primer proyecto se revisa con `validate_draft.py` y abriéndolo.
5. **Proyectos molde y fuentes,** con CapCut cerrado:
   ```
   python "<skill>\kit\instalar_plantillas.py" "<EDICIONES>\kit\plantillas-capcut" --prueba
   python "<skill>\kit\instalar_plantillas.py" "<EDICIONES>\kit\plantillas-capcut"
   ```
   Pone en CapCut los proyectos molde (con respaldo de root_meta_info) y lista las fuentes que faltan. Dile que no los abra ni los borre. Las fuentes se bajan dentro de CapCut: poner un texto, elegir la fuente para que se baje y borrar el texto.
6. **Prueba corta:** transcribe 10 s de cualquier clip con `transcribe.py`.
7. Si todo funcionó, pon `"instalacion_pendiente": false` en editor.json y avisa: "Quedó instalado. ¿Empezamos con tu primer video, o ya tienes uno grabado?". Si algo quedó sin resolver, deja la marca en `true` y di qué falta, en palabras simples.

## Cuando llega un kit nuevo
La persona corre `instalar.bat` otra vez. Se actualizan la skill, las herramientas y los moldes, y **se conservan** su `editor.json`, su `aprendido.md`, su `aprobados.md` y su carpeta `mis-formatos\`. Por eso lo que aprendes de ella va en esos archivos y no en `estilos\` ni en `references\`.

## Si algo falla
- **`FileNotFoundError … draft_content.json`:** falta un proyecto molde en CapCut. Corre otra vez el paso 5.
- **El proyecto no abre en CapCut:** `validate_draft.py "<nombre>"` dice qué está mal. No lo arregles a mano en el JSON sin respaldo.
- **"No hay suficiente espacio en disco" al exportar:** CapCut pide 5 GB libres en C:.
- **ffmpeg o python "no se reconoce":** abre una terminal nueva (el PATH se actualiza al abrirla).
