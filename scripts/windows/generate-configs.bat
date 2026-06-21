@echo off
REM Generate WireGuard configuration files from config\topology.json.
REM Author: HAMAILI Ahmed-Imad

cd /d "%~dp0\..\.."
python -m pip install -r requirements.txt
python tools\generate_configs.py --topology config\topology.json --output generated --force
