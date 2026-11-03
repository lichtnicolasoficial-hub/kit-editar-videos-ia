# Instala el kit del curso (skill editar-videos) en este computador.
# Uso: doble clic en instalar.bat, o:
#   powershell -ExecutionPolicy Bypass -File instalar.ps1 [-Ediciones <carpeta>] [-Skills <carpeta>]
# Copia la skill a ~\.claude\skills\editar-videos, las herramientas a la carpeta Ediciones y deja los proyectos
# molde de CapCut listos para instalar_plantillas.py. Nunca pisa editor.json, aprendido.md, aprobados.md ni mis-formatos\.
param(
    [string]$Ediciones = (Join-Path ([Environment]::GetFolderPath("MyDocuments")) "Ediciones"),
    [string]$Skills = (Join-Path $HOME ".claude\skills")
)
$ErrorActionPreference = "Stop"
$kit = $PSScriptRoot
$utf8 = New-Object System.Text.UTF8Encoding $false
$skill = Join-Path $Skills "editar-videos"
$propios = @("editor.json", "aprendido.md", "aprobados.md")

function Copiar($desde, $hacia, [string[]]$extra = @()) {
    # robocopy: /E subcarpetas; codigos < 8 = bien
    $rc = @($desde, $hacia, "/E", "/NFL", "/NDL", "/NJH", "/NJS", "/NP") + $extra
    robocopy @rc | Out-Null
    if ($LASTEXITCODE -ge 8) { throw "No se pudo copiar $desde a $hacia (robocopy $LASTEXITCODE)" }
}

Write-Host "Kit del curso: editar-videos"
Write-Host "  Ediciones: $Ediciones"
Write-Host "  Skill:     $skill"

# 0) en el computador del editor original no se instala: pisaria su skill
$ed = Join-Path $skill "editor.json"
if (Test-Path $ed) {
    $cfg = Get-Content $ed -Raw -Encoding UTF8 | ConvertFrom-Json
    if ($cfg.editor_original -eq $true) {
        Write-Host ""
        Write-Host "Este es el computador del editor original: su skill editar-videos no se reemplaza con la del curso."
        Write-Host "No se instalo nada."
        exit 1
    }
}

# 1) skills de un kit anterior que esta skill reemplaza: se guardan aparte, no se borran
$respaldo = Join-Path $Ediciones ("backups\skills-anteriores-" + (Get-Date -Format "yyyyMMdd-HHmmss"))
foreach ($vieja in @("reel-desde-cero", "reel-imagenes-rostro")) {
    $p = Join-Path $Skills $vieja
    if (Test-Path $p) {
        New-Item -ItemType Directory -Force $respaldo | Out-Null
        Move-Item $p (Join-Path $respaldo $vieja)
        Write-Host "  skill $vieja guardada en $respaldo (ahora va dentro de editar-videos)"
    }
}

# 2) la skill: las carpetas del kit se reemplazan completas; lo propio de la persona no se toca
$origen = Join-Path $kit "skills\editar-videos"
New-Item -ItemType Directory -Force $skill | Out-Null
foreach ($sub in @("estilos", "references", "assets", "kit")) {
    Copiar (Join-Path $origen $sub) (Join-Path $skill $sub) @("/PURGE")
}
Get-ChildItem $origen -File | Where-Object { $propios -notcontains $_.Name } | ForEach-Object {
    Copy-Item $_.FullName (Join-Path $skill $_.Name) -Force
}
foreach ($a in @("aprendido.md", "aprobados.md")) {
    if (-not (Test-Path (Join-Path $skill $a))) { Copy-Item (Join-Path $origen $a) (Join-Path $skill $a) }
}
New-Item -ItemType Directory -Force (Join-Path $skill "mis-formatos") | Out-Null

# 3) herramientas, estilo y scripts modelo
Copiar (Join-Path $kit "Ediciones") $Ediciones
New-Item -ItemType Directory -Force (Join-Path $Ediciones "musica") | Out-Null
New-Item -ItemType Directory -Force (Join-Path $Ediciones "backups") | Out-Null

# 4) proyectos molde de CapCut, a la espera de instalar_plantillas.py
Copiar (Join-Path $kit "plantillas-capcut") (Join-Path $Ediciones "kit\plantillas-capcut")

# 5) editor.json (solo si no existe)
if (-not (Test-Path $ed)) {
    $nuevo = [ordered]@{
        instalacion_pendiente = $true
        sistema = "windows"
        ediciones = $Ediciones
        musica = (Join-Path $Ediciones "musica")
        python = "python"
        sfx = ""
        luts = ""
        exportar = "preguntar"
        notas = "Instalado con el kit del curso el $(Get-Date -Format 'yyyy-MM-dd')."
    }
    [IO.File]::WriteAllText($ed, ($nuevo | ConvertTo-Json), $utf8)
    Write-Host "  editor.json creado"
} else {
    Write-Host "  editor.json ya existia: no se toco (tampoco aprendido.md, aprobados.md ni mis-formatos)"
}

Write-Host ""
Write-Host "Listo. Cierra CapCut, abre Claude Code y escribe:  /editar-videos"
Write-Host "La primera vez, Claude revisa Python, ffmpeg y CapCut, pone los proyectos molde y te pregunta por tu primer video."
