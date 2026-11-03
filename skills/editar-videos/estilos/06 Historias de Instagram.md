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
