# Reglas base de edición

Salieron de corregir videos reales hasta que se aprobaron: cada una existe porque no tenerla costó una ronda de corrección. Por eso traen su porqué.

Hay de tres tipos:
- **Calidad:** son errores, no gustos. Se cumplen siempre, aunque una referencia haga otra cosa.
- **Seguridad:** cuidan los archivos y el dinero de la persona.
- **Gustos por defecto:** se usan cuando el formato o la referencia no dicen nada. Si la persona quiere otra cosa, gana ella (y se anota en aprendido.md).

Lo que la persona corrija **gana sobre estas reglas**: está en [../aprendido.md](../aprendido.md).

## Forma de trabajar
- **Video completo de punta a punta, y las dudas al final.** Se pregunta lo imprescindible al inicio, en un solo mensaje (canción, archivos que falten, cerrar CapCut), y se decide el resto. Corregir sobre un video completo es más rápido que contestar diez preguntas sueltas.
- **Mostrar el video entero, no por bloques.** Un primer bloque sirve para fijar el tono de un video largo, pero enseguida va el video completo: por pedazos no se entiende el hilo.
- **Las correcciones, una por una,** en el orden en que las dice la persona.
- **Propuestas de tomas en un tablero visual:** la toma actual y la propuesta lado a lado, con su tiempo y una línea de por qué. Así la persona elige rápido ("todas menos la 3").
- **La vista previa va también con audio Opus** (`*_opus.mp4`): la vista previa de VS Code no reproduce el AAC.
- **Las contraseñas y los inicios de sesión los hace la persona.** No toques sus cuentas.
- **Si una escritura del proyecto falla a mitad** (por ejemplo, `validate_draft` marca un error después de `actualizar`), el proyecto ya quedó escrito: restaura el respaldo y escribe una sola vez. Nunca reintentes encima.
- **Di siempre en el resumen si el video lleva el ajuste de color automático** y con qué valores. Si no lo dices, la persona ve un color que no pidió y no sabe de dónde salió.

## Trabajar rápido
- **Una sola vista previa por video, al final.** Las revisiones que no necesitan imagen (errores, huecos, sincronía, textos) corren en segundos sobre el proyecto armado afuera (`build_draft.py … --fuera <carpeta>`). Para medir picos o escuchar la mezcla: `vista_previa_capcut.py … --solo-audio`.
- **Primero a CapCut, después la vista previa:** la persona corrige en CapCut, así que no tiene que esperar el render para empezar a revisar.
- **Una sola pasada por carpeta:** dos procesos que escriben el mismo `plan.json` o la misma vista previa se dañan entre sí.
- **Las pruebas van en una copia,** nunca en la carpeta de un video que la persona ya tiene en CapCut: su proyecto apunta a los archivos de esa carpeta (voz, imágenes) y una prueba se los cambia.

## Cortes y voz (calidad)
- **La última toma buena de cada frase.** Cuando alguien repite una frase, la última casi siempre es la buena: ya se equivocó y la dijo bien.
- **Nunca un corte brusco.** La última sílaba suena completa, sobre todo después de una consonante fuerte (favori-*to*, mun-*do*). `plan_edit.py` termina los cortes en la caída de la energía y deja una respiración corta al final de frase. `CORTES BRUSCOS` debe dar 0.
  - Solo cuentan los cortes donde se quitó tiempo. En un cambio de cámara de corrido la voz sigue en el clip siguiente: ahí no hay nada cortado.
  - **Con un micrófono muy limpio** (piso de ruido cerca de −61 dB) la revisión persigue el ruido de fondo: cada vez que se alarga un final pide unos cuadros más. Ahí decide la energía cada 10 ms: el corte va donde la voz llega al piso y antes de la respiración siguiente, aunque sea dentro de la cola de la última sílaba.
  - **El inicio de cada toma también va hacia adelante, nunca hacia atrás:** CapCut corre los inicios hasta 33 ms al guardar, y hacia atrás se cuela el final de la palabra anterior. `build_draft.py` ya los pone en la grilla de 1/30 s.
