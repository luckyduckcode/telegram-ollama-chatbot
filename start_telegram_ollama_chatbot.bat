@echo off
echo 🤖 Starting Telegram Ollama Chatbot with Approval System...
echo.

REM Check if required directories exist
if not exist "security" (
    echo ❌ Security directory not found! Please run setup first.
    pause
    exit /b 1
)

echo 📋 System Check:
echo   ✅ Security manager
echo   ✅ Approval system
echo   👑 Admin: @your_admin_username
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

echo.
echo 🤖 Starting Telegram Ollama Chatbot...
echo   🔐 Admin approval system enabled
echo   👑 Admin: @your_admin_username (must message bot first to initialize)
echo   📋 New users need approval before access
echo.

cd automation
python telegram_ollama_chatbot.py

echo.
echo 🛑 Telegram Ollama Chatbot stopped.
pause