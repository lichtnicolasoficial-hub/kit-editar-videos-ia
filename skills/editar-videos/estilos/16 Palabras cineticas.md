# 16 · Palabras cinéticas con la palabra gigante detrás de la cabeza

**Qué es:** reel hablando a cámara, con guion. No lleva subtítulos clásicos: las palabras salen una a una, chicas y blancas, a los dos lados de la cara. La palabra clave sale GIGANTE detrás de la cabeza, y cada tanto entra una cortinilla a pantalla completa con la frase.

**Estado:** en prueba. En el primer video, quien aprobaba terminó prefiriendo el formato 10 para ese clip. Por eso, antes de armar el video entero, muestra una vista previa corta (unos 10 s, con una gigante y una cortinilla) y espera a que la persona confirme que es lo que quiere.

**Referencia:** un reel de alguien que habla a cámara con palabras cinéticas (4:3, 55 s, 28 cortes por minuto). Ahí las gigantes y una de las cortinillas van en rojo. **El color de la referencia no se copia:** por defecto, las gigantes van blancas y las cortinillas negras (letra blanca) o blancas (letra negra), que es como se pidió en la primera prueba. Si la persona quiere el color de su marca, va en las gigantes.

**Pedir al empezar:** el clip, el guion si lo hay (para los nombres y las palabras clave), la canción y en qué parte del video entra, y si está grabado en log.

## Formato
- Lienzo: 9:16 (1080×1920) para reels. La referencia es 4:3 y el primer video quedó en 16:9 porque la persona lo eligió así. Las medidas van en proporción a la cara y al ancho, así que sirven en cualquier lienzo.
- Una cámara. Si está en log, el color va en una capa de ajuste con su LUT, como en el [formato 10](10%20Organico%20con%20subtitulos%20a%20los%20lados.md). **Si la persona ya puso su capa de ajuste, esa capa no se toca.**
- **Zona segura de Instagram (9:16):** las palabras chicas, las gigantes y el texto de las cortinillas van entre y 270 y 1250 px y entre x 65 y 1015 px. Desde y ~1000, a la derecha, están los botones de Instagram (me gusta, comentar, compartir): ahí nada pasa de x 940. Fuera de esa zona, la interfaz de Instagram tapa el texto. Una gigante centrada con el 88 % del ancho llega justo de x 65 a x 1015.

## Imagen y ritmo
- Última toma buena de cada frase, cortes en silencio real y pausas de más de 0,45 s recortadas.
- Zoom alterno 1,0 / 1,2, con la cara en su lugar. Los cambios de zoom caen en las pausas entre frases.
- **Gigantes:** entre 0,5 y 2,5 s. Si una dura menos de 1,2 s, se queda durante la pantalla siguiente, y esas palabras chicas bajan, debajo de ella.
- **Cortinillas:** cada 8 a 12 s, de 1,2 a 3,3 s. Alternan negra y blanca.

## Texto
- **Palabras chicas:** Metropolis Medium (id 13927692 en la caché de CapCut), em de 38 px en un lienzo de 1080 de ancho. Sin signos y con espacio ancho entre palabras (0,75 em). Cada palabra entra cuando se dice, y la pantalla se va cuando empieza la siguiente.
- **A los lados:** la frase se parte en dos, a la izquierda y a la derecha de la cara, a la altura de la nariz. La cara se mide cuadro a cuadro (MediaPipe Face Landmarker) para que ninguna palabra la tape.
- **Gigante:** Arial Black con las letras apretadas (−0,055 em). Su alto de mayúscula es 0,85 del alto de la cara, y ocupa como máximo el 88 % del ancho. Va a la altura de la frente, detrás de la persona. Entra en 4 cuadros: de 118 % a 100 % y de desenfocada a nítida.
  - Va en un MP4 negro con la palabra blanca y el hueco de la persona, recortada cuadro a cuadro en el encuadre de salida (con el zoom de cada toma).
  - En CapCut va en una pista de video **encima de la capa de ajuste**, con la mezcla **Trama** (Screen). Así el negro no cambia nada, la palabra queda blanca pura y la persona sigue siendo su toma con su color. Si quedara debajo de la capa de ajuste, el color de esa capa la volvería gris (bastan unas luces bajas).
