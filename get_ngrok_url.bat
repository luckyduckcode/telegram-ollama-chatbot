@echo off
echo Checking ngrok tunnel status...
echo.

REM Check if ngrok is running by trying to access the API
curl -s http://localhost:4040/api/tunnels 2>nul >temp_ngrok.json
if %errorlevel% neq 0 (
    echo ❌ ngrok is not running or web interface is not accessible
    echo.
    echo To start ngrok:
    echo   start_ngrok.bat
    echo.
    goto cleanup
)

REM Try to parse the JSON to get the public URL
powershell -Command "try { $json = Get-Content 'temp_ngrok.json' | ConvertFrom-Json; $tunnel = $json.tunnels | Where-Object { $_.proto -eq 'https' -and $_.config.addr -eq 'localhost:8000' } | Select-Object -First 1; if ($tunnel) { Write-Host '✅ ngrok tunnel is active:' -ForegroundColor Green; Write-Host ''; Write-Host 'Public URL: ' -NoNewline -ForegroundColor Yellow; Write-Host $tunnel.public_url -ForegroundColor White; $domain = $tunnel.public_url -replace 'https://', ''; Write-Host 'Domain only: ' -NoNewline -ForegroundColor Yellow; Write-Host $domain -ForegroundColor White; Write-Host ''; Write-Host 'Add this to your .env file:' -ForegroundColor Cyan; Write-Host 'NGROK_WEBHOOK_HOST=' -NoNewline -ForegroundColor Gray; Write-Host $domain -ForegroundColor Green; Write-Host ''; Write-Host 'Web Interface: http://localhost:4040' -ForegroundColor Blue } else { Write-Host '❌ No HTTPS tunnel found for port 8000' -ForegroundColor Red } } catch { Write-Host '❌ Error parsing ngrok status' -ForegroundColor Red }"

:cleanup
if exist "temp_ngrok.json" del "temp_ngrok.json"
echo.
pause