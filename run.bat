@echo off
cd /d "%~dp0"
where python >nul 2>nul || (
    echo Python is not installed.
    echo Download it from https://www.python.org/downloads/ and tick "Add Python to PATH" while installing.
    pause
    exit /b 1
)
python -c "import pandas, matplotlib, PIL" 2>nul || (
    echo First run: installing required libraries...
    python -m pip install -r requirements.txt || (pause & exit /b 1)
)
python app.py
if errorlevel 1 pause
