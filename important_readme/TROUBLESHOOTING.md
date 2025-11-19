# 🔧 Troubleshooting Guide - Telegram Ollama Chatbot

## 🚨 Common Issues & Solutions

### 1. "ModuleNotFoundError" or Import Errors

**Symptoms:**
```
ModuleNotFoundError: No module named 'requests'
```

**Solutions:**
```bash
# Activate virtual environment
telebotenv\Scripts\activate

# Reinstall all dependencies
pip install -r requirements.txt --force-reinstall

# Or install specific missing package
pip install python-telegram-bot requests python-dotenv psutil flask
```

### 2. Bot Not Responding on Telegram

**Symptoms:**
- Bot doesn't reply to messages
- `/start` command doesn't work

**Solutions:**
1. **Check Bot Token:**
   ```bash
   # Verify token in .env file
   type .env
   ```
   - Token should look like: `1234567890:ABCdefGHIjklMNOpqrsTUVwxyz`
   - No spaces or quotes around the token

2. **Test Bot Token:**
   ```bash
   # Quick test (replace YOUR_TOKEN with actual token)
   curl "https://api.telegram.org/botYOUR_TOKEN/getMe"
   ```
   Should return: `{"ok":true,"result":{...}}`

3. **Check Internet Connection:**
   ```bash
   ping google.com
   ```

4. **Restart Bot:**
   ```bash
   # Stop bot (Ctrl+C) and restart
   python automation/telegram_ollama_chatbot.py
   ```

### 3. Ollama Connection Issues

**Symptoms:**
- "AI service is not available" messages
- Bot says "Cannot connect to AI service"

**Solutions:**
1. **Start Ollama:**
   ```bash
   ollama serve
   ```

2. **Check Ollama Status:**
   ```bash
   # Should show running models
   ollama list

   # Test API endpoint
   curl http://localhost:11434/api/tags
   ```

3. **Download Required Models:**
   ```bash
   ollama pull nemotron-mini:4b
   ollama pull llama3.1:8b
   ```

4. **Check Port Availability:**
   ```bash
   netstat -ano | findstr :11434
   ```

### 4. Permission/File Access Errors

**Symptoms:**
- "Permission denied" errors
- Cannot write to logs directory

**Solutions:**
1. **Run as Administrator** (Windows):
   - Right-click command prompt → "Run as administrator"

2. **Check Directory Permissions:**
   ```bash
   # Create directories if missing
   mkdir logs
   mkdir user_data
   mkdir rag_databases
   ```

3. **Fix File Permissions:**
   ```bash
   # Windows - take ownership
   icacls logs /grant Users:F /T
   ```

### 5. GUI Not Starting

**Symptoms:**
- Tkinter errors
- GUI window doesn't appear

**Solutions:**
1. **Install Tkinter:**
   ```bash
   pip install tk
   ```

2. **Check Python Version:**
   ```bash
   python --version
   # Should be 3.8 or higher
   ```

3. **Alternative GUI Launch:**
   ```bash
   python -m gui.telegram_ollama_chatbot_gui
   ```

### 6. Memory/Performance Issues

**Symptoms:**
- Bot is slow to respond
- Out of memory errors

**Solutions:**
1. **Use Lighter Models:**
   Edit `.env`:
   ```env
   OLLAMA_CHAT_MODEL=nemotron-mini:4b
   OLLAMA_AUTOMATION_MODEL=llama3.2:3b
   ```

2. **Reduce Concurrent Users:**
   Edit `security/security_config.json`:
   ```json
   {
     "max_users": 5,
     "rate_limit_per_hour": 50
   }
   ```

3. **Monitor Resources:**
   ```bash
   # Check memory usage
   tasklist /FI "IMAGENAME eq python.exe"
   ```

### 7. Database/File Corruption

**Symptoms:**
- User data lost
- RAG documents not working

**Solutions:**
1. **Backup Important Files:**
   ```bash
   # Backup user data
   xcopy user_data user_data_backup /E /I /H /Y
   xcopy rag_databases rag_databases_backup /E /I /H /Y
   ```

2. **Reset Database:**
   ```bash
   # Delete corrupted files (CAUTION: loses data)
   rmdir /S user_data
   mkdir user_data
   ```

3. **Check Disk Space:**
   ```bash
   dir /S | find "bytes free"
   ```

---

## 🔍 Diagnostic Commands

### Quick System Check
```bash
# Check Python
python --version

# Check virtual environment
telebotenv\Scripts\activate && python --version

# Check dependencies
pip list | findstr "telegram\|requests\|dotenv"

# Check Ollama
ollama list
curl http://localhost:11434/api/tags

# Check bot token (first 10 chars)
set | findstr TELEGRAM_BOT_TOKEN
```

### Log Analysis
```bash
# View recent errors
type logs\errors.log | tail -20

# View startup logs
type logs\startup_marker.txt

# Check message logs
type logs\message_timeline.json | jq . 2>nul || type logs\message_timeline.json
```

### Network Diagnostics
```bash
# Test Telegram API
curl "https://api.telegram.org/botYOUR_TOKEN/getMe"

# Test Ollama API
curl "http://localhost:11434/api/generate" -X POST -H "Content-Type: application/json" -d "{\"model\":\"nemotron-mini:4b\",\"prompt\":\"test\"}"

# Check firewall
netsh advfirewall firewall show rule name="Ollama"
```

---

## 🚑 Emergency Recovery

### Complete Reset
```bash
# Stop all processes
taskkill /F /IM python.exe
taskkill /F /IM ollama.exe

# Clean restart
rmdir /S logs
rmdir /S user_data
mkdir logs
mkdir user_data

# Restart services
ollama serve
python automation/telegram_ollama_chatbot.py
```

### Factory Reset
```bash
# Backup configs
copy .env .env.backup
copy security\security_config.json security\security_config.json.backup

# Clean everything except configs
rmdir /S logs
rmdir /S user_data
rmdir /S rag_databases
mkdir logs
mkdir user_data
mkdir rag_databases

# Restore configs
copy .env.backup .env
copy security\security_config.json.backup security\security_config.json
```

---

## 📞 Getting Help

### Debug Information to Provide
When asking for help, include:
1. **Error messages** (copy-paste exactly)
2. **Your setup:**
   - OS version
   - Python version
   - Ollama version
3. **Recent logs:**
   ```bash
   type logs\errors.log
   type logs\startup_marker.txt
   ```
4. **Configuration:**
   ```bash
   type .env
   type security\security_config.json
   ```

### Community Support
- Check existing GitHub issues
- Review `API_DOCUMENTATION.md`
- Test with minimal configuration first

---

## ⚡ Quick Fixes

| Problem | Quick Fix |
|---------|-----------|
| Import errors | `pip install -r requirements.txt` |
| Bot not responding | Check `.env` token format |
| Ollama errors | `ollama serve` then `ollama list` |
| Permission errors | Run as Administrator |
| GUI issues | `pip install tk` |
| Slow responses | Use lighter models in `.env` |

---

## 📊 Performance Tuning

### For Better Speed
1. **Use SSD storage**
2. **Increase RAM** (8GB+ recommended)
3. **Use lighter models:**
   ```env
   OLLAMA_CHAT_MODEL=nemotron-mini:4b
   ```
4. **Reduce concurrent users** in security config

### For Better Quality
1. **Use stronger models:**
   ```env
   OLLAMA_AUTOMATION_MODEL=llama3.1:70b
   ```
2. **Increase context window** (if supported by model)
3. **Add more user data/documents**

---

**Remember: Most issues are solved by checking the `.env` file and ensuring Ollama is running!** 🔧