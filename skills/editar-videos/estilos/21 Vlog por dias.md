# 21 · Vlog por días (YouTube largo)

**Qué es:** el vlog largo de YouTube de una persona, contado por días. Cada capítulo es un fin de semana o una semana, con sonido directo, charlas de corrido, tarjetas de día, despedida a cámara y un recap final que anuncia el próximo capítulo.

**Estado:** aprobado. El aprobado dura 21:34 y salió en 15 rondas dentro del mismo proyecto, con ediciones a mano de la persona entre una y otra.

**Diferencia con el [12](12%20YouTube%20largo.md):** el 12 es una sola toma hablando a cámara, con subtítulos y capítulos. Este cuenta la vida de varios días, va sin subtítulos y en él manda la voz de la persona en lo que vive.

**Referencias:** un vlog de vida y negocios contado por días, donde manda la voz de quien lo protagoniza, y un mini film de 2–3 min del mismo creador, por las transiciones de música y los efectos. Si la persona trae sus propios vlogs de referencia, mídelos con `analizar_trailer.py` (cortes, largo de cada plano y volumen por segundo).

**Pedir al empezar:** el material por día (cámara, verticales, celular y la despedida), el plan del capítulo si ya lo tiene, qué días son "Día 1" y "Día 2" para ella, la canción del tráiler y las de cada bloque (libres y sin crédito, porque va a YouTube), qué se anuncia al final (el destino o el tema del próximo capítulo), si el material está en log y si ya instaló Gyroflow.

## Antes de grabar: el plan del capítulo
Casi todo lo que hace bueno un vlog se decide antes de grabar. Si no hay plan, arma uno corto con la persona (`plan.md` en la carpeta del capítulo):
- **Premisa en una frase:** qué semana o qué proyecto, dónde y qué está en juego. Cada capítulo tiene una meta, al menos un tropiezo real y un resultado con números cerca del final.
- **Gancho** (30–90 s, antes de saludar). Tiene tres variantes:
  - vida y lugar: una o dos frases de la tesis sobre lo mejor de la semana;
  - tráiler de frases: 6–8 frases en orden de historia (tesis → lo que está en juego → emoción → recompensa);
  - pregunta y promesa: una pregunta polémica, con una palabra gigante encima y una cifra en grande.
- **Promesa y pieza premio:** lo que se anuncia en la bienvenida ("después les muestro la casa") y se paga al final.
- **Tomas para quien graba:**
  - la bienvenida en trípode;
  - actualizaciones a cámara en mano, diciendo la hora;
  - detalles de 1–2 s (comida, manos, pantallas, objetos);
  - seguirla de espaldas al entrar a los lugares;
  - un plano aéreo de cada lugar, si hay dron;
  - las conversaciones a dos cámaras;
  - la despedida a cámara.
- **Título:** de vida concreta (edad, identidad o logro), no de tesis abstracta: rinde más.

## Formato
- **Lienzo:** 16:9, 1920×1080 a 30 fps (molde "1020"). Dura 20–50 min.
- **Material:** cámara en 4K, en log y en perfil normal (Rec709); verticales de cámara y de celular; y la despedida, que se graba aparte al final.
- **La hora de la cámara:** compárala con un clip del celular antes de ordenar por días. Si la cámara tiene mal la hora, los días quedan mezclados.

## Estructura (la del aprobado)
1. **Tráiler de ~45 s.**
   - Frases de la persona durante la semana sobre una canción con fuerza, con su voz.
   - Subida, respiro en negro y drop con los picos (brazos abiertos, público saltando, luces, abrazos).
   - Un plano cada 2 golpes.
   - Cierra con una tarjeta con el nombre de la persona, de golpe.
2. **Apertura especial sin título:** el momento más fuerte de la semana, con la voz de la persona guiando.
3. **Cuerpo por momentos y días.**
   - Tarjetas animadas DÍA 1 y DÍA 2 (los días centrales) y el día tranquilo con su nombre ("LUNES"). El boom de la tarjeta cae en el drop de la canción.
   - **Corte–frase–golpe antes de cada tarjeta:** la música se corta en seco en un corte de plano, queda la frase clave sola y la canción de la ráfaga entra seca en el corte siguiente.
   - **Puentes de 5–8 s al pulso** (9–13 golpes) entre días y momentos: planos de 1–2 golpes con la persona caminando o seguida de espaldas, con amigos y equipo, espacios y detalles. Las verticales van en fila de 3 dentro del 16:9.
4. **Conversaciones de relleno:** solo ideas completas. Una idea a medias se siente como un error de edición.
5. **Charla en tarima** (si la hubo): es el único lugar donde se aceptan cambios de plano mientras se habla.
6. **Despedida a cámara**, al final. Ahí, y solo ahí, se dice dónde están o adónde van.
7. **Recap final en cuadros rápidos.**
   - Entra en el drop de la canción del tráiler, con un boom.
   - 32 tomas de una corchea cada una (0,257 s a 116,69 BPM en el aprobado), en el orden del vlog.
   - Cierra con la persona en un gesto grande (brazos abiertos), sosteniendo los últimos golpes.
   - Encima van "PRÓXIMAMENTE" y el destino del próximo capítulo. Si es un viaje, la bandera del país en video real, a pantalla completa y al 40 % de opacidad, con el nombre del país en sus colores, en los últimos ~5 s.