- **Reinicios** ("pero nosotros, pero nosotros…"): Whisper junta las repeticiones y corre los límites. Pasa por `verify_cut.py` → `repeats_to_exclusions.py` → `exclusiones.json` en los mínimos de energía (cada 10 ms). El corte va **después** de que muere el primer intento; si no, quedan sílabas sueltas que hay que limpiar a mano.
- **Colas que se filtran:** el final de una toma no puede dejar oír la palabra siguiente ("listo", "ya"). La cola para 0,25 s antes de la siguiente palabra; `revisar_corte.py` lista los sonidos que no son palabras.
- **Poco aire entre frases:** como máximo ~0,15 s de silencio entre el final de una frase y la siguiente. Los silencios de 0,3–0,5 s en las uniones se sienten lentos (`apretar_pausas.py`, y después `restos_en_cortes.py`).
- **Lo que suena a voz es voz:** una "s" final larga o el tono grave con que alguien apaga una frase no se cortan.
- **Un "mmm" antes de la primera palabra se corta:** el video arranca con la palabra.
- **No alargues el final:** después de la última palabra, unos 0,1–0,3 s.
- **Voz desincronizada:** antes de cambiar nada, mide. `revisar_sync.py` (voz contra imagen), `restos_en_cortes.py` (sílabas de otra toma pegadas al corte) y `revisar_subs_voz.py` (subtítulos contra lo que se oye). CapCut exporta sincronizado; si la persona lo sigue viendo, pide el video y el segundo, porque puede ser la reproducción de CapCut con 4K HDR, que se traba en el editor pero exporta bien.
- **Palabras fantasma** de Whisper en un corte ("Gracias por ver el video" antes de una pausa larga): `correcciones_texto {"<t>": ""}` las borra.
- **Frases sueltas de un evento:** el corte se ajusta con la energía del audio real, no con los tiempos de Whisper, que se equivoca hasta 0,45 s. Si en el borde la voz sube, empieza otra palabra y el corte va antes; si baja, es la cola de la sílaba y hay que esperarla. El corte va cuando la voz cae unos 20 dB bajo el nivel de la frase.
- **Cada frase suelta termina en un final de oración** ("." o "?"), nunca en una coma: una frase colgada se siente cortada.
- **El micrófono no se adivina por el nombre del archivo:** corre siempre `cual_es_mic.py`. El archivo con micrófono tiene unos −87 a −92 dB entre palabras; el del celular sin micrófono, −56 a −67 dB. Un video con el audio del cuarto se nota enseguida.
- **Toma bajita:** `plan_edit` iguala la voz por clip. Si piden "otra donde lo diga más fuerte", mide la energía de todas las tomas completas y usa la más fuerte.

## Subtítulos
**Calidad:**
- **No tapan la cara.** El borde de arriba del texto va debajo del mentón, también en las palabras grandes de dos líneas y en el gancho. Revisa 4–5 cuadros de la vista previa. Si la persona se inclina, el texto de ese momento baja.
- **Dentro de la pantalla:** ninguna línea pasa del 84 % del ancho. CapCut dibuja cada fuente según su alto de línea, así que se mide con `texto_capcut.py "<proyecto>"`, no a ojo. Lo largo va en dos líneas o un poco más chico.
- **Líneas que se leen:** nunca una palabra corta sola ("Te", "Y", "El"), nunca terminar una línea en "que", "de", "y" o "el". Los nombres propios van juntos ("Roger Bannister").
- **Dicen lo que se oye,** no lo que dice el guion: la gente cambia palabras al grabar, y está bien. Si Whisper oye una palabra distinta al guion y no estás seguro, pon la duda en el reporte para que la persona la escuche.
- **Nombres propios, marcas y cifras bien escritos:** la transcripción se equivoca con ellos. Pídelos o sácalos del guion y ponlos en `correcciones_texto`.
- **Zona segura de Instagram** (videos 9:16 para Instagram, en 1080×1920): textos, fotos y logos van entre **y 270 y 1250 px** y entre **x 65 y 1015 px**. Arriba, abajo y a los lados, Instagram pone su interfaz encima (guía de Meta para Reels: libres el 14 % de arriba, el 35 % de abajo y ~6 % a los lados).
  - **A la derecha, desde y ~1000, están los botones** (me gusta, comentar, compartir): ahí nada pasa de **x 940**.
  - Revísalo marcando la zona en rojo sobre los cuadros de la vista previa (ffmpeg `drawbox`, también la franja `x=940:y=1000:w=140:h=700`).
  - Textos pegados a los bordes se ven descentrados: en columnas a los lados, deja unos 140 px de margen.
