@echo off
chcp 65001 > nul
echo Starting Network Connection Recorder...
echo.
python network_connection_recorder.py
if %errorlevel% neq 0 (
    echo.
    echo Program error occurred. Please ensure all dependencies are installed.
    echo Run the following command to install dependencies:
    echo pip install -r requirements.txt
    echo.
    pause
)