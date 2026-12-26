@echo off
cd /d "%~dp0"
git add -A
git status --short
echo.
echo Os arquivos acima vao para o GitHub (publico).
pause
git commit -m "Novo README com foco no Interchange Intro"
git push
pause
