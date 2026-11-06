# Programa el relevo diario de precios del SISAP en este equipo (Windows), sin ventanas.
# Uso (PowerShell):  powershell -ExecutionPolicy Bypass -File app\despliegue\programar_relevo.ps1 -Servidor root@IP
# Corre a las 07:00 y, si el equipo estaba apagado, apenas se encienda (StartWhenAvailable).
# Registro: %USERPROFILE%\relevo_precios.log
param(
    [Parameter(Mandatory = $true)][string]$Servidor,
    [string]$Llave = "$env:USERPROFILE\.ssh\contabo_tesis",
    [string]$Hora = "07:00"
)
$backend = Resolve-Path (Join-Path $PSScriptRoot "..\backend")
$pythonw = Join-Path $backend ".venv\Scripts\pythonw.exe"
$script = Join-Path $backend "scripts\relevo_precios.py"
$accion = New-ScheduledTaskAction -Execute $pythonw `
    -Argument "-W ignore `"$script`" --servidor $Servidor --llave `"$Llave`"" -WorkingDirectory $backend
$disparador = New-ScheduledTaskTrigger -Daily -At $Hora
$ajustes = New-ScheduledTaskSettingsSet -StartWhenAvailable -RunOnlyIfNetworkAvailable `
    -ExecutionTimeLimit (New-TimeSpan -Minutes 30) -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 15)
Register-ScheduledTask -TaskName "Tesis - relevo de precios SISAP" -Action $accion -Trigger $disparador `
    -Settings $ajustes -Description "Extrae los precios del SISAP desde Lima y los envía al servidor de la plataforma." `
    -Force | Out-Null
Write-Host "Tarea programada: todos los días a las $Hora (o al encender el equipo si estaba apagado)."
