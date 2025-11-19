# ⚡ Quick Start Guide - Telegram Ollama Chatbot

## 🚀 5-Minute Setup

### Prerequisites Check
- [ ] Python 3.8+ installed (`python --version`)
- [ ] Ollama installed (`ollama --version`)

### Step 1: Environment Setup (1 minute)
```bash
# Create and activate virtual environment
python -m venv telebotenv
telebotenv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Ollama Setup (2 minutes)
```bash
# Download required AI models
ollama pull nemotron-mini:4b
ollama pull llama3.1:8b

# Verify Ollama is running
ollama serve
```

### Step 3: Telegram Bot Setup (1 minute)
1. Go to [@BotFather](https://t.me/botfather) on Telegram
2. Send `/newbot`
3. Choose name and username
4. **Copy the API token**

### Step 4: Configure Bot (30 seconds)
Edit `.env` file:
```env
TELEGRAM_BOT_TOKEN=your_token_from_botfather_here
```

### Step 5: Launch! (30 seconds)
```bash
# Start the bot
python automation/telegram_ollama_chatbot.py
```

## ✅ Success Checklist
- [ ] Bot responds to `/start` on Telegram
- [ ] First user becomes admin automatically
- [ ] AI responses work (try "Hello!")
- [ ] `/help` command shows available options

## 🎯 First Test
1. Message your bot: `/start`
2. Send a message: "Hello, how are you?"
3. Try admin commands: `/stats`

## 🔧 If Something Goes Wrong
- Check `.env` file has correct bot token
- Verify Ollama is running: `ollama list`
- Check logs in `logs/` directory
- Restart the bot

## 📚 Need More Help?
See `SETUP_GUIDE.md` for detailed instructions!

---
**Time to completion: ~5 minutes** ⏱️