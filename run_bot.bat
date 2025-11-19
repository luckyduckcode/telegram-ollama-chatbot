@echo off
echo Starting Telegram Bot with Ollama Integration...
echo.

REM Check if virtual environment exists
if not exist "telebotenv\Scripts\activate.bat" (
    echo Error: Virtual environment not found!
    echo Please run setup.bat first to create the environment.
    pause
    exit /b 1
)

REM Activate virtual environment
echo Activating virtual environment...
call telebotenv\Scripts\activate.bat

REM Check if Ollama is running (optional check)
echo Checking Ollama service...
curl -s http://localhost:11434/api/tags >nul 2>&1
if %errorlevel% neq 0 (
    echo Warning: Ollama service may not be running.
    echo Make sure to start Ollama with: ollama serve
    echo.
)

REM Run the bot
echo Starting bot...
python automation\telegram_ollama_chatbot.py

REM Keep window open if there's an error
if %errorlevel% neq 0 (
    echo.
    echo Bot exited with error code %errorlevel%
    pause
)