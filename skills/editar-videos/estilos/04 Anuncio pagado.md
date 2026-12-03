# 04 · Anuncio pagado (pauta) y anuncio "orgánico"

**Qué es:** un anuncio para pauta pagada (vender un evento, un producto o un servicio) con una persona hablando a cámara, y su versión "orgánica" de una sola toma (por ejemplo, grabada en casa).

**Para un evento online** (gancho en MAYÚSCULAS, logo en cada mención y llamado a la acción en el color de la marca), usa el [17](17%20Anuncio%20de%20evento%20online.md).

**Pedir al empezar:** el clip, el logo en PNG (con fondo transparente), el póster o la imagen de cierre, las tomas de apoyo de impacto y **música con licencia libre**, porque es pauta pagada.

## Pauta 3:4
Se empieza **siempre** desde `<EDICIONES>\estilo\plantilla_pauta.json` (cópiala como `config.json` de la carpeta de trabajo y llena lo de esa marca).
- **Formato:** 3:4 (lienzo del proyecto molde "1011", escala base 1,38).
- **Sin zoom, sin cortes exagerados** (pausas de máximo 0,9 s): en un anuncio el mensaje tiene que entenderse a la primera.
- **Subtítulos:** minúsculas, sin puntuación, escala 1,207, y −0,29 (debajo del mentón; revisa el contraste con la ropa). Sin animación de entrada (entran por corte).
  - Las frases fijas van juntas en una línea (`subs_juntas`): el nombre de la marca, la fecha, "ver más", "dale al botón".
- **Logo:** cuando la persona dice el nombre de la marca, el logo reemplaza ese subtítulo durante ~0,6–0,9 s (`logo` en config: `de_proyecto` "1010 (2)", `frase` con las palabras de la marca en minúsculas, `dur_min`, `ajustes` por PNG y `carpeta`). El molde "1010 (2)" trae el logo en dos imágenes: **`logo1.png`** (arriba) y **`logo2.png`** (abajo). Guarda los PNG de la marca con esos nombres en una carpeta y pon esa carpeta en `logo.carpeta`; si el logo es una sola imagen, deja `logo2.png` transparente. Grande y en la mitad de arriba, sin tapar la cara: en el anuncio aprobado, "logo más grande y más abajo" fue una de las correcciones.
- **Tomas de impacto JUSTO después del logo,** no al final: 3 tomas seguidas de ~1,1–1,4 s sobre los datos (fecha, lugar, qué incluye), con `broll_tras_logo`. El cierre se queda en quien habla.
  - Variante por probar: una mini-ráfaga de trailer (3–6 planos de 0,3–0,5 s) en lugar de las 3 tomas.
- **Cierre:** el póster los últimos 5 s, escalado para que se vea completo, con un impacto de sonido.
- **Música:** épica suave que crece (con licencia libre), niveles [-27.5, -28.5, -28.5] LUFS, fundido de 2,7 s.

## Anuncio "orgánico" (una toma)
- Sin zooms, sin cortes exagerados, con subtítulos y música.
- La versión 2 del aprobado sumó el logo y 2–3 tomas de impacto al final.

## Errores que ya costaron correcciones
- **Música con derechos en un anuncio pagado:** las plataformas bajan o silencian el anuncio. Solo licencia libre.
- **Animaciones:** solo curvas suaves en lo acordado. Nada de efectos de texto llamativos.
- **Logo chico o encima de la cara.**

## Cómo se arma
1. `config.json` desde `plantilla_pauta.json`: carpeta, `camara_mic`, `wav_mic`, `keep`, `correcciones_texto`, `subs_juntas`, `logo`, `broll_tras_logo`, `cierre`, música.
2. Transcribir → `plan_edit.py` → vista previa → `build_draft.py` → `validate_draft.py`.
3. Después de que la persona exporte, compara su versión con el plan (`volcar_proyecto.py`) para aprender lo que cambió.
