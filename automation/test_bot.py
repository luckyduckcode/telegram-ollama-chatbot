import requests
import time
import json
import os

# Load environment
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# Configuration
BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', 'YOUR_BOT_TOKEN_HERE')
OLLAMA_API_URL = os.getenv('OLLAMA_API_URL', 'http://localhost:11434/api/generate')
# Default chat model for tests
OLLAMA_CHAT_MODEL = os.getenv('OLLAMA_CHAT_MODEL', 'nemotron-mini:4b')
# Automation model (not used by test bot but keep consistent)
OLLAMA_AUTOMATION_MODEL = os.getenv('OLLAMA_AUTOMATION_MODEL', 'llama3.1:8b')

class SimpleTelegramBot:
    def __init__(self, token):
        self.token = token
        self.api_url = f"https://api.telegram.org/bot{token}"
        self.offset = 0
        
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
    
    def send_message(self, chat_id, text):
        """Send message to Telegram"""
        try:
            url = f"{self.api_url}/sendMessage"
            data = {'chat_id': chat_id, 'text': text}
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
    
    def get_ollama_response(self, prompt):
        """Get response from Ollama"""
        try:
            data = {
                "model": OLLAMA_CHAT_MODEL,
                "prompt": prompt,
                "stream": False
            }
            
            print(f"Sending to Ollama: {prompt[:50]}...")
            response = requests.post(OLLAMA_API_URL, json=data, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            ai_response = result.get('response', 'No response received')
            print(f"Ollama responded: {ai_response[:50]}...")
            return ai_response
            
        except Exception as e:
            print(f"Ollama error: {e}")
            return "Sorry, I'm having trouble connecting to the AI service."
    
    def handle_message(self, message):
        """Handle incoming message"""
        chat_id = message['chat']['id']
        text = message.get('text', '')
        user = message.get('from', {}).get('first_name', 'User')
        
        print(f"Message from {user}: {text}")
        
        if text.startswith('/start'):
            response = f"Hi {user}! 👋 I'm your AI bot with Ollama integration. Send me any message!"
        elif text.startswith('/help'):
            response = "🤖 Commands:\n/start - Start\n/help - This help\n/status - Check Ollama\n\nJust send any message for AI response!"
        elif text.startswith('/status'):
            try:
                test_response = requests.get('http://localhost:11434/api/tags', timeout=5)
                if test_response.status_code == 200:
                    response = "✅ Ollama is running and ready!"
                else:
                    response = "⚠️ Ollama may have issues"
            except:
                response = "❌ Cannot connect to Ollama service"
        else:
            # Send typing indicator
            self.send_typing(chat_id)
            # Get AI response
            response = self.get_ollama_response(text)
        
        # Send response
        self.send_message(chat_id, response)
    
    def run(self):
        """Main bot loop"""
        print("🤖 Simple Telegram Bot starting...")
        print(f"📡 Using Ollama chat model: {OLLAMA_CHAT_MODEL}")
        print("✅ Bot is running! Press Ctrl+C to stop.")
        
        try:
            while True:
                updates = self.get_updates()
                
                if updates and updates.get('ok'):
                    for update in updates.get('result', []):
                        self.offset = update['update_id']
                        
                        if 'message' in update:
                            self.handle_message(update['message'])
                
                time.sleep(1)  # Prevent hammering the API
                
        except KeyboardInterrupt:
            print("\n🛑 Bot stopped by user")
        except Exception as e:
            print(f"❌ Bot error: {e}")

if __name__ == '__main__':
    bot = SimpleTelegramBot(BOT_TOKEN)
    bot.run()