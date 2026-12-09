@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ============================================
echo   ABRIR LANGGRAPH STUDIO
echo ============================================
echo.
echo  Que pasa si dices S:
echo   - Se abre una pagina web (smith.langchain.com)
echo   - Te pide una cuenta gratis de LangChain
echo   - Tus agentes y conversaciones SE QUEDAN en tu PC
echo   - Los datos de uso estan APAGADOS
echo   - El bloqueo de internet sigue ACTIVO
echo.
echo  Para cerrarlo: cierra esta ventana.
echo.
choice /C SN /M "Abrir Studio"
if errorlevel 2 exit /b
"python\python.exe" studio.py
pause
