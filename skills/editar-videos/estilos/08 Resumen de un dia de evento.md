# 08 · Resumen de un día de evento (16:9 de cine, ~1:30)

**Qué es:** el resumen de UN día de un evento, con el look y la voz del trailer (formato 07) pero con su propia estructura: gancho rápido, energía, emoción y una declaración con repaso al final.

**Pedir al empezar:** la carpeta del día, una canción épica y una canción emotiva (la del evento, si tiene), la frase central del día y si se usa IA (con su costo).

## Look (igual que el trailer)
- Barras de cine 2,39, color del formato, Bebas Neue y la voz real del evento.
- Subtítulos Bebas en trozos. Las palabras de la declaración van grandes (escala 1,0), en seco, una por palabra dicha.

## Estructura del aprobado (~90 planos, mediana 0,98 s, 60 cortes por minuto)
| Tiempo | Acto | Imagen | Sonido | Cortes/min |
|---|---|---|---|---|
| 0–4 | Gancho | 8 planos de 0,4 s con los picos del día | La canción épica desde su golpe más fuerte + gritos reales | 120 |
| 4–10 | Llegada | Puerta y abrazo → salón vacío a lleno → "D Í A   1" en la entrada fuerte | Intro de la canción; risers que terminan en la entrada; una frase sobre el título | 39 |
| 10–22 | Ponencias y energía | Los oradores de cerca; juegos, risas, fiesta | Solo música | 76 |
| 22–30 | Contener | Un momento íntimo, caras de cerca | La canción baja con fundido de 1,5 s, un golpe, dos frases casi en silencio | 47 |
| 30–40 | Alegría → gritos | Celebración y risas; los gritos con su sonido | Entra la canción emotiva con fundido de 3 s; los gritos caen en un hueco | 39 |
| 40–50 | Celebrar | El salón de pie aplaudiendo, abrazos en cámara lenta 0,5 | El coro | 44 |
| 50–63 | Reconocer | Premiados sorprendidos, placas, el salón saltando | Instrumental bajo una frase del anfitrión | 42 |
| 63–74 | Transformar | El momento más físico del día | Testimonio de una frase | 37 |
| 74–83 | Declaración + **repaso** | **21 clips de 8–10 cuadros del día entero, una palabra por corte** | La voz colectiva real muy arriba y las palabras grandes | 159 |
| 83–90 | Cierre | El equipo, el logo | Final de la canción, un golpe en el logo | 33 |

La forma: **gancho rápido → llegada → energía → contener → explotar → celebrar → reconocer → transformar → declaración con repaso → cierre.** Lo rápido son el gancho y el repaso, que retienen hasta el final; el resto respira.

## Día de "puro hablar" (mastermind, conversatorio)
- Se arma en frases: planteamiento del anfitrión → respuesta de un asistente, aunque sea de otro momento del día.
- La frase fuerte lleva **palabras grandes** en Bebas en lugar de subtítulo.
- Negativo e impacto en las palabras clave, acercamiento lento a la cara en las frases fuertes, cámara lenta 0,5 en quien escucha.
- **La palabra final suena sola:** la música casi en silencio debajo, y el golpe entra cuando la palabra termina, no encima.
- **Ejemplos visuales de lo que se dice** con tomas de otro día. Pocos: saturar cansa.

## Gancho y transiciones
- **Gancho fuerte:** golpe seco en el cuadro 0 (sin silencio inicial), ráfaga de 6 tomas al pulso, después quien habla en sincronía. Una pregunta en palabras grandes va a escala 1,7 abajo (y −0,48): en el centro tapa los ojos.
- **Entre partes van transiciones,** porque solo tomas del momento no transmiten nada:
  - Ráfaga de todo el evento: 7 tomas de ~0,2 s que no repitan otros videos.
  - Destello a blanco: la toma se quema a blanco, 3 cuadros blancos, sale en otra toma de encuadre parecido, con un woosh que corta seco.
  - Flash en negativo de 2 cuadros en el golpe.
  - Un movimiento de cámara con IA (formato 14 / [ia-en-videos.md](../references/ia-en-videos.md)), solo con su sí.
- **Para hacerles espacio, recorta frases** antes que alargar el video. Tope: 1:30.

