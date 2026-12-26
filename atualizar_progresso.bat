@echo off
cd /d "%~dp0"
where py >nul 2>nul && (py atualizar_progresso.py) || (python atualizar_progresso.py)
pause
