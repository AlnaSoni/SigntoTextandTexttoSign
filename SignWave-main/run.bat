@echo off
REM SignWave Flask Application Launcher
REM This script sets up and runs the Flask application

echo.
echo ======================================================
echo SignWave Flask Application Launcher
echo ======================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python from https://www.python.org/
    pause
    exit /b 1
)

REM Activate virtual environment
echo [INFO] Activating virtual environment...
call venv\Scripts\activate.bat

REM Check if requirements are installed
pip show flask >nul 2>&1
if errorlevel 1 (
    echo [INFO] Installing dependencies...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo [ERROR] Failed to install dependencies
        pause
        exit /b 1
    )
)

REM Check if model file exists
if not exist "..\Sign-Language-To-Text-and-Speech-Conversion-main\cnn8grps_rad1_model.h5" (
    echo [WARNING] Model file not found at:
    echo ..\Sign-Language-To-Text-and-Speech-Conversion-main\cnn8grps_rad1_model.h5
    echo.
    echo The application will run but Sign-to-Text predictions may not work.
    echo Please ensure the model file exists in the correct location.
    echo.
)

REM Start the Flask application
echo.
echo ======================================================
echo Starting SignWave Flask Application...
echo ======================================================
echo.
echo Access the application at:
echo   Landing Page: http://127.0.0.1:5000/
echo   Sign to Text: http://127.0.0.1:5000/sign-to-text
echo.
echo Press Ctrl+C to stop the server
echo ======================================================
echo.

python app.py

pause
