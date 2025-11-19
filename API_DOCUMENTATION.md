# AI Automation System API Documentation

## Overview
This system provides an AI-powered automation platform with:
- **Telegram Bot Interface** - Chat with AI and trigger automations
- **Orchestrator API** - Manages and executes automation modules
- **Modular Automations** - Pluggable automation modules
- **AI Decision Making** - AI suggests and validates automations

## Architecture

```
[Telegram User] 
    ↓ (chat messages)
[AI Automation Bot] 
    ↓ (API calls)
[Orchestrator API] 
    ↓ (loads & executes)
[Automation Modules]
```

## Telegram Bot Features

### Commands
- `/start` - Welcome and feature overview
- `/automate` - Show automation menu with inline buttons
- `/help` - Detailed help and examples
- `/status` - System health check

### AI Capabilities
- **Natural Language Processing** - Understands automation requests
- **Smart Suggestions** - Recommends relevant automations
- **Context Awareness** - Remembers conversation context
- **Interactive Menus** - Inline keyboards for easy selection

### Example Conversations
```
User: "I need to organize my messy downloads folder"
Bot: "🤖 I can help with file organization! 
      Available automations:
      • File Organizer - Sort by type, date, or size
      • [Organize Now] [Get Details] [Custom Settings]"

User: "Monitor my blog for changes"
Bot: "📊 Website monitoring available!
      I can check for content changes and notify you.
      [Start Monitoring] [Set Schedule] [Configure Alerts]"
```

## Orchestrator API Endpoints

### Base URL: `http://localhost:8001`

#### GET /health
**Description:** System health check
**Response:**
```json
{
  "status": "healthy",
  "modules_loaded": 3,
  "active_tasks": 2,
  "completed_tasks": 15,
  "failed_tasks": 1,
  "ai_model": "llama3.1:8b"
}
```

#### GET /automations
**Description:** List available automation modules
**Response:**
```json
{
  "automations": [
    {
      "id": "file_organizer",
      "name": "File Organizer",
      "description": "Automatically organize files by type, date, or custom rules",
      "parameters": {
        "source_path": {"type": "string", "required": true},
        "organization_type": {"type": "string", "default": "type"}
      },
      "status": "available"
    }
  ]
}
```

#### POST /execute
**Description:** Execute an automation
**Request Body:**
```json
{
  "automation_id": "file_organizer",
  "parameters": {
    "source_path": "C:/Users/username/Downloads",
    "organization_type": "type"
  }
}
```
**Response:**
```json
{
  "task_id": "abc123",
  "status": "created",
  "automation": "file_organizer"
}
```

#### GET /tasks/{task_id}
**Description:** Get task status and results
**Response:**
```json
{
  "id": "abc123",
  "automation_id": "file_organizer",
  "status": "completed",
  "created_at": "2025-11-17T22:30:00",
  "completed_at": "2025-11-17T22:30:15",
  "result": {
    "success": true,
    "files_organized": 25,
    "organization_type": "type"
  }
}
```

#### GET /tasks
**Description:** List all tasks
**Response:**
```json
{
  "tasks": [
    {
      "id": "abc123",
      "automation_id": "file_organizer",
      "status": "completed",
      "created_at": "2025-11-17T22:30:00"
    }
  ]
}
```

#### POST /ai-decision
**Description:** Get AI analysis and recommendations
**Request Body:**
```json
{
  "prompt": "User wants to organize files and monitor websites"
}
```
**Response:**
```json
{
  "decision": "I recommend starting with file organization using the File Organizer module, then setting up website monitoring..."
}
```

## Available Automation Modules

### 1. File Organizer (`file_organizer`)
**Purpose:** Organize files in directories
**Parameters:**
- `source_path` (required): Directory to organize
- `organization_type`: "type", "date", or "size" 
- `create_folders`: Boolean, create category folders
- `file_types`: Array of file types to organize

**Example Usage:**
```json
{
  "source_path": "C:/Users/username/Downloads",
  "organization_type": "type",
  "create_folders": true
}
```

### 2. Website Monitor (`website_monitor`)
**Purpose:** Monitor websites for content changes
**Parameters:**
- `url` (required): Website URL to monitor
- `check_interval`: Check frequency in seconds
- `alert_method`: "log", "email", or "webhook"
- `save_snapshots`: Boolean, save content snapshots

**Example Usage:**
```json
{
  "url": "https://example.com/blog",
  "check_interval": 300,
  "alert_method": "log",
  "save_snapshots": true
}
```

