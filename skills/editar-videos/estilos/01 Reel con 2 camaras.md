# 01 · Reel con 2 cámaras (hablando a cámara)

**Qué es:** reel de Instagram donde una persona habla a cámara, grabada con dos cámaras a la vez (o con una). Directo, para enseñar algo o motivar con energía.

**Pedir al empezar:** los clips de las 2 cámaras (o de 1), la canción, la palabra del cierre ("comenta la palabra ___") o si va sin cierre, y si quiere también una versión corta.

## Formato
- 9:16, 1080×1920, 30 fps.
- Material: dos celulares en 4K/60 grabando a la vez. La cámara del micrófono manda el audio; la otra es el segundo ángulo.
- **Con una sola cámara también funciona:** los planos "B" son la misma cámara con zoom ×1,3.

## Imagen y ritmo
- **Alternancia A/B estricta,** empezando por la cámara del micrófono.
- **Clips de 2–5 s.** Para alguien de ritmo rápido, máximo 4 s (`ritmo.max_clip` 4.0).
- **Zooms con keyframes** 1.0 ↔ 1.2 en muchos clips, más un zoom de énfasis en la palabra clave.
- **Sin tomas de stock:** el video es la persona.

## Subtítulos
- Montserrat blanca, centrada, 2–3 palabras, mayúscula inicial y puntuación.
- Sin color, con sombra suave.
- Una palabra clave grande con zoom de énfasis (`notas.json`: `enfasis_max`, `resaltar_forzar`, `no_resaltar`).
- Sin títulos de gancho; las líneas no dejan palabras cortas solas ni terminan en que/de/y; los nombres propios van juntos.

## Cierre
- "Comenta la palabra…" con la palabra grande al final, en mayúsculas (una palabra corta: EVENTO, NIVEL, SEGUIR). Entrada "Enfoque brillante".
- Puede ir sin cierre o con un texto propio (`cta.texto`).
- Cola después del cierre ≈ 0,3 s.

## Sonido
- **Voz** igualada por clip, sin cortes bruscos.
- **Efectos:** 4–7 por video, sutiles y variados (risers, whoosh, impactos), con el pico sobre la frase (`sfx`, `sfx_enfasis` en config).
- **Música:** piano u orquesta emotiva o épica, más alta al inicio y más baja bajo la voz (`musica_lufs` ≈ [-28.5, -29.5, -30.5]), con fundido final.
- **Variante con golpe:** para música más rápida e impactante, `musica_modo "golpe"` hace que el golpe fuerte (después de un silencio) caiga sobre la palabra del cierre (`golpes_musica.py`), y `cortes_al_ritmo` desliza los cambios de cámara a los golpes.

## Errores que ya costaron correcciones
- **Repeticiones que Whisper ocultaba:** ciclo de verificación hasta que no queda ninguna.
- **Cortes bruscos:** `CORTES BRUSCOS = 0`.
- **Micrófono equivocado:** un reel salió con el audio del cuarto. Siempre `cual_es_mic.py`.
- **Sincronía de cámaras con el signo al revés:** `offset_b` = **−k**. Confírmalo con la vista (`check_sync_visual.py`), que acierta ~45 ms mejor que el audio.
- "esperando. Esperando" (eco entre frases) no es una repetición.
- **Videos largos** (80 s o más): ofrecer una versión más corta.

## Cómo se arma
1. Sincronizar cámaras: `sync.py` / `sync_video.py` → `check_sync_visual.py`.
2. Elegir el micrófono: `cual_es_mic.py`. Si está en la cámara B, usa `voz_camara`.
3. Transcribir: wav 16 kHz → `transcribe.py` (corta en pausas para no juntar repeticiones).
4. `config.json` copiado de `<EDICIONES>\modelos\configs\01 reel con 2 camaras.json` (llena carpeta, cámaras, offset, keep, correcciones, cierre, efectos y música) + `notas.json`.
5. `plan_edit.py <workdir>` → `verify_cut.py` → `repeats_to_exclusions.py` → `plan_edit.py`, hasta 0 repeticiones y 0 cortes bruscos.
6. Vista previa con `planilla.py` → mirar cuadros.
7. `build_draft.py` → `validate_draft.py` → `check_sync.py`.
8. Versión corta si aplica: `keep_corta` + `plan_edit.py <workdir> corta`.
