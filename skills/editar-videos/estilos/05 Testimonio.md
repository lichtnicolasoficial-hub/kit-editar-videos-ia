# 05 · Testimonio

**Qué es:** una persona cuenta su experiencia a cámara, con una sola cámara, para la pauta y las redes de una marca o un evento.

**Pedir al empezar:** el clip, el póster de cierre y la música.

## Formato
- 3:4, una cámara, escala 1,38 (lienzo del proyecto molde "1011").
- **Zoom fijo:** sin acercamientos (`zoom_fijo`).
- Sin cortes exagerados (pausas de máximo 0,9 s, `pausa_max`).

## Subtítulos
- Minúsculas, sin puntuación.
- Escala 1,207, y 0,063.
- Blancos, sombra suave, sin efectos.

## Sonido
- Música desde el segundo 0 (`musica_modo` "inicio"), debajo de la voz.
- La voz manda; cortes en silencio real.

## Cierre
- El póster con "Desvanecimiento granulado de entrada" + un impacto de sonido ("Cinematic Impact").

## Recurso puntual
- Un momento en blanco y negro con el efecto "Radio FM", **solo para un chiste.**

## Testimonios dentro de otros videos (resúmenes, trailers, video web)
- Los testimonios **verticales del celular** van **solo en audio** sobre tomas del evento: en imagen no encajan con un video horizontal.
- Del testimonio, **solo la frase más fuerte.**
- Evita frases sobre dinero, precios, otros programas o mentores.

## Cómo se arma
- `config.json` con `zoom_fijo`, `pausa_max` 0.9, `lienzo_de` "1011", `escala_base` 1.38, `estilo_subs` {"escala": 1.207, "y": 0.063, "minusculas": true, "sin_puntuacion": true}, `musica_modo` "inicio" y `cierre` con el póster. Modelo: `<EDICIONES>\modelos\configs\05 testimonio.json`.
- Transcribir → `plan_edit.py` → vista previa → `build_draft.py` → `validate_draft.py`.
