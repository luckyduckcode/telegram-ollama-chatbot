@echo off
echo Setting up Telegram Bot environment...
echo.

REM Create virtual environment
echo Creating virtual environment...
python -m venv telebotenv
if %errorlevel% neq 0 (
    echo Error: Failed to create virtual environment!
    echo Make sure Python is installed and added to PATH.
    pause
    exit /b 1
)

REM Activate virtual environment
echo Activating virtual environment...
call telebotenv\Scripts\activate.bat

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip

REM Install requirements
echo Installing requirements...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo Error: Failed to install requirements!
    pause
    exit /b 1
)

echo.
echo ✅ Setup complete!
echo.
echo Next steps:
echo 1. Copy .env.example to .env
echo 2. Edit .env with your bot token from @BotFather
echo 3. Start Ollama service: ollama serve
echo 4. Run the bot: run_bot.bat
echo.
pause