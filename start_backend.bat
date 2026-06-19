@echo off
chcp 65001 >nul
cd /d %~dp0backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