- **Si la persona señala hacia un lugar al hablar, los subtítulos van ahí.** Mira en los cuadros adónde apunta y mide la cabeza para que la letra no la toque. Columnas fijas, sin saltar de frase en frase. Con un fondo claro detrás, la sombra sube a 0,9.

**Gustos por defecto:**
- Blancos, sin resaltar palabras en color; el énfasis se marca con tamaño. Sombra suave (opacidad 0,40, blur 0,80, distancia 4); sobre ropa clara, más firme (0,65).
- Sin títulos de gancho sobreimpresos: el gancho tiene que funcionar dicho.
- **Sin animación de entrada:** los subtítulos entran por corte. La animación va solo si el formato la pide. Una entrada en cada línea cansa y retrasa la lectura.
- Sin efectos de texto llamativos (pop, rebote, palabra por palabra).
- Los emojis escritos dentro del texto de CapCut sí funcionan (por ejemplo "ENERGÍA⚡"): mejor que poner el emoji como imagen aparte.

## Imagen y tomas
**Calidad:**
- **Nada movido, oscuro ni borroso en un plano sostenido.** Se mide con `estabilidad.py` (movida > 2,6 px, oscura < 40, borrosa < 120) y se usa el tramo más quieto de la toma. Los cortes rápidos de energía (0,3–0,5 s) sí pueden moverse. Un acercamiento multiplica el temblor.
- **Toda toma se mide, también las de sincronía** (las que se eligen por la voz): si la de sincronía se mueve, en ese tramo va otra toma y se vuelve a quien habla cuando queda quieto.
- **Continuidad:** nadie aparece en un lugar que contradiga los planos vecinos. Revisa el fondo hasta el último cuadro de cada plano: los giros de cámara al final suelen meter a alguien.
- **Sin fotos congeladas** en videos de movimiento, tampoco con un acercamiento lento: se ven muertas. Siempre video.

**Gustos por defecto:**
- **Color:** el ajuste del formato va en todos los videos, adaptado a cada material (`color_adaptativo.py`, automático en `build_draft.py`). `"sin_color": true` lo quita. El material de iPhone suele ser HDR (HLG): las vistas previas pasan por un tone map, y sin él se ven más oscuras que la exportación.
  - Para quitarlo de un proyecto que la persona ya abrió, dentro y con respaldo: `sin_color_en_proyecto.py "<proyecto>"` (`--prueba` solo cuenta lo que quitaría). `"sin_color": true` deja el ajuste base del molde "1004 (2)" (saturación −0,075, nitidez 0,104, claridad 0,192).
