@echo off
cd /d "%~dp0"

REM Busca automáticamente un Python válido con Tkinter en cualquier computadora
python -c "import tkinter" >nul 2>&1 && (
    python -B main.py
    goto :eof
)

py -3 -c "import tkinter" >nul 2>&1 && (
    py -3 -B main.py
    goto :eof
)

if exist "%LOCALAPPDATA%\Python\bin\python.exe" (
    "%LOCALAPPDATA%\Python\bin\python.exe" -B main.py
    goto :eof
)

for /d %%D in ("%LOCALAPPDATA%\Programs\Python\Python3*") do (
    if exist "%%D\python.exe" (
        "%%D\python.exe" -B main.py
        goto :eof
    )
)

echo No se encontro una instalacion completa de Python con Tkinter en esta PC.
pause
