@echo off
cd /d "%~dp0"
py -m pip install -r requirements.txt
if errorlevel 1 goto fail
py main.py
if errorlevel 1 goto fail
exit /b 0
:fail
echo Installation or launch failed. Check that Python is installed.
pause
exit /b 1
