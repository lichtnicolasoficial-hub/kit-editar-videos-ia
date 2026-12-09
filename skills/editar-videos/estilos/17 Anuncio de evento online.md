# 17 · Anuncio de evento online (pauta 3:4)

**Qué es:** el anuncio pagado (Meta, 3:4) para llenar un evento online gratis. La persona habla a cámara con el celular, con un gancho fuerte, el logo del evento cada vez que lo nombra y un llamado a la acción que se queda en pantalla hasta el final.

**Estado:** aprobado. Salió de dos rondas de 7 anuncios (de 36 a 63 s): las correcciones que hizo a mano quien aprobaba son esta receta. El detalle, las medidas y las trampas están en la [guía de anuncios de evento online](../references/anuncios-evento-online.md).

**Diferencia con el [04](04%20Anuncio%20pagado.md):** el 04 va sin zoom, en minúsculas y con póster al final. Este lleva el gancho en MAYÚSCULAS, palabras clave grandes, zoom solo si la cámara está apoyada, el logo en cada mención y no lleva póster.

**Pedir al empezar:** los clips de toda la ronda, el logo del evento en PNG transparente (blanco con sombra suave se lee sobre cualquier toma), el color de la marca, qué marca vende cada anuncio si se nombran dos, y **una canción por anuncio con licencia libre**, porque es pauta pagada.

## Formato
- 3:4, 1440×1920 (lienzo del molde "1011"), escala base 1,38, 30 fps.
- Material: clips del celular en vertical, en HDR (HLG).
- **Los clips con la misma ropa son un solo anuncio,** pegados en orden: casi siempre son la continuación. Un clip de ensayo o sin una frase útil se mueve a una carpeta aparte; no se borra.
- **Se cortan todas las fechas y horas** ("25 y 26 de…", "7 pm hora…"), porque el anuncio corre semanas. "Dos días" y "en vivo" sí se quedan.

## Imagen y ritmo
- La última toma buena de cada frase, con pausas de 0,35 s como máximo. Las repeticiones a propósito se quedan ("hacer, hacer, hacer").
- **Cámara apoyada (trípode, mesa):** un cambio de tamaño en cada corte, de ×1,25 o más, con **la cara en el mismo lugar** al salir y al entrar del corte. Los cortes que se ven mal son los que corren la cara o casi no cambian de tamaño.
- **Cámara en la mano: 100 % quieto.** Una sola escala (1,38) y una sola posición para todo el video, sin keyframes. Los cortes son tramos de la misma toma, y cualquier cambio de encuadre entre ellos se ve como un salto. Si la persona elige un encuadre ("con la copa más visible"), ese va en todas las tomas.
- **Cómo saber cuál es:** mide cuánto se mueve el fondo con `estabilidad.py`. Una cámara apoyada da casi 0; una en la mano, varias veces más. Si hay duda, mira la toma.
- Si lleva IA, va integrada a la toma real y **completa desde el cuadro 1**, sin aparecer de a poco.
- **Cámara en la mano, de corrido:** las frases de una misma toma se dejan seguidas, sin partirlas en cortes chicos. Por qué: cada corte en una toma en la mano se ve como un salto, y la toma seguida se siente real.
- **Sin aire antes de la primera palabra:** el anuncio arranca en la sílaba. Por qué: en pauta el primer medio segundo decide si la persona sigue mirando.
- **B-roll de autoridad:** cuando dice ante cuántas personas ha hablado o a cuántas ha ayudado, esa frase va cubierta con 2 o 3 tomas suyas de mucha autoridad (tarima con luces, auditorio lleno, público de pie), de 0,6 a 1,2 s cada una, en una pista encima de sus tomas y debajo de los textos, sin audio y con el color de su material. Su voz sigue debajo. Por qué: la cifra se cree cuando se ve.
  - **Una toma de cada evento distinto,** no las tres del mismo. Por qué: varios eventos prueban una trayectoria; uno solo parece una vez. Si se recorta de horizontal a 3:4, prefiere planos donde se vea la gente: la espalda de la persona muy cerca se come la sala.

