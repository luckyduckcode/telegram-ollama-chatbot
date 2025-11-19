import json
import logging
import os
import requests
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# Load environment variables
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# Configuration
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', 'YOUR_BOT_TOKEN_HERE')
OLLAMA_API_URL = os.getenv('OLLAMA_API_URL', 'http://localhost:11434/api/generate')
# Use smaller chat model by default for simple chat bot
OLLAMA_CHAT_MODEL = os.getenv('OLLAMA_CHAT_MODEL', 'nemotron-mini:4b')

# Setup logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start command"""
    await update.message.reply_text(
        "Hi! I'm your AI bot with Ollama integration. Send me any message and I'll respond!"
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Help command"""
    help_text = """
🤖 Bot Commands:
/start - Start the bot
/help - Show this help
/status - Check Ollama status

Just send me any message and I'll respond using AI!
    """
    await update.message.reply_text(help_text)

async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Status command"""
    try:
        response = requests.get('http://localhost:11434/api/tags', timeout=5)
        if response.status_code == 200:
            await update.message.reply_text("✅ Ollama is running!")
        else:
            await update.message.reply_text("⚠️ Ollama may have issues")
    except:
        await update.message.reply_text("❌ Cannot connect to Ollama")

def get_ollama_response(prompt):
    """Get response from Ollama"""
    try:
        data = {
            "model": OLLAMA_CHAT_MODEL,
            "prompt": prompt,
            "stream": False
        }
        
        response = requests.post(OLLAMA_API_URL, json=data, timeout=30)
        response.raise_for_status()
        
        result = response.json()
        return result.get('response', 'No response received')
        
    except Exception as e:
        logger.error(f"Ollama error: {e}")
        return "Sorry, I'm having trouble connecting to the AI service."

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle messages"""
    try:
        user_message = update.message.text
        logger.info(f"Received: {user_message}")
        
        # Send typing action
        await context.bot.send_chat_action(
            chat_id=update.effective_chat.id, 
            action="typing"
        )
        
        # Get AI response
        ai_response = get_ollama_response(user_message)
        
        # Send response
        await update.message.reply_text(ai_response)
        
    except Exception as e:
        logger.error(f"Message handling error: {e}")
        await update.message.reply_text("Sorry, an error occurred.")

def main():
    """Main function"""
    logger.info("Starting simple Telegram bot...")
    
    # Create application
    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
    
    # Add handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("status", status_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    # Start bot
    logger.info("Bot starting in polling mode...")
    application.run_polling()

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        logger.info("Bot stopped")
    except Exception as e:
        logger.error(f"Bot error: {e}")