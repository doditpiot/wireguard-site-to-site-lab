@echo off
REM Validate the project structure and generated WireGuard configs.
REM Author: HAMAILI Ahmed-Imad

cd /d "%~dp0\..\.."
python tools\validate_project.py