## Texto
- **Subtítulos:** la misma fuente del 04 (la que pone `build_draft`), size 10 y escala 1,207, blancos con sombra suave y **sin animación de entrada** (quien aprobaba la quitó en los 13 anuncios que abrió).
  - Con **puntuación, signos y mayúsculas correctos**, no las minúsculas sin puntuación del 04.
  - De 1 a 4 palabras, siempre a **la misma altura en todo el video:** y −0,29 por defecto, más abajo si el encuadre lo pide, pero **nunca más abajo de −0,63**. En −0,79 quedan pegados al borde.
- **Gancho:** la primera frase entera en MAYÚSCULAS ("¿VUELVO AL MISMO PUNTO…?").
- **Palabras clave:** Montserrat Bold ×2,0, solas en su subtítulo, de 6 a 11 por anuncio: el llamado a la acción y las palabras centrales ("disciplina", "tu identidad", "la paz"). Crecen hacia abajo y quedan al menos 60 px bajo el mentón.
  - Duda abierta: en 4 de 14 anuncios quien aprobaba las dejó del tamaño del subtítulo. Si la persona las achica, anótalo en `aprendido.md`.
- **Logo del evento en CADA mención.** Esas palabras salen del subtítulo, porque el logo ya dice el nombre.
  - **Debajo del mentón, en el pecho**, a unos 70 % del ancho (escala 0,63–0,90), sin tapar nunca la boca. Si la persona levanta los brazos y hay aire, va arriba de la cabeza.
  - Dura de 0,9 a 1,3 s. Entra con "Aparición progresiva" de 0,35 s, crece del 86 al 100 % y sale desvaneciéndose.
  - **Mientras el logo está en pantalla no hay subtítulo.**
  - Dos menciones a menos de 3 s llevan **un solo logo;** la segunda se queda en el subtítulo.
  - **Lleva logo solo la marca que vende el anuncio.** Si nombra otra marca, esa va en el subtítulo. Si nombra dos y no está claro, el logo es el de la que más nombra.
- **Llamado a la acción en bloque:**
  - Arriba, "TOCA EL BOTÓN" (o "DALE AL BOTÓN") en blanco, Montserrat Bold ~1,5.
  - Debajo, **el lugar o el botón** ("DE ACÁ ABAJO", "VER MÁS", "MÁS INFORMACIÓN") en **el color de la marca**, Bold ~2,0.
  - Cada línea entra cuando la dice y **las dos se quedan hasta el final**. La despedida ("y nos vemos allá") no lleva subtítulo.
  - Se queda hasta el final si después quedan hasta 4,5 s de voz. Si queda más, el bloque sale y siguen los subtítulos.
  - Si el llamado es una sola palabra, va sola, grande (×2,44) y en el color de la marca.

## Sonido
- **Voz:** una sola limpieza y −14 LUFS. Si una voz suena floja frente a las de los otros anuncios, súbela: en tres anuncios quien aprobaba la subió entre 7 y 16 dB.
- **Música:** una canción por anuncio, ninguna repetida en la ronda ni de la ronda anterior. Suele ser de estilo banda sonora de cine, pero no siempre. La elige y la consigue la persona, con licencia libre.
  - A **−21 LUFS.** Los −27 de la pauta del 04 aquí se quedaban cortos: quien aprobaba la subió hasta −18/−22.
  - Con keyframes en un solo segmento (`volumen_kf.py`): más presente en el gancho, **sube 2–3 dB con el logo** y baja bajo el cuerpo y el cierre.
  - **Termina con el video,** sin segundos en negro.
- **Efectos:** un whoosh grave en cada logo, risers que llegan al logo y "Cinematic Impact" en la última mención. Nunca dos golpes a menos de 0,4 s, y nada pasa de −0,3 dBFS.
- **En la versión dinámica, sin golpe en cada corte:** los efectos van en los cambios grandes (pantalla negra o blanca, entrada del logo), no en cada corte de toma. Por qué: un golpe por corte cansa y tapa la voz.
- **Si la canción es fuerte, la voz sube,** no la música baja hasta desaparecer: la canción se tiene que sentir.

