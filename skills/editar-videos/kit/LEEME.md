# Kit del curso: editar videos con IA

Con este kit, Claude Code edita tus videos en CapCut por ti, con 21 formatos probados: reels hablando a cámara, historias, trailers y resúmenes de evento, anuncios y VSL de un evento online, testimonios, YouTube, vlog y más. Si nunca has editado, también te acompaña desde antes de grabar: tu idea, tu guion, tu marca, tu música y cómo grabar.

Funciona en **Windows** y en **Mac**.

## Lo que necesitas
- **Windows 10 u 11, o macOS.**
- **CapCut de escritorio**, abierto al menos una vez y con un proyecto creado.
- **Claude Code** (en la terminal o en VS Code), con un plan de Claude de pago.
- Unos **2 GB libres** para Python, ffmpeg y el modelo de transcripción.
- En Mac, además, **Homebrew** (https://brew.sh): Claude te dice cómo instalarlo si no lo tienes.

## Instalar (5 minutos)
1. Descomprime el zip en una carpeta de ruta corta, como el Escritorio o Descargas. Windows no acepta rutas de más de 260 caracteres, y el kit trae carpetas de CapCut con nombres largos.
2. Abre el instalador:
   - **Windows:** `instalar.bat`, con doble clic.
   - **Mac:** `instalar.command`, con doble clic. Si el Mac dice que no lo puede abrir porque es de un desarrollador no identificado: clic derecho sobre el archivo → **Abrir** → **Abrir**.
   - Las herramientas quedan en `Documentos/Ediciones` y la skill en tu carpeta de Claude.
   - Si ya lo tenías instalado, se actualiza sin borrar tu configuración, lo que Claude aprendió de ti ni tus formatos propios.
3. Cierra CapCut.
4. Abre Claude Code y escribe `/editar-videos`.
   - La primera vez, Claude revisa que tengas Python, ffmpeg y la transcripción, y te pide permiso para instalar lo que falte.
   - También pone en CapCut 9 proyectos molde: **"1004 (2)", "1011", "1011 (1)", "1011 (7)", "1010 (2)", "0919 (2)", "0928 (1)", "1020" y "Molde 16x9 cine"**. No los abras ni los borres: las herramientas los usan para armar tus proyectos.
   - En Mac, si te pregunta si Terminal o Claude pueden entrar a tu carpeta Películas, di que sí: ahí guarda CapCut tus proyectos.
5. Si te dice que faltan fuentes: abre CapCut, pon un texto, elige esa fuente para que se baje y borra el texto.

## Cómo se usa
- **Si estás empezando:** escribe `/editar-videos` y cuéntale que es tu primer video. Te hace preguntas sencillas, revisa tu guion y tus videos de referencia, y te dice cómo grabar. Después edita por ti.
- **Si ya grabaste:** "edita este video" y pásale la carpeta o el archivo. Te pregunta el formato y, en un solo mensaje, lo que falte (la canción, el logo, la palabra del cierre).
- Arma el proyecto en CapCut y te manda una vista previa. Corriges por chat o a mano en CapCut.
- Cuando dices "ok" o "quedó bien", aprende de tus correcciones para el próximo video.

## Cuidados
- **CapCut cerrado** mientras Claude arma o cambia un proyecto.
- **Lee lo que apruebas:** Claude te pide permiso para cada comando, y te lo describe en español.
- **Si ya editaste a mano, díselo:** cambia solo lo que pides, dentro de tu proyecto y con respaldo.
- **La música es tu responsabilidad:** usa música con licencia, y en anuncios pagados, solo libre de derechos.
- **IA (Higgsfield):** Claude te dice cuánto cuesta cada creación y espera tu sí antes de gastar.

## Lo que no trae
- **Música, efectos de sonido y LUTs.** Usa los tuyos: Claude te pregunta dónde los guardas.
- **Créditos de IA.** Necesitas tu propia cuenta.

## Si algo falla
Cuéntaselo a Claude con el mensaje de error. Las herramientas están en `Documentos/Ediciones/herramientas`, y cada una dice para qué sirve en su primera línea.
