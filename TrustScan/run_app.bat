@echo off
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  echo Python launcher not found. Install Python 3.12 from python.org and tick "Add python.exe to PATH".
  pause & exit /b 1
)
if not exist .venv (
  py -3.12 -m venv .venv
  if errorlevel 1 (
    echo Python 3.12 was not found. Install Python 3.12 from python.org, then run this file again.
    pause & exit /b 1
  )
)
call .venv\Scripts\activate.bat
python -m pip install -r requirements.txt
python -m streamlit run app.py
pause
