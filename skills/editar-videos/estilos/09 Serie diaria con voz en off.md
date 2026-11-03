# 09 · Serie diaria con voz en off ("Día N de 30")

**Qué es:** una serie de reels que cuenta un reto o un proceso día por día ("Hoy es el día N de 30 creando…"). La voz se graba aparte (una nota de voz) y va sobre clips de vlog o del evento en silencio.

**Pedir al empezar:** la nota de voz, el número del día, los clips del vlog y la canción (o el ambiente que quiere).

## Formato
- 9:16, de 55 a 113 s.
- 25–35 cortes por minuto, clip medio de 1,3–2,3 s.
- **Sin transiciones, sin zooms con keyframes y sin animaciones de CapCut.**

## Estructura narrativa
1. **Gancho (0–6 s):** frase polémica o pregunta + la imagen que la prueba.
2. **Ancla de la serie (3–14 s):** "Hoy es el día N de 30…", casi siempre sobre negro o destello, con el "N de 30" más grande.
3. **Lo que pasó hoy.**
4. **Giro** ("pero…", "ENTONCES…"): aquí caen la pantalla negra, el corte de música y el riser.
5. **Lección:** un principio en frases cortas.
6. **Puente a la meta del reto.**
7. **Cierre:** "sígueme" al principio de la serie; después "comenta ___ + envíale este video a…".

## La firma
- **Pantallas negras con la frase fuerte** apilada en diagonal (4–12 por video): el hueco va en la pista principal.
- **Destellos blancos** (PNG blanco) de 0,4–2 s con el texto en negro, justo después de la versión blanca sobre negro: efecto de inversión.
- **Subtítulo** de 2–3 palabras en Montserrat blanca con sombra, que cambia de altura con cada plano (y ≈ +0,52 / −0,50). Las frases fuertes, más grandes y sobre negro al centro.
- **Una canción por bloque entre pantallas negras:** cambia el ritmo en cada negro y da dinamismo. La que sale termina seca en su negro y la siguiente entra cuando vuelve la imagen, en su golpe. Risers con el pico en cada negro.

## Lo que pidió el aprobado
- **Los planos horizontales NO se recortan a 9:16:** van completos, ajustados al ancho, con negro arriba y abajo. Los textos van en las franjas, pegados a la imagen (y ±0,40 los subtítulos, ±0,45 los grandes). Los verticales, a pantalla completa.
- Con el plano completo, una toma lejana no se lee: elige tomas cercanas.
- **La imagen ilustra la frase literal** (decisión = entrar al agua fría; dinero = números), no solo la emoción.
- **Conexión:** primero el celular vertical para los momentos importantes. La persona tiene que verse en su propia historia.
- **La locución va COMPLETA:** nunca se quitan frases del guion para acortar; solo reinicios y tomas repetidas.
- **Sin instrucciones de escenario** ("¡Grítalo!", cuentas regresivas) como sonido real.
- **Música dinámica y conocida** (tipo "Mr. Blue Sky"); las canciones planas no conectan. Densa o no, la **voz va 8–10 dB por encima** donde se habla (`nivelar_musica.py`).
- **Repaso de 30 cortes** al final ("Estos fueron 30 días…"), en orden cronológico, al pulso de la canción (corcheas y luego semicorcheas hasta el negro).
- **Silencios:** la música puede callarse en una frase clave (con un reverse cymbal que termina en el corte) y retomar; la lección puede ir solo con la voz.
- **Los huecos que deja la persona** al recortar son para material nuevo, alineado a los trozos de subtítulo.

## Cómo se arma
El kit no trae los guiones de armado de la serie original (tenían el guion y las tomas del cliente). Estos son los pasos, con las herramientas generales y los modelos de `<EDICIONES>\modelos\`:
1. Voz: `transcribe.py` → `voz_cortes.json` (última toma buena, cortes en silencio medido).
2. `montaje.py` → planos anclados a las palabras (centro de recorte y zoom); `verificar_planos.py` saca hojas con la ventana 9:16 dibujada.
3. `textos.py` → texto exacto del guion alineado a la voz, pilas en negro y blanco, ancho ≤ 84 %.
4. `audio.py` → música medida tramo a tramo y efectos con el pico en la pantalla; `nivelar_musica.py`.
5. `preview.py` → vista previa. Para revisar sincronía, saca cuadros con `-ss` exacto (una hoja con `fps=1/1.5` se corre ~0,75 s).
6. `armar.py` solo para el primer armado (clona las piezas del molde "0928 (1)"). Con el proyecto ya editado por la persona: `tomas_en_proyecto.py`, `musica_en_proyecto.py` y `render_tramo.py` para ver un tramo. Nunca `armar.py` otra vez.
7. Auditoría antes de cada entrega: estabilidad y luz por plano (`estabilidad.py`), repetidos con otros videos, cortes en el pulso (`cortes_vs_pulso.py`), vacíos de la mezcla.