### 3. System Monitor (`system_monitor`)
**Purpose:** Monitor system health and resources
**Parameters:**
- `metrics`: Array ["cpu", "memory", "disk", "network", "processes"]
- `threshold_cpu`: CPU alert threshold (%)
- `threshold_memory`: Memory alert threshold (%)
- `threshold_disk`: Disk alert threshold (%)
- `save_report`: Boolean, save detailed report

**Example Usage:**
```json
{
  "metrics": ["cpu", "memory", "disk"],
  "threshold_cpu": 80.0,
  "threshold_memory": 85.0,
  "save_report": true
}
```

## Configuration

### Environment Variables (.env)
```env
# Telegram Bot
TELEGRAM_BOT_TOKEN=your_bot_token_here

# Ollama AI
OLLAMA_API_URL=http://localhost:11434/api/generate
# Use a smaller model for chat (faster) and a stronger model for automation tasks
OLLAMA_CHAT_MODEL=nemotron-mini:4b
OLLAMA_AUTOMATION_MODEL=llama3.1:8b
# Optional legacy fallback single-model variable
# OLLAMA_MODEL=llama3.1:8b

# Orchestrator
ORCHESTRATOR_API_URL=http://localhost:8001
ORCHESTRATOR_AI_MODEL=llama3.1:8b

# Webhooks (optional)
NGROK_WEBHOOK_HOST=
WEBHOOK_PORT=8000
```

## Setup Instructions

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Start System Components
```bash
# Option A: Use startup script
start_automation_system.bat

# Option B: Manual startup
# Terminal 1: Start Orchestrator
python orchestrator/orchestrator.py

# Terminal 2: Start Bot
python automation/ai_automation_bot.py
```

### 3. Test System
```bash
test_system.bat
```

## Adding Custom Automation Modules

### 1. Create Module File
Create a new `.py` file in `automation_modules/`:

```python
from orchestrator.orchestrator import AutomationModule

class MyCustomAutomation(AutomationModule):
    def __init__(self):
        super().__init__()
        self.name = "My Custom Automation"
        self.description = "What this automation does"
        self.parameters = {
            'param1': {'type': 'string', 'required': True},
            'param2': {'type': 'integer', 'default': 10}
        }
    
    def execute(self, parameters=None):
        # Your automation logic here
        self.log("Starting custom automation")
        
        # Do your work...
        
        return {
            'success': True,
            'message': 'Automation completed',
            'data': {}
        }
```

### 2. Restart System
The orchestrator automatically loads new modules on startup.

## Integration Examples

### Python Script Integration
```python
import requests

# Execute automation
response = requests.post('http://localhost:8001/execute', json={
    'automation_id': 'file_organizer',
    'parameters': {'source_path': '/path/to/organize'}
})

task_id = response.json()['task_id']

# Check status
status = requests.get(f'http://localhost:8001/tasks/{task_id}')
print(status.json())
```

### Webhook Integration
Set up webhooks to trigger automations from external events.

### Scheduled Tasks
Use Windows Task Scheduler or cron to trigger automations on schedule.

## Troubleshooting

### Common Issues
1. **Bot not responding**: Check if Ollama service is running
2. **Orchestrator errors**: Verify port 8001 is available
3. **Module not loading**: Check syntax in module files
4. **Permission errors**: Run with appropriate file/folder permissions

### Logs
- Bot logs: Console output
- Orchestrator logs: Console output with timestamps
- Module logs: Individual module logging

### Health Checks
- Bot: Send `/status` command
- Orchestrator: GET `/health` endpoint
- System: Use `test_system.bat`

## Security Considerations

1. **API Security**: Add authentication for production use
2. **File Permissions**: Ensure proper access controls
3. **Input Validation**: Modules should validate parameters
4. **Resource Limits**: Monitor system resources during automation
5. **Network Security**: Secure webhook endpoints and API access

## Performance Optimization

1. **Concurrent Execution**: Orchestrator supports parallel tasks
2. **Resource Monitoring**: Built-in system monitoring
3. **Task Queuing**: Background execution prevents blocking
4. **Caching**: Implement caching for repeated operations

## Future Enhancements

1. **Web Dashboard**: Visual interface for managing automations
2. **Database Storage**: Persistent task and result storage  
3. **User Management**: Multi-user support with permissions
4. **Advanced Scheduling**: Cron-like scheduling system
5. **Cloud Integration**: Support for cloud services and APIs