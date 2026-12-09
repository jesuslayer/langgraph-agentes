@echo off
rem Chat en consola. Uso: doble clic (agente con herramientas) o "chat.bat agente_simple"
cd /d "%~dp0"
"python\python.exe" chat.py %*
pause