## Imagen y ritmo
- **Escenas largas en una toma, todo al 100 %.**
  - Nada de saltos de zoom, porque los cambios de tamaño quitan la atención.
  - Nada de tomas de apoyo que corten una charla: en el aprobado se borraron 25 de 39. La excepción es la charla en tarima.
- **Cambio de conversación:** corte J de 0,4 s (la voz entra antes que la imagen), con un fundido corto.
- **Nunca se parte a alguien a mitad de palabra.** Si la misma persona habla en dos tramos, van de corrido.
- **Tarjetas de día:**
  - Montserrat Bold a ~74 % del ancho, con una letra por pulso de la canción y un pulso de aire antes del número.
  - Dentro de las letras, el fondo en negativo, siempre más claro que el fondo.
  - De fondo, planos de ese día cada 2 cuadros, oscurecidos.
  - En la última letra van el BOOM y 2 cuadros de negativo a pantalla completa.
  - Los golpes y el boom, en una pista de efectos.
- **Todo estabilizado con Gyroflow,** porque el "Estabilizar" de CapCut se ve raro en estas tomas. Gyroflow es gratis, no viene en el kit y la persona lo instala desde gyroflow.xyz. Funciona con las cámaras que guardan los datos del giroscopio en el archivo.
  - Se estabiliza solo el tramo que se usa, ±1 s, porque el clip entero tarda unas 4 veces más en renderizar. La salida va en H.265 a ~120 Mbps.
  - Si el material es de 10 bits 4:2:2, la salida de Gyroflow lleva el formato de píxel P010LE. Si no, el render falla con "Pixel format YUV422P10LE is not supported".
  - Después se cambia el archivo de la toma dentro del proyecto (modelo `<EDICIONES>\modelos\escribir-dentro\poner_ia.py`). El inicio exacto del tramo se mide con el audio, para que la voz no se corra.
  - Los clips que tienen mal la marca de giro (salen de lado) no se estabilizan, porque Gyroflow los saca girados. La persona los gira a mano en CapCut.
- **Color:**
  - El LUT de log va SOLO sobre el material en log, en una capa de ajuste.
  - Lo grabado en perfil normal (Rec709) va sin esa capa, porque se satura.
  - Si la persona agrega sus propias capas de ajuste, no se tocan.
- **Lo que va encima** (un destello, la bandera) va en una pista de video DESPUÉS de las capas de ajuste, para que el LUT no lo tiña. Los textos van encima de todo.
- **Pocos efectos:** uno en una entrada grande como mucho. La persona quitó la silueta y dos frases sobreimpresas.

## Texto
- **Sin subtítulos ni etiquetas de escena.** En el aprobado se quitaron las etiquetas ("casa del bosque", "montaje") y el texto "Vlog #N".
- **Montserrat:**
  - Light para los lugares y los títulos ("Ciudad, País"; "PRÓXIMAMENTE" a ×1,9 y en y +0,07).
  - Bold para las tarjetas y el destino.
- **El destino del próximo capítulo:**
  - Montserrat Bold 14,8, en y −0,203.
  - Cada sílaba con un color de la bandera.
  - Sombra y borde negro fino (0,04, alfa 0,55).
  - De 4 letras que se probaron, ganó Montserrat Bold (no Druk Wide ni Bebas).

## Sonido
- **Voz:**
  - Cada pieza va en su propio wav, nivelada a −16 LUFS con limitador. Para la limpieza, la cadena de `<EDICIONES>\modelos\voces\voz_natural.py`, con su objetivo cambiado a −16.
  - Cada wav lleva un nombre nuevo por ronda (`r<N>_<clip>_<desde>_<hasta>.wav`), para que CapCut no use su caché vieja.
  - Si la pieza continúa una charla que ya está, se UNE a ella en un solo wav. Así no hay saltos de volumen ni palabras cortadas.
  - Si la persona sube a mano una voz floja, se respeta.
  - **Audio de sala saturado:** esa voz sale, y en su lugar entra una canción con el drop en un golpe visual.
- **Música libre y sin crédito, porque va a YouTube** (Mixkit, por ejemplo, tiene reggaetón, trap y EDM/house).
  - Dinámica, no melancólica. Va reggaetón o trap en los traslados y en la casa, electrónica con golpe en el tráiler y antes de cada día, y house suave en el día tranquilo. Un piano de fondo todo el tiempo convierte el vlog en un recuerdo triste.
  - Una canción por bloque (tráiler, apertura, puentes, recap), cada una en UN segmento con keyframes de volumen (`volumen_kf.py`; dentro de su proyecto, `musica_en_proyecto.py` o el modelo `modelos\musica\musica_keyframes.py`).
  - Cada canción se nivela a −12 LUFS con limitador, en una copia: los archivos vienen de −10 a −16 LUFS y los saltos se notan.
  - El pulso se mide con `pulso_cancion.py`. Con reggaetón puede confundirse con el dembow: comprueba a oído que los cortes caigan en el golpe.
