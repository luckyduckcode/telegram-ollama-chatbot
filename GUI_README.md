# 🖥️ Telegram Ollama Chatbot Desktop GUI Application

Professional desktop interface for controlling Telegram Ollama Chatbot with one-click start/stop functionality.

## 🎯 Features

### 🎮 **Simple Control Interface**
- **🟢 START/STOP Button** - One-click bot control
- **🔄 RESTART Button** - Quick bot restart
- **⚙️ SETTINGS Button** - Configure bot settings
- **Real-time Status** - Live system monitoring

### 📊 **Status Dashboard**
- **🤖 Bot Status** - Online/Offline with visual indicators
- **🧠 Ollama Status** - AI service monitoring
- **🛡️ Security Status** - Configuration validation
- **📈 Live Updates** - Real-time status refresh

### 📝 **Integrated Logging**
- **Live Log Output** - Real-time bot console output
- **Color-coded Messages** - Error/Warning/Success indicators
- **Log Management** - Clear and save log functions
- **Auto-scroll** - Always shows latest activity

### ⚙️ **Configuration Management**
- **Admin Settings** - Configure admin username
- **Visual Settings Panel** - Easy configuration interface
- **Settings Persistence** - Saves configuration to files

## 🚀 Quick Start

### **Method 1: Run from Source**
```bash
# Start the GUI directly
.\start_gui.bat
```

### **Method 2: Build Desktop App**
```bash
# Build standalone executable
.\build_desktop_app.bat
```

## 🖼️ GUI Screenshots

### Main Interface
```
┌─────────────────────────────────────────────┐
│           🤖 Telegram Ollama Chatbot Controller            │
├─────────────────────────────────────────────┤
│  System Status                              │
│  🟢 Bot: Online                             │
│  🟢 Ollama: Online                          │
│  🛡️ Security: Ready                         │
├─────────────────────────────────────────────┤
│  Bot Control                                │
│  [🔴 STOP BOT] [🔄 RESTART] [⚙️ SETTINGS]    │
├─────────────────────────────────────────────┤
│  Bot Log Output                             │
│  [15:30:45] [INFO] Telegram Ollama Chatbot started...    │
│  [15:30:46] [SUCCESS] Security loaded...   │
│  [15:30:47] [INFO] Message logging...      │
│  [15:30:48] [SUCCESS] Bot ready!           │
│                                             │
│  [Clear Log] [Save Log]                     │
├─────────────────────────────────────────────┤
│  Ready to start Telegram Ollama Chatbot                   │
└─────────────────────────────────────────────┘
```

## 🔧 Building Desktop Application

### **Automatic Build**
```powershell
# Run the build script
.\build_desktop_app.bat

# Or manually:
python build_gui.py
```

### **Manual Build with GUI**
```powershell
# Install auto-py-to-exe
pip install auto-py-to-exe

# Launch GUI builder
auto-py-to-exe

# Configuration:
# Script: gui/telegram_ollama_chatbot_gui.py
# Output: One File
# Console: Window Based (No Console)
# Icon: assets/bot_icon.ico
# Additional Files: security/, automation/, logs/
```

### **Build Output**
- **Executable**: `dist/Telegram_Ollama_Chatbot_Controller.exe`
- **Portable**: Single file, no installation needed
- **Dependencies**: Includes all required Python libraries

## 📱 GUI Components

### **Status Indicators**
- **🟢 Green**: Service online/ready
- **🔴 Red**: Service offline/error  
- **⚠️ Yellow**: Warning/configuration needed
- **❓ Gray**: Checking/unknown status

### **Control Buttons**
```python
# Start/Stop Button States
"🟢 START BOT"    # When bot is offline
"🔴 STOP BOT"     # When bot is online

# Additional Controls  
"🔄 RESTART"      # Restart running bot
"⚙️ SETTINGS"     # Open configuration
```

### **Log Output Colors**
- **White**: General information
- **Green**: Success messages  
- **Red**: Error messages
- **Orange**: Warning messages
- **Gray**: Debug information

## ⚙️ Configuration Panel

