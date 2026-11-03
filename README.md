# Editar videos con IA (kit del curso)

Una skill para **Claude Code** que edita tus videos en **CapCut** por ti, con 15 formatos probados en videos reales: reels hablando a cámara, historias de Instagram, trailers y resúmenes de evento, anuncios, testimonios, video web, YouTube largo y más.

Si nunca has editado, también te acompaña desde antes de grabar: revisa tu idea y tu guion, saca de los videos que te gustan cómo se tiene que ver el tuyo, lo adapta a tu marca y te dice cómo grabar. Después arma el proyecto de CapCut completo, te manda una vista previa y aplica tus correcciones. Con cada video que apruebas, aprende tu estilo.

## Lo que necesitas
- **Windows 10 u 11** (en Mac no funciona).
- **CapCut de escritorio**, abierto al menos una vez y con un proyecto creado.
- **Claude Code** (en la terminal o en VS Code), con un plan de Claude de pago.
- Unos **2 GB libres** para Python, ffmpeg y el modelo de transcripción.

## Instalar
1. Baja el kit: **Code → Download ZIP** en esta página.
2. Descomprímelo en el Escritorio o en Descargas. No lo pongas en una carpeta muy adentro: Windows no acepta rutas de más de 260 caracteres.
3. Abre `instalar.bat` con doble clic.
4. Cierra CapCut, abre Claude Code y escribe `/editar-videos`. La primera vez, Claude revisa lo que falta (Python, ffmpeg, la transcripción) y te pide permiso antes de instalarlo.

La guía completa, en palabras simples, está en [LEEME.md](LEEME.md).

## Cómo se usa
- **Si estás empezando:** escribe `/editar-videos` y cuéntale que es tu primer video.
- **Si ya grabaste:** "edita este video" y pásale la carpeta o el archivo. Te pregunta el formato y lo que falte, en un solo mensaje.
- Corriges por chat o a mano en CapCut. Cuando dices "ok", Claude anota lo que aprendió para el próximo video.

## Qué hay aquí
| Carpeta | Qué es |
|---|---|
| `skills/editar-videos/` | La skill: el modo desde cero, el modo editar, las reglas base y los 15 formatos (`estilos/`) |
| `Ediciones/herramientas/` | Los scripts que arman, revisan y corrigen los proyectos de CapCut (Python + ffmpeg + faster-whisper) |
| `Ediciones/modelos/` | Scripts modelo y configs de ejemplo para adaptar a cada video |
| `Ediciones/estilo/` | Datos que leen las herramientas: color, ritmos, catálogo de efectos de CapCut, fuentes |
| `plantillas-capcut/` | Los proyectos molde que usan las herramientas, con textos de relleno y sin medios |
| `instalar.bat`, `instalar.ps1` | El instalador. Si ya lo tenías, lo actualiza sin borrar tu configuración ni lo que Claude aprendió de ti |

## Lo que no trae
- Música, efectos de sonido ni LUTs: usa los tuyos, con licencia.
- Créditos de IA: si un formato usa IA (Higgsfield), necesitas tu cuenta, y Claude te dice cuánto cuesta cada creación y espera tu sí.
- Material de clientes: los proyectos molde llevan textos de relleno y rutas de ejemplo.

## Cuidados
- CapCut cerrado mientras Claude arma o cambia un proyecto.
- Lee cada comando antes de aprobarlo.
- Si ya editaste algo a mano, díselo: cambia solo lo que pides, dentro de tu proyecto y con respaldo.