- **Tres niveles de música:**
  - a tope en los montajes;
  - ≈ −24 LUFS, unos 8 dB bajo la voz, cuando habla caminando (en el aprobado, −28 se oía demasiado bajo);
  - fuera del todo en la frase clave.
- **Camas bajo las caminatas habladas:**
  - Es la MISMA canción que golpea después, en su segundo exacto, así todo se siente de una pieza.
  - Va sin la voz cantada. Si la canción tiene letra, Claude la separa con un script en la carpeta de trabajo (una librería de separación de voces, como Demucs, que hay que instalar aparte).
  - Se va en la frase clave, y la canción de la ráfaga entra seca, sin fundido.
  - Debajo de las charlas quietas no va música.
- **Efectos:** grabaciones reales, y cada efecto visual con su sonido (un boom en el drop del recap, un flash de cámara en el destello).

## Lo que pidió el aprobado
- **"Día 1" es el primer día central**, no el primero que se grabó: los días se cuentan como la persona los vive. La apertura especial va sin título.
- **Un tráiler potente al inicio,** con la canción que eligió la persona y con su voz.
- **Todo estabilizado.**
- **El lugar se dice solo en la despedida.** Decirlo antes le quita fuerza al cierre.
- **El material en perfil normal va sin color.**
- **Sin tomas de apoyo dentro de las charlas y sin zoom alterno.**
- **Camas más altas:** la persona las subió unos 4,5 dB.
- **"El corte tan brusco cuando habla" una invitada:** se dejó de corrido.
- **El avance del próximo no lleva tomas de otro lugar:** "no tiene nada que ver con lo que se viene". Va un recap del vlog con PRÓXIMAMENTE y el destino.
- **Menos efectos:** cuando algo ya funciona, "revisa y déjalo como está".
- **El destino, grande y llamativo:** la bandera "en grande y con menos opacidad" y "una fuente más llamativa, cada sílaba con un color de la bandera".
- **La persona es la protagonista:** los invitados no le quitan el lugar.

## Cómo se arma
1. **Inventario.**
   - `hojas_rapidas.py` da la duración, la orientación y los fps de cada clip, con hojas de cuadros.
   - `transcribir_clips.py` transcribe todos los clips, en la tarjeta de video si hay una. Se puede cortar y retomar.
   - Claude escribe el inventario por historia: frases a cámara, momentos por clip y segundo, y qué falta grabar.
2. **Primera versión.**
   - Se crea un proyecto 16:9 nuevo con `proyecto_clips.py "1020" "<nombre>" <lista.json>`.
   - Lo propio del formato (tráiler, apertura, puentes, tarjetas, escenas con su voz en wav y recap) lo escribe Claude en un script de la carpeta de trabajo. Sigue esta receta, el formato del proyecto de CapCut de [herramientas-y-capcut.md](../references/herramientas-y-capcut.md) y el patrón de `<EDICIONES>\modelos\escribir-dentro\`.
   - Las tarjetas de día también las renderiza Claude (pillow + ffmpeg), sobre el pulso exacto de su canción.
   - Primero en prueba, sin escribir.
3. **Rondas, siempre DENTRO de su proyecto,** con un script por ronda.
   - Antes de escribir, mira qué cambió la persona (`aprender_cambios.py` o `volcar_proyecto.py`). Compara el proyecto con lo último que escribiste, con una tolerancia de 30 ms, porque CapCut redondea los tiempos al volver a guardar. Si no coincide, ella lo editó, y su versión es la base.
   - Para meter tiempo, inserta del final hacia el principio y corre lo que sigue en todas las pistas (ripple). Si no, cada inserción mueve el lugar de la siguiente.
   - Primero la prueba. Después escribe con `copiar_proyecto.actualizar` (respaldo completo) y guarda lo escrito, para compararlo en la ronda siguiente.
4. **Gyroflow** para las tomas nuevas de cada ronda, y cambio del archivo dentro del proyecto.
5. **Comprobar.**
   - `validate_draft.py`.
   - `estabilidad.py` en cada plano sostenido.
   - La vista con `vista_previa_capcut.py`. No dibuja las pistas de video de encima (la bandera, los destellos): esas se componen aparte con ffmpeg para revisarlas.
   - Cada wav de voz nuevo se transcribe (`transcribir_tramo.py`), para comprobar que no corta palabras. `restos_en_cortes.py` no sirve aquí, porque las voces van en wav aparte y no en el audio de los clips.

## Dónde está
- **Material:** en el disco de la persona, en una carpeta por capítulo, con las verticales y los tramos estabilizados en subcarpetas.
- **Trabajo:** `<EDICIONES>\vlog-<N>\`, con el plan, el inventario, los scripts de cada ronda, las voces en wav y las tarjetas.
- **Proyecto:** uno solo por capítulo, y todas las rondas van dentro de él.
