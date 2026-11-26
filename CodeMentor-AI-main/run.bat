@echo off
title CodeMentor AI - AI-Powered Code Reviewer
echo ========================================================
echo         Launching CodeMentor AI Dashboard...
echo ========================================================
echo.

REM 1. Try WindowsApps Python (Where packages are installed)
if exist "%LOCALAPPDATA%\Microsoft\WindowsApps\python.exe" (
    echo [OK] Launching with WindowsApps Python...
    "%LOCALAPPDATA%\Microsoft\WindowsApps\python.exe" -m streamlit run app.py
    if %ERRORLEVEL% equ 0 goto end
)

REM 2. Try venv Python
if exist "venv\Scripts\python.exe" (
    echo [OK] Launching with virtual environment...
    "venv\Scripts\python.exe" -m streamlit run app.py
    if %ERRORLEVEL% equ 0 goto end
)

REM 3. Try standard python in PATH
where python >nul 2>nul
if %ERRORLEVEL% equ 0 (
    echo [OK] Launching with system python...
    python -m streamlit run app.py
    if %ERRORLEVEL% equ 0 goto end
)

REM 4. Try py launcher
where py >nul 2>nul
if %ERRORLEVEL% equ 0 (
    echo [OK] Launching with py launcher...
    py -m streamlit run app.py
    if %ERRORLEVEL% equ 0 goto end
)

echo [ERROR] Could not start Streamlit. Please run:
echo pip install -r requirements.txt
echo python -m streamlit run app.py
pause

:end
