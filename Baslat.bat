@echo off
chcp 65001 >nul
title Futbol Analiz Stüdyosu
cd /d "%~dp0"
python desktop_app.py
if errorlevel 1 pause
