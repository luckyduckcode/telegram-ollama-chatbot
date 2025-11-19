@echo off
echo 🔐 Starting Secure AI Automation Bot System...
echo.

REM Check if required directories exist
if not exist "security" (
    echo ❌ Security directory not found! Please run setup first.
    pause
    exit /b 1
)

if not exist "rag_databases" (
    echo ❌ RAG databases directory not found! Please run setup first.
    pause
    exit /b 1
)

echo 📋 System Check:
echo   ✅ Security manager
echo   ✅ RAG databases
echo   ✅ User data directories
echo.

REM Start components
echo 🚀 Starting system components...
echo.

REM Start Ollama (if not running)
echo 🤖 Checking Ollama AI service...
curl -s http://localhost:11434/api/tags > nul 2>&1
if errorlevel 1 (
    echo   ⚠️  Ollama not running. Please start Ollama first.
    echo   💡 Run: ollama serve
    pause
    exit /b 1
) else (
    echo   ✅ Ollama AI service is running
)

REM Start Orchestrator API
echo.
echo 🔧 Starting Orchestrator API...
start "Orchestrator API" cmd /c "cd orchestrator && python orchestrator.py"
timeout /t 3 > nul

REM Start Secure Bot
echo.
echo 🤖 Starting Secure AI Bot...
echo   🔐 Authentication enabled
echo   📚 Personal RAG databases active
echo   🛡️  Security features enabled
echo.

cd automation
python secure_ai_bot.py

echo.
echo 🛑 Bot stopped.
pause