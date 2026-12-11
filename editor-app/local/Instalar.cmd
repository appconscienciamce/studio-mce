@echo off
title Tu Editor Consciente - instalacion
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0instalar.ps1" %*
echo.
pause