- **Las chicas que quedan debajo de una gigante** van bajo sus colas (g, p: 0,21 em) y bajo la frase chica que la acompaña. Si no, pisan las letras: pasó en la primera vista previa.
- **Cortinilla:** un MP4 opaco con la gigante. Las palabras chicas van como texto de CapCut, centradas arriba de la gigante, y la frase final va debajo.
- **La gigante y las cortinillas no se editan como texto en CapCut:** para cambiarlas se cambia `pantallas.json` y se vuelven a renderizar. Díselo a la persona al entregar, para que sepa que esos cambios te los pide a ti.
- Si la persona tiene letra de marca, va la suya ([analizar-referencia.md](../references/desde-cero/analizar-referencia.md)): de la referencia se copian el ritmo, el tamaño y el lugar.

## Sonido
- La voz de la cámara tal cual (estaba a −15 LUFS).
- **Música:** la elige y la consigue la persona, con licencia libre verificada. En el primer video entró **solo en la última parte**, desde la frase que abre el cierre, a volumen 0,2 (unos 14 dB bajo la voz), con su golpe fuerte en una cortinilla (`golpes_musica.py`).
- Un woosh suave (volumen 0,35) al entrar cada cortinilla, de la carpeta de efectos de la persona (`"sfx"` de editor.json).

## Errores que ya costaron correcciones
- **Copiar el color de la referencia:** se pidió blanco en lugar del rojo.
- **Palabras chicas encima de las letras de la gigante** (las colas de la g y la p).
- **"Le cambiaste el color":** la capa de ajuste estaba idéntica; lo distinto era la vista previa, que imitaba el LUT con ffmpeg y salió amarillenta. Antes de mandarla, compárala con la portada que CapCut guarda con su color real (`draft_cover.jpg`, en la carpeta del proyecto). Si no se parecen, avísalo en el reporte: el color de verdad es el de CapCut.
- **Armar todo sin probar:** es un formato vistoso que puede no convencer. Primero el tramo de prueba (ver "Estado").

## Cómo se arma (carpeta de trabajo `<EDICIONES>\<marca>-palabras\<clip>\`)
1. wav mono 16 kHz → `transcribe.py`; compárala con el guion.
2. `config.json` con `"formato": "16"`, `keep` (la última toma buena de cada frase), `pausa_max` 0.45, `zoom_fijo` y `plano_cerrado` 1.2 (una frase a 1,0 y la siguiente a 1,2), `sin_subtitulos` true (las palabras las pone el formato), `voz_lufs` null (la voz queda tal cual) y, en material log, `sin_color` true (el color lo da la capa de ajuste). `notas.json` {"enfasis_max": 0}. → `plan_edit.py <workdir>`.
3. Con CapCut cerrado: `build_draft.py <plan.json> "<nombre>"` → `validate_draft.py "<nombre>"`.
4. **La cara, cuadro a cuadro:** adapta el modelo `<EDICIONES>\modelos\subtitulos-mixtos\medir_cara.py` (Face Landmarker; necesita el paquete `mediapipe`).
5. **`pantallas.json`**, desde la transcripción: cada pantalla es "lados", "gigante" o "cortinilla", con sus palabras y sus tiempos.
6. Lo propio del formato lo escribe Claude en scripts de la carpeta de trabajo, siguiendo esta receta, el formato del proyecto de CapCut de [herramientas-y-capcut.md](../references/herramientas-y-capcut.md) y el patrón de `<EDICIONES>\modelos\escribir-dentro\`. Primero solo el tramo de prueba; con el sí de la persona, el resto.
   - **Diseño:** el tamaño y el lugar de cada palabra, dentro de la zona segura (con `assert`).
   - **Render de gigantes y cortinillas:** la persona se recorta cuadro a cuadro con rembg (modelo `u2net_human_seg`; unos 0,8 s por cuadro en CPU). rembg no viene en el kit: si falta, se instala con `python -m pip install "rembg[cpu]"` (con el Python de editor.json).
   - **Escribir en el proyecto, con respaldo:** las palabras chicas como texto, las gigantes en una pista de video encima de la capa de ajuste con Trama, las cortinillas y los woosh. Ningún molde del kit trae la mezcla Trama: es un material `mix_mode` (effect_id 871339, resource_id 6758325170760323597) cuyo `path` apunta a `Resources\MixMode\` dentro de la instalación de CapCut. Si no lo encuentras, pídele a la persona que la ponga a mano en una gigante (clic en el clip → Mezcla → Trama) y clónala para las demás.
7. `vista_previa_capcut.py "<nombre>" <desde> <hasta> <salida.mp4>`: ya dibuja la capa de ajuste con su LUT y los videos de arriba con Trama. Antes de mandarla, mira los cuadros con la zona segura marcada en rojo (`drawbox` de ffmpeg).
