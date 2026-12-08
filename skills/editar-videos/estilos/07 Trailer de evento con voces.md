# 07 · Trailer de evento con voces (16:9 de cine)

**Qué es:** el recap de un evento de varios días como una película corta: la voz real del evento cuenta la idea y la imagen muestra el evento completo. ~1:30, horizontal.

**Antes de armarlo, lee la [guía de trailers](../references/trailers.md):** estructuras por duración, recursos y revisión de contraste.

**Pedir al empezar:** las carpetas del evento por día, las canciones, las frases o voces clave (o las busco yo en las transcripciones) y la duración. En un solo mensaje, con "cierra CapCut".

## El concepto
- Cada acto va de **contener a explotar:** se construye en calma (caras, respiración, voz) y se rompe en el pico (gritos, risa, un momento físico), cortado al pulso y con el sonido real del momento.
- Entre ráfagas, los planos se sostienen. El contraste de ritmo es lo que da la fuerza.
- Los días se separan con negro y una tarjeta de día.

## Look
- 1920×1080, 30 fps. **Barras de cine 2,39:1** encima de todo, durante todo el video.
- Color del formato plano por plano, más el efecto "Mejora HD" a 0,53.
- **Cortes secos, sin transiciones.** Negro de 1,4–1,8 s entre días.
- **Cámara lenta 0,5** en los planos emocionales (aplausos, reconocimientos, abrazos).
- Zoom o recorte (1,7–3) para sacar planos cerrados de tomas abiertas.

## Texto
Solo dos cosas en pantalla. Sin títulos ni frases inventadas.
- **Subtítulos de las voces:** Bebas Neue, size 10, escala 0,6, blancos, sombra suave, y −0,606 (justo encima de la barra), fundido de 0,5 s. Trozos de 2 a 6 palabras al ritmo de la voz.
- **Tarjetas "D Í A   n":** letras separadas, centradas, 2,4–2,5 s, sobre el negro y luego sobre el primer plano del día.

## Ritmo
- **Ráfagas de 3 planos de 7 cuadros** con un golpe de tambor en cada corte y otro en el aterrizaje.
- **Rebanadas de 5 cuadros** de caras distintas (un "timelapse" de muchas caras del mismo momento + un plano general sostenido).
- **Picos de 0,7–0,9 s** con su propio audio.
- **Planos de 1,1 s** en cámara lenta para el resto del día.
- **El último acto es el más lento** (planos de 1,4–3,9 s).
- Cortes por minuto del aprobado: apertura 58, día 1 88, día 2 110, día 3 23.

## Estructura del aprobado
| Tramo | Qué pasa |
|---|---|
| Apertura (0–11 s) | Una narración propia del cliente, dos ráfagas con tambores, los oradores bajo una frase fuerte |
| Día 1 (11–49 s) | Entrada al día → timelapse de caras → contener → el pico con su sonido → el resto del día en cámara lenta |
| Día 2 (49–74 s) | Plano aéreo → un momento en rebanadas con su sonido real → otro pico → cierre en cámara lenta |
| Día 3 (74–95 s) | Ritmo lento, una frase de testimonio, la frase final del anfitrión |
| Logo (94,5–97,8 s) | Logo sobre negro; la música termina con la imagen |

## Sonido, por capas
1. **Voces.** Si la frase viene de un material del propio cliente (narración, nota de voz), se usa el archivo original, no la grabación de sala. Las de sala, con la mejora local (`mejorar_voces.py`).
2. **Sonido real de cada pico:** gritos, agua, respiración.
3. **Música que cambia por tramo,** para variar el ánimo.
4. **Risers y golpes:** los risers **terminan en el pico** al que llevan. Los golpes de las ráfagas son tambores reales en tempo con los cortes (`rafaga_tambores.py buscar|armar`), la misma frase en las ráfagas. Nada sintetizado.

## Errores que ya costaron correcciones
- **"Logística" en pantalla:** nada de la cuenta "1, 2, 3" antes de un grito ni instrucciones del escenario. El sonido real tiene que ser celebración.
- Nada de silencio antes de un grito. Para un grito más largo, busca la **repetición real** en el mismo clip antes que estirar.
- **Cada día muestra el evento completo** (ponencias, aplausos, reconocimientos, dinámicas), no solo su momento fuerte.
- Del testimonio, solo la frase más fuerte.
- **El video no se alarga:** lo que entra se compensa recortando.
- Al insertar o quitar tiempo, los risers se mueven por su final (el pico), no por su inicio.
- **CapCut redondea al cuadro:** los tiempos se generan en la grilla de 30 fps, y el wav de una ráfaga empieza 1 cuadro antes del primer corte.

## Variante rápida sin voces, para vender una experiencia
- Unos 40 s, planos de ~0,6 s cortados en los golpes de la música: ráfaga de 5 s → negro con una frase → plano aéreo → subida → clímax → silencio → frase final. Las frases van en tarjetas negras, no sobre la imagen.
- **Que no parezca película de terror:** con música de trailer, las caras serias, las miradas fijas y el color oscuro y azulado dan miedo en vez de ganas de ir. Usa gente que sonríe o está en calma, y color claro y cálido.
- Abre y cierra con una sonrisa, dentro de la experiencia que se vende.

## Cómo se arma
1. Transcripciones de las voces del evento (`transcribir_clips.py`) y planos por acto. Para elegir planos de cientos de clips: `analisis_cortes.py` → `hoja_cortes.py` → decisiones → `aplicar_cortes.py` (el mejor momento de cada clip).
2. Una partitura por acto (planos, voces, música y golpes, como en el formato 08) y una maqueta del video completo antes de CapCut. El kit no trae el guion de armado del trailer original: tenía las frases y las tomas del cliente. Arma el `plan.json` con las herramientas y revisa con `vista_previa_capcut.py`.
3. `build_draft.py` con el lienzo del molde "Molde 16x9 cine" → `validate_draft.py` → mira cuadros.
