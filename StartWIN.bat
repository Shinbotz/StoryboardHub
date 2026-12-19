@echo off
setlocal
if not exist "%~dp0Storyboard\server.py" (
  echo Storyboard Hub needs its whole folder, not just this file.
  echo Unzip the download first, then run StartWIN.bat from inside the unzipped folder.
  pause
  exit /b 1
)
cd /d "%~dp0Storyboard"

rem Find a Python 3 that really runs. Windows ships a placeholder "python" that only opens the
rem Microsoft Store, so each candidate is run once instead of just being looked up.
set "PY="
for %%P in ("pythonw" "pyw -3" "python" "py -3") do if not defined PY (
  %%~P -c "import sys;sys.exit(sys.version_info<(3,7))" >nul 2>nul && set "PY=%%~P"
)
if not defined PY goto nopy

rem pythonw / pyw have no window; plain python gets a minimized one.
set "MIN="
if /i "%PY%"=="python" set "MIN=/min"
if /i "%PY%"=="py -3" set "MIN=/min"

rem The server opens the browser itself once it is ready. If the hub is already running it just opens
rem that one; if another program has the port it shows a message saying so.
start "" %MIN% %PY% "%~dp0Storyboard\server.py"
endlocal
exit /b 0

:nopy
echo Python 3 was not found on this PC.
echo.
echo Install it from https://www.python.org/downloads/
echo (tick "Add python.exe to PATH" during setup), then run this file again.
pause
exit /b 1
