@echo off
chcp 65001 >nul
set PYTHONIOENCODING=utf-8
title SiaiLon-1
wsl.exe -d SiaiLon -- bash /mnt/d/XY/SiaiLon-1/scripts/start_siailon02_fast.sh
if errorlevel 1 echo If WSL says access denied, right-click this file and Run as administrator.
echo.
pause