## Tomas
Todas las reglas de "Material de evento" de [reglas-base.md](../references/reglas-base.md), y además:
- **Nada que repita el video anterior del mismo evento,** cruzado por segundo exacto con su mapa.
- **Más ponencias:** los oradores de cerca, gesticulando. Sin nombres en pantalla.
- No van planos generales de gente acostada en el piso (se ven amontonados): los momentos así van en primeros planos.
- Solo el día del evento: nada de la noche anterior (montaje, banners).

## Voces
- Frases potentes de la conferencia (mejor el audio de la consola que el de la sala) o del propio material. Del testimonio, una sola frase.
- **Cada frase termina en un final de oración.**
- **Voces claras:** mide la claridad antes de proponer (probabilidad media por palabra de Whisper y voz sobre ruido). Una frase con 83 % y 13 dB no se entiende.
- **Quién habla:** si hay dudas entre dos oradores, compáralo con una referencia de cada uno (`modelos\voces\quien_habla.py`).

## Música y sonido
- Una canción épica para el arranque y la energía, y la emotiva para la emoción, **de corrido hasta el final.**
- **Fundidos, no cortes secos:** la épica sale en 1,5 s, la emotiva entra en 3 s. Entre canciones, cruces de 3–3,5 s, con una canción puente si hace falta.
- **La épica tiene que ser cinematográfica:** las suaves no generan emoción.
- **Igualar la sonoridad** al cruzar canciones.
- **La letra se cruza con las frases:** transcribe la canción para saber qué canta en cada segundo (en inglés, Whisper con `language="en"`). Las paradas propias de la canción sirven de silencio para una frase sola.
- **Al insertar tiempo, en compases enteros,** para que lo que sigue caiga en su lugar.
- **Sonidos de cine reales:** un golpe entre partes, risers que terminan en la entrada, un woosh en las transiciones. Si la persona pone sus propios risers, mira antes.
- **Sin vacíos:** la mezcla se mide cada 0,5 s; ningún tramo baja de unos −23 dB salvo el final.

## Flujo que funcionó
1. **Partitura de planos y música antes de CapCut:** todas las canciones elegidas con la persona y mapeadas (secciones, golpes, subidas, letra con su segundo); cada acto sobre una sección de la canción; los cruces escritos. Sin partitura, la música se rehizo cinco veces dentro de CapCut y cada cambio movió tomas.
2. El primer bloque en vista previa para fijar el impacto del inicio.
3. **Maqueta del video completo** en 1080p (~13 Mbps, con el color aproximado) y con audio Opus. Una maqueta en baja calidad se ve mal y no deja juzgar.
4. Construir en CapCut cuando lo pide. **Desde ahí su proyecto es el original:** cambios dentro, con respaldo.
5. Rondas: tomas con `tomas_en_proyecto.py`; voces y textos con un script `aplicar_vN.py`; siempre `validate_draft.py` y la comparación con el respaldo.
6. Propuestas de tomas en tableros por código (la persona responde "todas menos la 13"); audiciones de voz numeradas.
7. Antes de cada ronda, mira qué cambió la persona en CapCut. Sus negros son lugares para algo nuevo.

## Cómo se arma
- El kit no trae los guiones de armado de los resúmenes originales: tenían las frases y las tomas de los clientes. La maqueta se arma con un `plan.json` (el formato de `build_draft.py`) y se mira con `vista_previa_capcut.py` sobre una copia, antes de construir.
- Modelos en `<EDICIONES>\modelos\evento\`: `revision_tomas.py` (3 cuadros por toma con movimiento, nitidez y luz), `catalogo_tomas.py` (hoja de planos numerados para que la persona elija por código) y `tablero_plan.py` (el plan en una hoja). Cópialos a la carpeta de trabajo y cambia NOMBRE y rutas.
- Cortes de voz con la energía real: la regla está en reglas-base ("Frases sueltas de un evento").
- Voz natural: `modelos\voces\voz_natural.py` (ver "Sonido y música" en reglas-base).
- Volumen de la música con keyframes: `volumen_kf.py`; dentro de un proyecto, `modelos\musica\musica_keyframes.py`.
- Trampas técnicas: CapCut va en la grilla de 30 fps y los bordes se igualan en µs exactos; las pistas de texto se buscan por contenido, no por posición; algunos clips no decodifican con CUDA (reintenta sin hwaccel); las fotos HEIC del celular se pasan a JPG.
