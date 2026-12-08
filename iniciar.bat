@echo off
rem ==================================================================
rem  Inicia l'aplicació dels agents d'estudi.
rem  Abans, cal haver executat instal·lar.bat una vegada.
rem ==================================================================

rem --- Preparació: accents a la consola i carpeta del projecte ---
chcp 65001 >nul
cd /d "%~dp0"
title Agents d'estudi

rem --- 1. L'entorn virtual ha d'existir ---
if not exist ".venv\Scripts\python.exe" (
    echo.
    echo  El programa encara no està instal·lat.
    echo  Fes doble clic a instal·lar.bat i després torna a obrir aquest fitxer.
    goto :error
)

rem --- 2. Ollama: si no està en marxa, l'engeguem ---
set "OLLAMA="
where ollama >nul 2>nul && set "OLLAMA=ollama"
if not defined OLLAMA if exist "%LOCALAPPDATA%\Programs\Ollama\ollama.exe" set "OLLAMA=%LOCALAPPDATA%\Programs\Ollama\ollama.exe"
if not defined OLLAMA (
    echo.
    echo  FALTA OLLAMA. Descarrega'l de https://ollama.com/download i instal·la'l.
    goto :error
)
"%OLLAMA%" list >nul 2>nul
if errorlevel 1 (
    echo  Engegant Ollama...
    start "" /min "%OLLAMA%" serve
    for /l %%i in (1,1,20) do (
        rem Espera 1 segon: ping funciona també si l'entrada està redirigida
        ping -n 2 127.0.0.1 >nul
        "%OLLAMA%" list >nul 2>nul && goto :ollama_ok
    )
    echo.
    echo  OLLAMA NO RESPON. Obre l'aplicació Ollama des del menú Inicia i torna-ho a provar.
    goto :error
)
:ollama_ok

rem --- 3. Obrim l'aplicació ---
rem Streamlit s'executa en mode "headless" (sense preguntes a la consola) i
rem obrim nosaltres el navegador al cap d'uns 4 segons, quan ja està en marxa.
echo.
echo  Obrint l'aplicació a http://localhost:8501
echo  No tanquis aquesta finestra mentre facis servir el programa.
echo.
start "" /b cmd /c "ping -n 5 127.0.0.1 >nul & start http://localhost:8501"
".venv\Scripts\python.exe" -m streamlit run app.py --server.headless true
exit /b 0

:error
echo.
pause
exit /b 1
