@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo.
echo   Mesure de l'adherence - Assetto Corsa doit tourner, session en cours.
echo.
python mesurer_adherence.py
if errorlevel 1 (
  echo.
  echo   Ca n'a pas marche. Lis POUR_SULLAYMAN.md, section "Si ca ne marche pas".
)
echo.
pause
