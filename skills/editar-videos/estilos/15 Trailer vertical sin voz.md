# 15 · Trailer vertical sin voz (promo de un evento)

**Qué es:** el trailer promocional de un evento antes de que pase: vertical, sin voz, con música épica y texto grande en mayúsculas al ritmo. Es distinto del trailer con voces (formato 07).

**Antes de armarlo, lee la [guía de trailers](../references/trailers.md):** estructuras por duración, recursos y revisión de contraste.

**Estado:** en prueba (la estructura salió de 6 versiones y 3 trailers de referencia analizados).

**Pedir al empezar:** el material del evento (de ediciones anteriores o de la preparación), la canción, los beneficios o textos, el logo y el póster.

## Formato
- 9:16, 30–37 s.
- Sin voz, salvo un "cold open" corto con la voz real de quien guía el evento.

## Ritmo
- 38–49 cortes por minuto, planos medianos de 0,5–0,8 s.
- Ráfagas de cortes de 0,13–0,4 s en los golpes.

## Estructura
1. **Gancho tranquilo** (3–8 s): pregunta o "imagina…", poco movimiento, música baja.
2. **Golpe + montaje rápido:** entra la música fuerte con una ráfaga de momentos del evento.
3. **Logo en el golpe,** sostenido.
4. **Un beneficio por plano:** el nombre de cada experiencia sobre su imagen.
5. **Frase de giro con caída a silencio** (~1 s).
6. **Póster o logo final** en el golpe, con fundido.

## Texto
- MAYÚSCULAS, tipografía condensada muy gruesa (Prohibition-Rough), blanca, centrada, mucho más grande que un subtítulo.
- **Una tarjeta por idea.** No acumular palabra por palabra ni repetir palabras entre tarjetas.
- Sí vale el **revelado en dos pasos** ("EMPIEZA" se queda y aparece "ADENTRO" abajo).

## Contenido
- **Mostrar la experiencia:** las dinámicas, los abrazos, el público. El anfitrión en 2–3 planos como máximo: el protagonista es lo que se vive.
- El logo grande: chico se pierde (en el aprobado subió a ~0,95–1,05).

## Música
- Épica de trailer con movimiento (tambores, metales), con licencia libre si va en pauta.
- **Pocos saltos y bien empalmados:** los cortes de la música se sienten mucho. Puntos de empalme medidos con `empalme_musica.py`, fase verificada (un error de 0,1 s se oye) y crossfade corto.
- **Si la persona corre el video sin la música, hay que volver a sincronizar los golpes.**

## Cómo se arma
- `spec.json` (los campos están en el docstring de `trailer.py`) → `trailer.py` → `cola_trailer.ps1 -Work <carpeta> -Nombre "<nombre>"` en Windows. En Mac, los mismos pasos uno por uno: `trailer.py <carpeta>/spec.json <carpeta>`, `borrar_proyectos.py "<nombre>"` si ya existía, `build_draft.py <carpeta>/plan.json "<nombre>"` y `validate_draft.py "<nombre>"`.
- Canción: `mapa_cancion.py`, `pulso_cancion.py`, `empalme_musica.py`, `golpes_musica.py`.

## Variante corta con palabras (unos 20 s)
- **Estructura:** gancho en frío con el clímax de la canción, 3–4 s de duda, caída con la primera palabra, una palabra por bloque, ráfaga, silencio con la frase final, golpe y logo.
- **Elige el tramo de la canción midiendo la energía, no solo el pulso.** La intro puede ir 10 dB por debajo del clímax y el trailer se siente flojo aunque los cortes estén a ritmo.
- **Cada palabra va sobre alguien haciendo eso, con la cara visible.** Así la palabra se entiende sin leerla dos veces.
- **Mira las caras ampliadas antes de usarlas.** En miniatura, alguien que llora puede parecer que sonríe, y cambia el mensaje.
- **El texto no tapa los ojos.** Reencuadra la toma o cambia la altura del texto.
