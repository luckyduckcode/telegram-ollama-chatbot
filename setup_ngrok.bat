@echo off
echo ============================================
echo   Telegram Bot + Ollama + ngrok Setup
echo ============================================
echo.

echo Step 1: Checking ngrok installation...
where ngrok >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ ngrok is not installed
    echo Please install from https://ngrok.com/download
    pause
    exit /b 1
) else (
    echo ✅ ngrok is installed
    ngrok version
)
echo.

echo Step 2: Checking ngrok auth configuration...
ngrok config check >nul 2>&1
if %errorlevel% neq 0 (
    echo ⚠️  ngrok auth token not configured
    echo Please run: ngrok config add-authtoken YOUR_TOKEN
    echo Get your token from: https://dashboard.ngrok.com/get-started/your-authtoken
    pause
    echo.
    echo Would you like to add your auth token now? (y/n)
    set /p "choice=Enter choice: "
    if /i "%choice%"=="y" (
        set /p "token=Enter your ngrok auth token: "
        ngrok config add-authtoken %token%
        if %errorlevel% equ 0 (
            echo ✅ Auth token configured successfully
        ) else (
            echo ❌ Failed to configure auth token
            pause
            exit /b 1
        )
    ) else (
        echo Please configure your auth token manually and run this script again.
        pause
        exit /b 1
    )
) else (
    echo ✅ ngrok auth token is configured
)
echo.

echo Step 3: Checking Ollama service...
curl -s http://localhost:11434/api/tags >nul 2>&1
if %errorlevel% neq 0 (
    echo ⚠️  Ollama service not running on localhost:11434
    echo Please start Ollama with: ollama serve
    echo.
) else (
    echo ✅ Ollama service is running
)

echo Step 4: Setting up environment file...
if not exist ".env" (
    if exist ".env.example" (
        copy ".env.example" ".env" >nul
        echo ✅ Created .env from .env.example
    ) else (
        echo Creating .env file...
        echo TELEGRAM_BOT_TOKEN=your_bot_token_here > .env
        echo OLLAMA_API_URL=http://localhost:11434/api/generate >> .env
        echo OLLAMA_MODEL=llama3 >> .env
        echo NGROK_WEBHOOK_HOST= >> .env
        echo ✅ Created basic .env file
    )
    echo ⚠️  Please edit .env file with your bot token from @BotFather
) else (
    echo ✅ .env file exists
)
echo.

echo ============================================
echo Setup complete! Next steps:
echo ============================================
echo 1. Edit .env file with your Telegram bot token
echo 2. Start Ollama: ollama serve
echo 3. Start ngrok: start_ngrok.bat
echo 4. Update .env with ngrok domain
echo 5. Run bot: run_bot.bat
echo ============================================
pause