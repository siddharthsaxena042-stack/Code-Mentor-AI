# CodeMentor AI PowerShell Launcher
Write-Host "========================================================" -ForegroundColor Cyan
Write-Host "       Launching CodeMentor AI Dashboard...            " -ForegroundColor Cyan
Write-Host "========================================================" -ForegroundColor Cyan
Write-Host ""

$winAppsPython = "$env:LOCALAPPDATA\Microsoft\WindowsApps\python.exe"

if (Test-Path $winAppsPython) {
    Write-Host "[OK] Launching with WindowsApps Python..." -ForegroundColor Green
    & $winAppsPython -m streamlit run app.py
} elseif (Test-Path ".\venv\Scripts\python.exe") {
    Write-Host "[OK] Launching with virtual environment..." -ForegroundColor Green
    & ".\venv\Scripts\python.exe" -m streamlit run app.py
} elseif (Get-Command py -ErrorAction SilentlyContinue) {
    Write-Host "[OK] Launching with Python Launcher..." -ForegroundColor Green
    & py -m streamlit run app.py
} else {
    Write-Host "[OK] Launching with system Python..." -ForegroundColor Green
    & python -m streamlit run app.py
}
