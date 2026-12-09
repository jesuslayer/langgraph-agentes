# Quita las reglas creadas por "Firewall - bloquear internet.ps1".
if (-not ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    Start-Process powershell -Verb RunAs -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File `"$PSCommandPath`""
    exit
}
Get-NetFirewallRule -Group "Agentes LangGraph" -ErrorAction SilentlyContinue | Remove-NetFirewallRule
Write-Host "Reglas eliminadas. Los agentes pueden salir a internet si la app lo permite." -ForegroundColor Yellow
Read-Host "Pulsa Enter para cerrar"
