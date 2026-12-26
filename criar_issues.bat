@echo off
cd /d "%~dp0"
where gh >nul 2>nul || (echo Falta o GitHub CLI. Instale com: winget install GitHub.cli & pause & exit /b)
gh auth status >nul 2>nul || gh auth login --web
where py >nul 2>nul && (py criar_issues.py) || (python criar_issues.py)
pause
