@echo off
title PathFinder AI - One-Click Launcher (MySQL)
cd /d "%~dp0"

echo ============================================================
echo   AI-Powered Personalized Learning Path System (MySQL Mode)
echo ============================================================

python -c "import sys" >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Real Python is not installed yet!
    echo Please install Python 3.10+ from https://www.python.org/downloads/
    echo Make sure to check "Add python.exe to PATH" during installation.
    pause
    exit /b 1
)

if not exist ".env" (
    copy ".env.example" ".env" >nul
    echo [INFO] Created .env from .env.example.
    echo [IMPORTANT] Please make sure your MySQL password in .env is correct!
)

if not exist ".venv" (
    echo [STEP 1/3] Creating Python virtual environment...
    python -m venv .venv
)

call ".venv\Scripts\activate.bat"

echo [STEP 2/3] Installing dependencies (if needed)...
pip install -q -r backend\requirements.txt

if not exist "ml\artifacts\mastery_model.joblib" (
    echo [STEP 3/3] Training Scikit-learn ML model...
    python -m ml.train_model
)

echo.
echo Starting server at http://localhost:8000 ...
echo Swagger API Docs: http://localhost:8000/docs
start "" http://localhost:8000
cd backend
uvicorn app.main:app --reload --port 8000
pause
