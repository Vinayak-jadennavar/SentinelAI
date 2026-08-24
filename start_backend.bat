@echo off
title SentinelAI Backend
cd /d "%~dp0"
python -m pip install -r requirements.txt
python backend/main.py
pause