- **Material en log** (S-Log3 y parecidos): necesita su LUT; un LUT de log sobre material normal deja la piel naranja.
  - **Que se vea orgánico, no filtrado.** Un LUT creativo fuerte compensado con muchos ajustes, HSL extremos y el filtro "Mejorar" se nota. Lo que funcionó, en tres capas: la conversión técnica del log a Rec.709 con una curva de película suave; el balance y la exposición de cada video medidos en la piel de quien habla (el balance por grises falla en exteriores, porque el cielo y el follaje lo desvían); y el mismo estilo suave para todos en una capa de ajuste.
  - **Claridad 0,20 + nitidez 0,08** como punto medio: con 0,32 + 0,19 la imagen se ve tostada, y con 0,10 + 0,03 se ve lavada.
  - La sensación de "mucho brillo" suele venir de poca saturación y medios-altos claros, no del brillo general.
- **Sin tomas de stock** en los videos a cámara, salvo los formatos que las piden (anuncio, imágenes, collage).
  - **Excepción, el b-roll de autoridad:** cuando la persona dice ante cuántas personas ha hablado o a cuántas ha ayudado ("he estado frente a 5.000 personas", "he ayudado a miles"), esa frase se cubre con 2 o 3 tomas suyas de mucha autoridad: tarima con luces, auditorio lleno, público de pie. Solo dura lo que dura la frase y su voz sigue debajo. Por qué: una cifra dicha a cámara se olvida; vista, se cree.
    - **Una toma de cada evento distinto,** no las tres del mismo. Por qué: varios eventos prueban una trayectoria; uno solo parece una vez. Antes de escribirlas, muéstrale las candidatas ya recortadas al formato del video: un cuadro de cada una y las tomas seguidas en video.
- **El zoom depende del formato:** zooms con keyframes (01), zoom suave continuo (03) o ninguno (02, 04, 05, 06, 10).

## Material de evento
- **De cerca y con luz** gana a lo general y oscuro.
- **Sin nombres en pantalla,** tampoco los que salen en las pantallas del escenario.
- **Alegría = risas, brazos arriba, celebración.** Las caras serenas se leen tristes.
- **Personas cómodas y naturales:** nadie mirando al lente de forma incómoda, nadie acostado sobre algo raro, ningún objeto sin personas, ningún gesto que se vea raro.
- **En las reacciones solo va gente escuchando:** nadie hablando ni riendo a carcajadas mientras suena otra voz (parece doblaje). Mejor quedarse en quien habla que cortar a una reacción floja.
- **Nada repetido:** ni la misma toma dos veces en el video, ni lo que ya salió en otro video del mismo evento (se cruza por segundo, no solo por clip).
- **Nada sin relación con el mensaje:** cada toma dice algo de lo que se oye. La imagen ilustra la frase literal (decisión = alguien entrando al agua fría; dinero = números), no solo la emoción.
- **Cámara lenta con cuadros reales:** si la cámara grabó a 59,94 fps, al 0,5 queda suave. No se paga IA para eso.
- **Celular vertical en un video horizontal:** recortado solo sirve en planos abiertos; los testimonios verticales a cámara van solo en audio, sobre tomas del evento.
- **Testimonios:** solo la frase más fuerte. Evita las que hablan de dinero, precios, otros programas o mentores.
- **Los huecos que la persona deja en la pista** al quitar tomas son pedidos de reemplazo. Antes de llenarlos mira qué quitó y por qué (repetido, movido, oscuro, triste) y propone algo sin ese problema.

