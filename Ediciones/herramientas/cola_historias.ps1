# Crea en CapCut las historias de un spec (una por plan) y un video de revision por historia (se revisa en el chat).
# Uso: .\cola_historias.ps1 -Spec ..\historias-cena\v2\spec_t2.json -Proy ..\historias-cena\v2\proyectos
param([string]$Spec = "..\historias-cena\spec.json", [string]$Proy = "..\historias-cena\proyectos")
$env:Path = [Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [Environment]::GetEnvironmentVariable("Path","User")
Set-Location $PSScriptRoot
$s = Get-Content $Spec -Raw -Encoding UTF8 | ConvertFrom-Json
while (Get-Process CapCut -ErrorAction SilentlyContinue) { Start-Sleep -Seconds 10 }
foreach ($h in $s.historias) {
    $n = $h.nombre.Replace(" · ", " - ")
    "########## $n"
    python -X utf8 build_draft.py "$Proy\$($h.id)\plan.json" $n | Select-Object -Last 1
    python -X utf8 validate_draft.py $n | Select-String "ERRORES|duracion"
    python -X utf8 preview_historia.py "$Proy\$($h.id)\plan.json" "$Proy\$($h.id)\revision.mp4"
}
"COLA HISTORIAS TERMINADA $(Get-Date -Format HH:mm:ss)"
