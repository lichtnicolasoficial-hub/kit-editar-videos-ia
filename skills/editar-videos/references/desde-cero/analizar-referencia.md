# Analizar las referencias y adaptarlas a la marca

Lo técnico del video sale de las referencias que manda la persona: los videos de otros que le encantan. El trabajo de Claude es leerlos con detalle, sacar su receta y adaptarla a la marca. La persona no tiene que saber nombrar nada ("zoom", "tipografía", "ritmo"): basta con que diga "me gusta cómo se ve este".

## 1 · Conseguir el video
- **Link** (Instagram, TikTok, YouTube):
  ```
  python -m yt_dlp -o "<EDICIONES>\<marca>\referencias\%(title).60s.%(ext)s" "<link>"
  ```
  Instagram a veces pide inicio de sesión. Si falla, pídele que lo descargue y te mande el archivo, o que lo grabe con la grabación de pantalla del celular.
- **Archivo:** cópialo a `<EDICIONES>\<marca>\referencias\`.

## 2 · Medir
1. `python <EDICIONES>\herramientas\analizar_trailer.py "<video>" "<marca>\referencias\<nombre>"` da la lista de cortes, el largo de cada plano, una hoja con un cuadro por plano y el volumen por segundo.
2. Cuadros para mirar de cerca los subtítulos: 2 por segundo en los primeros 5 s (el gancho) y en los últimos 5 s (el cierre), y 1 cada 2 s en el resto:
   ```
   ffmpeg -i "<video>" -vf "fps=2,scale=540:-2" "<carpeta>\cuadros\%03d.jpg"
   ```
3. Mira los cuadros y escucha el audio (volumen de la música contra la voz, efectos en los cortes).

## 3 · La receta (llénala completa)
| Qué | Qué mirar |
|---|---|
| Formato | Vertical u horizontal, duración |
| Plano | Una o dos cámaras, qué tan cerca, dónde queda la cara, de pie o sentado |
| Ritmo | Cortes por minuto, largo promedio del plano, si el gancho va más rápido |
| Movimiento | Zoom suave continuo, zooms de golpe en palabras, ninguno |
| Subtítulos | Dónde van (centro, pecho, abajo, a los lados); tamaño (alto de la letra como % del ancho); palabras por pantalla; tipo de letra (gruesa, delgada, con serif, mezcla); mayúsculas o minúsculas; puntuación; color y si resalta palabras; contorno, sombra o fondo; animación (aparece, palabra por palabra, rebote) |
| Encima del video | Imágenes, tomas de apoyo, emojis, títulos, barras, logo |
| Sonido | Música (tipo, si está presente o de fondo, si los cortes caen en el golpe); efectos (cuántos, en qué momentos) |
| Color | Cálido o frío, contraste, saturado o lavado |
| Estructura | Cómo engancha en los primeros 3 s, cómo cierra (llamado a la acción dicho, escrito o ninguno) |

Si la persona dijo qué le gusta de cada referencia ("la letra de este, el ritmo de este"), toma solo eso de cada una. Si dos referencias chocan y no lo dijo, pregúntale con una sola pregunta, mostrando las dos opciones.

## 4 · Adaptarla a la marca
- **Tipografía:** la de su marca en lugar de la de la referencia, si CapCut la tiene. Si no, la más parecida a la de la referencia, y se avisa.
- **Colores:** donde la referencia usa un color (palabras resaltadas, fondos, cierre), va el color de su marca.
- **Tono:** el guion suena a la persona, no a quien hizo la referencia.
- **Lo que su marca nunca usa** se quita aunque esté en la referencia.
- **Su plano:** si la referencia está grabada distinto a como ella puede grabar (dos cámaras y ella tiene un celular), adapta (el segundo ángulo sale del mismo plano con zoom) y díselo.

## 5 · Las reglas de calidad se mantienen
Aunque la referencia haga otra cosa, esto no cambia, porque son errores y no gustos:
- No se cortan palabras, no hay cortes bruscos y se usa la última toma buena.
- Los subtítulos no tapan la cara ni se salen de la pantalla, y no dejan una palabra corta sola en una línea.
- La voz siempre se entiende por encima de la música.
- El video no termina en negro.

Si la referencia rompe una ("en tu referencia la letra tapa la cara"), díselo en una línea y cuéntale cómo queda en el suyo.

Los gustos por defecto de las reglas base (subtítulos blancos sin resaltar, sin efectos de texto, sin títulos, sin tomas de apoyo) solo se usan cuando la referencia no dice nada sobre eso.

## 6 · Estilo base para las herramientas
Las herramientas arman mejor desde un estilo que ya conocen. Elige el más cercano a la receta y anota en la ficha qué cambia:
- Subtítulo al centro, cortes entre ángulos o zooms → **01**
- Imagen encima de la cabeza → **02**
- Tipografías mezcladas en el pecho → **03**
- Frase partida a los lados de la cara → **10**
- Nada parecido → "Formato nuevo" (sección 5 del SKILL.md), con esta receta como su ficha.

## 7 · Mostrárselo a la persona
En palabras simples, 5 a 7 líneas, con un cuadro de la referencia si ayuda:

> De tus referencias tomé esto para tu video:
> - Letra grande y gruesa al centro, 2 o 3 palabras a la vez, con tu color naranja en la palabra importante.
> - Cortes rápidos, más o menos cada 2 segundos, y un acercamiento cuando dices algo fuerte.
> - Música con energía de fondo, que baja cuando hablas.
> - Un efecto de sonido suave en los cambios importantes.
> - Cierre con tu frase escrita en grande.
>
> ¿Es eso lo que te gusta, o cambiarías algo?

Guarda la receta en `<EDICIONES>\<marca>\referencias\receta.md` y el resumen en su perfil. Si un video usa otra referencia, su receta va en la ficha de ese video.

## Si no tiene referencias
Muéstrale los 4 estilos base con vista previa (en [perfil-de-marca.md](perfil-de-marca.md)) y que elija. Ese estilo es su receta, adaptada a su marca de la misma forma.
