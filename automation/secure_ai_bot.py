"""
Secure Enhanced Telegram Bot with RAG Integration and User Authentication
"""

import requests
import time
import json
import os
import threading
import sys
from datetime import datetime
from typing import Dict, List, Any
from concurrent.futures import ThreadPoolExecutor

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from security.security_manager import SecurityManager
from rag_databases.rag_manager import UserRAGManager

# Load environment
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# Configuration
BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', 'YOUR_BOT_TOKEN_HERE')
OLLAMA_API_URL = os.getenv('OLLAMA_API_URL', 'http://localhost:11434/api/generate')
# Use a smaller, stable chat model and a stronger automation model by default
OLLAMA_CHAT_MODEL = os.getenv('OLLAMA_CHAT_MODEL', 'nemotron-mini:4b')
OLLAMA_AUTOMATION_MODEL = os.getenv('OLLAMA_AUTOMATION_MODEL', 'llama3.1:8b')
ORCHESTRATOR_API_URL = os.getenv('ORCHESTRATOR_API_URL', 'http://localhost:8001')

class SecureAutomationBot:
    def __init__(self, token):
        self.token = token
        self.api_url = f"https://api.telegram.org/bot{token}"
        self.offset = 0
        self.executor = ThreadPoolExecutor(max_workers=4)
        
        # Initialize security and RAG managers
        self.security_manager = SecurityManager()
        self.user_rag_managers: Dict[int, UserRAGManager] = {}
        
        # Track user sessions and states
        self.user_sessions = {}
        self.user_states = {}  # For multi-step operations
        
        print("🤖 Secure Automation Bot initialized with authentication and RAG support")
        
    def get_or_create_rag_manager(self, user_id: int) -> UserRAGManager:
        """Get or create RAG manager for authorized user"""
        if user_id not in self.user_rag_managers:
            try:
                self.user_rag_managers[user_id] = UserRAGManager(user_id, self.security_manager)
            except PermissionError:
                raise PermissionError("User not authorized")
        return self.user_rag_managers[user_id]
        
    def authenticate_user(self, user_data: Dict) -> bool:
        """Authenticate user and create session"""
        user_id = user_data.get('id')
        username = user_data.get('username', 'Unknown')
        first_name = user_data.get('first_name', 'User')
        last_name = user_data.get('last_name')
        
        return self.security_manager.authenticate_user(
            user_id, username, first_name, last_name
        )
        
    def is_action_allowed(self, user_id: int, action: str, resource: str = None) -> bool:
        """Check if user can perform action"""
        return self.security_manager.is_action_allowed(user_id, action, resource)
        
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
                
            response = requests.post(url, json=data, timeout=10)
            return response.json()
        except Exception as e:
            print(f"Error sending message: {e}")
            return None
    
    def handle_start_command(self, chat_id: int, user_data: Dict):
        """Handle /start command with authentication"""
        user_id = user_data.get('id')
        username = user_data.get('username', 'Unknown')
        
        try:
            # Authenticate user
            if self.authenticate_user(user_data):
                welcome_msg = f"""🔒 *Welcome to Secure AI Automation Bot*, {user_data.get('first_name', 'User')}!

✅ *Authentication Successful*

🤖 I'm your personal AI assistant with automation capabilities and document knowledge.

*Available Commands:*
• `/help` - Show available commands
• `/rag` - Manage your personal documents
• `/automate` - AI automation suggestions
• `/status` - Check system status
• `/security` - Security information

*Features:*
🔐 Secure user authentication
📚 Personal RAG database (your documents only)
🤖 AI-powered automation suggestions
⚡ Task execution capabilities
🛡️ Data isolation and encryption

Type a message to start chatting with AI!"""

                # Create initial inline keyboard
                keyboard = {
                    'inline_keyboard': [
                        [{'text': '📚 Manage Documents', 'callback_data': 'rag_menu'}],
                        [{'text': '⚡ Automations', 'callback_data': 'automation_menu'}],
                        [{'text': '📊 System Status', 'callback_data': 'system_status'}],
                        [{'text': '🛡️ Security Info', 'callback_data': 'security_info'}]
                    ]
                }
                
                self.send_message(chat_id, welcome_msg, keyboard)
                
            else:
                # User not authorized
                unauthorized_msg = f"""🚫 *Access Denied*

Sorry {username}, you are not authorized to use this bot.

*To get access:*
1. Contact the administrator
2. Provide your Telegram User ID: `{user_id}`
3. Wait for authorization approval

🔒 This bot requires explicit authorization for security."""

                self.send_message(chat_id, unauthorized_msg)
                
        except Exception as e:
            error_msg = f"🔴 Authentication error: {str(e)}"
            self.send_message(chat_id, error_msg)
    
    def handle_help_command(self, chat_id: int, user_id: int):
        """Handle /help command"""
        if not self.security_manager.is_user_authorized(user_id):
            self.send_message(chat_id, "🚫 Access denied. Please use /start to authenticate.")
            return
        
        help_text = """🤖 *Secure AI Automation Bot - Help*

*Main Commands:*
• `/start` - Initialize and authenticate
• `/help` - Show this help message
• `/rag` - Manage your personal documents
• `/automate` - Get automation suggestions
• `/status` - System and user status
• `/security` - Security information

*RAG Database Commands:*
• `/rag add <title> <content>` - Add document
• `/rag search <query>` - Search documents  
• `/rag list` - List all documents
• `/rag delete <doc_id>` - Delete document
• `/rag stats` - Database statistics

*AI Chat:*
Just type any message to chat with AI. Your personal documents will provide context for better responses.

*Automation:*
Ask about automation tasks and I'll suggest and execute them for you.

*Security Features:*
🔐 User authentication required
📚 Isolated personal RAG database
🛡️ Encrypted data storage
📊 Audit logging
⏱️ Rate limiting protection"""

        self.send_message(chat_id, help_text)
    
    def handle_rag_command(self, chat_id: int, user_id: int, message_parts: List[str]):
        """Handle RAG-related commands"""
        if not self.security_manager.is_user_authorized(user_id):
            self.send_message(chat_id, "🚫 Access denied. Please authenticate first with /start")
            return
        
        try:
            rag_manager = self.get_or_create_rag_manager(user_id)
            
            if len(message_parts) < 2:
                # Show RAG menu
                self.show_rag_menu(chat_id, rag_manager)
                return
            
            subcommand = message_parts[1].lower()
            
            if subcommand == "add":
                if len(message_parts) < 4:
                    self.send_message(chat_id, "📝 Usage: `/rag add <title> <content>`")
                    return
                
                title = message_parts[2]
                content = " ".join(message_parts[3:])
                
                doc_id = rag_manager.add_document(title, content, source="telegram_input")
                self.send_message(chat_id, f"✅ Document added successfully!\n📄 Title: {title}\n🔖 ID: {doc_id}")
                
            elif subcommand == "search":
                if len(message_parts) < 3:
                    self.send_message(chat_id, "🔍 Usage: `/rag search <query>`")
                    return
                    
                query = " ".join(message_parts[2:])
                results = rag_manager.search_documents(query)
                
                if results:
                    response = f"🔍 *Search Results for: {query}*\n\n"
                    for i, result in enumerate(results[:5], 1):
                        response += f"📄 *{i}. {result.title}*\n"
                        response += f"🎯 Similarity: {result.similarity_score}\n"
                        response += f"📝 {result.content[:200]}{'...' if len(result.content) > 200 else ''}\n"
                        response += f"🔖 ID: `{result.document_id}`\n\n"
                else:
                    response = f"🔍 No documents found for: '{query}'"
                    
                self.send_message(chat_id, response)
                
            elif subcommand == "list":
                docs = list(rag_manager.documents.values())
                if docs:
                    response = f"📚 *Your Documents* ({len(docs)} total)\n\n"
                    for i, doc in enumerate(docs[:10], 1):
                        response += f"📄 *{i}. {doc.title}*\n"
                        response += f"📅 {doc.created_at[:10]}\n"
                        response += f"🔖 `{doc.id}`\n\n"
                    
                    if len(docs) > 10:
                        response += f"... and {len(docs) - 10} more documents"
                else:
                    response = "📚 No documents in your database yet."
                    
                self.send_message(chat_id, response)
                
            elif subcommand == "delete":
                if len(message_parts) < 3:
                    self.send_message(chat_id, "🗑️ Usage: `/rag delete <doc_id>`")
                    return
                    
                doc_id = message_parts[2]
                if rag_manager.delete_document(doc_id):
                    self.send_message(chat_id, f"🗑️ Document deleted successfully: `{doc_id}`")
                else:
                    self.send_message(chat_id, f"❌ Document not found: `{doc_id}`")
                    
            elif subcommand == "stats":
                stats = rag_manager.get_rag_stats()
                response = f"""📊 *Your RAG Database Statistics*

📄 Documents: {stats['total_documents']} / {stats['max_documents']}
📝 Content Length: {stats['total_content_length']:,} characters
🤖 Embedding Model: {stats['embedding_model']}
🎯 Similarity Threshold: {stats['similarity_threshold']}

*File Types:*
{chr(10).join([f'• {ft}: {count}' for ft, count in stats['file_types'].items()])}

*Sources:*
{chr(10).join([f'• {src}: {count}' for src, count in stats['sources'].items()])}"""
                
                self.send_message(chat_id, response)
                
            else:
                self.send_message(chat_id, f"❌ Unknown RAG command: {subcommand}\nUse `/rag` to see available options.")
                
        except PermissionError:
            self.send_message(chat_id, "🚫 Access denied. User not authorized.")
        except Exception as e:
            self.send_message(chat_id, f"❌ RAG command error: {str(e)}")
    
    def show_rag_menu(self, chat_id: int, rag_manager: UserRAGManager):
        """Show RAG management menu"""
        stats = rag_manager.get_rag_stats()
        
        menu_text = f"""📚 *Personal RAG Database*

📊 *Statistics:*
• Documents: {stats['total_documents']} / {stats['max_documents']}
• Total Content: {stats['total_content_length']:,} chars
• Embedding Model: {stats['embedding_model']}

*Quick Commands:*
• `/rag add <title> <content>` - Add document
• `/rag search <query>` - Search documents
• `/rag list` - List all documents
• `/rag stats` - Detailed statistics

Use the buttons below for common actions:"""

        keyboard = {
            'inline_keyboard': [
                [{'text': '📝 Add Document', 'callback_data': 'rag_add_prompt'}],
                [{'text': '🔍 Search Documents', 'callback_data': 'rag_search_prompt'}],
                [{'text': '📋 List Documents', 'callback_data': 'rag_list'}],
                [{'text': '📊 Statistics', 'callback_data': 'rag_stats'}],
                [{'text': '🔙 Main Menu', 'callback_data': 'main_menu'}]
            ]
        }
        
        self.send_message(chat_id, menu_text, keyboard)
    
    def handle_security_command(self, chat_id: int, user_id: int):
        """Handle /security command"""
        if not self.security_manager.is_user_authorized(user_id):
            self.send_message(chat_id, "🚫 Access denied. Please authenticate first with /start")
            return
        
        try:
            profile = self.security_manager.user_profiles.get(user_id)
            if not profile:
                self.send_message(chat_id, "❌ User profile not found")
                return
            
            security_info = f"""🛡️ *Security Information*

👤 *Your Profile:*
• User ID: `{profile.user_id}`
• Username: @{profile.username}
• Access Level: {profile.access_level}
• Account Status: {'🟢 Active' if profile.is_active else '🔴 Inactive'}
• Created: {profile.created_at[:10]}
• Last Login: {profile.last_login[:10] if profile.last_login else 'First time'}

🔒 *Security Features:*
• ✅ Authentication required
• ✅ Personal data isolation  
• ✅ Encrypted storage
• ✅ Rate limiting protection
• ✅ Audit logging
• ✅ Session management

📊 *Rate Limiting:*
• Limit: {self.security_manager.config['rate_limit_per_hour']} requests/hour
• Remaining: {profile.rate_limit_remaining}

🔐 *Data Protection:*
• Your documents are stored separately
• Encryption keys are unique per user
• No access to other users' data
• Regular security audits"""

            self.send_message(chat_id, security_info)
            
        except Exception as e:
            self.send_message(chat_id, f"❌ Security command error: {str(e)}")
    
    def handle_ai_chat(self, chat_id: int, user_id: int, message: str):
        """Handle AI chat with RAG context"""
        if not self.security_manager.is_user_authorized(user_id):
            self.send_message(chat_id, "🚫 Access denied. Please authenticate first with /start")
            return
        
        try:
            # Get RAG context for user
            rag_manager = self.get_or_create_rag_manager(user_id)
            rag_context = rag_manager.generate_context_for_query(message)
            
            # Prepare AI prompt with context
            system_prompt = """You are a helpful AI assistant with access to the user's personal documents. 
            Use the provided context from their documents to give more personalized and relevant responses.
            If the context is relevant, reference it naturally in your response.
            If no relevant context is available, respond normally based on your training."""
            
            full_prompt = f"{system_prompt}\n\n{rag_context}\n\nUser Question: {message}"
            
            # Get AI response
            ai_response = self.get_ai_response(full_prompt)
            
            if ai_response:
                # Add indicator if RAG context was used
                if rag_context.strip():
                    response = f"🧠 *AI Response* (with your document context):\n\n{ai_response}"
                else:
                    response = f"🧠 *AI Response*:\n\n{ai_response}"
                
                self.send_message(chat_id, response)
            else:
                self.send_message(chat_id, "❌ Sorry, I couldn't process your request right now. Please try again.")
                
        except Exception as e:
            self.send_message(chat_id, f"❌ AI chat error: {str(e)}")
    
    def get_ai_response(self, prompt: str, context: str = 'general') -> str:
        """Get response from Ollama AI. Use different models for chat vs automation.

        context: 'general'|'automation'
        """
        try:
            model_to_use = OLLAMA_AUTOMATION_MODEL if context == 'automation' else OLLAMA_CHAT_MODEL

            response = requests.post(
                OLLAMA_API_URL,
                json={
                    'model': model_to_use,
                    'prompt': prompt,
                    'stream': False,
                    'options': {
                        'temperature': 0.7,
                        'max_tokens': 500
                    }
                },
                timeout=30
            )

            if response.status_code == 200:
                result = response.json()
                return result.get('response', '').strip()
            else:
                print(f"AI API error: {response.status_code} - {response.text}")
                return None

        except Exception as e:
            print(f"Error getting AI response: {e}")
            return None
    
    def handle_callback_query(self, query_data: Dict):
        """Handle inline keyboard callbacks"""
        callback_data = query_data['data']
        chat_id = query_data['message']['chat']['id']
        user_id = query_data['from']['id']
        
        if not self.security_manager.is_user_authorized(user_id):
            self.send_message(chat_id, "🚫 Access denied.")
            return
        
        if callback_data == 'rag_menu':
            rag_manager = self.get_or_create_rag_manager(user_id)
            self.show_rag_menu(chat_id, rag_manager)
            
        elif callback_data == 'rag_stats':
            self.handle_rag_command(chat_id, user_id, ['rag', 'stats'])
            
        elif callback_data == 'rag_list':
            self.handle_rag_command(chat_id, user_id, ['rag', 'list'])
            
        elif callback_data == 'security_info':
            self.handle_security_command(chat_id, user_id)
            
        elif callback_data == 'system_status':
            self.handle_status_command(chat_id, user_id)
            
        elif callback_data == 'automation_menu':
            self.show_automation_menu(chat_id, user_id)
            
        elif callback_data == 'main_menu':
            self.handle_start_command(chat_id, {'id': user_id, 'first_name': 'User'})
    
    def show_automation_menu(self, chat_id: int, user_id: int):
        """Show automation management menu"""
        menu_text = """⚡ *Automation Center*

🤖 *Available Features:*
• AI-powered automation suggestions
• Task execution and monitoring
• Custom automation scripts
• System integration

*Commands:*
• `/automate <task description>` - Get automation suggestions
• Type your automation needs in natural language

Choose an option below:"""

        keyboard = {
            'inline_keyboard': [
                [{'text': '🔧 Available Automations', 'callback_data': 'list_automations'}],
                [{'text': '💡 AI Suggestions', 'callback_data': 'ai_automate'}],
                [{'text': '📊 Automation Status', 'callback_data': 'automation_status'}],
                [{'text': '🔙 Main Menu', 'callback_data': 'main_menu'}]
            ]
        }
        
        self.send_message(chat_id, menu_text, keyboard)
    
    def handle_status_command(self, chat_id: int, user_id: int):
        """Handle /status command"""
        if not self.security_manager.is_user_authorized(user_id):
            self.send_message(chat_id, "🚫 Access denied.")
            return
        
        try:
            # Get security report
            security_report = self.security_manager.get_security_report()
            
            # Get user's RAG stats
            rag_manager = self.get_or_create_rag_manager(user_id)
            rag_stats = rag_manager.get_rag_stats()
            
            # Check orchestrator status
            orchestrator_status = self.check_orchestrator_status()
            
            status_text = f"""📊 *System Status*

🤖 *Bot Status:* 🟢 Online
🔒 *Security:* 🟢 Active
🗃️ *Orchestrator:* {'🟢 Online' if orchestrator_status else '🔴 Offline'}

👤 *Your Account:*
• Documents: {rag_stats['total_documents']}
• Storage Used: {rag_stats['total_content_length']:,} chars
• Account Status: 🟢 Active

🛡️ *Security Stats:*
• Authorized Users: {security_report['authorized_users_count']}
• Active Sessions: {security_report['active_sessions']}
• Recent Activities: {security_report['recent_successful_actions']}

⚡ *System Health:* All systems operational"""

            self.send_message(chat_id, status_text)
            
        except Exception as e:
            self.send_message(chat_id, f"❌ Status error: {str(e)}")
    
    def check_orchestrator_status(self) -> bool:
        """Check if orchestrator is available"""
        try:
            response = requests.get(f"{ORCHESTRATOR_API_URL}/status", timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def process_message(self, message_data):
        """Process incoming message"""
        try:
            message = message_data.get('message', {})
            chat_id = message.get('chat', {}).get('id')
            user_data = message.get('from', {})
            text = message.get('text', '')
            
            if not chat_id or not text:
                return
            
            user_id = user_data.get('id')
            username = user_data.get('username', 'Unknown')
            
            print(f"📨 Message from {username} (ID: {user_id}): {text[:50]}...")
            
            # Handle commands
            if text.startswith('/'):
                command_parts = text[1:].split()
                command = command_parts[0].lower()
                
                if command == 'start':
                    self.handle_start_command(chat_id, user_data)
                elif command == 'help':
                    self.handle_help_command(chat_id, user_id)
                elif command == 'rag':
                    self.handle_rag_command(chat_id, user_id, command_parts)
                elif command == 'security':
                    self.handle_security_command(chat_id, user_id)
                elif command == 'status':
                    self.handle_status_command(chat_id, user_id)
                else:
                    if self.security_manager.is_user_authorized(user_id):
                        self.send_message(chat_id, f"❓ Unknown command: /{command}\nUse /help for available commands.")
                    else:
                        self.send_message(chat_id, "🚫 Access denied. Please use /start to authenticate.")
            
            else:
                # Handle regular chat
                self.handle_ai_chat(chat_id, user_id, text)
                
        except Exception as e:
            print(f"Error processing message: {e}")
            if 'chat_id' in locals():
                self.send_message(chat_id, "❌ An error occurred processing your message.")
    
    def process_callback_query(self, callback_data):
        """Process callback queries from inline keyboards"""
        try:
            self.handle_callback_query(callback_data)
        except Exception as e:
            print(f"Error processing callback query: {e}")
    
    def run(self):
        """Main bot loop"""
        print(f"🚀 Starting Secure Automation Bot...")
        print(f"🔐 Security Manager: {len(self.security_manager.authorized_users)} authorized users")
        
        while True:
            try:
                updates = self.get_updates()
                
                if updates and updates.get('ok'):
                    for update in updates.get('result', []):
                        self.offset = max(self.offset, update.get('update_id', 0))
                        
                        # Handle different update types
                        if 'message' in update:
                            self.executor.submit(self.process_message, update)
                        elif 'callback_query' in update:
                            self.executor.submit(self.process_callback_query, update['callback_query'])
                
                # Cleanup expired sessions periodically
                self.security_manager.cleanup_expired_sessions()
                
            except KeyboardInterrupt:
                print("\n🛑 Bot stopped by user")
                break
            except Exception as e:
                print(f"❌ Bot error: {e}")
                time.sleep(5)
        
        self.executor.shutdown(wait=True)
        print("🤖 Bot shutdown complete")

if __name__ == "__main__":
    bot = SecureAutomationBot(BOT_TOKEN)
    bot.run()