## Sonido y música
**Calidad:**
- **La voz manda:** se entiende siempre por encima de la música. En videos a cámara, la música va unos 8–10 dB por debajo de la voz donde se habla; las canciones con mucha energía tapan más que las orquestales con el mismo volumen medido.
- **Una sola limpieza por voz.** Limpiada dos o tres veces (con la reducción de ruido o "Mejorar voz" de CapCut encima de otra limpieza) suena metálica. Si la voz va limpia, esas dos opciones de CapCut van apagadas. La "voz natural" suena bien en casi todo: desde el corte crudo, afftdn de 8 dB, −3 dB en 300 Hz, +3 dB en 3,5 kHz, compresión 2,5:1, de-esser y todo a −10 LUFS con limitador a −1 dBTP (`voz_natural.py`; para voces de sala o celular, `mejorar_voces.py`; rutas en [herramientas-y-capcut.md](herramientas-y-capcut.md)). Adobe Podcast al 100 % suena a robot (si se usa, al 40–60 % y mezclado con el original).
- **Voz grabada con celular que se entiende bien: prueba primero la original.** Una limpieza fuerte (compuerta espectral, EQ) le cambia el timbre y la persona la oye "rara". Ponla tal cual y limpia solo si el ruido tapa las palabras; si la limpias, deja la opción de volver a la original en las dudas.
- **El volumen de una voz va dentro de su archivo,** con limitador a −1 dBTP, no subiendo el clip en CapCut: subido en el clip satura.
- **La voz de un reel hablado queda en ≈ −14/−13 LUFS.** Con una sola pasada de normalización quedaba cerca de −18 y se oía bajita en el celular. `plan_edit.py` la sube dentro de un archivo nuevo, con limitador (`"voz_lufs"` en config, −13 por defecto; `null` lo apaga).
- **Un archivo de audio cambiado lleva un nombre nuevo,** para que CapCut no siga tocando su caché vieja.
- **Sin vacíos de sonido:** se mide la mezcla cada 0,5 s. Un tramo sin música en un video con música se siente como un error.
- **El final no termina en negro:** la música termina con la imagen, con un fundido de ~2 s.
- **Al cruzar dos canciones, iguala su sonoridad** (LUFS): una canción 8 dB más baja que las de los lados se nota.
- **Saltos dentro de una canción:** nunca a ojo. `empalme_musica.py` busca el punto y se verifica la fase; un error de 0,1 s se oye.

**Seguridad:**
- **La música la elige y la consigue la persona.** No descargues música con derechos de autor. Recomienda solo música libre con licencia verificada (por ejemplo Pixabay, o Scott Buckley con crédito CC-BY) y, en anuncios pagados, solo esa.
- **La música va en la carpeta de música de editor.json,** no en Descargas: si se borra de Descargas, el proyecto queda "sin reconocer la música".
- **YouTube: música libre que NO pida crédito,** también en el gancho. Una canción con derechos puede bloquear el video o quitarle la monetización, y las de licencia CC BY obligan a poner el crédito en la descripción (si falta, el autor puede reclamar).
  - Fuente probada: **Mixkit** ("Stock Music Free License": sin crédito, YouTube permitido; prohíbe registrar la canción en Content ID). Su catálogo está por etiquetas (`mixkit.co/free-stock-music/tag/<cinematic|ambient|piano|sad|dramatic|inspirational|suspense>/`) y cada canción trae su duración: elige por duración según el bloque. Si la persona elige una, puedes bajarla de su página oficial.
  - Una carpeta por video dentro de la carpeta de música, con un `LICENCIA.txt` al lado (de dónde salió y con qué licencia).
  - No repitas canciones entre videos del mismo canal.

**Gustos por defecto:**
- Más alta al inicio, más baja bajo la voz, fundido final de ~2 s.
- **Los cambios de volumen van con keyframes en UN segmento por canción,** nunca partiendo la canción en tramos: los tramos suenan en escalón, cuestan de editar y uno muy corto puede perderse y dejar un cuadro sin música. Las bajadas son rampas de 0,3 s por fuera de la voz (`volumen_kf.py`, `"volumen_kf"` en `build_draft.py`). Los keyframes de volumen van en el segundo de la canción, no del segmento.
- **Efectos de sonido reales, nunca sintetizados con código:** los sintetizados suenan horribles. 4–7 por video, sutiles y variados, con el pico sobre la frase. Si la persona pone los suyos, mira antes de agregar uno.
  - **El pico medido de un riser cae en el cuadro del corte.** Muchos risers tienen silencio al inicio y su pico no está al final del archivo: mídelo, no lo supongas. En los cambios de canción, el pico va en el cuadro donde se corta la canción.
  - Para "los efectos que siempre uso", busca los más repetidos en los proyectos de la persona antes de bajar paquetes nuevos.
  - Contadores de números en pantalla: un "click" suave en cada número.
