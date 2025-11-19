@echo off
echo ============================================
echo   AI Automation System Startup
echo ============================================
echo.

REM Check virtual environment
if not exist "telebotenv\Scripts\activate.bat" (
    echo ❌ Virtual environment not found
    echo Please run setup.bat first
    pause
    exit /b 1
)

echo Activating virtual environment...
call telebotenv\Scripts\activate.bat

echo Installing/updating dependencies...
pip install -r requirements.txt --quiet

echo.
echo ============================================
echo   Starting System Components
echo ============================================

REM Start orchestrator API in background
echo 🚀 Starting Automation Orchestrator API...
start "Orchestrator API" cmd /k "telebotenv\Scripts\activate.bat && python orchestrator\orchestrator.py"
timeout /t 3 /nobreak >nul

REM Check if Ollama is running
echo 🧠 Checking Ollama service...
curl -s http://localhost:11434/api/tags >nul 2>&1
if %errorlevel% neq 0 (
    echo ⚠️  Ollama service not detected
    echo Please start Ollama manually: ollama serve
    echo.
) else (
    echo ✅ Ollama is running
)

echo.
echo ============================================
echo   Choose Bot to Start
echo ============================================
echo.
echo 1) Simple Bot (basic functionality)
echo 2) AI Automation Bot (advanced with API)
echo 3) Both bots
echo 4) Exit
echo.

set /p "choice=Enter your choice (1-4): "

if "%choice%"=="1" (
    echo.
    echo 🤖 Starting Simple Bot...
    python automation\test_bot.py
) else if "%choice%"=="2" (
    echo.
    echo 🤖 Starting AI Automation Bot...
    python automation\ai_automation_bot.py
) else if "%choice%"=="3" (
    echo.
    echo 🤖 Starting both bots...
    start "Simple Bot" cmd /k "telebotenv\Scripts\activate.bat && python automation\test_bot.py"
    timeout /t 2 /nobreak >nul
    echo 🚀 Starting AI Automation Bot...
    python automation\ai_automation_bot.py
) else if "%choice%"=="4" (
    echo Exiting...
    exit /b 0
) else (
    echo Invalid choice. Starting AI Automation Bot...
    python automation\ai_automation_bot.py
)

pause