# Lanzamiento tipo Apple (tráiler de presentación de un producto)

Guía para tráilers de lanzamiento de un producto digital, como una app o una plataforma. Sale de un video de presentación de una app que se aprobó después de 7 versiones.

**Se usa como guía, no como plantilla.** Se toma la misma preferencia visual, pero cada video tiene que ser algo distinto y con menos efectos. Copiar la referencia toma por toma se ve mal (regla 2).

## Qué es
- **Un recorrido por la app en 15 escenas, sin cortes bruscos.** Cada escena nace de la anterior, y cada cambio cae en un golpe de la música.
- **No hay narrador ni presentador.** El protagonista es el producto, con títulos cortos, música de tráiler y sonidos hechos a la medida.
- **La app no se grabó en pantalla.** Se volvió a dibujar en 3D a partir de su código y su diseño reales (HTML + CSS + GSAP) y se renderizó cuadro a cuadro (HyperFrames).
- **La versión final no usa video hecho con IA.** Las 4 versiones con personas y aparatos de IA gastaron más de 1.000 créditos de Higgsfield y se descartaron: "se sigue viendo como IA".
- **Solo hay dos piezas reales,** puestas para que se sienta auténtico:
  - 15 s de la persona dando una clase, sin sonido, dentro del reproductor de la app;
  - la voz de la IA de la app.

## Estructura (2:02)
| Tiempo | Escena | Recurso |
|---|---|---|
| 0:00 | El haz | Cae una línea de luz, se enciende un filo y se abre una caja de pregunta ("Pregúntale a…"), con un destello sonoro |
| 0:03 | Los tres mundos | Tres frases en el centro, una por golpe, cada una con su BOOM; la última se deshace en partículas |
| 0:10 | El logo | Las partículas dibujan el logo y la cámara entra por una de sus letras (túnel) |
| 0:14–1:38 | Recorrido | Cada función con su título de 2 tiempos ("Tu rutina. · Día cerrado."): las pantallas se arman en capas 3D, se marcan hábitos, suben números y gira la tarjeta |
| 1:04 | La IA | 2 s de silencio antes; después cae el haz. La IA responde con datos de la persona usuaria; la música baja al 25 % bajo la voz y los subtítulos salen palabra por palabra |
| 1:50 | La frase | Negro, y la frase de la marca palabra por palabra, en dos tiempos |
| 1:54 | Cierre | Las partículas vuelven a formar el logo, sin nada más debajo |

## Reglas que salieron de las 7 versiones
1. **Ver referencias reales antes de producir.** Se buscan 3 o 4 videos reales del nivel que se quiere (aquí, lanzamientos de Apple: Liquid Glass, Siri, MacBook, iPhone), y la persona dice "así". Las 3 primeras versiones fallaron por no hacerlo.
2. **La referencia marca el nivel, no la toma.** Copiar literal una toma de la referencia (el teléfono que se desarma) "se vio mal". De cada referencia se saca una idea concreta:
   - presentar con un nombre grande y el objeto;
   - una IA que despierta;
   - una toma continua con los cortes escondidos;
   - luz dramática y un solo color de acento.
3. **Mostrar opciones de estilo en imágenes antes de producir.** Ahorra versiones. Es la misma regla de "primero las imágenes, después los videos" del [formato 14](../estilos/14%20Cortometraje%20con%20IA.md).
4. **Primero una muestra corta (30–40 s) y después el video completo.** La que convenció fue la muestra de 41 s.
5. **Música:**
   - 3 opciones montadas sobre la MISMA muestra y al mismo volumen, para elegir de oído;
   - sin reclamos de derechos si va a YouTube o a pauta: música libre con licencia verificada, que elige y consigue la persona;
   - el video se acomoda a la música, y cada escena entra en un golpe fuerte;
   - un silencio de ~2 s antes del momento clave.
6. **Una sola toma aparente:** los cortes se esconden y cada escena nace de la anterior.
   - **Transición motivada:** un elemento de la escena A se vuelve el inicio de la B. Por ejemplo, la luz del botón "Entrar a la clase" se vuelve el haz de la IA.
   - Un cambio sin ese puente "se ve como un corte, raro".
7. **Títulos:**
   - cortos, de 2 tiempos y centrados;
   - si una etiqueta pequeña repite el título grande, se quita;
   - el logo final va limpio: un texto debajo ("LA APP") "se ve feo".
8. **Sonido:**
   - musical, no ruido, pero tampoco con sonido de instrumento: un piano no sirve;
   - los toques de interfaz llevan cuerpo grave y aire;
   - firmas fijas: haz, boom de tráiler (el tercero, el más grande), partículas que se juntan, túnel (una subida larga hasta el golpe), cristal, whoosh, pop.
   - ⚠ En la referencia, los 52 sonidos se fabricaron con código. **Aquí no:** los efectos van con grabaciones reales, porque los sintetizados suenan horribles ([reglas-base.md](reglas-base.md)).
9. **Voz encima de la música:** la música baja a ~25 % y los subtítulos van palabra por palabra.
10. **Datos de un usuario inventado** en las pantallas. Nunca clientes ni alumnos reales.
11. **Pulir con una pregunta.** Cuando ya casi está, se pregunta "¿qué crees que le falta para que quede pulido?" y se proponen los detalles. Los ajustes típicos fueron:
    - acortar la escena que se alarga (de 8 a 5,5 s);
    - explicar rápido con un gesto visual (4 puntos dorados que vuelan a la tarjeta y 3 títulos);
    - no quitar lo que ya gustó.
12. **Las personas hechas con IA se notan.** Si se usan:
    - cada creación necesita un sí con su costo ([ia-en-videos.md](ia-en-videos.md));
    - un modelo que pone a hablar a una persona no siempre repite un audio tal cual: dale la frase exacta escrita;
    - los nombres de marca suelen salir mal pronunciados: escúchalos antes de aprobar;
    - siempre va una prueba corta antes del clip largo.

## Lenguaje visual que se puede reutilizar (sin copiar)
- **Base:** fondo negro y luz dramática, con un solo color de acento (el color de la marca).
- **Recursos:**
  - capas que flotan y se rearman;
  - partículas que forman el logo;
  - cámara que entra por una letra del logo;
  - un haz de luz como transición;
  - negro y una frase palabra por palabra;
  - números que suben y textos que se escriben solos.
- **Cómo se hace:** casi todo se hace con código (HTML/GSAP o Python) y no gasta créditos. La IA queda para lo que no se puede dibujar, como paisajes y lugares.
- **Nada de esto viene en el kit.** Las escenas por código las escribe Claude en la carpeta de trabajo (por ejemplo, Python con pillow y ffmpeg, o HTML con un renderizador cuadro a cuadro que hay que instalar aparte). Los clips que salen se pueden montar en CapCut sobre la música, para que la persona ajuste los cortes y los volúmenes.

## La receta para repetirlo
1. Pedir el video aclarando qué es: una presentación del producto, sin dolor y sin personas.
2. Ver 3–4 referencias reales y que la persona elija cuáles le gustan.
3. Hacer una muestra de 30–40 s.
4. Elegir la música entre 3 opciones montadas sobre la muestra.
5. Hacer el recorrido completo, escena por escena.
6. Pulir en rondas cortas, preguntando qué falta.
7. Renderizar en 4K y entregarlo.
