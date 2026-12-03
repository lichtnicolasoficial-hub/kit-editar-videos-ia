# 06 · Historias de Instagram (detrás de cámaras y recap)

**Qué es:** historias cortas de detrás de cámaras o de un momento (una cena, una visita, un día de evento), con planos rápidos del celular.

**Pedir al empezar:** la carpeta de clips, vertical u horizontal, el ritmo (clásico de 15 s o `rafaga-12`) y de quién es la historia.

## Imagen
- **El encuadre del teléfono tal cual:** zoom 1,0, **sin acercamientos ni reencuadres.** La primera versión aprobada pasó por una con primeros planos que se rechazó: "no importa que estén los personajes de lejos".
- Ángulos variados del mismo momento: general, medio, perfil, detalles.
- **Continuidad de fondo:** nadie puede aparecer en un lugar que contradiga los planos vecinos. Revisa el fondo hasta el **último cuadro** de cada plano.
- **No todas van en vertical:** si la persona la pide horizontal, va horizontal.

## Ritmo
- **Clásico:** ~10 planos de 1–2 s en 15 s; el último de ~2–2,7 s.
- **Plantillas de ritmo** en `<EDICIONES>\estilo\ritmos_historias.json`:
  - **`rafaga-12`:** 0,3 ×3 → 1 ×3 → 2 ×3 → cierre de 2,1 = 12,0 s, 10 planos.
  - Bloques: destellos de detalle con acción (de muy cerca a abierto) → personas (gesto, reacción, mirada) → lo que pasa, con aire → plano abierto de cierre.
  - Los ritmos nuevos se agregan al json con nombre, sin tocar código.

## Duración
- 15 s exactos (o 12 con `rafaga-12`).
- Un recap general puede durar un poco más (18–20 s), sin pasarse.

## Sonido
- **Sin texto ni música:** la música se pone en Instagram.
- Una cama continua de ambiente (`ambiente_candidatos.py`); las risas grupales con su propio sonido.
- **Sin audio** (`"audio": false`) si la persona lo prefiere: los clips quedan en volumen 0 y se pueden subir en CapCut.
- Si lleva canción, va en una pista aparte con los videos en silencio (`poner_cancion.py`).

## Contenido
- **La historia de cada persona es un recap de todo el momento con todos:** llegadas y abrazos → comida → risas → grupo.
- La persona aparece en ~1/3 de los planos (por ejemplo, abre con su llegada y cierra con su risa), y se ve a los demás invitados principales, no solo de fondo.
- **Orden cronológico** cuando cuenta una visita: desde el saludo hasta la reunión.
- **"Más planos de <persona>":** primero identifícala comparando su cara con un clip donde se sepa quién es, y lista en qué clips sale de verdad con la cara, no chiquita al fondo.
- **Si pide un momento que no existe,** dilo con la prueba: qué cámara cerró a qué hora y qué hay en su lugar.

## Entrega
- **"Guárdalo" sin poder exportar desde CapCut:** un render 1080×1920 sin color, con ffmpeg, en la carpeta de los clips. Avisa que la versión con color sale de CapCut.

## Cómo se arma
1. Ver el material: `hoja_contactos.py`, `tira_fina.py`, `analisis_clips.py` → `ver_analisis.py` (nitidez y movimiento por segundo).
2. `spec.json` (planos: clip, in, dur, sonido; o `"ritmo": "rafaga-12"`) → `verificar_cortes.py` (primer, medio y último cuadro de cada plano).
3. `historias.py` → `preview_historia.py` → por el chat.
4. Horizontal: `proyecto_clips.py "1020"` + `poner_cancion.py`. Vertical desde horizontal: `vertical_evento.py`.
5. Cambiar una toma dentro del mismo proyecto: `tomas_en_proyecto.py` (con `rutas.json` si los clips están fuera de la ruta que busca). Una "vN" aparte, solo si la pide.

## Historia de evento con cámara
**Qué es:** una historia vertical de un evento grabada con cámara (no con el celular), con planos cortos en cámara lenta suave. Es la receta de una muestra corta de un lugar (planos a 0,69x, sin texto ni música) llevada a un evento.

**Estado:** aprobada.

**Pedir al empezar:** la carpeta de la cámara (horizontales y verticales), quién es la persona protagonista y si ella pone su color y su música.

- **La persona protagonista sale en casi todos los planos.** La gente del evento va como parte de la fiesta (bailarines, luces LED, globos), no como protagonista. Una primera versión que abría con público y detalles se rechazó porque casi no se veía a la persona.
- **Verticales nativas antes que recortes.** Si hay tomas verticales de cámara, reemplazan a los horizontales recortados a 9:16. Recortado se queda solo lo que no tiene equivalente (por ejemplo, unas chispas).
  - Las verticales de cámara traen la marca de giro de 90° y van a escala 1.
  - Las que no traen la marca salen de lado: déjalas fuera y avísale.
- **Horizontales en filas de 3** (escala 1,0535, y ±0,6667), para variar. Como mucho, dos filas por historia.
- **Ritmo:** planos de 0,5–1,1 s a 0,69x, y el final en cámara lenta a 0,5x (1,3–1,8 s).
  - El aprobado quedó en 13,3 s y 12 planos.
  - Abre directo con la persona caminando entre la gente.
  - Junta dos momentos seguidos de una misma toma.
  - Cierra con 1,8 s.
