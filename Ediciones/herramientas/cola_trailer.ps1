# Crea el proyecto del trailer en CapCut cuando CapCut se cierre (reemplaza la version anterior: va a la Papelera).
param([string]$Work = "..\trailer-marca", [string]$Nombre = "Trailer Marca")
$env:Path = [Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [Environment]::GetEnvironmentVariable("Path","User")
Set-Location $PSScriptRoot
"esperando a que se cierre CapCut... $(Get-Date -Format HH:mm:ss)"
while (Get-Process CapCut -ErrorAction SilentlyContinue) { Start-Sleep -Seconds 10 }
python -X utf8 trailer.py "$Work\spec.json" $Work | Select-Object -First 1
if (Test-Path "$env:LOCALAPPDATA\CapCut\User Data\Projects\com.lveditor.draft\$Nombre") { python -X utf8 borrar_proyectos.py $Nombre }
python -X utf8 build_draft.py "$Work\plan.json" $Nombre | Select-Object -Last 3
python -X utf8 validate_draft.py $Nombre | Select-String "ERRORES|huecos"
python -X utf8 volcar_proyecto.py $Nombre | Select-String "'audio'|logo1.png|LOGO|IMG_4214"
"COLA TRAILER TERMINADA $(Get-Date -Format HH:mm:ss)"
