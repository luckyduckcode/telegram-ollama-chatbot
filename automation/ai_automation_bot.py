"""
Enhanced Telegram Bot with API Integration and Automation Capabilities
"""

import requests
import time
import json
import os
import threading
from datetime import datetime
from typing import Dict, List, Any
import asyncio
from concurrent.futures import ThreadPoolExecutor

# Load environment
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# Configuration
BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', 'YOUR_BOT_TOKEN_HERE')
OLLAMA_API_URL = os.getenv('OLLAMA_API_URL', 'http://localhost:11434/api/generate')
# Separate models for chat vs automation workloads
OLLAMA_CHAT_MODEL = os.getenv('OLLAMA_CHAT_MODEL', 'nemotron-mini:4b')
OLLAMA_AUTOMATION_MODEL = os.getenv('OLLAMA_AUTOMATION_MODEL', 'llama3.1:8b')
ORCHESTRATOR_API_URL = os.getenv('ORCHESTRATOR_API_URL', 'http://localhost:8001')

class AutomationTelegramBot:
    def __init__(self, token):
        self.token = token
        self.api_url = f"https://api.telegram.org/bot{token}"
        self.offset = 0
        self.active_sessions = {}  # Track user automation sessions
        self.executor = ThreadPoolExecutor(max_workers=4)
        
    def get_updates(self):
        """Get updates from Telegram"""
        try:
            url = f"{self.api_url}/getUpdates"
            params = {'offset': self.offset + 1, 'timeout': 10}
            response = requests.get(url, params=params, timeout=15)
            return response.json()
        except Exception as e:
            print(f"Error getting updates: {e}")
            return None
    
    def send_message(self, chat_id, text, reply_markup=None):
        """Send message to Telegram"""
        try:
            url = f"{self.api_url}/sendMessage"
            data = {
                'chat_id': chat_id, 
                'text': text,
                'parse_mode': 'Markdown'
            }
            if reply_markup:
                data['reply_markup'] = json.dumps(reply_markup)
            
            response = requests.post(url, data=data, timeout=10)
            return response.json()
        except Exception as e:
            print(f"Error sending message: {e}")
            return None
    
    def send_typing(self, chat_id):
        """Send typing action"""
        try:
            url = f"{self.api_url}/sendChatAction"
            data = {'chat_id': chat_id, 'action': 'typing'}
            requests.post(url, data=data, timeout=5)
        except:
            pass
    
    def get_ai_response(self, prompt, context="general"):
        """Get AI response with context awareness and model routing."""
        try:
            # Enhanced prompt with automation context
            if context == "automation":
                system_prompt = """You are an AI automation assistant. You can:
1. Suggest automations for common tasks
2. Help users create workflows
3. Explain automation possibilities
4. Guide users through automation setup

Available automation types:
- File operations (organize, backup, cleanup)
- Web scraping and monitoring
- Email automation
- System monitoring
- Data processing
- API integrations
- Scheduled tasks

When suggesting automations, be specific about what can be done and ask clarifying questions."""
                full_prompt = f"{system_prompt}\n\nUser: {prompt}\nAssistant:"
                model_to_use = OLLAMA_AUTOMATION_MODEL
            else:
                full_prompt = prompt
                model_to_use = OLLAMA_CHAT_MODEL

            data = {
                "model": model_to_use,
                "prompt": full_prompt,
                "stream": False,
                "options": {
                    "temperature": 0.7,
                    "max_tokens": 1000
                }
            }

            response = requests.post(OLLAMA_API_URL, json=data, timeout=45)
            response.raise_for_status()

            result = response.json()
            return result.get('response', 'No response received')

        except Exception as e:
            print(f"AI error: {e}")
            return "Sorry, I'm having trouble with the AI service right now."
    
    def call_orchestrator_api(self, endpoint, data=None, method="GET"):
        """Call the orchestrator API"""
        try:
            url = f"{ORCHESTRATOR_API_URL}/{endpoint}"
            
            if method == "GET":
                response = requests.get(url, timeout=10)
            elif method == "POST":
                response = requests.post(url, json=data, timeout=30)
            elif method == "PUT":
                response = requests.put(url, json=data, timeout=30)
            
            if response.status_code == 200:
                return response.json()
            else:
                return {"error": f"API error: {response.status_code}"}
                
        except requests.exceptions.ConnectionError:
            return {"error": "Orchestrator API not available"}
        except Exception as e:
            return {"error": str(e)}
    
    def get_available_automations(self):
        """Get list of available automation modules"""
        result = self.call_orchestrator_api("automations")
        if "error" not in result:
            return result.get("automations", [])
        return []
    
    def suggest_automations(self, user_input):
        """AI-powered automation suggestions"""
        automations = self.get_available_automations()
        
        # Use AI to analyze user input and suggest relevant automations
        suggestion_prompt = f"""
Based on this user request: "{user_input}"

Available automation modules: {[auto['name'] for auto in automations]}

Suggest the most relevant automations and explain how they could help. 
Be specific about what each automation can do.
"""
        
        return self.get_ai_response(suggestion_prompt, context="automation")
    
    def create_automation_keyboard(self, automations):
        """Create inline keyboard for automation selection"""
        keyboard = []
        for auto in automations[:6]:  # Limit to 6 options
            keyboard.append([{
                "text": f"🤖 {auto['name']}",
                "callback_data": f"auto_{auto['id']}"
            }])
        
        keyboard.append([{"text": "❓ Get Suggestions", "callback_data": "suggest"}])
        keyboard.append([{"text": "📋 View All", "callback_data": "list_all"}])
        
        return {"inline_keyboard": keyboard}
    
    def execute_automation(self, automation_id, parameters=None):
        """Execute an automation through the orchestrator"""
        data = {
            "automation_id": automation_id,
            "parameters": parameters or {}
        }
        
        result = self.call_orchestrator_api("execute", data, method="POST")
        return result
    
    def handle_automation_command(self, chat_id, user_input):
        """Handle automation-related commands"""
        self.send_typing(chat_id)
        
        if user_input.lower().startswith('/automate'):
            # Show available automations
            automations = self.get_available_automations()
            
            if not automations:
                self.send_message(chat_id, "🤖 **Automation System**\n\nThe automation orchestrator is not available right now. Please make sure it's running.")
                return
            
            text = "🤖 **Available Automations:**\n\n"
            for auto in automations[:5]:
                text += f"• **{auto['name']}** - {auto['description']}\n"
            
            if len(automations) > 5:
                text += f"\n_And {len(automations) - 5} more..._"
            
            text += "\n\nSelect an automation or ask me to suggest one!"
            
            keyboard = self.create_automation_keyboard(automations)
            self.send_message(chat_id, text, reply_markup=keyboard)
            
        elif any(keyword in user_input.lower() for keyword in ['automate', 'automation', 'workflow', 'task']):
            # AI suggests relevant automations
            suggestions = self.suggest_automations(user_input)
            
            response = f"🤖 **Automation Suggestions**\n\n{suggestions}\n\n"
            response += "Use `/automate` to see all available automations or tell me more about what you'd like to automate!"
            
            self.send_message(chat_id, response)
        
        else:
            return False  # Not an automation command
        
        return True
    
    def handle_callback_query(self, callback_query):
        """Handle inline keyboard callbacks"""
        chat_id = callback_query['message']['chat']['id']
        data = callback_query['data']
        
        if data.startswith('auto_'):
            automation_id = data.replace('auto_', '')
            # Execute the selected automation
            result = self.execute_automation(automation_id)
            
            if "error" in result:
                response = f"❌ **Automation Error**\n\n{result['error']}"
            else:
                response = f"✅ **Automation Started**\n\nTask ID: `{result.get('task_id', 'N/A')}`\nStatus: {result.get('status', 'Running')}"
            
            self.send_message(chat_id, response)
            
        elif data == 'suggest':
            response = "💡 **Tell me what you'd like to automate!**\n\nFor example:\n• 'Organize my downloads folder'\n• 'Monitor a website for changes'\n• 'Backup my photos automatically'\n• 'Send weekly reports'"
            self.send_message(chat_id, response)
            
        elif data == 'list_all':
            automations = self.get_available_automations()
            text = "📋 **All Available Automations:**\n\n"
            
            for auto in automations:
                text += f"🤖 **{auto['name']}**\n"
                text += f"_{auto['description']}_\n"
                text += f"Status: {auto.get('status', 'Available')}\n\n"
            
            self.send_message(chat_id, text)
    
    def handle_message(self, message):
        """Enhanced message handling"""
        chat_id = message['chat']['id']
        text = message.get('text', '')
        user = message.get('from', {}).get('first_name', 'User')
        
        print(f"Message from {user}: {text}")
        
        # Handle standard commands
        if text.startswith('/start'):
            response = f"""👋 **Welcome {user}!**

I'm your **AI Automation Bot**! I can:

🤖 **Chat & Answer Questions** - Ask me anything
⚡ **Suggest Automations** - Tell me what tasks you want to automate
🔧 **Execute Automations** - Run automated workflows
📊 **Monitor Tasks** - Track automation progress

**Quick Commands:**
• `/automate` - Show available automations
• `/help` - Get detailed help
• `/status` - Check system status

**Try saying:** _"I want to automate organizing my files"_
"""
            self.send_message(chat_id, response)
            
        elif text.startswith('/help'):
            response = """📖 **Help & Commands**

**Basic Commands:**
• `/start` - Welcome message
• `/help` - This help menu
• `/status` - System status
• `/automate` - Show automation menu

**Automation Features:**
🔍 **Discover** - Ask "what can you automate?"
💡 **Suggest** - Tell me your task, I'll suggest automations
⚡ **Execute** - Run automations directly from chat
📊 **Monitor** - Track running automations

**Examples:**
• _"Automate my file organization"_
• _"I need help with email automation"_
• _"Monitor my website for changes"_
• _"Schedule weekly backups"_

Just describe what you want to automate and I'll help! 🚀
"""
            self.send_message(chat_id, response)
            
        elif text.startswith('/status'):
            # Check system status
            orchestrator_status = self.call_orchestrator_api("health")
            ai_status = "✅ Online"
            
            try:
                test_response = requests.get('http://localhost:11434/api/tags', timeout=5)
                ollama_status = "✅ Online" if test_response.status_code == 200 else "❌ Offline"
            except:
                ollama_status = "❌ Offline"
            
            if "error" in orchestrator_status:
                orch_status = "❌ Offline"
                active_automations = "N/A"
            else:
                orch_status = "✅ Online"
                active_automations = orchestrator_status.get("active_tasks", 0)
            
            response = f"""📊 **System Status**

**Core Services:**
🤖 Bot API: {ai_status}
🧠 Ollama AI: {ollama_status}
⚡ Orchestrator: {orch_status}

**Automation System:**
📋 Active Tasks: {active_automations}
🔧 Models: Chat={OLLAMA_CHAT_MODEL} | Automation={OLLAMA_AUTOMATION_MODEL}

**Last Updated:** {datetime.now().strftime('%H:%M:%S')}
"""
            self.send_message(chat_id, response)
            
        # Check if it's an automation-related command
        elif self.handle_automation_command(chat_id, text):
            return  # Already handled
            
        else:
            # Regular AI chat
            self.send_typing(chat_id)
            
            # Determine context based on keywords
            context = "automation" if any(word in text.lower() for word in ['automate', 'automation', 'workflow', 'task', 'schedule']) else "general"
            
            response = self.get_ai_response(text, context=context)
            
            # Add automation suggestions for relevant queries
            if context == "automation":
                response += "\n\n💡 _Use `/automate` to see available automations!_"
            
            self.send_message(chat_id, response)
    
    def run(self):
        """Main bot loop with enhanced features"""
        print("🤖 AI Automation Bot starting...")
        print(f"🧠 Models: Chat={OLLAMA_CHAT_MODEL} | Automation={OLLAMA_AUTOMATION_MODEL}")
        print(f"⚡ Orchestrator API: {ORCHESTRATOR_API_URL}")
        print("✅ Bot is running! Press Ctrl+C to stop.")
        
        try:
            while True:
                updates = self.get_updates()
                
                if updates and updates.get('ok'):
                    for update in updates.get('result', []):
                        self.offset = update['update_id']
                        
                        # Handle regular messages
                        if 'message' in update:
                            self.executor.submit(self.handle_message, update['message'])
                        
                        # Handle callback queries (inline keyboard presses)
                        elif 'callback_query' in update:
                            self.executor.submit(self.handle_callback_query, update['callback_query'])
                
                time.sleep(1)  # Prevent API hammering
                
        except KeyboardInterrupt:
            print("\n🛑 Bot stopped by user")
        except Exception as e:
            print(f"❌ Bot error: {e}")
        finally:
            self.executor.shutdown(wait=True)

if __name__ == '__main__':
    bot = AutomationTelegramBot(BOT_TOKEN)
    bot.run()