## Errores que ya costaron correcciones
- **Cortes poco fluidos:** la cara se corría de lugar o el tamaño casi no cambiaba.
- **Zoom en una toma en la mano:** se ve mal. Quieto.
- **Logo grande, en medio de la cara o con su subtítulo debajo:** al pecho, más chico y solo.
- **Una fecha que se quedó:** el anuncio sigue corriendo cuando la fecha ya cambió.
- **Subtítulos con animación de entrada,** o a alturas distintas, o pegados al borde de abajo.
- **Música muy baja o con negro al final.**
- **Finales sin aire:** la última toma va con medio segundo más.
- **Tomas de relleno** ("incluso, este, un poquito más"): fuera.
- **La muletilla del arranque** ("Y bueno,"): una vez la cortamos y quien aprobaba la volvió a poner. Si pasa de nuevo, deja de cortarla.

## Cómo se arma
**Cada ronda parte de la anterior.** La primera vez se arma la carpeta de trabajo; en las rondas siguientes se copia entera a una carpeta nueva (`<EDICIONES>\anuncios-<fecha>\`): config, logo, lista de canciones usadas y los scripts propios del formato. Así la segunda ronda sale en una fracción del tiempo.
- **Nunca armes ni pruebes dentro de la carpeta de una ronda ya entregada:** sus proyectos leen la voz de esa carpeta, y una pasada nueva la reemplaza y los desincroniza.
- **Una sola pasada a la vez por carpeta:** dos a la vez dañaron una vista previa, y la medida de picos salió falsa.
- Si la persona dice "como antes" o "rápido", no se pregunta el formato: va este, básico. La versión dinámica (subtítulos a los lados, pantallas negras y blancas, golpes) solo si la pide; sus recursos están en los formatos [10](10%20Organico%20con%20subtitulos%20a%20los%20lados.md) y [12](12%20YouTube%20largo.md).

**Pasos:**
1. `config.json` desde `<EDICIONES>\estilo\plantilla_pauta.json`, con estos cambios: `pausa_max` 0.35; en `estilo_subs`, `minusculas` y `sin_puntuacion` en false y sin `entrada`; sin `cierre`; `zoom_fijo` true si la cámara va en la mano.
2. Transcribir todos los clips: `preparar_clips.py <carpeta> <clips…>`. El `keep` va desde la primera palabra real hasta la última, con la última toma buena de cada frase y **las fechas partidas fuera**.
3. Una subcarpeta por anuncio: `plan_edit.py <carpeta>` → `verify_cut.py` → `repeats_to_exclusions.py` → `plan_edit.py`. Revisa las exclusiones: también quita repeticiones que van a propósito. Si un anuncio son varios clips, cada uno se planea aparte y se juntan con `unir_planes.py`.
4. **Lo propio del formato lo escribe Claude en un script de la carpeta de trabajo** sobre el `plan.json`: gancho en mayúsculas, palabras clave, logo en cada mención, bloque del llamado (`textos_animados`, con `runs` y su `color`), un tamaño por toma o el encuadre quieto (la cara se mide con MediaPipe, como en `<EDICIONES>\modelos\subtitulos-mixtos\medir_cara.py`), música con keyframes y efectos. Sigue esta receta, el formato del proyecto de [herramientas-y-capcut.md](../references/herramientas-y-capcut.md) y el patrón de `<EDICIONES>\modelos\escribir-dentro\`.
5. **Revisión antes de construir (2–3 min):** el nombre y la canción de cada anuncio, la puntuación y los nombres de los textos, unas 5 palabras centrales por anuncio y que no quede ninguna fecha.
6. `build_draft.py <plan.json> "Anuncio N - <idea>"` (con CapCut abierto, `--fuera <carpeta>` y se escribe cuando lo cierre) → `validate_draft.py` → `revisar_sync.py` y `restos_en_cortes.py`.
7. Vistas previas con `vista_previa_capcut.py` en una carpeta `Maquetas` junto a los clips. Los picos se miden con `--solo-audio --crudo`, que da la mezcla en segundos.
8. **Correcciones sobre un anuncio que ya abrió:** dentro de su proyecto y con respaldo, después de `comparar_proyectos.py`. Nunca se reconstruye.
