@echo off
rem Arranca el servidor de LM Studio y carga Qwen3.5 9B (buen uso de herramientas)
"%USERPROFILE%\.lmstudio\bin\lms.exe" server start
"%USERPROFILE%\.lmstudio\bin\lms.exe" load qwen/qwen3.5-9b --yes
rem Para agentes grandes, quita "rem" de la linea de abajo y pon "rem" en la de arriba:
rem "%USERPROFILE%\.lmstudio\bin\lms.exe" load qwen/qwen3.5-35b-a3b --yes
pause
