# One-time setup (safe to run again). Run from the slot-lab folder:  .\scripts\setup.ps1
# The Python environment lives in a SHORT path, because some packages break on very long Windows paths.
$venv = "$HOME\.venvs\slot-lab"
if (-not (Test-Path "$venv\Scripts\python.exe")) {
    Write-Host "Creating Python environment in $venv"
    python -m venv $venv
}
& "$venv\Scripts\python.exe" -m pip install --quiet --upgrade pip
& "$venv\Scripts\pip.exe" install --quiet -r requirements-dev.txt
& "$venv\Scripts\playwright.exe" install chromium
Write-Host ""
Write-Host "Done. Activate it in each new terminal with:"
Write-Host "  & `"$venv\Scripts\Activate.ps1`""
