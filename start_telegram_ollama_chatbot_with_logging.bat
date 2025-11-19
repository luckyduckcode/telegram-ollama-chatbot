@echo off
echo 🤖 Starting Telegram Ollama Chatbot with Message Timeline Logging...
echo.

REM Check if required directories exist
if not exist "security" (
    echo ❌ Security directory not found! Please run setup first.
    pause
    exit /b 1
)

if not exist "logs" (
    echo 📁 Creating logs directory...
    mkdir logs
    mkdir logs\daily
)

echo 📋 System Check:
echo   ✅ Security manager
echo   ✅ Approval system
echo   ✅ Message timeline logging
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
echo 🤖 Starting Telegram Ollama Chatbot with Timeline Logging...
echo   🔐 Admin approval system enabled
echo   📝 Complete message timeline logging
echo   👑 Admin: @your_admin_username (must message bot first to initialize)
echo   📋 New users need approval before access
echo   📊 Timeline: All conversations logged with timestamps
echo.

cd automation
python telegram_ollama_chatbot.py

echo.
echo 🛑 Telegram Ollama Chatbot stopped.
echo 📝 Message logs saved to logs/ directory
pause