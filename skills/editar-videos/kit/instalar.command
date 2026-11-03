#!/bin/bash
# Instala el kit del curso (skill editar-videos) en un Mac.
# Uso: doble clic (si el Mac no lo deja abrir: clic derecho > Abrir), o en Terminal:
#   bash instalar.command [<carpeta Ediciones>] [<carpeta de skills>]
# Copia la skill a ~/.claude/skills/editar-videos, las herramientas a ~/Documents/Ediciones y deja los proyectos
# molde de CapCut listos para instalar_plantillas.py. Nunca pisa editor.json, aprendido.md, aprobados.md ni mis-formatos/.
set -e
KIT="$(cd "$(dirname "$0")" && pwd)"
EDICIONES="${1:-$HOME/Documents/Ediciones}"
SKILLS="${2:-$HOME/.claude/skills}"
SKILL="$SKILLS/editar-videos"
ORIGEN="$KIT/skills/editar-videos"

copiar() {  # copia el contenido de $1 dentro de $2, sin borrar lo que ya hay en $2
    mkdir -p "$2"
    (cd "$1" && tar cf - .) | (cd "$2" && tar xf -)
}

echo "Kit del curso: editar-videos (Mac)"
echo "  Ediciones: $EDICIONES"
echo "  Skill:     $SKILL"

# 0) en el computador del editor original no se instala: pisaria su skill
if [ -f "$SKILL/editor.json" ] && grep -q '"editor_original": *true' "$SKILL/editor.json"; then
    echo ""
    echo "Este es el computador del editor original: su skill editar-videos no se reemplaza con la del curso."
    echo "No se instalo nada."
    exit 1
fi

# 1) skills de un kit anterior que esta skill reemplaza: se guardan aparte, no se borran
RESPALDO="$EDICIONES/backups/skills-anteriores-$(date +%Y%m%d-%H%M%S)"
for vieja in reel-desde-cero reel-imagenes-rostro; do
    if [ -d "$SKILLS/$vieja" ]; then
        mkdir -p "$RESPALDO"
        mv "$SKILLS/$vieja" "$RESPALDO/$vieja"
        echo "  skill $vieja guardada en $RESPALDO (ahora va dentro de editar-videos)"
    fi
done

# 2) la skill: las carpetas del kit se reemplazan completas; lo propio de la persona no se toca
mkdir -p "$SKILL"
for sub in estilos references assets kit; do
    rm -rf "$SKILL/$sub"
    copiar "$ORIGEN/$sub" "$SKILL/$sub"
done
for f in "$ORIGEN"/*; do
    [ -f "$f" ] || continue
    n="$(basename "$f")"
    case "$n" in
        editor.json) continue ;;
        aprendido.md|aprobados.md) [ -f "$SKILL/$n" ] && continue ;;
    esac
    cp "$f" "$SKILL/$n"
done
mkdir -p "$SKILL/mis-formatos"

# 3) herramientas, estilo y modelos
copiar "$KIT/Ediciones" "$EDICIONES"
mkdir -p "$EDICIONES/musica" "$EDICIONES/backups"

# 4) proyectos molde de CapCut, a la espera de instalar_plantillas.py
copiar "$KIT/plantillas-capcut" "$EDICIONES/kit/plantillas-capcut"

# 5) editor.json (solo si no existe)
if [ ! -f "$SKILL/editor.json" ]; then
    cat > "$SKILL/editor.json" <<FIN
{
  "instalacion_pendiente": true,
  "sistema": "mac",
  "ediciones": "$EDICIONES",
  "musica": "$EDICIONES/musica",
  "python": "$EDICIONES/.venv/bin/python",
  "sfx": "",
  "luts": "",
  "exportar": "preguntar",
  "notas": "Instalado con el kit del curso el $(date +%Y-%m-%d)."
}
FIN
    echo "  editor.json creado"
else
    echo "  editor.json ya existia: no se toco (tampoco aprendido.md, aprobados.md ni mis-formatos)"
fi

echo ""
echo "Listo. Cierra CapCut, abre Claude Code y escribe:  /editar-videos"
echo "La primera vez, Claude revisa Python, ffmpeg y CapCut, pone los proyectos molde y te pregunta por tu primer video."
