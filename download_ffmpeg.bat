@echo off
echo ========================================
echo FFmpeg Downloader for YouTube Downloader
echo ========================================
echo.

set FFMPEG_DIR=ffmpeg
set BIN_DIR=%FFMPEG_DIR%\bin

if exist "%BIN_DIR%\ffmpeg.exe" (
    echo FFmpeg already exists in %BIN_DIR%
    echo.
    pause
    exit /b 0
)

echo This script will download FFmpeg to %FFMPEG_DIR%\bin
echo.
echo Downloading FFmpeg...
echo.

REM Create directories
if not exist "%BIN_DIR%" mkdir "%BIN_DIR%"

REM Download FFmpeg using PowerShell
powershell -Command "& {[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; $ProgressPreference = 'SilentlyContinue'; Invoke-WebRequest -Uri 'https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip' -OutFile 'ffmpeg-temp.zip'}"

if not exist "ffmpeg-temp.zip" (
    echo.
    echo ERROR: Failed to download FFmpeg.
    echo Please download manually from: https://www.gyan.dev/ffmpeg/builds/
    echo Extract the zip and copy ffmpeg.exe and ffprobe.exe to %BIN_DIR%
    echo.
    pause
    exit /b 1
)

echo.
echo Extracting FFmpeg...
powershell -Command "Expand-Archive -Path 'ffmpeg-temp.zip' -DestinationPath 'ffmpeg-temp' -Force"

REM Find and copy ffmpeg.exe and ffprobe.exe
for /r "ffmpeg-temp" %%f in (ffmpeg.exe) do (
    copy "%%f" "%BIN_DIR%\ffmpeg.exe" >nul
    echo Found ffmpeg.exe
)
for /r "ffmpeg-temp" %%f in (ffprobe.exe) do (
    copy "%%f" "%BIN_DIR%\ffprobe.exe" >nul
    echo Found ffprobe.exe
)

REM Cleanup
rmdir /s /q "ffmpeg-temp" 2>nul
del "ffmpeg-temp.zip" 2>nul

if exist "%BIN_DIR%\ffmpeg.exe" (
    echo.
    echo SUCCESS! FFmpeg has been downloaded to %BIN_DIR%
    echo You can now run the downloader.
    echo.
) else (
    echo.
    echo ERROR: Could not extract ffmpeg.exe
    echo Please download manually from: https://www.gyan.dev/ffmpeg/builds/
    echo Extract the zip and copy ffmpeg.exe and ffprobe.exe to %BIN_DIR%
    echo.
)

pause



