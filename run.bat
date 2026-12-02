@echo off
title Library Management System
cd /d "%~dp0"

echo ===================================================
echo     Starting Library Management System...
echo ===================================================

if exist "%USERPROFILE%\anaconda3\python.exe" (
    "%USERPROFILE%\anaconda3\python.exe" main.py
) else (
    python main.py
)

pause