- **Para cambiar la música de un proyecto que la persona ya mezcló,** cada canción nueva va al **nivel efectivo** que ella dejó en cada momento y en sus mismos segmentos: volumen fijo donde dejó fijo y keyframes donde puso keyframes. Si no, se pierde su mezcla.
- **Instrumental bajo la voz:** una canción con letra compite con lo que se dice. Con letra, solo donde no hay voz.

## CapCut y archivos (seguridad)
- **CapCut cerrado** al escribir un proyecto. Un `.locked` en la carpeta del proyecto indica que está abierto. Si CapCut está abierto, CapCut pisa lo que escribiste al guardar.
- **Los proyectos de la persona no se tocan sin que lo pida.** Un video nuevo es un proyecto nuevo, con respaldo de `root_meta_info.json` antes de registrarlo.
- **Si ya editó un proyecto, se cambia por dentro:** `copiar_proyecto.actualizar` hace un respaldo completo en `<EDICIONES>\backups\`, se toca solo lo pedido y se comprueba contra el respaldo que el resto quedó idéntico. Nunca se reconstruye con `build_draft`.
- **Si la persona crea el proyecto, pone el clip y pide editarlo ahí** ("en la línea de tiempo que tengo abierta acabo de poner un video, hazle los cortes"), se edita y se escribe **dentro de ese proyecto**, con respaldo:
  - Lo que le hizo al clip es su encuadre y se conserva en todos los cortes: si lo giró o lo escaló, va en config como `"rotacion"` (grados) y `"escala_base"`.
  - Con CapCut abierto se arma afuera (`build_draft.py … --fuera <carpeta>`) para la vista previa. Para escribir, se le pide cerrar CapCut.
  - Antes de escribir se compara su proyecto con la copia leída al empezar, para no pisar lo que haya cambiado mientras tanto.
- **Escribir dentro de su proyecto con un script propio:** primero una prueba que no escribe, después `--escribir` con CapCut cerrado. El patrón está en [herramientas-y-capcut.md](herramientas-y-capcut.md).
- **Bordes exactos:** las tomas nuevas empiezan y terminan en los microsegundos exactos de las suyas; si no, `validate_draft` marca un solapamiento de 1 µs.
- **CapCut redondea al cuadro** (30 fps) al guardar: genera los tiempos ya en la grilla. Si algo tiene que caer exacto (un golpe en un corte), empieza en un cuadro.
- **Insertar o quitar tiempo:** revisa lo que cruza ese punto. Los risers se mueven por su final, que es el pico al que llevan.
- **Borrar = Papelera** (`borrar_proyectos.py`), nunca borrado permanente. Después de aprobar una versión, ofrece mandar las viejas a la Papelera.
  - **Nunca borres proyectos dentro de un ciclo que lee una lista** (`while read … ` en bash con un `python` adentro): el python se come líneas de la entrada, y una línea vacía llegó a mandar a la Papelera la carpeta entera de proyectos de CapCut. Usa listas fijas y revisa, antes de cada borrado, que la carpeta de proyectos siga ahí. `borrar_proyectos.py` ya rechaza nombres vacíos, "." y rutas.
- **`build_draft.py` con un nombre que ya existe crea "<nombre> (2)".** Para reemplazar un proyecto tuyo que la persona no ha tocado, primero mándalo a la Papelera.
- **Al exportar,** "Cerrar" y nunca "Compartir".

## IA (Higgsfield, ElevenLabs)
- **Un sí explícito por cada creación,** con el costo cotizado antes. Un "ok" que respondía otra cosa no es permiso, y el sí vale para esa creación, no para las siguientes.
- **IA integrada al video real,** nunca mundos de fantasía. Todo en [ia-en-videos.md](ia-en-videos.md).
