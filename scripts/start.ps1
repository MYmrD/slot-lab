# Starts the game on http://localhost:8000 (Ctrl+C to stop).
#   .\scripts\start.ps1          practice build, with the seeded bugs
#   .\scripts\start.ps1 -Fixed   fixed build, no bugs
# --reload restarts the server automatically when you edit a file in app\
param([switch]$Fixed)

$env:SLOTLAB_SEEDED_BUGS = if ($Fixed) { "0" } else { "1" }
& "$HOME\.venvs\slot-lab\Scripts\python.exe" -m uvicorn app.main:app --reload --port 8000
