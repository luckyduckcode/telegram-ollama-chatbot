@echo off
echo 📦 Building Telegram Ollama Chatbot Desktop App...
echo.

echo Installing build requirements...
pip install auto-py-to-exe pyinstaller

echo.
echo 🔧 Running build script...
python build_gui.py

echo.
echo Build process completed!
pause