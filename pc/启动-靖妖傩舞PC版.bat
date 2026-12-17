@echo off
chcp 65001 >nul
cd /d "%~dp0"
python qingyu_pc.py %*
pause