### **Settings Window**
```
┌─────────────────────────────┐
│      ⚙️ Bot Settings         │
├─────────────────────────────┤
│  Admin Username:            │
│  [duck_on_tg________]       │
│                             │
│  Bot Token: (Optional)      │
│  [8406301774:AAH...]        │
│                             │
│  Ollama URL:                │
│  [http://localhost:11434]   │
│                             │
│  [Save Settings] [Cancel]   │
└─────────────────────────────┘
```

### **Settings Features**
- **Admin Username**: Configure approval admin
- **Bot Token**: Update Telegram bot token
- **Ollama URL**: Configure AI service endpoint
- **Auto-save**: Settings saved to configuration files

## 🔍 Status Monitoring

### **Real-time Checks**
```python
# Checks every 2 seconds:
✅ Ollama API health (http://localhost:11434/api/tags)
✅ Security files exist (security/authorized_users.json)  
✅ Bot process running
✅ Configuration validity
```

### **Status Messages**
- **🟢 Bot: Online** - Telegram Ollama Chatbot is running
- **🟢 Ollama: Online** - AI service ready
- **🛡️ Security: Ready** - Auth system configured
- **⚠️ Security: Not Configured** - Missing config files

## 📋 Log Management

### **Log Features**
- **Real-time Output**: Live bot console output
- **Timestamp**: All messages timestamped
- **Color Coding**: Visual message classification
- **Auto-scroll**: Always shows latest activity
- **Size Management**: Automatically limits log size

### **Log Actions**
- **Clear Log**: Remove all displayed messages
- **Save Log**: Export to timestamped file
- **Auto-save**: Logs saved to `gui_logs/` directory

## 🛠️ Development Features

### **Error Handling**
```python
# Comprehensive error handling for:
- Process startup failures
- Ollama connectivity issues  
- Configuration file errors
- Permission problems
- Resource conflicts
```

### **Threading**
```python
# Separate threads for:
- Bot process monitoring
- Output capture and display
- Status updates
- GUI responsiveness
```

### **Resource Management**
```python
# Proper cleanup:
- Process termination on exit
- Thread cleanup
- File handle management
- Memory management
```

## 📦 Distribution

### **Packaging for Distribution**
1. **Build Executable**: Run `build_desktop_app.bat`
2. **Include Dependencies**: Ensure Ollama is available
3. **Configuration**: Include security/ directory
4. **Documentation**: Include README files

### **Installation Package Structure**
```
Telegram_Ollama_Chatbot_Desktop/
├── Telegram_Ollama_Chatbot_Controller.exe    # Main executable
├── security/                   # Configuration files
├── automation/                 # Bot scripts  
├── logs/                       # Log files
├── README.md                   # Documentation
└── requirements.txt            # Python dependencies
```

### **System Requirements**
- **Windows**: 10/11 (64-bit)
- **Python**: 3.8+ (if running from source)
- **Ollama**: Latest version for AI features
- **Memory**: 512MB+ RAM
- **Storage**: 100MB+ free space

## 🎨 Customization

### **Theming**
```python
# Color scheme customization:
colors = {
    'bg': '#2b2b2b',        # Dark background
    'fg': '#ffffff',        # White text
    'success': '#4CAF50',   # Green success
    'error': '#f44336',     # Red error
    'warning': '#ff9800',   # Orange warning
    'info': '#2196F3'       # Blue info
}
```

### **UI Modifications**
- **Window Size**: Adjustable geometry
- **Font Choices**: Configurable fonts
- **Button Styles**: Custom button appearance
- **Icon Integration**: Custom icon support

## 🚨 Troubleshooting

### **Common Issues**

1. **"Ollama not running" Error**
   ```bash
   # Solution: Start Ollama service
   ollama serve
   ```

2. **"Bot script not found" Error**
   ```bash
   # Solution: Ensure file exists
   ls automation/telegram_ollama_chatbot.py
   ```

3. **Permission Errors**
   ```bash
   # Solution: Run as administrator or check file permissions
   ```

4. **Build Failures**
   ```bash
   # Solution: Install build dependencies
   pip install auto-py-to-exe pyinstaller
   ```

### **Debug Mode**
- Enable debug logging in source code
- Check console output for detailed errors
- Verify all file paths are correct
- Test individual components

---

**🎉 The GUI provides a complete desktop experience for managing Telegram Ollama Chatbot with professional styling, real-time monitoring, and one-click control!**