# 🚀 Telegram Ollama Chatbot - Setup Guide

## 📋 Overview
This is a secure, AI-powered Telegram chatbot with document knowledge base (RAG), admin approval system, and automation capabilities. The bot uses Ollama for AI responses and provides a desktop GUI for management.

## 🛠️ Prerequisites

### Required Software
- **Python 3.8+** (3.9+ recommended)
- **Ollama** (for AI model hosting)
- **Git** (for cloning/downloading)

### System Requirements
- **RAM**: Minimum 4GB, Recommended 8GB+
- **Storage**: 2GB free space
- **OS**: Windows 10/11, macOS, or Linux

---

## 📦 Installation Steps

### Step 1: Set Up Python Environment

#### Option A: Using Virtual Environment (Recommended)
```bash
# Create virtual environment
python -m venv telebotenv

# Activate environment
# Windows:
telebotenv\Scripts\activate
# macOS/Linux:
# source telebotenv/bin/activate

# Upgrade pip
python -m pip install --upgrade pip
```

#### Option B: Using Conda (Alternative)
```bash
# Create conda environment
conda create -n telebot python=3.9
conda activate telebot
```

### Step 2: Install Dependencies
```bash
# Install required packages
pip install -r requirements.txt
```

### Step 3: Install and Set Up Ollama

