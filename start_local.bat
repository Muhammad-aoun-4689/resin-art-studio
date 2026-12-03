@echo off
REM Quick-start script for Resin Art App on Windows

echo.
echo ========================================================
echo RESIN ART E-COMMERCE APP - QUICK START
echo ========================================================
echo.

echo [1/2] Setting up environment...
call resin-venv\Scripts\activate.bat

echo [2/2] Starting app with local CSS and fonts...
echo.
echo  CSS:    dist/output.css (local, not CDN)
echo  Fonts:  static/fonts/ (downloaded locally)
echo  URL:    http://localhost:5000
echo.
echo Press Ctrl+C to stop
echo.

python run_local.py

pause
