@echo off
echo 🚀 GitHub Repository Setup Helper
echo ==================================
echo.
echo This script will help you connect your local repository to GitHub.
echo.
echo IMPORTANT: You must create the GitHub repository first!
echo.
echo Steps:
echo 1. Go to https://github.com and create a new repository
echo 2. Name it: telegram-ollama-chatbot
echo 3. Copy the repository URL
echo 4. Run this script and paste the URL when prompted
echo.
echo Press any key to continue or Ctrl+C to cancel...
pause >nul

echo.
echo Enter your GitHub repository URL:
echo (Example: https://github.com/yourusername/telegram-ollama-chatbot.git)
echo.
set /p repo_url="Repository URL: "

echo.
echo Adding GitHub as remote origin...
git remote add origin %repo_url%

echo.
echo Pushing code to GitHub...
git push -u origin master

echo.
echo ✅ Setup complete!
echo.
echo Check your GitHub repository to see your uploaded code.
echo.
echo Press any key to exit...
pause >nul