@echo off
echo ===========================================
echo   Telegram Bot - Update ngrok Domain
echo ===========================================
echo.

echo Checking ngrok status...
curl -s http://localhost:4040/api/tunnels > temp_tunnels.json 2>nul

if errorlevel 1 (
    echo ❌ ngrok is not running!
    echo Please run: start_ngrok.bat
    pause
    exit /b 1
)

echo ✅ ngrok is running
echo.

echo Getting tunnel URL...
powershell -Command "try { $json = Get-Content 'temp_tunnels.json' | ConvertFrom-Json; $tunnel = $json.tunnels | Where-Object { $_.proto -eq 'https' -and $_.config.addr -eq 'localhost:8000' } | Select-Object -First 1; if ($tunnel) { Write-Host '✅ Found tunnel URL!' -ForegroundColor Green; Write-Host ''; $domain = $tunnel.public_url -replace 'https://', ''; Write-Host '📋 Current ngrok domain:' -ForegroundColor Yellow; Write-Host $domain -ForegroundColor White; Write-Host ''; Write-Host '✏️  Update your .env file with:' -ForegroundColor Cyan; Write-Host 'NGROK_WEBHOOK_HOST=' -NoNewline -ForegroundColor Gray; Write-Host $domain -ForegroundColor Green; Write-Host ''; Write-Host '🔄 Then restart your bot with: run_bot.bat' -ForegroundColor Blue } else { Write-Host '❌ No HTTPS tunnel found for port 8000' -ForegroundColor Red; Write-Host 'Make sure ngrok is running on port 8000' -ForegroundColor Yellow } } catch { Write-Host '❌ Error parsing ngrok status' -ForegroundColor Red; Write-Host 'Check http://localhost:4040 manually' -ForegroundColor Yellow }"

echo.
if exist temp_tunnels.json del temp_tunnels.json
pause