- **Luz estroboscópica:** mide el parpadeo antes de poner una toma lenta. Un parpadeo de 5 veces por segundo se vuelve un flash cada 0,35 s en cámara lenta. El kit no trae herramienta para esto: Claude lo mide con un script corto en la carpeta de trabajo. Saca el brillo medio de cada cuadro con ffmpeg y marca los cuadros que caen más de un 25 % respecto a sus vecinos.
- **Sin color ni música al entregar,** si la persona pone los suyos: el sonido de la cámara en volumen 0 y los clips sin ajuste de color (`"sin_color": true` en el plan, o `sin_color_en_proyecto.py` en un proyecto ya armado). Ella pone su capa de ajuste y su canción en CapCut.
- **Cómo se arma:**
  - Ver el material con `hojas_rapidas.py`, que también dice la orientación de cada clip. Elegir el tramo más quieto de cada toma con `estabilidad.py`.
  - La base 9:16 sale de `vertical_evento.py` → `build_draft.py`: horizontales recortadas con `centro`, filas de 3 con `"tipo": "trio"` y cámara lenta con `velocidad`. Se mira con `preview_vertical.py`.
  - Lo que esa herramienta no hace lo agrega Claude con un script en la carpeta de trabajo: las verticales con marca de giro, la velocidad 0,69x en las filas y el volumen 0. Sigue el formato del proyecto de CapCut de [herramientas-y-capcut.md](../references/herramientas-y-capcut.md) y el patrón de `<EDICIONES>\modelos\escribir-dentro\`.
  - Si la persona ya la tocó en CapCut, los cambios van dentro de su proyecto, con respaldo.

## Historia de ponencia (una por ponente)
**Qué es:** una historia vertical de ~16 s con 3 frases de quien da la charla y sus tomas de más autoridad.

**Estado:** es el molde. La persona terminó a mano la primera y pide las de los demás ponentes "exactamente igual".

**Pedir al empezar:** los clips de la ponencia, quién es el ponente y si ya hay una historia de ponente terminada (el molde).

- **Estructura (~16 s de video):**
  - Apertura de 4 tomas de 0,3 s a 0,69x.
  - Frase 1 en sincronía (2,77 s a 1,0x; la voz empieza 0,1 s después del corte) + 2 tomas encima de 1,4 s.
  - Fila de 3 horizontales (1,6 s) + 1 toma (1,87 s) bajo la frase 2.
  - Frase 3 en sincronía (2,43 s) + lenta a 0,5x de 2,0 s + cierre lento de 1,4 s.
- **Frases "de autoridad":** 3 mensajes cortos y declarativos (2,5–4,5 s), cada uno terminado en final de oración (ver "Frases sueltas de un evento" en [reglas-base.md](../references/reglas-base.md)).
  - Se cortan en silencio real con un paso que hace Claude en la carpeta de trabajo. Primero saca los tiempos de cada palabra con Whisper (el modelo de `whisper_gpu.py`, con `word_timestamps=True`) y la energía del audio cada 20 ms.
  - El inicio va en el punto más silencioso justo antes de la primera palabra.
  - El final va cuando la cola cae a ~4 dB del piso de la sala, como mucho 0,45 s después de la última palabra.
  - Cada corte se comprueba transcribiéndolo solo (`transcribir_tramo.py`).
- **Tomas de autoridad:**
  - contrapicado con su pantalla o su nombre detrás;
  - la entrada con chispas, humo y luces;
  - de espaldas frente al auditorio lleno (el cierre);
  - el público grabándolo con el celular.
- **Audio:**
  - Cada frase va en su propio wav con la voz natural, limpieza suave y −10 LUFS con limitador (`<EDICIONES>\modelos\voces\voz_natural.py`).
  - En el molde, la persona dejó las voces con volumen 3,997 en el clip y su canción en un solo segmento a 1,253, sin keyframes. Como eso pasa de 0 dB, la vista previa baja todo 12 dB por igual para no saturar.
  - La canción la elige la persona. Si ya eligió una para la serie, va la misma en todos los ponentes.
- **Color:** lo pone la persona. Si lo pide, va cinematográfico y no muy saturado, en una capa de ajuste: saturación 0,72, resaltes que ruedan, negros +0,035, sombras frías y luces cálidas, y viñeta 0,049.
  - Si el material NO está en log, va la misma receta sin la conversión de log.
  - Revisa siempre con qué curva se grabó cada clip (en cámaras Sony, `CaptureGammaEquation` en el XML del clip).
- **Clips marcados verticales pero grabados horizontales** (salen de lado): rotación 90 en sentido horario (como `transpose=1` de ffmpeg) y escala 1,7778. Se recortan igual que un horizontal.
- **Cada ponente nuevo sale de la versión final de la persona, no de tu plan.** De su proyecto se copian la capa de ajuste, el volumen de las voces y la canción. Lo hace Claude con un script en la carpeta de trabajo, siguiendo el patrón de `<EDICIONES>\modelos\escribir-dentro\`.
