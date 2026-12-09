# Bloqueo duro con el Firewall de Windows: el Python de ESTA carpeta no puede
# salir a internet, pero sí hablar con LM Studio en 127.0.0.1.
# Se ejecuta como administrador (clic derecho > Ejecutar con PowerShell, acepta el aviso).
# Para quitarlo: "Firewall - permitir internet.ps1".
param([switch]$IncluirLMStudio)

if (-not ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    $extra = if ($IncluirLMStudio) { "-IncluirLMStudio" } else { "" }
    Start-Process powershell -Verb RunAs -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File `"$PSCommandPath`" $extra"
    exit
}

$carpeta = Split-Path -Parent $PSCommandPath
$programas = @("$carpeta\python\python.exe", "$carpeta\python\pythonw.exe")
if ($IncluirLMStudio) {
    $programas += Get-ChildItem "$env:LOCALAPPDATA\Programs\LM Studio" -Recurse -Filter "*.exe" -ErrorAction SilentlyContinue | ForEach-Object FullName
}

# Todo menos loopback (127.0.0.0/8 y ::1)
$remotas = @("0.0.0.0-126.255.255.255", "128.0.0.0-255.255.255.255",
             "::2-ffff:ffff:ffff:ffff:ffff:ffff:ffff:ffff")

Get-NetFirewallRule -Group "Agentes LangGraph" -ErrorAction SilentlyContinue | Remove-NetFirewallRule
foreach ($p in $programas) {
    New-NetFirewallRule -DisplayName "Agentes LangGraph - bloquear $(Split-Path -Leaf $p)" -Group "Agentes LangGraph" `
        -Direction Outbound -Action Block -Program $p -RemoteAddress $remotas -Profile Any | Out-Null
    Write-Host "Bloqueado: $p"
}
Write-Host "`nListo. Los agentes ya no pueden salir a internet." -ForegroundColor Green
Read-Host "Pulsa Enter para cerrar"
