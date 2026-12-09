# Guía de trailers

Se lee antes de cualquier trailer (formatos 07 y 15, y la apertura de un vlog). Sale de medir más de 20 trailers: plantillas de redes, cine, documentales de retos y videos de eventos.

## 1. La idea: contraste
Un trailer se siente de cine por la diferencia entre sus partes, no por ir rápido todo el tiempo.
- **Negro:** en los trailers de cine medidos, entre el 11 y el 25 % del tiempo. Los de eventos que se sienten resumen casi no tienen.
- **Duración de las tomas:** unas sostenidas (1–4 s) y otras en ráfaga (0,1–0,35 s). Si todas duran lo mismo, el ojo se acostumbra y nada sorprende.
- **Cortes:** en el cine, el tercer cuarto del trailer junta casi la mitad.
- **Volumen:** para que un golpe se sienta fuerte, lo de antes tiene que bajar. Uno o dos segundos entre 12 y 20 dB por debajo, o silencio total.

## 2. Estructuras
Los tiempos van al pulso de la canción. Una sola idea de principio a fin, y cada cosa se dice una vez.

**15 s, tic-tic-sostener**
1. El primer cuadro ya trae el título: es la miniatura.
2. Tres veces: 2 tomas de 0,1–0,2 s + 1 de ~1 s en el golpe → negro de ~1,2 s con 1–3 palabras.
3. 5 tomas de 0,2 s → golpe con la mejor toma, sostenida ~1,8 s.
4. Toma en calma con el título encima.

**20–30 s, vertical**
1. 0–3: la toma más fuerte, o negro de 0,8 s con riser y caída.
2. 3–9: calma, tomas de 1–2 s y tarjetas; la música baja de verdad.
3. 9–10: parpadeo de 2 pulsos → caída con quemado.
4. 10–18: bloques de 3 tomas de ~0,9 s que terminan en 4 tomas de 0,2 s.
5. 18–20: negro con un grave que cae, o silencio con una sola persona.
6. 20–25: golpe, título sobre imagen viva y fecha.

**45–60 s, horizontal**
1. 0–12: tarjeta negra ↔ una toma, ~1,1 s cada una, música muy baja.
2. 12: caída con quemado; tomas de 1,2 s.
3. 20–26: 3 tomas rápidas y un negro largo con un retumbo que sube.
4. 26–40: lo más épico; generales de 2,4 s y ráfagas de 0,35 s.
5. 40–44: el pico se corta a negro y silencio.
6. Golpe y tarjeta de póster (título, fecha, lugar).
7. Opcional: una última toma corta después del título.

## 3. Recursos
Los que dicen ⚙ los hace `recursos_trailer.py` sobre un mp4. De 3 a 5 por trailer: todos juntos parecen plantilla.

| Recurso | Receta | Cuándo |
|---|---|---|
| ⚙ Parpadeo | casi negro 3 cuadros, imagen 3 cuadros, máximo 3 pulsos | justo antes de cambiar de sección |
| ⚙ Pestañeo | un solo negro de 4 cuadros en la misma toma | un golpe suelto |
| ⚙ Quemado | blanco → naranja → imagen en 0,33 s | en la caída de la música |
| ⚙ Tarjeta de dos pesos | línea chica muy espaciada + palabra gruesa, encendidas por una luz que pasa | 1,1–1,4 s, 1–3 palabras |
| ⚙ Misma toma, otro tratamiento | blanco y negro, negativo, posterizado, contornos; ~0,1 s cada uno | una toma heroica, uno por golpe |
| ⚙ Radial con colores separados | 0,2 s al entrar la toma | ráfagas |
| Negro con grave | 1–5 s de negro, un grave al entrar y un riser que termina en la toma siguiente | una vez, antes de lo más grande |
| Silencio total | 1–3 s | una vez, antes del título |
| Doble exposición | 4 imágenes encimadas que cambian cada 0,1–0,2 s | arranque |
| Palabra ↔ toma | una palabra por tarjeta, alternada con tomas de 0,4 s | la frase central |
| La persona sola | una sola persona en un lugar enorme, ~4 s | antes del cierre |

**Límite de seguridad: nunca más de 3 destellos en un mismo segundo** (parpadeo, pestañeo, quemado y negativo cuentan). Más que eso puede provocar crisis en personas fotosensibles. La herramienta avisa.

## 4. Sonido
- **El contraste sale de la forma propia de la canción, no de saltar entre partes.** Pasar del clímax a la calma y volver se oye como un error. Busca una canción que ya traiga fuerza, respiro, caída y final, déjala correr y acomoda las tomas. Si hay que acortarla, un solo empalme entre partes con las mismas notas, bajo un golpe.
- **La música se arma antes que la imagen:** una parte baja, una que sube y una que estalla. Si se pone al final, los golpes caen donde no hay nada.
- **Cada tarjeta suena:** un riser antes y un golpe cuando aparece el texto. Sin sonido, la tarjeta se siente como una pausa.
- **Sembrar un sonido:** primero se oye sobre negro y un compás después se ve. Eso crea curiosidad.
- **Percusión con sonidos reales del evento** (pasos, agua, palmas, respiración): nadie más los tiene.

## 5. Imagen y tono
- Alternar grande (dron, lugar) y cerca (una cara).
- Grupos de 2–3 tomas que cuentan algo sin resolverlo.
- **Si el trailer vende una experiencia, color claro y gente feliz o en calma.** Música épica con caras serias y azul oscuro se lee como película de terror.
- Nada de textos de relleno de plantilla: van la fecha, el lugar y la promesa reales.
- **Los textos salen del lenguaje que el cliente ya usa** (lo que publicó del evento, su nombre y su lema), no de frases genéricas inventadas: el cliente reconoce su mensaje y lo aprueba más rápido.
- **Frases de 2–3 palabras por línea, reveladas en dos pasos, y que la música termine la frase:** la última palabra cae en la caída y la pregunta final la responde el logo. Una palabra suelta por corte ("EN", "UN", "LA") gasta planos enteros en relleno.
- **El golpe de la acción va limpio:** la frase entra en el plano siguiente.
- **B-roll de bancos (Pinterest u otros) para las ideas abstractas:** ciudad y ruido para el problema, siluetas de energía o personas de luz para la consciencia, mezclado con el material real y cada uno una sola vez. Antes de usarlo, mirar cuadros grandes y recortar marcas de agua y barras negras.
- **Texto y B-roll se turnan:** la frase avanza palabra por palabra con los cortes y entre frase y frase queda un hueco de B-roll sin texto, en ráfaga, con acercamientos bruscos. El hueco deja respirar al texto y es donde el ritmo juega.
- **La altura del texto se mide toma por toma:** si una cabeza toca el texto, un acercamiento leve hacia arriba (1,2–1,3) baja a la persona sin que parezca recorte.

## 6. Revisión antes de entregar
`python desglosar_trailer.py <mp4> <carpeta>` mide cortes, negros y volumen.
- [ ] ¿Hay al menos un negro o silencio de 1 s antes de lo más grande?
- [ ] ¿La caída está 12 dB o más por encima de lo anterior?
- [ ] ¿Hay tomas de más de 1 s y ráfagas de menos de 0,3 s?
- [ ] ¿El primer cuadro funciona como miniatura?
- [ ] ¿Nunca hay más de 3 destellos en un segundo?
- [ ] ¿Se entiende una sola idea sin sonido?