#### Download Ollama
1. Visit [ollama.ai](https://ollama.ai) and download Ollama for your OS
2. Install and run Ollama
3. Verify installation:
```bash
ollama --version
```

#### Download Required AI Models
```bash
# Chat model (lightweight, fast responses)
ollama pull nemotron-mini:4b

# Automation model (stronger reasoning)
ollama pull llama3.1:8b

# Alternative models you can try:
# ollama pull llama3.2:3b        # Lightweight
# ollama pull llama3.1:8b        # Balanced
# ollama pull llama3.1:70b       # High quality (requires more RAM)
```

#### Verify Ollama is Running
```bash
# Check if Ollama service is running
curl http://localhost:11434/api/tags
```

### Step 4: Set Up Telegram Bot

#### Create a Telegram Bot
1. Open Telegram and search for **@BotFather**
2. Send `/newbot` command
3. Follow the prompts:
   - **Bot name**: `Your Bot Name`
   - **Username**: `your_bot_username_bot` (must end with 'bot')
4. **Save the API token** - you'll need it next!

#### Configure Bot Token
1. Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```

2. Edit `.env` file and replace:
```
TELEGRAM_BOT_TOKEN=your_actual_bot_token_here
```

**Example:**
```
TELEGRAM_BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz123456789
```

---

## 🚀 Running the Bot

### Method 1: Basic Bot (Command Line)
```bash
# Activate environment (if using venv)
telebotenv\Scripts\activate

# Run the bot
python automation/telegram_ollama_chatbot.py
```

### Method 2: Using Batch Scripts (Windows)
```bash
# Run bot with logging
start_telegram_ollama_chatbot_with_logging.bat

# Or run basic bot
start_telegram_ollama_chatbot.bat
```

### Method 3: Desktop GUI (Recommended)
```bash
# Run the GUI application
python gui/telegram_ollama_chatbot_gui.py

# Or use batch script
start_gui.bat
```

---

## 🔧 Configuration

### Environment Variables (.env file)
```env
# Telegram Bot Configuration
TELEGRAM_BOT_TOKEN=your_bot_token_here

# Ollama Configuration
OLLAMA_API_URL=http://localhost:11434/api/generate
OLLAMA_CHAT_MODEL=nemotron-mini:4b
OLLAMA_AUTOMATION_MODEL=llama3.1:8b

# Orchestrator Configuration
ORCHESTRATOR_API_URL=http://localhost:8001
ORCHESTRATOR_AI_MODEL=llama3.1:8b

# Webhook Configuration (optional)
NGROK_WEBHOOK_HOST=
WEBHOOK_PORT=8000
```

### Security Configuration
Edit `security/security_config.json` to customize:
- Maximum users
- Session timeouts
- Rate limiting
- Encryption settings

---

## 📱 Using the Bot

### First Time Setup
1. **Start the bot** using one of the methods above
2. **Message your bot** on Telegram with `/start`
3. **Admin Setup**: The first user to message the bot becomes the admin
4. **Approve Users**: Admin receives notifications for new user requests

### User Commands
```
/start     - Initialize and check access status
/help      - Show available commands
/rag       - Manage personal documents
/status    - Check system status
```

### Admin Commands
```
/pending   - View users waiting for approval
/users     - Manage authorized users
/approve <user_id> - Approve a user
/reject <user_id>  - Reject a user
/stats     - View system statistics
/timeline  - View message history
```

### AI Chat
- Simply **type any message** to chat with AI
- The bot uses your uploaded documents for context
- Supports document-based Q&A

---

## 📚 Document Management (RAG)

### Upload Documents
1. Send `/rag` command
2. Upload PDF, TXT, or DOC files
3. The bot will index your documents

### Document Features
- **Personal Knowledge Base**: Each user has their own document collection
- **Context-Aware Responses**: AI uses your documents for relevant answers
- **Search & Retrieval**: Find information across all uploaded documents

---

## 🖥️ Desktop GUI Features

### Main Features
- **Start/Stop Bot**: Visual controls
- **User Management**: Approve/reject users
- **System Monitoring**: View logs and statistics
- **Document Management**: Upload and manage files
- **Settings**: Configure bot parameters

### Running GUI
```bash
python gui/telegram_ollama_chatbot_gui.py
```

---

## 🔧 Troubleshooting

### Common Issues

#### 1. "Module not found" errors
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

#### 2. "Connection refused" to Ollama
```bash
# Check if Ollama is running
ollama serve

# Verify models are downloaded
ollama list
```

#### 3. Bot not responding on Telegram
- Check your bot token in `.env`
- Verify internet connection
- Check bot logs for errors

#### 4. Permission errors
```bash
# Run as administrator (Windows)
# Or check file permissions on logs/ and user_data/ directories
```

#### 5. GUI not starting
```bash
# Install Tkinter if missing
pip install tk

# Or on Ubuntu/Debian:
sudo apt-get install python3-tk
```

### Log Files
Check these files for debugging:
- `logs/debug_logger.py` - Debug information
- `logs/message_timeline.json` - Message history
- `logs/errors.log` - Error details

---

## 🔒 Security Features

### Built-in Security
- **Admin Approval System**: New users must be approved
- **Rate Limiting**: Prevents spam and abuse
- **Session Management**: Automatic cleanup of expired sessions
- **Encrypted Data Storage**: User data is encrypted
- **Access Control**: Granular permissions system

### Best Practices
- Keep your bot token secure (never share it)
- Regularly update dependencies
- Monitor logs for suspicious activity
- Use strong admin passwords
- Keep Ollama updated

---

## 📊 System Monitoring

### Built-in Monitoring
- **Message Timeline**: Track all conversations
- **User Statistics**: Active users, message counts
- **System Health**: AI service status, memory usage
- **Error Logging**: Automatic error reporting

### Viewing Statistics
- Use `/stats` command in Telegram
- Check GUI dashboard
- Review log files

---

## 🚀 Advanced Configuration

### Custom AI Models
Edit `.env` to use different models:
```env
OLLAMA_CHAT_MODEL=your_preferred_chat_model
OLLAMA_AUTOMATION_MODEL=your_preferred_automation_model
```

### Webhook Setup (Production)
For production deployment with webhooks:
1. Set up ngrok or similar service
2. Configure `NGROK_WEBHOOK_HOST` in `.env`
3. Update webhook URL in BotFather

### Orchestrator Integration
The bot includes an orchestrator for automation:
```bash
# Start orchestrator (optional)
python orchestrator/orchestrator.py
```

---

## 📞 Support

### Getting Help
1. Check the logs in `logs/` directory
2. Review `TROUBLESHOOTING.md` (if available)
3. Check GitHub issues for common problems

### Community
- Report bugs on GitHub
- Check documentation in `API_DOCUMENTATION.md`
- Review `README_SECURE.md` for security info

---

## ✅ Quick Start Checklist

- [ ] Python 3.8+ installed
- [ ] Virtual environment created and activated
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Ollama installed and running
- [ ] AI models downloaded (`ollama pull nemotron-mini:4b`)
- [ ] Telegram bot created via BotFather
- [ ] Bot token configured in `.env`
- [ ] Bot started successfully
- [ ] First message sent to bot for admin setup
- [ ] User approval system tested

---

## 🎯 What's Next

After setup, you can:
1. **Customize the bot** - Modify responses, add features
2. **Add integrations** - Connect to other services
3. **Deploy to production** - Set up webhooks, monitoring
4. **Extend functionality** - Add new commands, features

**Happy chatting with your AI assistant! 🤖✨**