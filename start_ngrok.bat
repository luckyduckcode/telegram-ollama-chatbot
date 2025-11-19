@echo off
echo Setting up ngrok for Telegram Bot...
echo.

REM Check if ngrok is installed
where ngrok >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: ngrok is not installed or not in PATH
    echo Please install ngrok from https://ngrok.com/download
    pause
    exit /b 1
)

REM Check if auth token is configured by trying to start a quick test
echo Checking ngrok configuration...
ngrok version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: ngrok installation issue
    pause
    exit /b 1
)

echo ✅ ngrok is ready
echo.

REM Check if config file exists, if not use default settings
if exist "ngrok.yml" (
    echo Using ngrok.yml configuration file...
    ngrok start telegram-bot --config ngrok.yml --log stdout
) else (
    echo Using default ngrok configuration...
    echo.
    echo Starting ngrok tunnel for Telegram bot on port 8000...
    echo.
    echo This will create a public HTTPS URL for your bot webhooks.
    echo.
    echo ==========================================
    echo IMPORTANT: Copy the HTTPS URL that appears below
    echo and update your .env file with:
    echo NGROK_WEBHOOK_HOST=your-domain.ngrok-free.app
    echo ==========================================
    echo.
    echo Press Ctrl+C to stop ngrok when done.
    echo.
    ngrok http 8000 --log stdout
)