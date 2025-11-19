import json
import logging
import os
from typing import Optional
from urllib.parse import urljoin

import requests
from telegram import Update, BotCommand
from telegram.ext import (
    ApplicationBuilder, 
    CommandHandler, 
    MessageHandler, 
    filters,
    ContextTypes
)

# Load environment variables from .env file if available
try:
    from dotenv import load_dotenv
    load_dotenv()
    logger = logging.getLogger(__name__)
    logger.info("Loaded environment variables from .env file")
except ImportError:
    # dotenv not installed, use system environment variables
    pass

# Configuration - Using environment variables for security
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', 'YOUR_BOT_TOKEN_HERE')
OLLAMA_API_URL = os.getenv('OLLAMA_API_URL', 'http://localhost:11434/api/generate')
BUFFER_API_URL = os.getenv('BUFFER_API_URL', 'http://localhost:8000')
# Default chat and automation models
OLLAMA_CHAT_MODEL = os.getenv('OLLAMA_CHAT_MODEL', 'nemotron-mini:4b')
OLLAMA_AUTOMATION_MODEL = os.getenv('OLLAMA_AUTOMATION_MODEL', 'llama3.1:8b')
NGROK_WEBHOOK_HOST = os.getenv('NGROK_WEBHOOK_HOST', '').strip()  # Empty by default for polling mode
WEBHOOK_PORT = int(os.getenv('WEBHOOK_PORT', '8000'))  # Port for webhook server
MAX_MESSAGE_LENGTH = 4096  # Telegram's message limit
REQUEST_TIMEOUT = 30  # seconds

