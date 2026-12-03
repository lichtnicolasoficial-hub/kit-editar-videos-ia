# IA dentro de los videos (Higgsfield, ElevenLabs)

Vale para los resúmenes, trailers y reels de evento. El cortometraje con IA tiene su formato propio: [../estilos/14 Cortometraje con IA.md](../estilos/14%20Cortometraje%20con%20IA.md).

La persona necesita su propia cuenta y sus créditos. El inicio de sesión lo hace ella en el navegador (`higgsfield auth login`, después `higgsfield workspace set <id>`; sin eso sale "workspace_membership_required").

## Permiso y créditos
- **Un sí explícito por cada creación,** en Higgsfield, en ElevenLabs y en cualquier herramienta que gaste créditos.
  - Antes se fijan el prompt, el modelo, la duración, la resolución y el costo.
  - Un "listo" o un "ok" que responde otra pregunta no es permiso.
  - El sí vale para esa creación, no para las siguientes.
- **Cotiza siempre** (`get_cost: true` no gasta) y di el costo y el saldo antes de pedir el sí. `get_cost` cotiza por unidad: multiplícalo por `count`.
- **La opción más barata que sirva:** menos variantes, 720p si el plano dura menos de 1 s, y una prueba antes de una tanda.
- **Vista previa local y gratis antes de una idea nueva:** un provisional rotulado ("IMAGEN IA - falta animarla") sobre una COPIA del proyecto, con `vista_previa_capcut.py`. Así se descarta una idea que no funciona sin haber gastado créditos.
- El sistema de permisos de Claude Code puede bloquear un comando que gasta créditos: entonces la persona lo aprueba o lo corre ella.

## Qué funciona y qué no
- **Sí: IA integrada en un video real.**
  - Movimientos de cámara que viajan del primer cuadro al último ("frame to frame"): avanzar por un salón vacío mientras se llena, atravesar a alguien y aterrizar en otro grupo, subir de las manos al puño, salir de adentro hacia afuera por una ventana. "Que se transforme, no que una desaparezca sobre la otra."
  - IA híbrida: la persona sigue siendo real y la IA cambia el entorno.
  - Una imagen animada como **ejemplo de un concepto** que no existe en el material.
- **No:**
  - Gente cambiada a mundos fantásticos (fuego, hielo, otro planeta): se siente falso.
  - Un cuerpo que se convierte en otro, o pasar a través de un logo.
- **Gratis en CapCut y funciona:** el flash en negativo de 2 cuadros en el golpe y el destello a blanco.
- **Cámara lenta sin IA:** si la cámara grabó a 59,94 fps, al 0,5 ya queda suave con cuadros reales. No se paga para eso.

## La imagen tiene que decir lo que dice la voz
- La toma bajo una palabra grande se lee como "esa palabra es esto". Si no dicen lo mismo, confunde (alguien entrando al agua fría bajo "SACRIFICIO" no es sacrificio).
- Cuando la palabra es la creencia que se deja atrás, va el mundo de antes: frío, casi sin color (por ejemplo `eq=saturation=0.45:brightness=-0.03,colorbalance=rs=-0.05:rm=-0.03:bs=0.06:bm=0.04`).
- Para dar ejemplos de lo que se dice, primero se busca en el material real. La IA va cuando no existe. Pocas: saturar cansa.

## Modelos y costos (medidos en octubre de 2026: cotiza siempre, cambian)
| Para qué | Modelo | Costo aproximado |
|---|---|---|
| Frame to frame o movimiento de cámara | Seedance 2.5, `start_image` + `end_image`, sin audio | 64 por 4 s y 80 por 5 s a 1080p; 35 por 5 s a 720p |
| Híbrida con el video real | Seedance 2.5 `omni_reference` con video | 80 por 5 s; `video_edit`, 100 |
| Imagen fija (ejemplo, concepto) | Cinema Studio 2.5 a 2K | 2 |
| Imagen con referencia de identidad o lugar | Nano Banana Pro a 2K | 2 por imagen |
| Animar una imagen | Kling 3.0 std, 5 s, sin sonido | 7,5 (1280×720 a 24 fps); pro a 1080p, 8,75 |
| Vertical → horizontal | `reframe` a 1080p | 39 por 3 s y 63 por 5 s. Para lugares, no para personas |
| Efectos de sonido | ElevenLabs Sound Effects | ~11 créditos por segundo |
| Limpiar voces | ElevenLabs Voice Isolator | Gasta créditos. Mezclar al 50–60 % con el original |

- **Filtro "nsfw":** bloquea primeros planos con ropa de baño o top, y devuelve los créditos. No reintentes con la misma toma: usa a otra persona.
- **Marcas quemadas:** Cinema Studio deja la hora abajo a la izquierda y "IMAX FILM" abajo a la derecha. Recorta un 4,5 % a la derecha y abajo, manteniendo la proporción, antes de animar.
- **Subir una imagen local por MCP:** `media_upload` → `curl -X PUT -H "Content-Type: image/jpeg" -H "If-None-Match: *" --data-binary @archivo '<upload_url>'` → `media_confirm`. Después, `jobs_wait` cada 15 s.

## Ponerla en el proyecto
- Con un script propio `poner_<cosa>.py <parámetros> [--escribir]`, siguiendo el patrón de [herramientas-y-capcut.md](herramientas-y-capcut.md). Modelos: `<EDICIONES>\modelos\escribir-dentro\poner_ia.py` (cambiar el archivo de una toma por el clip de IA, con su velocidad) y `poner_clip_en_negro.py` (un clip nuevo en un negro).
- El primer cuadro del frame to frame es el último del plano anterior, y el último es el primero del siguiente.
- **Seedance sale a 24 fps.** Para que un cuadro clave caiga en el golpe de la canción, va a velocidad constante: `vel = (FIN − CRUCE) / (largo − golpe)` y `desde = CRUCE − golpe × vel` (`poner_ia.py`).
- En el montaje los frame to frame van acelerados (2,5–3,1×). Si una parte de la IA falla, se corta donde todavía sirve y se entra en la toma real: no hace falta generar de nuevo.
- Los clips de IA llevan el mismo color que lo que los rodea. Si el plano dura menos de 1 s, 720p reescalado alcanza; ofrece la versión 1080p con su costo.
- **IA sobre un clip HDR del iPhone (HLG) sin reemplazarlo:** un archivo SDR en su lugar cambia el color de todo el plano. En vez de eso, saca dos capas en el espacio del archivo original (mismo tamaño, por ejemplo 1080×1920) con la diferencia entre la IA y el original:
  - **Multiplicar** (efecto de mezcla 871333; blanco = sin cambio) para lo que oscurece.
  - **Pantalla** (871339; negro = sin cambio) para la luz.
  - Van en dos pistas encima del clip, con su mismo zoom, posición y keyframes (`time_offset` corrido al inicio del archivo nuevo), sin color propio y con `hdr_settings` de SDR.
  - Fuera del efecto, el original queda exacto; si la persona borra las dos pistas, vuelve a lo de antes.
