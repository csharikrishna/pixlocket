@echo off
cd /d "%~dp0"
py -3 app.py %*
if errorlevel 1 (
  echo.
  echo Could not start PixLocket. Check that Python 3.10+ and requirements.txt are installed.
  pause
)
