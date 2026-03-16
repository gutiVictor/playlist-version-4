@echo off
chcp 65001 >nul
title YouTube MP3 Downloader
echo ========================================
echo  YouTube Playlist to MP3 Downloader
echo ========================================
echo.

REM Verificar si Python está instalado
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python no esta instalado.
    echo Por favor instala Python desde: https://python.org
    echo.
    pause
    exit /b 1
)

REM Ejecutar el programa
echo Iniciando programa...
python "%~dp0youtube_mp3_downloader_gui.py"

pause
