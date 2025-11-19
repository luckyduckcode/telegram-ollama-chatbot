@echo off
echo ========================================
echo   Available Ollama Models
echo ========================================
echo.

echo Checking Ollama service...
curl -s http://localhost:11434/api/tags >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Ollama service is not running
    echo Please start Ollama first
    pause
    exit /b 1
)

echo ✅ Ollama is running
echo.
echo Available models:

powershell -Command "try { $response = Invoke-RestMethod -Uri 'http://localhost:11434/api/tags' -Method Get; Write-Host ''; foreach ($model in $response.models) { $size = [math]::Round($model.size / 1GB, 2); Write-Host ('• {0} ({1} GB)' -f $model.name, $size) -ForegroundColor Green } } catch { Write-Host 'Error fetching models' -ForegroundColor Red }"

echo.
echo ========================================
echo Current bot configuration:
echo ========================================
echo Model: llama3.1:8b
echo API: http://localhost:11434/api/generate
echo.
echo To change model, edit your .env file:
echo OLLAMA_MODEL=model_name_here
echo.
pause