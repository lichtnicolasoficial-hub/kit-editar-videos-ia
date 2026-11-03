# 13 · Clip para carrusel (el momento de una persona)

**Qué es:** un clip de ~10 s del momento de una persona en un evento (un reconocimiento, una placa, un abrazo) para que ella lo suba en un carrusel, más algunas tomas extra suyas.

**Estado:** en prueba.

**Pedir al empezar:** quién es la persona (y cómo se ve ese día), el clip y los segundos del momento, de dónde sale la voz (consola o sala) y si va en 16:9 o 4:5.

## Formato
- 16:9 (o 4:5 para el carrusel), ~10 s, unos 6 planos.

## Voz
- **La voz de quien la presenta desde el audio de la consola,** no la de la sala: se entiende mucho mejor. Nivelada a −16 LUFS, en una pista aparte.
- La frase completa del reconocimiento + los aplausos.

## Los momentos de ella
- Escuchando en su silla → la reacción al oír su nombre → camina a la tarima → recibe el reconocimiento → en la tarima.
- **Asegúrate de que es ella:** compara su cara y su ropa con un clip donde se sepa quién es. En el evento suele haber varios premiados parecidos.

## Reglas
- **Que se vea:** ella de cerca, con la cara.
- Nada movido en lo sostenido (los abrazos suelen estar movidos: mide con `estabilidad.py`).

## Cómo se arma
- Misma técnica que una historia con canción: video en silencio y la voz en una pista aparte (`poner_cancion.py`).
- Pasos, con CapCut cerrado y desde `<EDICIONES>\herramientas`: (1) la voz nivelada de la consola en un wav; (2) `proyecto_clips.py "1020" "<nombre>" <lista.json>` con los 6 planos; (3) `poner_cancion.py "<nombre>" <voz.wav> 0 --silenciar` para la voz en su pista y los videos en silencio; (4) `validate_draft.py "<nombre>"`.
- Para sumar tomas extra al final de un proyecto suyo: primero una copia con `copiar_proyecto.py` (el original no se toca) y después `agregar_cortes.py` sobre la copia.
