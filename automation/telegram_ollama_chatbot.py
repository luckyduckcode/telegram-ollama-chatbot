"""
Telegram Ollama Chatbot - Secure AI Bot with Admin Approval System
"""

import requests
import time
import json
import os
import threading
import sys
import traceback
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any
from concurrent.futures import ThreadPoolExecutor

# Ensure stdout and stderr use UTF-8 encoding
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from security.security_manager import SecurityManager
except ModuleNotFoundError:
    # Fallback for frozen executables where the `security` package may be
    # bundled as data under the extracted _MEIPASS directory. Attempt to
    # load the module directly from the security/security_manager.py file.
    import importlib.util
    import types
    from pathlib import Path

    base_dir = Path(getattr(sys, 'frozen', False) and getattr(sys, '_MEIPASS', '') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    sec_file = base_dir / 'security' / 'security_manager.py'
    if sec_file.exists():
        # Ensure a `security` package module exists
        if 'security' not in sys.modules:
            pkg = types.ModuleType('security')
            pkg.__path__ = [str(base_dir / 'security')]
            sys.modules['security'] = pkg

        spec = importlib.util.spec_from_file_location('security.security_manager', str(sec_file))
        sec_mod = importlib.util.module_from_spec(spec)
        sys.modules['security.security_manager'] = sec_mod
        spec.loader.exec_module(sec_mod)
        SecurityManager = sec_mod.SecurityManager
    else:
        raise

from rag_databases.rag_manager import UserRAGManager
from logs.message_logger import MessageTimelineLogger
from logs.debug_logger import debug_logger

# Load environment
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# Configuration
BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', 'YOUR_BOT_TOKEN_HERE')
OLLAMA_API_URL = os.getenv('OLLAMA_API_URL', 'http://localhost:11434/api/generate')
# Support separate models for casual chat vs automation tasks
OLLAMA_CHAT_MODEL = os.getenv('OLLAMA_CHAT_MODEL', 'nemotron-mini:4b')
OLLAMA_AUTOMATION_MODEL = os.getenv('OLLAMA_AUTOMATION_MODEL', 'llama3.1:8b')
# Backwards-compat: single var fallback
OLLAMA_MODEL = os.getenv('OLLAMA_MODEL') or OLLAMA_CHAT_MODEL
ORCHESTRATOR_API_URL = os.getenv('ORCHESTRATOR_API_URL', 'http://localhost:8001')
BUFFER_URL = os.getenv('BUFFER_URL', 'http://localhost:8000')
BUFFER_API_KEY = os.getenv('BUFFER_API_KEY', '')

class TelegramOllamaChatbot:
    def __init__(self, token):
        # Startup marker for diagnostics
        try:
            with open('logs/startup_marker.txt', 'a', encoding='utf-8') as f:
                f.write(f"Started at {datetime.now().isoformat()}\n")
        except Exception:
            pass
        debug_logger.info("Initializing Telegram Ollama Chatbot", token_preview=f"{token[:10]}...")
        
        self.token = token
        self.api_url = f"https://api.telegram.org/bot{token}"
        self.offset = 0
        self.executor = ThreadPoolExecutor(max_workers=4)
        
        # Initialize security manager
        try:
            self.security_manager = SecurityManager()
            debug_logger.info("Security Manager initialized successfully")
        except Exception as e:
            debug_logger.critical("Failed to initialize Security Manager", exception=e)
            raise
            
        self.user_rag_managers: Dict[int, UserRAGManager] = {}
        
        # Initialize message logger
        try:
            self.message_logger = MessageTimelineLogger()
            debug_logger.info("Message Timeline Logger initialized successfully")
        except Exception as e:
            debug_logger.critical("Failed to initialize Message Logger", exception=e)
            raise
        
        print("[BOT] Telegram Ollama Chatbot initialized with approval system")
        print(f"[ADMIN] Admin: @{self.security_manager.admin_username}")
        print(f"[LOGGING] Message logging enabled")
        debug_logger.info("Telegram Ollama Chatbot initialization complete", 
                         admin=self.security_manager.admin_username,
                         authorized_users=len(self.security_manager.authorized_users))
        
        # Ensure logs directory exists for error dumps
        try:
            Path('logs').mkdir(parents=True, exist_ok=True)
        except Exception:
            pass

    def _write_error_traceback(self, location: str, tb_text: str):
        """Persist exception tracebacks to logs/errors.log and a timestamped file."""
        try:
            ts = datetime.now().strftime('%Y%m%d_%H%M%S')
            errors_log = Path('logs') / 'errors.log'
            with open(errors_log, 'a', encoding='utf-8') as ef:
                ef.write(f"[{ts}] [{location}]\n")
                ef.write(tb_text + "\n\n")

            # Also write a separate recent file for quick inspection
            recent_file = Path('logs') / f'last_exception_{location}_{ts}.txt'
            with open(recent_file, 'w', encoding='utf-8') as rf:
                rf.write(tb_text)
        except Exception:
            # Best-effort; avoid crashing the bot while trying to log
            pass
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
    
    def send_message(self, chat_id, text, reply_markup=None, parse_mode='Markdown', 
                    user_id=None, username=None, first_name=None, message_type='text'):
        """Send message to Telegram with logging"""
        try:
            url = f"{self.api_url}/sendMessage"
            data = {
                'chat_id': chat_id,
                'text': text,
                'parse_mode': parse_mode
            }
            if reply_markup:
                data['reply_markup'] = json.dumps(reply_markup)
                
            response = requests.post(url, json=data, timeout=10)
            
            # Log outgoing message
            if user_id and username:
                self.message_logger.log_outgoing_message(
                    chat_id=chat_id,
                    user_id=user_id,
                    username=username,
                    first_name=first_name or 'User',
                    content=text,
                    message_type=message_type,
                    metadata={'has_markup': reply_markup is not None}
                )
            
            return response.json()
        except Exception as e:
            print(f"Error sending message: {e}")
            return None
    def send_document(self, chat_id, document, filename=None):
        """Send a document to Telegram"""
        try:
            url = f"{self.api_url}/sendDocument"
            data = {'chat_id': chat_id}
            files = {'document': (filename, document)} if filename else {'document': document}
            response = requests.post(url, data=data, files=files, timeout=60)
            return response.json()
        except Exception as e:
            print(f"Error sending document: {e}")
            return None

    def send_buffer_request(self, method, endpoint, data=None):
        """Send request to the FastAPI buffer"""
        url = f"{BUFFER_URL}{endpoint}"
        headers = {}
        if BUFFER_API_KEY:
            headers["X-API-Key"] = BUFFER_API_KEY
        
        try:
            if method == "GET":
                response = requests.get(url, headers=headers, timeout=30)
            elif method == "POST":
                response = requests.post(url, json=data, headers=headers, timeout=300)
            else:
                return None
            return response
        except Exception as e:
            print(f"Buffer request error: {e}")
            return None
    

    def notify_admin_new_user(self, user_data: Dict):
        """Notify admin about new user requesting access"""
        if not self.security_manager.admin_user_id:
            return
        
        user_id = user_data.get('id')
        username = user_data.get('username', 'No username')
        first_name = user_data.get('first_name', 'Unknown')
        last_name = user_data.get('last_name', '')
        
        full_name = f"{first_name} {last_name}".strip()
        
        admin_message = f"""🔔 *New User Approval Request*
        
👤 **User Details:**
• Name: {full_name}
• Username: @{username}
• User ID: `{user_id}`
• Request Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

**Actions:**
Reply with one of these commands:
• `approve {user_id}` - Grant access
• `reject {user_id}` - Deny access

This user is waiting for your decision."""

        # Create inline keyboard for quick approval
        keyboard = {
            'inline_keyboard': [
                [
                    {'text': '✅ Approve', 'callback_data': f'approve_{user_id}'},
                    {'text': '❌ Reject', 'callback_data': f'reject_{user_id}'}
                ],
                [{'text': '📊 User Info', 'callback_data': f'userinfo_{user_id}'}]
            ]
        }
        
        self.send_message(self.security_manager.admin_user_id, admin_message, keyboard)
    
    def handle_approval_callback(self, callback_data: str, admin_user_id: int):
        """Handle approval/rejection callbacks"""
        parts = callback_data.split('_')
        if len(parts) < 2:
            return
        
        action = parts[0]
        target_user_id = int(parts[1])
        
        if action == 'approve':
            if self.security_manager.approve_user(admin_user_id, target_user_id):
                # Notify user of approval
                self.send_message(target_user_id, 
                    "🎉 *Access Approved!*\n\nYou now have access to Telegram Ollama Chatbot resources!\n\nUse /start to begin.")
                
                # Confirm to admin
                self.send_message(admin_user_id, f"✅ User {target_user_id} has been approved and notified.")
            else:
                self.send_message(admin_user_id, f"❌ Failed to approve user {target_user_id}")
        
        elif action == 'reject':
            if self.security_manager.reject_user(admin_user_id, target_user_id):
                # Notify user of rejection
                self.send_message(target_user_id, 
                    "🚫 *Access Denied*\n\nYour request for access to Telegram Ollama Chatbot has been declined.\n\nIf you believe this is an error, please contact the administrator.")
                
                # Confirm to admin
                self.send_message(admin_user_id, f"❌ User {target_user_id} has been rejected and notified.")
            else:
                self.send_message(admin_user_id, f"❌ Failed to reject user {target_user_id}")
        
        elif action == 'userinfo':
            pending = self.security_manager.get_pending_approvals()
            user_str = str(target_user_id)
            
            if user_str in pending:
                user_info = pending[user_str]
                info_text = f"""📊 *User Information*
                
👤 **Details:**
• Name: {user_info['first_name']} {user_info.get('last_name', '')}
• Username: @{user_info['username']}
• User ID: `{user_info['user_id']}`
• Request Time: {user_info['requested_at'][:19]}
• Status: {user_info['status']}

**Quick Actions:**"""
                
                keyboard = {
                    'inline_keyboard': [
                        [
                            {'text': '✅ Approve', 'callback_data': f'approve_{target_user_id}'},
                            {'text': '❌ Reject', 'callback_data': f'reject_{target_user_id}'}
                        ]
                    ]
                }
                
                self.send_message(admin_user_id, info_text, keyboard)
            else:
                self.send_message(admin_user_id, f"❌ User {target_user_id} not found in pending approvals.")
    
    def handle_auto(self, chat_id, text):
        """Handle /auto command"""
        self.send_message(chat_id, "🤖 Generating code... please wait.")
        
        response = self.send_buffer_request("POST", "/generate", {"prompt": text})
        if response and response.status_code == 200:
            data = response.json()
            filename = data.get("filename", "generated_script.py")
            code = data.get("code", "")
            
            msg = f"✅ **Saved as {filename}**\n\n```python\n{code}\n```\n\nRun with `/run {filename}`"
            self.send_message(chat_id, msg)
        else:
            error_msg = "❌ Generation failed"
            if response:
                try:
                    error_msg += f": {response.json().get('detail', response.text)}"
                except:
                    pass
            self.send_message(chat_id, error_msg)

    def handle_run(self, chat_id, text):
        """Handle /run command"""
        filename = text.strip()
        if not filename:
            self.send_message(chat_id, "❌ Please specify a filename: `/run <filename>`")
            return

        self.send_message(chat_id, f"🚀 Running `{filename}`...")
        
        response = self.send_buffer_request("POST", "/run", {"file_path": filename})
        
        if response and response.status_code == 200:
            output = response.json().get("output", "")
            if not output:
                output = response.text
            
            if len(output) > 4000:
                self.send_message(chat_id, f"Output:\n```\n{output[:4000]}\n```")
                if len(output) > 4000:
                     self.send_message(chat_id, f"```\n{output[4000:8000]}\n```")
            else:
                self.send_message(chat_id, f"Output:\n```\n{output}\n```")
        else:
             self.send_message(chat_id, f"❌ Execution failed: {response.text if response else 'Unknown error'}")

    def handle_list(self, chat_id):
        """Handle /list command"""
        response = self.send_buffer_request("GET", "/list")
        if response and response.status_code == 200:
            files = response.json().get("files", [])
            if not files:
                self.send_message(chat_id, "📂 No files found.")
                return
            
            msg = "📂 **Available Scripts:**\n\n"
            for f in files:
                if isinstance(f, dict):
                    msg += f"• `{f.get('filename')}` ({f.get('size', '?')} bytes)\n"
                else:
                    msg += f"• `{f}`\n"
            self.send_message(chat_id, msg)
        else:
            self.send_message(chat_id, "❌ Failed to list files.")

    def handle_get(self, chat_id, text):
        """Handle /get command"""
        filename = text.strip()
        if not filename:
            self.send_message(chat_id, "❌ Please specify a filename: `/get <filename>`")
            return

        response = self.send_buffer_request("POST", "/get", {"filename": filename})
        if response and response.status_code == 200:
            content_type = response.headers.get("content-type", "")
            if "application/json" in content_type:
                data = response.json()
                if "code" in data:
                    self.send_message(chat_id, f"📄 **{filename}**:\n```python\n{data['code']}\n```")
                else:
                    self.send_document(chat_id, response.content, filename)
            else:
                self.send_document(chat_id, response.content, filename)
        else:
            self.send_message(chat_id, "❌ Failed to retrieve file.")

    def handle_delete(self, chat_id, text):
        """Handle /delete command"""
        filename = text.strip()
        if not filename:
            self.send_message(chat_id, "❌ Please specify a filename: `/delete <filename>`")
            return

        response = self.send_buffer_request("POST", "/delete", {"filename": filename})
        if response and response.status_code == 200:
            self.send_message(chat_id, f"🗑️ Deleted `{filename}` successfully.")
        else:
            self.send_message(chat_id, "❌ Failed to delete file.")

    def handle_start_command(self, chat_id: int, user_data: Dict):
        """Handle /start command with approval system"""
        user_id = user_data.get('id')
        username = user_data.get('username', 'Unknown')
        first_name = user_data.get('first_name', 'User')
        
        # Check if this is the admin user setting up for first time
        if username == self.security_manager.admin_username and not self.security_manager.admin_user_id:
            if self.security_manager.set_admin_user_id(user_id, username):
                admin_welcome = f"""👑 *Welcome Admin!*

You are now set as the administrator of Telegram Ollama Chatbot.

🛡️ **Admin Privileges:**
• Approve/reject new users
• Manage user access
• View system statistics
• Full bot access

📋 **Commands:**
• `/pending` - View pending approvals
• `/users` - Manage authorized users
• `/approve <user_id>` - Approve user
• `/reject <user_id>` - Reject user

🤖 You also have full access to all bot features!

Type any message to start chatting with AI."""
                
                self.send_message(chat_id, admin_welcome)
                return
        
        # Check if user is already authorized
        if self.security_manager.is_user_authorized(user_id):
            # Regular authorized user welcome
            welcome_msg = f"""🤖 *Welcome to Telegram Ollama Chatbot*, {first_name}!

✅ *Access Granted*

I'm your personal AI assistant with automation capabilities and document knowledge.

*Available Commands:*
• `/help` - Show available commands
• `/rag` - Manage your personal documents
• `/status` - Check system status

Type a message to start chatting with AI!"""

            keyboard = {
                'inline_keyboard': [
                    [{'text': '📚 Manage Documents', 'callback_data': 'rag_menu'}],
                    [{'text': '📊 System Status', 'callback_data': 'system_status'}],
                    [{'text': 'ℹ️ Help', 'callback_data': 'help_menu'}]
                ]
            }
            
            self.send_message(chat_id, welcome_msg, keyboard)
            return
        
        # Handle new user requesting access
        approval_result = self.security_manager.request_approval(
            user_id, username, first_name, user_data.get('last_name')
        )
        
        if approval_result == "approval_requested":
            # User is now pending approval
            pending_msg = f"""⏳ *Approval Required*

Hi {first_name}! Your request to access Telegram Ollama Chatbot has been submitted.

🔔 The administrator (@{self.security_manager.admin_username}) has been notified and will review your request.

⏱️ **Please wait a moment** while your access is being reviewed.

You'll receive a notification once your request is processed."""

            self.send_message(chat_id, pending_msg)
            
            # Notify admin
            self.notify_admin_new_user(user_data)
            
        elif approval_result == "already_pending":
            self.send_message(chat_id, 
                "⏳ Your approval request is already pending. Please wait for the administrator to review it.")
        
        elif approval_result == "admin_not_set":
            self.send_message(chat_id, 
                "⚠️ System not ready. Administrator needs to initialize the bot first.")
        
        else:
            self.send_message(chat_id, 
                "❌ Unable to process your request. Please try again later.")
    
    def send_help_message(self, chat_id: int, user_id: int, username: str, first_name: str):
        """Send help message with available commands"""
        help_text = f"""🤖 *Telegram Ollama Chatbot Help* - {first_name}

*Available Commands:*

📋 **General Commands:**
• `/start` - Initialize or check your access status
• `/help` - Show this help message

📚 **Document Management:**
• `/rag` - Manage your personal documents and knowledge base

📊 **System Status:**
• `/status` - Check system health and your session info

💬 **AI Chat:**
Just type any message to chat with AI! The bot uses your personal documents for context when relevant.

*Admin Commands (if you are admin):*
• `/pending` - View users waiting for approval
• `/users` - Manage authorized users
• `/approve <user_id>` - Approve a user
• `/reject <user_id>` - Reject a user
• `/timeline` - View recent message history
• `/stats` - View system statistics

For more information, contact the administrator."""

        keyboard = {
            'inline_keyboard': [
                [{'text': '📚 Manage Documents', 'callback_data': 'rag_menu'}],
                [{'text': '📊 System Status', 'callback_data': 'system_status'}],
                [{'text': '🔙 Back to Chat', 'callback_data': 'back_to_chat'}]
            ]
        }
        
        self.send_message(chat_id, help_text, keyboard, user_id=user_id, username=username, first_name=first_name)
    
    def handle_admin_commands(self, chat_id: int, user_id: int, text: str):
        """Handle admin-only commands"""
        if not self.security_manager.is_admin(user_id):
            return False
        
        parts = text.split()
        command = parts[0].lower()
        
        if command == '/pending':
            pending = self.security_manager.get_pending_approvals()
            
            if not pending:
                self.send_message(chat_id, "📋 No pending approval requests.")
                return True
            
            response = "📋 *Pending Approval Requests:*\n\n"
            
            for user_str, user_info in pending.items():
                response += f"👤 **{user_info['first_name']} {user_info.get('last_name', '')}**\n"
                response += f"   • Username: @{user_info['username']}\n"
                response += f"   • User ID: `{user_info['user_id']}`\n"
                response += f"   • Requested: {user_info['requested_at'][:19]}\n\n"
            
            response += "Use the buttons below or commands:\n"
            response += "• `approve <user_id>` - Approve user\n"
            response += "• `reject <user_id>` - Reject user"
            
            # Create keyboard with approve/reject buttons for each user
            keyboard_buttons = []
            for user_str, user_info in pending.items():
                user_id_num = user_info['user_id']
                keyboard_buttons.append([
                    {'text': f"✅ Approve @{user_info['username']}", 'callback_data': f'approve_{user_id_num}'},
                    {'text': f"❌ Reject @{user_info['username']}", 'callback_data': f'reject_{user_id_num}'}
                ])
            
            keyboard = {'inline_keyboard': keyboard_buttons}
            
            self.send_message(chat_id, response, keyboard)
            return True
        
        elif command == '/users':
            authorized_count = len(self.security_manager.authorized_users)
            pending_count = len(self.security_manager.get_pending_approvals())
            
            response = f"""👥 *User Management*
            
📊 **Statistics:**
• Authorized Users: {authorized_count}
• Pending Approvals: {pending_count}
• Admin: @{self.security_manager.admin_username}

**Commands:**
• `/pending` - View pending requests
• `/approve <user_id>` - Approve user
• `/reject <user_id>` - Reject user"""

            self.send_message(chat_id, response)
            return True
        
        elif command == '/timeline':
            # Get recent timeline
            recent_messages = self.message_logger.get_recent_messages(20)
            
            if not recent_messages:
                self.send_message(chat_id, "📋 No messages in timeline yet.",
                                user_id=user_id, username='Admin', first_name='Admin')
                return True
            
            response = "📝 *Recent Message Timeline:*\n\n"
            
            for msg in recent_messages:
                timestamp = msg.timestamp[11:19]  # HH:MM:SS
                direction = "➡️" if msg.direction == 'outgoing' else "⬅️"
                if msg.direction == 'system':
                    direction = "⚙️"
                
                content_preview = msg.content[:50] + "..." if len(msg.content) > 50 else msg.content
                
                response += f"`{timestamp}` {direction} **{msg.username}**: {content_preview}\n"
            
            # Add summary
            summary = self.message_logger.get_timeline_summary()
            response += f"\n📊 **Total Messages:** {summary['total_messages']}"
            response += f"\n👥 **Unique Users:** {summary['unique_users']}"
            
            keyboard = {
                'inline_keyboard': [
                    [{'text': '📊 Daily Stats', 'callback_data': 'daily_stats'}],
                    [{'text': '📋 Pending Requests', 'callback_data': 'pending_approvals'}]
                ]
            }
            
            self.send_message(chat_id, response, keyboard, user_id=user_id, 
                            username='Admin', first_name='Admin')
            return True
        
        elif command == '/stats':
            # Get system statistics
            timeline_summary = self.message_logger.get_timeline_summary()
            daily_stats = self.message_logger.get_daily_statistics()
            security_report = self.security_manager.get_security_report()
            
            response = f"""📊 *Telegram Ollama Chatbot Statistics*

**Timeline Stats:**
• Total Messages: {timeline_summary['total_messages']}
• Unique Users: {timeline_summary['unique_users']}

**Today's Activity:**
• Messages Today: {daily_stats['total_messages']}
• Active Users: {len(daily_stats['users'])}

**Security Stats:**
• Authorized Users: {security_report['authorized_users_count']}
• Active Sessions: {security_report['active_sessions']}

**Top Message Types Today:**"""
            
            for msg_type, count in daily_stats.get('message_types', {}).items():
                response += f"\n• {msg_type}: {count}"
            
            if daily_stats.get('commands'):
                response += "\n\n**Top Commands Today:**"
                for command_name, count in list(daily_stats['commands'].items())[:5]:
                    response += f"\n• {command_name}: {count}"
            
            self.send_message(chat_id, response, user_id=user_id, username='Admin', 
                            first_name='Admin', message_type='stats')
            return True
        
        elif command.startswith('/approve') and len(parts) == 2:
            try:
                target_user_id = int(parts[1])
                if self.security_manager.approve_user(user_id, target_user_id):
                    self.send_message(chat_id, f"✅ User {target_user_id} approved successfully!")
                    # Notify the approved user
                    self.send_message(target_user_id, 
                        "🎉 *Access Approved!*\n\nYou now have access to Telegram Ollama Chatbot resources!\n\nUse /start to begin.")
                else:
                    self.send_message(chat_id, f"❌ Failed to approve user {target_user_id}")
            except ValueError:
                self.send_message(chat_id, "❌ Invalid user ID format. Use: `/approve <user_id>`")
            return True
        
        elif command.startswith('/reject') and len(parts) == 2:
            try:
                target_user_id = int(parts[1])
                if self.security_manager.reject_user(user_id, target_user_id):
                    self.send_message(chat_id, f"❌ User {target_user_id} rejected successfully!")
                    # Notify the rejected user
                    self.send_message(target_user_id, 
                        "🚫 *Access Denied*\n\nYour request for access to Telegram Ollama Chatbot has been declined.")
                else:
                    self.send_message(chat_id, f"❌ Failed to reject user {target_user_id}")
            except ValueError:
                self.send_message(chat_id, "❌ Invalid user ID format. Use: `/reject <user_id>`")
            return True
        
        return False
    
    def get_or_create_rag_manager(self, user_id: int) -> UserRAGManager:
        """Get or create RAG manager for authorized user"""
        if user_id not in self.user_rag_managers:
            try:
                self.user_rag_managers[user_id] = UserRAGManager(user_id, self.security_manager)
            except PermissionError:
                raise PermissionError("User not authorized")
        return self.user_rag_managers[user_id]
    
    def handle_ai_chat(self, chat_id: int, user_id: int, message: str, username: str = None, first_name: str = None):
        """Handle AI chat with RAG context"""
        if not self.security_manager.is_user_authorized(user_id):
            self.send_message(chat_id, "Access denied. Please use /start to request access.")
            return
        
        try:
            # Get RAG context for user
            rag_manager = self.get_or_create_rag_manager(user_id)
            rag_context = rag_manager.generate_context_for_query(message)
            
            # Prepare AI prompt with context
            system_prompt = """You are Telegram Ollama Chatbot, a helpful AI assistant with access to the user's personal documents. 
            Use the provided context from their documents to give more personalized and relevant responses.
            If the context is relevant, reference it naturally in your response.
            If no relevant context is available, respond normally based on your training."""
            
            full_prompt = f"{system_prompt}\n\n{rag_context}\n\nUser Question: {message}"
            
            # Get AI response
            ai_response = self.get_ai_response(full_prompt)
            
            if ai_response:
                # Add indicator if RAG context was used
                if rag_context.strip():
                    response = f"*Telegram Ollama Chatbot* (with your document context):\n\n{ai_response}"
                else:
                    response = f"*Telegram Ollama Chatbot*:\n\n{ai_response}"
                
                self.send_message(chat_id, response)
            else:
                self.send_message(chat_id, "❌ Sorry, I couldn't process your request right now. Please try again.")
                
        except Exception as e:
            tb = traceback.format_exc()
            try:
                self._write_error_traceback('handle_ai_chat', tb)
            except Exception:
                pass
            self.send_message(chat_id, f"[ERROR] AI chat error: {str(e)}")
    
    def get_ai_response(self, prompt: str, context: str = 'general') -> str:
        """Get response from Ollama AI with comprehensive error handling"""
        start_time = time.time()
        # Implement retries with exponential backoff to handle transient Ollama crashes
        max_retries = 3
        backoff_base = 2

        # Choose model based on context
        model_to_use = OLLAMA_AUTOMATION_MODEL if context == 'automation' else OLLAMA_CHAT_MODEL
        debug_logger.debug("Requesting AI response", model=model_to_use, prompt_length=len(prompt))

        # Quick health check before attempting heavy request
        try:
            health_check = requests.get("http://localhost:11434/api/tags", timeout=4)
            if health_check.status_code != 200:
                debug_logger.error("Ollama service health endpoint returned non-200", status_code=health_check.status_code)
                return "🔧 AI service is not available. Please ensure Ollama is running."
        except requests.exceptions.RequestException as e:
            debug_logger.error("Cannot reach Ollama service (health check)", exception=e)
            try:
                self._write_error_traceback('get_ai_response_healthcheck', traceback.format_exc())
            except Exception:
                pass
            return "🔧 Cannot connect to AI service. Please check if Ollama is running."

        last_error = None
        for attempt in range(1, max_retries + 1):
            try:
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
                    timeout=60
                )

                response_time = (time.time() - start_time) * 1000

                if response.status_code == 200:
                    result = response.json()
                    ai_response = result.get('response', '').strip()

                    debug_logger.log_api_call(
                        endpoint=OLLAMA_API_URL,
                        method="POST",
                        status_code=200,
                        response_time=response_time
                    )

                    debug_logger.info("AI response generated successfully", response_length=len(ai_response), response_time_ms=response_time)
                    return ai_response

                # Non-200 response: capture and decide
                error_text = response.text
                debug_logger.log_api_call(
                    endpoint=OLLAMA_API_URL,
                    method="POST",
                    status_code=response.status_code,
                    response_time=response_time,
                    error=error_text
                )

                # If model runner crashed, record and don't retry too many times
                if "llama runner process has terminated" in error_text or response.status_code >= 500:
                    last_error = f"AI model/crash ({response.status_code}): {error_text[:200]}"
                    debug_logger.error("Ollama reported internal error", detail=last_error)
                elif response.status_code == 404:
                    return f"🔧 AI model '{model_to_use}' not found. Please check if the model is installed."
                else:
                    last_error = f"AI service error ({response.status_code})"

            except requests.exceptions.Timeout as e:
                last_error = f"timeout: {e}"
                debug_logger.error("AI request timeout", timeout=60, exception=e)
                try:
                    self._write_error_traceback('get_ai_response_timeout', traceback.format_exc())
                except Exception:
                    pass
            except requests.exceptions.ConnectionError as e:
                last_error = f"connection_error: {e}"
                debug_logger.error("Cannot connect to Ollama service during request", exception=e)
                try:
                    self._write_error_traceback('get_ai_response_connection', traceback.format_exc())
                except Exception:
                    pass
            except Exception as e:
                last_error = f"unexpected: {e}"
                debug_logger.error("Unexpected error in AI response", exception=e)
                try:
                    self._write_error_traceback('get_ai_response_unexpected', traceback.format_exc())
                except Exception:
                    pass

            # If we get here, attempt to back off then retry (unless final attempt)
            if attempt < max_retries:
                wait = backoff_base ** (attempt - 1)
                debug_logger.info("Retrying AI request", attempt=attempt + 1, wait_seconds=wait)
                time.sleep(wait)

        # All retries failed
        debug_logger.error("AI request failed after retries", last_error=last_error)
        try:
            self._write_error_traceback('get_ai_response_final', f"last_error={last_error}")
        except Exception:
            pass
        return "🔧 AI service is temporarily unavailable. Please try again in a minute."
    
    def process_message(self, message_data):
        """Process incoming message with debug logging and guaranteed error persistence"""
        import time
        start_time = time.time()
        chat_id = None
        user_id = None
        username = "Unknown"
        # Message receipt marker for diagnostics
        try:
            with open('logs/message_receipt_marker.txt', 'a', encoding='utf-8') as f:
                f.write(f"[{datetime.now().isoformat()}] START processing message\n")
        except Exception:
            pass
        try:
            debug_logger.debug("Processing incoming message", message_data=message_data)
            message = message_data.get('message', {})
            chat_id = message.get('chat', {}).get('id')
            user_data = message.get('from', {})
            text = message.get('text', '')
            if not chat_id or not text:
                debug_logger.warning("Invalid message data", chat_id=chat_id, has_text=bool(text))
                return
            user_id = user_data.get('id')
            username = user_data.get('username', 'Unknown')
            print(f"Message from @{username} (ID: {user_id}): {text[:50]}...")
            debug_logger.info("Received message", user_id=user_id, username=username, text_preview=text[:50])
            # Auto-setup admin if this is the first message from admin user
            if username == self.security_manager.admin_username and not self.security_manager.admin_user_id:
                debug_logger.info("Auto-setting up admin user", username=username, user_id=user_id)
                print(f"[ADMIN] Auto-setting up admin user: @{username} (ID: {user_id})")
                if self.security_manager.set_admin_user_id(user_id, username):
                    # Also add admin to authorized users (admin authorizes themselves)
                    self.security_manager.add_authorized_user(user_id, user_id)
                    print(f"[ADMIN] Admin user @{username} auto-authorized")
                    debug_logger.info("Admin user auto-authorized successfully", username=username)
            # Log incoming message
            debug_logger.debug("About to log incoming message")
            self.message_logger.log_incoming_message(message_data, text)
            debug_logger.debug("Incoming message logged successfully")
            # Handle commands
            if text.startswith('/'):
                debug_logger.debug("Processing command", command=text[:20])
                # Check for admin commands first
                if self.handle_admin_commands(chat_id, user_id, text):
                    debug_logger.info("Handled admin command", command=text, user_id=user_id)
                    try:
                        with open('logs/message_receipt_marker.txt', 'a', encoding='utf-8') as f:
                            f.write(f"[{datetime.now().isoformat()}] COMPLETED processing command: {text[:20]}\n")
                    except Exception:
                        pass
                    return
                command_parts = text[1:].split()
                command = command_parts[0].lower()
                if command == 'start':
                    debug_logger.debug("Handling start command")
                    self.handle_start_command(chat_id, user_data)
                elif command == 'help':
                    debug_logger.debug("Handling help command")
                    if self.security_manager.is_user_authorized(user_id):
                        self.send_help_message(chat_id, user_id, username, user_data.get('first_name', 'User'))
                    else:
                        self.send_message(chat_id, "Access denied. Please use /start to request access.",
                                        user_id=user_id, username=username, first_name=user_data.get('first_name', 'User'))
                elif command == 'auto':
                    if self.security_manager.is_user_authorized(user_id):
                        self.handle_auto(chat_id, " ".join(command_parts[1:]))
                    else:
                        self.send_message(chat_id, "Access denied.")
                elif command == 'run':
                    if self.security_manager.is_user_authorized(user_id):
                        self.handle_run(chat_id, " ".join(command_parts[1:]))
                    else:
                        self.send_message(chat_id, "Access denied.")
                elif command == 'list':
                    if self.security_manager.is_user_authorized(user_id):
                        self.handle_list(chat_id)
                    else:
                        self.send_message(chat_id, "Access denied.")
                elif command == 'get':
                    if self.security_manager.is_user_authorized(user_id):
                        self.handle_get(chat_id, " ".join(command_parts[1:]))
                    else:
                        self.send_message(chat_id, "Access denied.")
                elif command == 'delete':
                    if self.security_manager.is_user_authorized(user_id):
                        self.handle_delete(chat_id, " ".join(command_parts[1:]))
                    else:
                        self.send_message(chat_id, "Access denied.")
                else:
                    debug_logger.debug("Handling unknown command", command=command)
                    if self.security_manager.is_user_authorized(user_id):
                        self.send_message(chat_id, f"❓ Unknown command: /{command}\nUse /help for available commands.",
                                        user_id=user_id, username=username, first_name=user_data.get('first_name', 'User'))
                    else:
                        self.send_message(chat_id, "Access denied. Please use /start to request access.",
                                        user_id=user_id, username=username, first_name=user_data.get('first_name', 'User'))
            else:
                debug_logger.debug("Processing AI chat message")
                # Handle regular chat
                self.handle_ai_chat(chat_id, user_id, text, username, user_data.get('first_name', 'User'))
                debug_logger.debug("AI chat processing completed")
            try:
                with open('logs/message_receipt_marker.txt', 'a', encoding='utf-8') as f:
                    f.write(f"[{datetime.now().isoformat()}] COMPLETED processing message\n")
            except Exception:
                pass
        except Exception as e:
            tb = traceback.format_exc()
            print(f"[ERROR] Exception processing message: {e}")
            print(f"[DEBUG] Exception type: {type(e).__name__}")
            print(f"[DEBUG] Traceback: {tb}")
            try:
                self._write_error_traceback('process_message', tb)
                with open('logs/message_receipt_marker.txt', 'a', encoding='utf-8') as f:
                    f.write(f"[{datetime.now().isoformat()}] EXCEPTION: {str(e)}\n")
            except Exception:
                pass
            if 'chat_id' in locals() and 'user_id' in locals():
                self.send_message(chat_id, "An error occurred processing your message.",
                                user_id=user_id, username=username, first_name='User')
    
    def run(self):
        """Main bot loop"""
        print(f"[STARTUP] Starting Telegram Ollama Chatbot...")
        print(f"[ADMIN] Admin: @{self.security_manager.admin_username}")
        print(f"[SECURITY] Authorized users: {len(self.security_manager.authorized_users)}")
        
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
                print("\nBot stopped by user")
                break
            except Exception as e:
                print(f"Bot error: {e}")
                time.sleep(5)
        
        self.executor.shutdown(wait=True)
        print("Bot shutdown complete")

    def process_callback_query(self, callback_query):
        """Process callback queries from inline keyboards"""
        try:
            callback_id = callback_query.get('id')
            callback_data = callback_query.get('data')
            user_id = callback_query.get('from', {}).get('id')
            username = callback_query.get('from', {}).get('username', 'Unknown')
            chat_id = callback_query.get('message', {}).get('chat', {}).get('id')
            
            if not callback_id or not callback_data or not chat_id:
                return
            
            # Answer the callback query to remove loading state
            try:
                requests.post(f"{self.api_url}/answerCallbackQuery", 
                            json={'callback_query_id': callback_id}, timeout=10)
            except Exception:
                pass
            
            # Handle different callback types
            if callback_data.startswith('approve_'):
                user_id_to_approve = int(callback_data.split('_')[1])
                if self.security_manager.is_admin(user_id):
                    if self.security_manager.approve_user(user_id, user_id_to_approve):
                        # Notify user of approval
                        self.send_message(user_id_to_approve, 
                            "🎉 *Access Approved!*\n\nYou now have access to Telegram Ollama Chatbot resources!\n\nUse /start to begin.")
                        
                        # Confirm to admin
                        self.send_message(chat_id, f"✅ User {user_id_to_approve} has been approved and notified.")
                    else:
                        self.send_message(chat_id, f"❌ Failed to approve user {user_id_to_approve}")
            
            elif callback_data.startswith('reject_'):
                user_id_to_reject = int(callback_data.split('_')[1])
                if self.security_manager.is_admin(user_id):
                    if self.security_manager.reject_user(user_id, user_id_to_reject):
                        # Notify user of rejection
                        self.send_message(user_id_to_reject, 
                            "🚫 *Access Denied*\n\nYour request for access to Telegram Ollama Chatbot has been declined.\n\nIf you believe this is an error, please contact the administrator.")
                        
                        # Confirm to admin
                        self.send_message(chat_id, f"❌ User {user_id_to_reject} has been rejected and notified.")
                    else:
                        self.send_message(chat_id, f"❌ Failed to reject user {user_id_to_reject}")
            
            elif callback_data.startswith('userinfo_'):
                user_id_to_check = int(callback_data.split('_')[1])
                if self.security_manager.is_admin(user_id):
                    pending = self.security_manager.get_pending_approvals()
                    user_str = str(user_id_to_check)
                    
                    if user_str in pending:
                        user_info = pending[user_str]
                        info_text = f"""📊 *User Information*
                        
👤 **Details:**
• Name: {user_info['first_name']} {user_info.get('last_name', '')}
• Username: @{user_info['username']}
• User ID: `{user_info['user_id']}`
• Request Time: {user_info['requested_at'][:19]}
• Status: {user_info['status']}

**Quick Actions:**"""
                        
                        keyboard = {
                            'inline_keyboard': [
                                [
                                    {'text': '✅ Approve', 'callback_data': f'approve_{user_id_to_check}'},
                                    {'text': '❌ Reject', 'callback_data': f'reject_{user_id_to_check}'}
                                ]
                            ]
                        }
                        
                        self.send_message(chat_id, info_text, keyboard)
                    else:
                        self.send_message(chat_id, f"❌ User {user_id_to_check} not found in pending approvals.")
            
            elif callback_data == 'rag_menu':
                if self.security_manager.is_user_authorized(user_id):
                    rag_text = """📚 *Document Management*

Manage your personal knowledge base and documents.

**Available Actions:**
• Upload documents for AI context
• Search your document collection
• Remove old documents

Use `/rag` command for full document management interface."""

                    keyboard = {
                        'inline_keyboard': [
                            [{'text': '🔙 Back to Chat', 'callback_data': 'back_to_chat'}]
                        ]
                    }
                    
                    self.send_message(chat_id, rag_text, keyboard)
            
            elif callback_data == 'system_status':
                if self.security_manager.is_user_authorized(user_id):
                    # Get basic system status
                    timeline_summary = self.message_logger.get_timeline_summary()
                    
                    status_text = f"""📊 *System Status*

🤖 **Bot Status:** Online
👥 **Your Access:** Authorized
📝 **Total Messages:** {timeline_summary['total_messages']}
👤 **Active Users:** {timeline_summary['unique_users']}

**AI Service:** Checking..."""

                    # Check Ollama status
                    try:
                        health_check = requests.get("http://localhost:11434/api/tags", timeout=5)
                        if health_check.status_code == 200:
                            status_text += "\n🧠 **AI Service:** ✅ Online"
                        else:
                            status_text += f"\n🧠 **AI Service:** ⚠️ Status {health_check.status_code}"
                    except Exception:
                        status_text += "\n🧠 **AI Service:** ❌ Offline"

                    keyboard = {
                        'inline_keyboard': [
                            [{'text': '🔙 Back to Chat', 'callback_data': 'back_to_chat'}]
                        ]
                    }
                    
                    self.send_message(chat_id, status_text, keyboard)
            
            elif callback_data == 'help_menu':
                if self.security_manager.is_user_authorized(user_id):
                    self.send_help_message(chat_id, user_id, username, callback_query.get('from', {}).get('first_name', 'User'))
            
            elif callback_data == 'back_to_chat':
                self.send_message(chat_id, "💬 Ready for your next message!", 
                                user_id=user_id, username=username, 
                                first_name=callback_query.get('from', {}).get('first_name', 'User'))
            
            elif callback_data == 'daily_stats':
                if self.security_manager.is_admin(user_id):
                    daily_stats = self.message_logger.get_daily_statistics()
                    
                    stats_text = f"""📊 *Daily Statistics*

📅 **Today:**
• Total Messages: {daily_stats['total_messages']}
• Active Users: {len(daily_stats['users'])}

**Message Types:**"""
                    
                    for msg_type, count in daily_stats.get('message_types', {}).items():
                        stats_text += f"\n• {msg_type}: {count}"
                    
                    if daily_stats.get('commands'):
                        stats_text += "\n\n**Top Commands:**"
                        for command_name, count in list(daily_stats['commands'].items())[:5]:
                            stats_text += f"\n• {command_name}: {count}"
                    
                    self.send_message(chat_id, stats_text)
            
            elif callback_data == 'pending_approvals':
                if self.security_manager.is_admin(user_id):
                    pending = self.security_manager.get_pending_approvals()
                    
                    if not pending:
                        self.send_message(chat_id, "📋 No pending approval requests.")
                        return
                    
                    response = "📋 *Pending Approval Requests:*\n\n"
                    
                    for user_str, user_info in pending.items():
                        response += f"👤 **{user_info['first_name']} {user_info.get('last_name', '')}**\n"
                        response += f"   • Username: @{user_info['username']}\n"
                        response += f"   • User ID: `{user_info['user_id']}`\n"
                        response += f"   • Requested: {user_info['requested_at'][:19]}\n\n"
                    
                    response += "Use the buttons below or commands:\n"
                    response += "• `approve <user_id>` - Approve user\n"
                    response += "• `reject <user_id>` - Reject user"
                    
                    # Create keyboard with approve/reject buttons for each user
                    keyboard_buttons = []
                    for user_str, user_info in pending.items():
                        user_id_num = user_info['user_id']
                        keyboard_buttons.append([
                            {'text': f"✅ Approve @{user_info['username']}", 'callback_data': f'approve_{user_id_num}'},
                            {'text': f"❌ Reject @{user_info['username']}", 'callback_data': f'reject_{user_id_num}'}
                        ])
                    
                    keyboard = {'inline_keyboard': keyboard_buttons}
                    
                    self.send_message(chat_id, response, keyboard)
        
        except Exception as e:
            tb = traceback.format_exc()
            print(f"[ERROR] Exception processing callback query: {e}")
            try:
                self._write_error_traceback('process_callback_query', tb)
            except Exception:
                pass

if __name__ == "__main__":
    bot = TelegramOllamaChatbot(BOT_TOKEN)
    bot.run()
