@echo off
echo ============================================
echo   Automation System Test & Demo
echo ============================================
echo.

call telebotenv\Scripts\activate.bat

echo Testing system components...
echo.

echo 1. Testing Orchestrator API...
echo Starting orchestrator...
start "Test Orchestrator" cmd /k "telebotenv\Scripts\activate.bat && python orchestrator\orchestrator.py"
timeout /t 5 /nobreak >nul

echo.
echo 2. Testing API endpoints...
curl -s http://localhost:8001/health
echo.
echo.

echo 3. Available automations:
curl -s http://localhost:8001/automations
echo.
echo.

echo 4. Testing file organization automation...
echo {\"automation_id\": \"file_organizer\", \"parameters\": {\"source_path\": \"C:\\\\temp\", \"organization_type\": \"type\"}} > test_request.json
curl -X POST -H "Content-Type: application/json" -d @test_request.json http://localhost:8001/execute
del test_request.json
echo.
echo.

echo ============================================
echo   Test Bot Commands
echo ============================================
echo.
echo Send these commands to your bot to test:
echo.
echo "/start" - Welcome message
echo "/automate" - Show automation menu  
echo "/status" - System status
echo "I want to organize my files" - AI suggestion
echo "Monitor my website" - Another suggestion
echo.

pause