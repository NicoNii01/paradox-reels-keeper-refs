@echo off
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0PARADOX_FIX_EVERYTHING.ps1" -Folder "%~dp0"
