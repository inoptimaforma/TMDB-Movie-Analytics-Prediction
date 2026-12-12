@echo off
cd /d "%~dp0"
python -m pip install -r requirements.txt
if errorlevel 1 goto fail
python rebuild.py
if errorlevel 1 goto fail
python -m streamlit run app.py
exit /b
:fail
echo Rebuild failed. Copy the error above for troubleshooting.
pause
