# Telegram Bot with Ollama Integration

A sophisticated Telegram bot that integrates with Ollama for AI-powered conversations.

## Features

- 🤖 AI-powered responses using Ollama
- 📱 Multiple command support (/start, /help, /status, /model)
- 🔄 Automatic message chunking for long responses
- 📊 Comprehensive logging with file and console output
- ⚡ Typing indicators for better UX
- 🛡️ Environment variable configuration for security
- 🔧 Health check commands for monitoring
- 📝 Detailed error handling and user feedback

## Setup

### Prerequisites

1. **Python 3.8+** installed on your system
2. **Ollama** installed and running locally
   - Download from: https://ollama.ai/
   - Install a model: `ollama pull llama3`
3. **Telegram Bot Token**
   - Create a bot via @BotFather on Telegram
   - Get your bot token

### Installation

1. **Clone/Download** this project to your local machine

2. **Create a virtual environment:**
   ```bash
   python -m venv telebotenv
   ```

3. **Activate the virtual environment:**
   - Windows: `telebotenv\Scripts\activate`
   - macOS/Linux: `source telebotenv/bin/activate`

4. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

5. **Configure environment variables:**
   - Copy `.env.example` to `.env`
   - Edit `.env` with your bot token and preferences
   - Or set environment variables directly

### Configuration

Create a `.env` file with your settings:

```env
TELEGRAM_BOT_TOKEN=your_actual_bot_token
OLLAMA_API_URL=http://localhost:11434/api/generate
# Use a lightweight model for chat and a stronger model for automation tasks
# Chat model: smaller, faster responses for casual conversation
OLLAMA_CHAT_MODEL=nemotron-mini:4b
# Automation model: more capable for planning code/workflows
OLLAMA_AUTOMATION_MODEL=llama3.1:8b
# (Optional legacy single-model variable)
# OLLAMA_MODEL=llama3
NGROK_WEBHOOK_HOST=your-ngrok-host.ngrok.io  # Optional, for webhooks
```

## Usage

1. **Start Ollama** (make sure it's running):
   ```bash
   ollama serve
   ```

2. **Run the bot:**
   ```bash
   python automation/bot.py
   ```

3. **Chat with your bot** on Telegram!

## Commands

- `/start` - Welcome message and command list
- `/help` - Detailed help information
- `/status` - Check bot and Ollama service status
- `/model` - Show current AI model information

## Deployment Options

### Local Development
- Uses polling by default
- Perfect for testing and development

### Production (with ngrok)
- Set `NGROK_WEBHOOK_HOST` in environment variables
- Bot will use webhooks for better performance
- Requires ngrok or similar service

## Logging

- All logs are saved to `bot.log`
- Console output for real-time monitoring
- Different log levels for debugging

## Troubleshooting

1. **Bot not responding:**
   - Check if Ollama is running: `ollama list`
   - Verify bot token is correct
   - Check logs in `bot.log`

2. **AI responses failing:**
   - Ensure Ollama model is installed: `ollama pull llama3`
   - Check Ollama API URL in configuration
   - Use `/status` command to check connection

3. **Webhook issues:**
   - Verify ngrok is running and accessible
   - Check webhook URL format
   - Fall back to polling mode by removing `NGROK_WEBHOOK_HOST`

## Security Notes

- Never commit your `.env` file or expose your bot token
- Use environment variables for sensitive configuration
- Consider using a reverse proxy for production webhooks
- Regularly update dependencies for security patches

## Dependencies

- `python-telegram-bot` - Telegram Bot API wrapper
- `requests` - HTTP library for Ollama API calls
- `python-dotenv` - Environment variable management

## Contributing

Feel free to submit issues and enhancement requests!

## License

This project is open source and available under the MIT License.