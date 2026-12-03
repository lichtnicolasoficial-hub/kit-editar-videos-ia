# Primera vez en un computador (Windows o Mac)

Se hace cuando no hay `editor.json`, o cuando dice `"instalacion_pendiente": true`. Va antes que todo lo demás y en este orden.

**Es el computador de la persona:** pide permiso antes de instalar cualquier programa y muéstrale primero lo que falta. Explícale cada paso en una línea simple ("voy a instalar Python, el programa que corre las herramientas de edición").

**¿Windows o Mac?** Lo dice `"sistema"` en editor.json. Si no está, míralo tú (`uname` en Mac responde "Darwin"). En Mac, las rutas de esta skill se escriben con `/` en vez de `\`, y los comandos van en Terminal (zsh), no en PowerShell.

## 1 · ¿Corrió el kit?
Busca `Documents/Ediciones/herramientas/build_draft.py` en su carpeta de usuario.
- **Si no está:** que baje el kit (el zip, o "Code → Download ZIP" en GitHub) y lo descomprima en el Escritorio o en Descargas (rutas cortas: Windows no acepta rutas de más de 260 caracteres).
  - **Windows:** doble clic en `instalar.bat`. También puedes correrlo tú: `powershell -ExecutionPolicy Bypass -File "<kit>\instalar.ps1"`.
  - **Mac:** doble clic en `instalar.command`. Si el Mac dice que no lo puede abrir porque es de un desarrollador no identificado: clic derecho → Abrir → Abrir. También puedes correrlo tú: `bash "<kit>/instalar.command"`.
- Si las herramientas están en otra carpeta, pregúntale cuál es.

## 2 · editor.json
Lo crea el instalador. Si falta, cópialo de [../editor.ejemplo.json](../editor.ejemplo.json) con sus rutas. Pregunta en un solo mensaje dónde guarda su música, sus efectos de sonido y sus LUTs; lo que no tenga queda vacío (la carpeta de música se crea sola en `Ediciones/musica`).

## 3 · Programas (revisa y muestra lo que falta antes de instalar)
### Windows
- Python 3.12: `python --version`. Si falta: `winget install Python.Python.3.12`.
- ffmpeg 7 o más nuevo: `ffmpeg -version`. Si falta: `winget install Gyan.FFmpeg`, y abrir una terminal nueva para que tome el PATH.
- Paquetes: `python -m pip install faster-whisper numpy pillow scipy mediapipe yt-dlp`.
- En editor.json, `"python": "python"`.

### Mac
- **Homebrew** (el instalador de programas del Mac): `brew --version`. Si falta, la persona lo instala en Terminal con el comando de https://brew.sh (pide su contraseña del Mac, por eso lo corre ella).
- Python 3.12 y ffmpeg: `brew install python@3.12 ffmpeg`.
- **Un entorno propio para las herramientas** (el Python de Homebrew no deja instalar paquetes sueltos):
  ```
  python3.12 -m venv ~/Documents/Ediciones/.venv
  ~/Documents/Ediciones/.venv/bin/python -m pip install faster-whisper numpy pillow scipy mediapipe yt-dlp
  ```
- En editor.json, `"python": "<EDICIONES>/.venv/bin/python"` (lo deja así `instalar.command`). **En Mac todas las herramientas se corren con ese Python**, no con `python` ni con `python3`.
- La primera vez que una herramienta toque la carpeta Películas (Movies), el Mac puede preguntar si Terminal o Claude pueden acceder a ella: hay que decir que sí.

En los dos, el modelo de transcripción (large-v3-turbo, ~1,6 GB) se baja solo la primera vez que se transcribe: avísale que esa primera vez se demora. En Mac (y en Windows sin tarjeta NVIDIA) transcribe con la CPU: es más lento, pero funciona igual.

## 4 · CapCut de escritorio
- `<python> <EDICIONES>/herramientas/plataforma.py` dice qué sistema detectó, dónde están los proyectos de CapCut y si está abierto:
  - Windows: `%LOCALAPPDATA%\CapCut\User Data\Projects\com.lveditor.draft\`
  - Mac: `~/Movies/CapCut/User Data/Projects/com.lveditor.draft/` (con el CapCut de la App Store puede estar en `~/Library/Containers/com.lemon.lvoverseas/Data/Movies/CapCut/...`; plataforma.py busca los dos).
- Si dice "NO EXISTE": que abra CapCut, cree un proyecto vacío y lo cierre.
- **Que el proyecto se pueda leer:** abre el `draft_content.json` de ese proyecto vacío con `json.load`. Si no es JSON (algunas versiones nuevas de CapCut lo guardan cifrado), las herramientas no pueden escribir en esa versión: díselo en palabras simples y propón instalar la versión de CapCut con la que se hicieron (9.6) o una cercana. No sigas con los moldes.
- Las herramientas se hicieron con CapCut 9.6 en Windows. Con otra versión o en Mac, el primer proyecto se revisa con `validate_draft.py` y abriéndolo en CapCut.

## 5 · Proyectos molde y fuentes (con CapCut cerrado)
```
<python> "<skill>/kit/instalar_plantillas.py" "<EDICIONES>/kit/plantillas-capcut" --prueba
<python> "<skill>/kit/instalar_plantillas.py" "<EDICIONES>/kit/plantillas-capcut"
```
Pone en CapCut los proyectos molde (con respaldo de root_meta_info), cambia las rutas del computador original por las de este y lista las fuentes que faltan. Dile que no abra ni borre los moldes. Las fuentes se bajan dentro de CapCut: poner un texto, elegir la fuente para que se baje y borrar el texto.

## 6 · Prueba corta
Transcribe 10 s de cualquier clip con `transcribe.py`.

## 7 · Listo
Si todo funcionó, pon `"instalacion_pendiente": false` en editor.json y avisa: "Quedó instalado. ¿Empezamos con tu primer video, o ya tienes uno grabado?". Si algo quedó sin resolver, deja la marca en `true` y di qué falta, en palabras simples.

## Cuando llega un kit nuevo
La persona corre otra vez el instalador (`instalar.bat` o `instalar.command`). Se actualizan la skill, las herramientas y los moldes, y **se conservan** su `editor.json`, su `aprendido.md`, su `aprobados.md` y su carpeta `mis-formatos/`. Por eso lo que aprendes de ella va en esos archivos y no en `estilos/` ni en `references/`.

## Si algo falla
- **`FileNotFoundError … draft_content.json`:** falta un proyecto molde en CapCut. Corre otra vez el paso 5.
- **El proyecto no abre en CapCut:** `validate_draft.py "<nombre>"` dice qué está mal. No lo arregles a mano en el JSON sin respaldo.
- **En Mac, CapCut no muestra un cambio:** `validate_draft.py "<nombre>"` iguala el `draft_info.json` (la copia que CapCut para Mac también guarda) con el `draft_content.json`. Córrelo después de cada escritura.
- **"No hay suficiente espacio en disco" al exportar:** CapCut pide 5 GB libres (Windows: `Get-PSDrive C`; Mac: `df -h ~`).
- **ffmpeg o python "no se reconoce" / "command not found":** abre una terminal nueva (el PATH se actualiza al abrirla). En Mac, usa siempre el Python de editor.json.
