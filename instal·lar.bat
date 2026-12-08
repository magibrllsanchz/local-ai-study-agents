@echo off
rem ==================================================================
rem  Instal·lació dels agents d'estudi
rem  Fes-hi doble clic una sola vegada. Necessita connexió a internet.
rem  Python i Ollama s'han d'instal·lar abans, a part.
rem ==================================================================

rem --- Preparació: accents a la consola i carpeta del projecte ---
chcp 65001 >nul
setlocal EnableDelayedExpansion
cd /d "%~dp0"
title Instal·lació - Agents d'estudi

echo.
echo  ============================================
echo   Instal·lació dels agents d'estudi
echo  ============================================
echo.

rem --- 1. Python (3.10 o més nou) ---
rem Primer provem el llançador "py" i després "python". La comprovació de la
rem versió evita també la drecera de Windows que obre la Microsoft Store.
echo [1/6] Comprovant Python...
set "PYTHON="
py -3 -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>nul && set "PYTHON=py -3"
if not defined PYTHON (
    python -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>nul && set "PYTHON=python"
)
if not defined PYTHON (
    echo.
    echo  FALTA PYTHON ^(versió 3.10 o més nova^).
    echo  1. Descarrega'l de https://www.python.org/downloads/
    echo  2. A la primera pantalla de l'instal·lador, marca la casella
    echo     "Add python.exe to PATH".
    echo  3. Torna a executar aquest fitxer.
    goto :error
)
for /f "delims=" %%v in ('%PYTHON% --version') do echo       %%v trobat.

rem --- 2. Ollama (instal·lat i en marxa) ---
echo [2/6] Comprovant Ollama...
set "OLLAMA="
where ollama >nul 2>nul && set "OLLAMA=ollama"
if not defined OLLAMA if exist "%LOCALAPPDATA%\Programs\Ollama\ollama.exe" set "OLLAMA=%LOCALAPPDATA%\Programs\Ollama\ollama.exe"
if not defined OLLAMA (
    echo.
    echo  FALTA OLLAMA.
    echo  1. Descarrega'l de https://ollama.com/download i instal·la'l.
    echo  2. Torna a executar aquest fitxer.
    goto :error
)
rem Si Ollama no respon, l'engeguem i esperem fins a 20 segons.
"%OLLAMA%" list >nul 2>nul
if errorlevel 1 (
    echo       Engegant Ollama...
    start "" /min "%OLLAMA%" serve
    for /l %%i in (1,1,20) do (
        rem Espera 1 segon: ping funciona també si l'entrada està redirigida
        ping -n 2 127.0.0.1 >nul
        "%OLLAMA%" list >nul 2>nul && goto :ollama_ok
    )
    echo.
    echo  OLLAMA NO RESPON. Obre l'aplicació Ollama des del menú Inicia
    echo  i torna a executar aquest fitxer.
    goto :error
)
:ollama_ok
echo       Ollama en marxa.

rem --- 3. Entorn virtual (carpeta .venv amb les biblioteques del programa) ---
echo [3/6] Preparant l'entorn virtual...
if not exist ".venv\Scripts\python.exe" (
    %PYTHON% -m venv .venv
    if errorlevel 1 (
        echo  No s'ha pogut crear l'entorn virtual.
        goto :error
    )
    echo       Entorn creat.
) else (
    echo       L'entorn ja existia.
)

rem --- 4. Dependències (requirements.txt) ---
echo [4/6] Instal·lant les biblioteques (pot tardar uns minuts)...
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -q -r requirements.txt
if errorlevel 1 (
    echo.
    echo  No s'han pogut instal·lar les biblioteques.
    echo  Comprova la connexió a internet i torna-ho a provar.
    goto :error
)
echo       Fet.

rem --- 5. Mermaid (per dibuixar els diagrames sense internet) ---
echo [5/6] Descarregant Mermaid...
".venv\Scripts\python.exe" -m scripts.get_mermaid
if errorlevel 1 (
    echo       AVÍS: no s'ha pogut descarregar. Els diagrames es mostraran com a codi.
    echo       Ho pots tornar a provar més tard executant aquest fitxer.
)

rem --- 6. Model de llenguatge ---
rem Si ja hi ha algun model a Ollama, no en baixem cap: es podrà triar a l'aplicació.
echo [6/6] Comprovant els models d'Ollama...
set "COUNT=0"
for /f "skip=1 tokens=1" %%m in ('"%OLLAMA%" list') do (
    set /a COUNT+=1
    echo       - %%m
)
if !COUNT! gtr 0 (
    echo       Ja tens !COUNT! model^(s^). No cal baixar-ne cap.
    goto :done
)
echo.
echo  No tens cap model instal·lat.
echo  Recomanat: qwen3.5:4b ^(uns 3,4 GB, adequat per a ordinadors de 16 GB de RAM^).
echo  Si en vols un altre, escriu-ne el nom tal com surt a https://ollama.com/library
echo.
set "MODEL="
set /p "MODEL=Prem Enter per baixar qwen3.5:4b o escriu el nom d'un altre model: "
if not defined MODEL set "MODEL=qwen3.5:4b"
"%OLLAMA%" pull "!MODEL!"
if errorlevel 1 (
    echo.
    echo  No s'ha pogut baixar el model "!MODEL!". Comprova el nom i la connexió.
    goto :error
)

:done
echo.
echo  ============================================
echo   Instal·lació completada.
echo   Per obrir l'aplicació, fes doble clic a iniciar.bat
echo  ============================================
echo.
pause
exit /b 0

:error
echo.
echo  La instal·lació no s'ha completat.
echo.
pause
exit /b 1
