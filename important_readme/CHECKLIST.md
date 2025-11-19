# ✅ Setup Checklist - Telegram Ollama Chatbot

## Pre-Setup Requirements
- [ ] **Python 3.8+** installed (`python --version`)
- [ ] **Ollama** downloaded and installed
- [ ] **Git** (optional, for cloning)
- [ ] **4GB+ RAM** available
- [ ] **Stable internet connection**

## 📦 Installation Steps

### 1. Environment Setup
- [ ] Create virtual environment: `python -m venv telebotenv`
- [ ] Activate environment: `telebotenv\Scripts\activate`
- [ ] Upgrade pip: `python -m pip install --upgrade pip`
- [ ] Install dependencies: `pip install -r requirements.txt`

### 2. Ollama Configuration
- [ ] Start Ollama: `ollama serve`
- [ ] Download chat model: `ollama pull nemotron-mini:4b`
- [ ] Download automation model: `ollama pull llama3.1:8b`
- [ ] Verify models: `ollama list`
- [ ] Test API: `curl http://localhost:11434/api/tags`

### 3. Telegram Bot Setup
- [ ] Visit [@BotFather](https://t.me/botfather) on Telegram
- [ ] Send `/newbot` command
- [ ] Choose bot name and username
- [ ] **Save the API token** (copy it!)

### 4. Configuration
- [ ] Copy `.env.example` to `.env`: `cp .env.example .env`
- [ ] Edit `.env` file
- [ ] Replace `TELEGRAM_BOT_TOKEN=YOUR_BOT_TOKEN_HERE` with actual token
- [ ] Verify other settings (OLLAMA_API_URL, models, etc.)

### 5. Directory Structure
- [ ] `logs/` directory exists (auto-created)
- [ ] `user_data/` directory exists (auto-created)
- [ ] `rag_databases/` directory exists (auto-created)
- [ ] All files are accessible (no permission issues)

## 🚀 Launch & Test

### Start the Bot
- [ ] Activate environment: `telebotenv\Scripts\activate`
- [ ] Launch bot: `python automation/telegram_ollama_chatbot.py`
- [ ] Check for startup messages (no errors)

### First Test on Telegram
- [ ] Open Telegram app
- [ ] Find and message your bot
- [ ] Send `/start` command
- [ ] **First user becomes admin automatically**
- [ ] Bot responds with welcome message

### Test AI Functionality
- [ ] Send regular message: "Hello!"
- [ ] Bot responds with AI-generated reply
- [ ] Test `/help` command
- [ ] Test `/status` command

### Admin Features (as admin user)
- [ ] Send `/stats` - view statistics
- [ ] Send `/pending` - check for pending users
- [ ] Send `/users` - manage users

## 🖥️ GUI Testing (Optional)

### Desktop Interface
- [ ] Run GUI: `python gui/telegram_ollama_chatbot_gui.py`
- [ ] GUI window opens successfully
- [ ] Can start/stop bot from GUI
- [ ] User management works
- [ ] Settings are accessible

## 📚 Document Features (Optional)

### RAG System
- [ ] Send `/rag` command
- [ ] Upload a document (PDF/TXT)
- [ ] Ask questions about uploaded content
- [ ] AI responds using document context

## 🔧 Troubleshooting Checklist

### If Bot Doesn't Start
- [ ] Check Python version (3.8+)
- [ ] Verify virtual environment is activated
- [ ] Check all dependencies installed
- [ ] Review error messages in console

### If Bot Doesn't Respond on Telegram
- [ ] Verify bot token format (no spaces/quotes)
- [ ] Test token: `curl "https://api.telegram.org/bot<TOKEN>/getMe"`
- [ ] Check internet connection
- [ ] Restart bot

### If AI Doesn't Work
- [ ] Verify Ollama is running: `ollama list`
- [ ] Check models are downloaded
- [ ] Test Ollama API: `curl http://localhost:11434/api/tags`
- [ ] Check `.env` model names match downloaded models

### If GUI Doesn't Work
- [ ] Install Tkinter: `pip install tk`
- [ ] Check Python version compatibility
- [ ] Try alternative launch: `python -m gui.telegram_ollama_chatbot_gui`

## 📊 Performance Verification

### Response Times
- [ ] `/start` responds within 5 seconds
- [ ] AI messages respond within 10-30 seconds
- [ ] Commands respond instantly

### Stability
- [ ] Bot stays running for hours
- [ ] No crashes during normal use
- [ ] Memory usage stays reasonable (<2GB)

## 🎯 Success Criteria

### Minimum Viable Setup
- [ ] Bot starts without errors
- [ ] Responds to `/start` on Telegram
- [ ] AI generates responses to messages
- [ ] Admin commands work (`/help`, `/stats`)

### Full Feature Setup
- [ ] All above ✓
- [ ] GUI works
- [ ] Document upload/RAG works
- [ ] Multiple users can be managed
- [ ] System monitoring works

---

## 📞 Need Help?

If you encounter issues:
1. Check the `TROUBLESHOOTING.md` file
2. Review console error messages
3. Verify all checklist items above
4. Check logs in `logs/` directory

**Most common issues are solved by:**
- ✅ Correct bot token in `.env`
- ✅ Ollama running with models downloaded
- ✅ Virtual environment activated
- ✅ All dependencies installed

---

**Status: ⬜ Not Started | 🟡 In Progress | ✅ Complete**

*Last updated: November 18, 2025*