# Setup logging with better formatting
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO,
    handlers=[
        logging.FileHandler('bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /start command with welcome message and instructions"""
    user_name = update.effective_user.first_name
    welcome_text = (
        f"Hi {user_name}! 👋\n\n"
        "I'm your AI-powered Telegram bot with Ollama integration and automation capabilities.\n\n"
        "Available commands:\n"
        "/start - Show this welcome message\n"
        "/help - Get help information\n"
        "/status - Check bot status\n"
        "/model - Show current AI model\n"
        "/auto <prompt> - Generate automation script\n"
        "/run <filename.py> - Execute saved script\n"
        "/list - List saved scripts\n\n"
        "Just send me any message and I'll respond using AI! 🤖"
    )
    
    try:
        await update.message.reply_text(welcome_text)
        logger.info(f"Started conversation with user {user_name} (ID: {update.effective_user.id})")
    except Exception as e:
        logger.error(f"Error in start command: {e}")
        await update.message.reply_text("Sorry, there was an error. Please try again.")

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /help command"""
    help_text = (
        "🤖 **Bot Help**\n\n"
        "This bot uses Ollama AI to respond to your messages and generate automation scripts.\n\n"
        "**Commands:**\n"
        "/start - Start the bot and see welcome message\n"
        "/help - Show this help message\n"
        "/status - Check if Ollama service is running\n"
        "/model - Show current AI model information\n"
        "/auto <prompt> - Generate an automation script\n"
        "/run <filename.py> - Execute a saved script\n"
        "/list - List all saved scripts\n\n"
        "**Usage:**\n"
        "Just type any message and I'll respond using AI!\n\n"
        "**Tips:**\n"
        "• Ask questions about any topic\n"
        "• Request explanations or summaries\n"
        "• Get creative writing help\n"
        "• Code assistance and debugging\n"
        "• Generate scripts with /auto and run them with /run"
    )
    
    try:
        await update.message.reply_text(help_text, parse_mode='Markdown')
    except Exception as e:
        logger.error(f"Error in help command: {e}")
        await update.message.reply_text(help_text)  # Fallback without markdown

async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /status command - check Ollama service status"""
    try:
        # Test connection to Ollama
        response = requests.get(
            OLLAMA_API_URL.replace('/api/generate', '/api/tags'),
            timeout=5
        )
        
        if response.status_code == 200:
            status_text = "✅ **Bot Status: ONLINE**\n\nOllama service is running and ready to respond!"
        else:
            status_text = "⚠️ **Bot Status: PARTIAL**\n\nBot is running but Ollama service may be experiencing issues."
            
    except requests.RequestException:
        status_text = "❌ **Bot Status: OFFLINE**\n\nCannot connect to Ollama service. Please check if it's running."
    except Exception as e:
        logger.error(f"Error in status command: {e}")
        status_text = "❓ **Bot Status: UNKNOWN**\n\nUnable to determine status."
    
    try:
        await update.message.reply_text(status_text, parse_mode='Markdown')
    except Exception:
        await update.message.reply_text(status_text)  # Fallback without markdown

async def model_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /model command - show current model information"""
    model_text = (
        f"🧠 **Current AI Model**\n\n"
        f"**Models:** Chat={OLLAMA_CHAT_MODEL} | Automation={OLLAMA_AUTOMATION_MODEL}\n"
        f"**API Endpoint:** {OLLAMA_API_URL}\n\n"
        "This model is used to generate all AI responses."
    )
    
    try:
        await update.message.reply_text(model_text, parse_mode='Markdown')
    except Exception:
        await update.message.reply_text(model_text)  # Fallback without markdown

async def auto_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /auto command - generate automation script"""
    if not context.args:
        await update.message.reply_text("Please provide a prompt after /auto, e.g., /auto Create a script to backup files")
        return
    
    prompt = ' '.join(context.args)
    try:
        response = requests.post(f"{BUFFER_API_URL}/generate", json={"prompt": prompt}, timeout=120)
        if response.status_code == 200:
            data = response.json()
            if data.get("success"):
                filename = data["data"]["filename"]
                await update.message.reply_text(f"✅ Script generated and saved as {filename}")
            else:
                await update.message.reply_text(f"❌ Error: {data.get('message')}")
        else:
            await update.message.reply_text("❌ Failed to generate script")
    except Exception as e:
        logger.error(f"Error in auto command: {e}")
        await update.message.reply_text(f"❌ Error: {str(e)}")

async def run_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /run command - execute a saved script"""
    if not context.args:
        await update.message.reply_text("Please provide a filename after /run, e.g., /run backup.py")
        return
    
    filename = context.args[0]
    if not filename.endswith('.py'):
        filename += '.py'
    
    try:
        response = requests.post(f"{BUFFER_API_URL}/run", json={"filename": filename}, timeout=60)
        if response.status_code == 200:
            data = response.json()
            if data.get("success"):
                output = data["data"].get("output", "")
                error = data["data"].get("error", "")
                if error:
                    await update.message.reply_text(f"⚠️ Execution completed with errors:\n{error}")
                else:
                    await update.message.reply_text(f"✅ Executed successfully:\n{output[:1000]}")  # Limit output
            else:
                await update.message.reply_text(f"❌ Error: {data.get('message')}")
        else:
            await update.message.reply_text("❌ Failed to run script")
    except Exception as e:
        logger.error(f"Error in run command: {e}")
        await update.message.reply_text(f"❌ Error: {str(e)}")

async def list_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /list command - list saved scripts"""
    try:
        response = requests.get(f"{BUFFER_API_URL}/list", timeout=10)
        if response.status_code == 200:
            data = response.json()
            if data.get("success"):
                files = data["data"]
                if not files:
                    await update.message.reply_text("📁 No scripts found")
                else:
                    file_list = "\n".join([f"• {f['filename']} ({f['size']} bytes, {f['modified'][:10]})" for f in files[:10]])  # Limit to 10
                    await update.message.reply_text(f"📁 Saved scripts:\n{file_list}")
            else:
                await update.message.reply_text(f"❌ Error: {data.get('message')}")
        else:
            await update.message.reply_text("❌ Failed to list scripts")
    except Exception as e:
        logger.error(f"Error in list command: {e}")
        await update.message.reply_text(f"❌ Error: {str(e)}")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle regular messages with improved error handling"""
    try:
        user_message = update.message.text
        user_id = update.effective_user.id
        user_name = update.effective_user.first_name
        
        logger.info(f"Received message from {user_name} (ID: {user_id}): {user_message[:100]}...")
        
        # Send typing indicator
        await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
        
        # Get AI response
        response = get_ollama_response(user_message)
        
        # Handle long messages by splitting them
        if len(response) > MAX_MESSAGE_LENGTH:
            # Split the response into chunks
            chunks = [response[i:i+MAX_MESSAGE_LENGTH] for i in range(0, len(response), MAX_MESSAGE_LENGTH)]
            for i, chunk in enumerate(chunks):
                if i > 0:
                    chunk = f"...{chunk}"  # Add continuation indicator
                await update.message.reply_text(chunk)
        else:
            await update.message.reply_text(response)
            
        logger.info(f"Sent response to {user_name} (ID: {user_id})")
        
    except Exception as e:
        logger.error(f"Error handling message: {e}")
        error_message = (
            "Sorry, I encountered an error while processing your message. "
            "Please try again later or contact the administrator if the problem persists."
        )
        try:
            await update.message.reply_text(error_message)
        except Exception as send_error:
            logger.error(f"Error sending error message: {send_error}")

def get_ollama_response(prompt: str) -> str:
    """Get response from Ollama model - synchronous version"""
    try:
        # Prepare the request data
        data = {
            "model": OLLAMA_CHAT_MODEL,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.7,
                "top_p": 0.9,
                "max_tokens": 2000
            }
        }
        
        logger.info(f"Sending request to Ollama with model: {OLLAMA_CHAT_MODEL}")
        
        # Make the request with timeout
        response = requests.post(
            OLLAMA_API_URL,
            json=data,
            timeout=REQUEST_TIMEOUT
        )
        
        response.raise_for_status()
        
        # Parse response
        result = response.json()
        
        if 'response' in result:
            ai_response = result['response'].strip()
            logger.info(f"Received response from Ollama (length: {len(ai_response)})")
            return ai_response
        else:
            logger.error(f"Unexpected response format: {result}")
            return "I received an unexpected response format. Please try again."
            
    except requests.exceptions.Timeout:
        logger.error("Timeout waiting for Ollama response")
        return "The AI is taking too long to respond. Please try with a shorter message or try again later."
        
    except requests.exceptions.ConnectionError:
        logger.error("Connection error to Ollama service")
        return "I can't connect to the AI service. Please make sure Ollama is running and try again."
        
    except requests.exceptions.HTTPError as e:
        logger.error(f"HTTP error from Ollama: {e}")
        return f"The AI service returned an error: {e.response.status_code}. Please try again."
        
    except json.JSONDecodeError:
        logger.error("Invalid JSON response from Ollama")
        return "I received an invalid response from the AI service. Please try again."
        
    except Exception as e:
        logger.error(f"Unexpected error getting Ollama response: {e}")
        return "I'm experiencing technical difficulties. Please try again later."

async def setup_bot_commands(application) -> None:
    """Set up bot commands for the Telegram menu"""
    commands = [
        BotCommand("start", "Start the bot and see welcome message"),
        BotCommand("help", "Get help information"),
        BotCommand("status", "Check bot and AI service status"),
        BotCommand("model", "Show current AI model information"),
        BotCommand("auto", "Generate automation script"),
        BotCommand("run", "Execute saved script"),
        BotCommand("list", "List saved scripts"),
    ]
    
    try:
        await application.bot.set_my_commands(commands)
        logger.info("Bot commands set successfully")
    except Exception as e:
        logger.error(f"Error setting bot commands: {e}")

def validate_config() -> bool:
    """Validate configuration before starting the bot"""
    if not TELEGRAM_BOT_TOKEN or TELEGRAM_BOT_TOKEN == 'YOUR_BOT_TOKEN_HERE':
        logger.error("TELEGRAM_BOT_TOKEN is not set or is placeholder")
        return False
        
    if not OLLAMA_API_URL:
        logger.error("OLLAMA_API_URL is not set")
        return False
        
    logger.info("Configuration validation passed")
    return True

async def post_init(application) -> None:
    """Post-initialization setup"""
    await setup_bot_commands(application)
    logger.info(f"Bot initialized successfully. Models: Chat={OLLAMA_CHAT_MODEL} | Automation={OLLAMA_AUTOMATION_MODEL}")

def main() -> None:
    """Main function to run the bot with improved error handling"""
    try:
        # Validate configuration
        if not validate_config():
            logger.error("Configuration validation failed. Exiting.")
            return
            
        logger.info("Starting Telegram bot with Ollama integration...")
        
        # Build application
        application = (
            ApplicationBuilder()
            .token(TELEGRAM_BOT_TOKEN)
            .post_init(post_init)
            .build()
        )
        
        # Add command handlers
        application.add_handler(CommandHandler("start", start))
        application.add_handler(CommandHandler("help", help_command))
        application.add_handler(CommandHandler("status", status_command))
        application.add_handler(CommandHandler("model", model_command))
        application.add_handler(CommandHandler("auto", auto_command))
        application.add_handler(CommandHandler("run", run_command))
        application.add_handler(CommandHandler("list", list_command))
        
        # Add message handler (for non-command messages)
        application.add_handler(
            MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message)
        )
        
        # Log startup information
        logger.info(f"Bot token: ...{TELEGRAM_BOT_TOKEN[-10:]}")
        logger.info(f"Ollama API: {OLLAMA_API_URL}")
        logger.info(f"Ollama Models: Chat={OLLAMA_CHAT_MODEL} | Automation={OLLAMA_AUTOMATION_MODEL}")
        
        # Start the bot
        if NGROK_WEBHOOK_HOST:
            logger.info(f"Starting with webhooks using ngrok host: {NGROK_WEBHOOK_HOST}")
            webhook_url = f"https://{NGROK_WEBHOOK_HOST}/webhook"
            logger.info(f"Webhook URL: {webhook_url}")
            
            # Start webhook server
            application.run_webhook(
                listen="0.0.0.0",
                port=WEBHOOK_PORT,
                secret_token="your_secret_token_here",
                webhook_url=webhook_url,
                url_path="/webhook"
            )
        else:
            logger.info("Starting with polling (no webhook configured)")
            logger.info("To use webhooks, set NGROK_WEBHOOK_HOST in your .env file")
            application.run_polling()
            
    except Exception as e:
        logger.error(f"Fatal error starting bot: {e}")
        raise

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.error(f"Bot crashed: {e}")
        exit(1)