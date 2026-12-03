# 20 · Lista sobre tomas

**Qué es:** reel vertical sin voz. Una frase de apertura ("Antes de ___, debes:") y una lista de puntos, cada uno con su cita entre paréntesis, y cada punto sobre una toma distinta de la vida de la persona. Solo suena el audio que ella elige.

**Estado:** en prueba.

**Referencia:** un reel de lista sobre tomas del día a día (18 s: la apertura y 6 puntos). De la referencia se copian la estructura, el ritmo y el lugar del texto. Su audio no (ver "Sonido").

**Pedir al empezar:** la carpeta con las tomas de su día, sus textos (la frase de apertura y cada punto con su cita), la referencia si la hay, y el audio (libre o suyo).

## Formato
- 9:16, 1080×1920, 30 fps. Dura lo que dura el tramo del audio (la referencia, 18,3 s).
- Material: tomas de su día. Se pueden mezclar tomas del celular en HDR y planos ya graduados.

## Imagen y ritmo
- **Un plano por punto de la lista;** el corte cae donde cambia el texto.
- **El ritmo va pegado al audio.** En la referencia, la apertura dura ~3,4 s, los puntos ~2,2–2,3 s y el último ~3,7 s (cortes en 0 / 3,40 / 5,67 / 7,97 / 10,17 / 12,47 / 14,63 / 18,30). Con el audio de la persona, los cortes caen en sus tiempos fuertes (`pulso_cancion.py`), con esas mismas proporciones.
- Sin zooms ni reencuadres de edición. Cámara lenta 0,5 solo en clips de 60/120 fps, y para esconder un barrido de cámara.
- Sin transiciones.
- **Cada toma ilustra su punto:** introspección (una silueta, un atardecer) para lo interior; naturaleza para soltar algo; esfuerzo visible (un baño de hielo con mueca, las pesas) para el carácter y la disciplina; los ojos cerrados mirando al cielo para lo espiritual; un escenario con público para el resultado.
- **Nada movido:** cada tramo se mide con `estabilidad.py`. En el primer video, un barrido de cámara se quedó fuera.

## Texto
- La letra del perfil de la persona. En el primer video: la fuente de CapCut 7540633113777540353, escala 0,96, tamaño 10, blanca, sombra suave 0,4, sin animación.
- 2 líneas: el punto arriba y la cita entre paréntesis abajo. Minúscula con mayúscula inicial, sin punto final.
- **Centrado a media altura (y 0,03).** Donde una cara o una cabeza ocupa el centro, el texto **sube a ~25 % del alto (y 0,50–0,56)**, sobre un fondo oscuro o medio (un techo negro, una pared), como hace la referencia. Así el texto nunca tapa a la persona.
- El texto entra y sale con su plano, desde el cuadro 0.

## Sonido
- **El audio lo elige la persona, y tiene que ser libre (con licencia verificada) o suyo.** El audio de la referencia, o el de cualquier otra persona, no se puede usar en un video publicado: la plataforma puede silenciarlo o bajarlo.
- Solo ese audio, a volumen 1,0 si ya viene a ~−14 LUFS, con un fundido de salida de 0,1 s. Sin efectos.

## Cómo se arma (carpeta de trabajo `<EDICIONES>\<marca>\<AAAA-MM-DD titulo-corto>\`)
1. **La referencia,** como en [analizar-referencia.md](../references/desde-cero/analizar-referencia.md): `analizar_trailer.py` da los cortes y una hoja con un cuadro por plano; en los cuadros se ve a qué altura va el texto en cada plano.
2. **Las tomas:** `hoja_contactos.py <carpeta> <salida>` (3 cuadros por clip) y, para mirar un tramo de cerca, `tira_fina.py`. Las tomas HLG del celular se ven lavadas en esas hojas: si hace falta verlas bien, Claude escribe en la carpeta de trabajo una hoja con tone map.
3. **Elegir la toma de cada punto,** mirando dónde queda la cara frente a la franja del texto, y medir cada tramo con `estabilidad.py "<ruta del clip>:<inicio>:<duración>"`.
4. **El plan** lo escribe Claude con un script de la carpeta de trabajo, siguiendo esta receta y el formato del proyecto de CapCut de [herramientas-y-capcut.md](../references/herramientas-y-capcut.md). Lleva los mismos campos que un `plan.json` de `plan_edit.py`, con las tomas en `timeline` (cada una con su `path`, su tramo y su `velocidad`), los textos en `textos_animados` (con su `fuente`, `scale` e `y`) y el audio.
5. Con CapCut cerrado: `build_draft.py plan.json "<nombre>"` → `validate_draft.py "<nombre>"` → `vista_previa_capcut.py "<nombre>" 0 <fin> <salida.mp4>`.
