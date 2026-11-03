# 11 · Video web de servicios ("impacto")

**Qué es:** un video de ~2:30 para la página web de una persona (no para redes) que demuestra lo que hace: eventos, mentorías, conferencias. Su oratoria, con frases suyas de eventos reales, sobre imágenes de esos eventos.

**Estado:** en prueba (la maqueta y las tomas se aprobaron; la música quedó por cerrar).

**Pedir al empezar:** para qué es (qué servicios muestra), las frases o voces elegidas (o las busco en las transcripciones), el material y la música (cine → emocional → adrenalina).

## Estructura (5 actos)
1. **Gancho:** la promesa más fuerte de la persona, dicha por ella.
2. **La trampa:** el problema de su público.
3. **El giro:** la idea central de su trabajo.
4. **El proceso:** cómo se vive (las dinámicas).
5. **Impacto en las personas:** 2–3 testimonios cortos, **solo la voz** sobre imagen del evento.
- **Cierre:** su invitación o su misión, dicha por ella.

## Imagen
- **Cambios de plano dinámicos:** media de ~2 s, con empuje o apertura del 9 %.
- **Autoridad por encima de lágrimas:** en la ronda a mano, la persona quitó casi todas las reacciones de llanto o vulnerabilidad y pidió **gente aplaudiendo, el salón de pie y planos suyos.** Un video de servicios vende confianza.
- **Arranque:** recorrido rápido de tomas + un plano de la persona con mucha autoridad.
- Reacciones de cerca que conecten con cada frase.

## Transiciones y énfasis
- **Flash en negativo de 2 cuadros** en los cambios fuertes.
- **Ráfagas de 5 tomas de 0,2 s** de todos los eventos antes de los actos 2, 3 y 5. El paso del 3 al 4 queda suave, sin ráfaga.
- **Acercamiento de +12 %** en las palabras clave.

## Sonido
- **Voces limpias** con la mejora local (`mejorar_voces.py`), nunca Adobe Podcast al 100 %.
- **Efectos reales** en los huecos, **nunca sobre una palabra.** El corte de acto va 0,3 s antes de la frase.
- Menos es más: la persona quitó el logo final, el pop y el impacto del cierre.
- **Música:** cine → emocional → adrenalina, una canción por tramo, en los cambios de acto.

## Cómo se arma
- Partitura (actos, frases, tomas, música) y maqueta del video completo antes de CapCut, como en el formato 08.
- El kit no trae los guiones del video original (eran de un cliente). Ráfagas y flashes en negativo como clips cortos en el plan; la música por tramos con keyframes (`volumen_kf.py`); las voces con `modelos\voces\`.
- Cuando la persona ordena el proyecto a mano: lee su versión antes de tocarlo y escribe dentro con respaldo.
