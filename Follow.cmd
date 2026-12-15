@echo off
setlocal
cd /d "%~dp0"
python manage.py install --follow
if errorlevel 1 (
  pause
  exit /b 1
)
echo Reload the subscription in Verge after installation. Keep this window open.
python follow.py
if errorlevel 1 pause
