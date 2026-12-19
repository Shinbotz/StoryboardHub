#!/usr/bin/env sh
# Storyboard Hub launcher for Mac / Linux. Run: sh StartLIN.sh
cd "$(dirname "$0")/Storyboard" || { echo "The Storyboard folder was not found next to this file. Unzip the whole download first."; exit 1; }

# Find a Python 3 that really runs.
PY=""
for c in python3 python; do
  if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys;sys.exit(sys.version_info<(3,7))' >/dev/null 2>&1; then PY=$c; break; fi
done
[ -n "$PY" ] || { echo "Python 3 was not found. Install it (Linux: sudo apt install python3. Mac: https://www.python.org/downloads/) and run this again."; exit 1; }

# The server runs in the background, opens your browser, and exits by itself when the tab closes.
LOG="${TMPDIR:-/tmp}/storyboard-hub.log"
nohup "$PY" server.py >"$LOG" 2>&1 &
PID=$!
sleep 1
if kill -0 "$PID" 2>/dev/null; then
  echo "Storyboard Hub is running at http://localhost:8000/hub.html (it closes by itself when you close the tab)."
elif wait "$PID"; then
  echo "Storyboard Hub was already running: it is open in your browser."
else
  echo "Storyboard Hub could not start:"; cat "$LOG"; exit 1
fi
