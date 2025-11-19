@echo off
echo 🎨 Starting Telegram Ollama Chatbot GUI...
echo.

REM Check if GUI script exists
if not exist "gui\telegram_ollama_chatbot_gui.py" (
    echo ❌ GUI script not found!
    echo Please ensure gui\telegram_ollama_chatbot_gui.py exists
    pause
    exit /b 1
)

REM Check if virtual environment exists
if exist "telebotenv\Scripts\activate.bat" (
    echo ✅ Activating virtual environment...
    call telebotenv\Scripts\activate.bat
) else (
    echo ⚠️  Virtual environment not found, using system Python
)

echo 🖥️ Launching Telegram Ollama Chatbot Desktop Controller...
echo.

REM Start the GUI
python gui\telegram_ollama_chatbot_gui.py

echo.
echo 🖥️ GUI closed.
pause