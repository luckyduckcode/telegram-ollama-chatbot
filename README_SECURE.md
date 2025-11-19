# 🔒 Secure AI Automation Bot

A Telegram bot with advanced security features, user authentication, and personalized RAG (Retrieval-Augmented Generation) databases.

## 🌟 Features

### 🛡️ Security & Authentication
- **User Authorization**: Only whitelisted Telegram users can access the bot
- **Personal Data Isolation**: Each user has their own encrypted RAG database
- **Session Management**: Secure session tokens with automatic expiration
- **Rate Limiting**: Protection against abuse with configurable limits
- **Audit Logging**: Complete security event tracking
- **Encryption**: User data encrypted with individual keys

### 📚 Personal RAG Database
- **Document Storage**: Each user has their own isolated document collection
- **Semantic Search**: AI-powered document search using embeddings
- **Context-Aware Chat**: AI responses enhanced with user's personal documents
- **Multiple Formats**: Support for text, PDF, DOCX, Markdown, JSON, CSV files
- **Metadata Tracking**: Tags, sources, and custom metadata for organization

### 🤖 AI Integration
- **Ollama Integration**: Local AI model (llama3.1:8b) for privacy
- **Embedding Generation**: nomic-embed-text for document embeddings
- **Contextual Responses**: AI uses personal documents to provide relevant answers
- **Automation Suggestions**: AI-powered task automation recommendations

### ⚡ Automation Features
- **Modular Architecture**: Plugin-based automation system
- **API Integration**: REST API for automation management
- **Background Execution**: Non-blocking task execution
- **Status Monitoring**: Real-time automation status tracking

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Ollama installed and running
- Telegram Bot Token

### Installation

1. **Clone and Setup**:
   ```bash
   git clone <repository>
   cd telegram-bot
   ```

2. **Install Dependencies**:
   ```bash
   pip install python-telegram-bot requests ollama python-dotenv
   ```

3. **Configure Ollama**:
   ```bash
   ollama pull llama3.1:8b
   ollama pull nomic-embed-text
   ollama serve
   ```

4. **Add Authorized Users**:
   Edit `security/authorized_users.json` and add your Telegram user ID:
   ```json
   {
     "authorized_user_ids": [123456789]
   }
   ```

5. **Set Bot Token**:
   Create `.env` file:
   ```env
   TELEGRAM_BOT_TOKEN=your_bot_token_here
   ```

### 🔧 Running the Bot

**Option 1: Quick Start Script**
```bash
./start_secure_bot.bat
```

**Option 2: Manual Start**
```bash
# Start Orchestrator API
cd orchestrator
python orchestrator.py

# Start Secure Bot (in new terminal)
cd automation
python secure_ai_bot.py
```

## 📖 Usage Guide

### Initial Setup

1. **Find Your Telegram User ID**:
   - Message @userinfobot on Telegram
   - Add your user ID to `security/authorized_users.json`

2. **Start the Bot**:
   - Send `/start` to your bot
   - Complete authentication process

### Commands

| Command | Description |
|---------|-------------|
| `/start` | Initialize and authenticate |
| `/help` | Show help information |
| `/rag` | Manage personal documents |
| `/rag add <title> <content>` | Add document |
| `/rag search <query>` | Search documents |
| `/rag list` | List all documents |
| `/rag delete <id>` | Delete document |
| `/rag stats` | Database statistics |
| `/automate` | Automation suggestions |
| `/status` | System status |
| `/security` | Security information |

### Document Management

**Add Documents**:
```
/rag add "Meeting Notes" "Today's meeting covered project timeline and budget allocation..."
```

**Search Documents**:
```
/rag search project timeline
```

**AI Chat with Context**:
```
What did we discuss about the budget in recent meetings?
```
*The AI will search your documents and provide contextual answers*

## 🔧 Configuration

### Security Settings
Edit `security/security_config.json`:
```json
{
  "max_users": 10,
  "session_timeout_hours": 24,
  "rate_limit_per_hour": 100,
  "require_phone_verification": true,
  "log_retention_days": 90,
  "data_retention_days": 30
}
```

### RAG Configuration
Per-user configuration in `rag_databases/user_<id>/config.json`:
```json
{
  "embedding_model": "nomic-embed-text",
  "chunk_size": 1000,
  "chunk_overlap": 200,
  "max_documents": 1000,
  "similarity_threshold": 0.7
}
```

## 📁 Directory Structure

```
telegram-bot/
├── automation/
│   ├── secure_ai_bot.py          # Main secure bot
│   └── ai_automation_bot.py      # Legacy bot
├── security/
│   ├── security_manager.py       # Authentication & authorization
│   ├── authorized_users.json     # User whitelist
│   ├── security_config.json      # Security settings
│   ├── user_profiles.json        # User profiles
│   └── logs/                     # Security audit logs
├── rag_databases/
│   ├── rag_manager.py            # RAG database manager
│   └── user_<id>/               # Per-user databases
│       ├── documents/           # Document storage
│       ├── embeddings/          # Vector embeddings
│       ├── metadata/           # Document metadata
│       └── config.json         # User RAG config
├── user_data/                   # Additional user data
├── orchestrator/               # Automation API
└── automation_modules/         # Automation plugins
```

## 🔒 Security Features

### User Authentication
- Telegram user ID verification
- Session token management
- Multi-level access control (admin, moderator, user)
- Phone number verification (optional)

### Data Protection
- Per-user data encryption
- Isolated storage directories
- Secure key management
- Data retention policies

### Rate Limiting
- Configurable request limits
- Per-user rate tracking
- Burst protection
- Automatic cooldowns

### Audit Logging
- Complete action logging
- Security event tracking
- Failed attempt monitoring
- Compliance reporting

## 🚨 Security Best Practices

1. **User Management**:
   - Regularly review authorized user list
   - Monitor failed authentication attempts
   - Implement principle of least privilege

2. **Data Protection**:
   - Regular backup of user data
   - Secure key storage
   - Data retention compliance
   - Encryption at rest

3. **Monitoring**:
   - Review security logs daily
   - Monitor rate limit violations
   - Track unusual activity patterns
   - Set up alerts for security events

## 🛠️ Development

### Adding New Features

1. **Security Integration**:
   ```python
   if not self.security_manager.is_user_authorized(user_id):
       return "Access denied"
   ```

2. **RAG Integration**:
   ```python
   rag_manager = self.get_or_create_rag_manager(user_id)
   context = rag_manager.generate_context_for_query(query)
   ```

3. **Logging Security Events**:
   ```python
   self.security_manager._log_security_event(
       user_id, "action_name", "resource", success=True
   )
   ```

### Testing

1. **Security Testing**:
   - Test unauthorized access attempts
   - Verify rate limiting
   - Check session management
   - Validate data isolation

2. **RAG Testing**:
   - Test document upload/search
   - Verify embedding generation
   - Check context retrieval
   - Test data persistence

## 📊 Monitoring & Analytics

### Security Dashboard
Access security information via `/security` command:
- User profile details
- Rate limit status
- Session information
- Security feature status

### System Status
Check system health via `/status` command:
- Bot operational status
- Security system status
- Orchestrator connectivity
- User account statistics

## 🐛 Troubleshooting

### Common Issues

1. **Authentication Failures**:
   - Verify user ID in authorized_users.json
   - Check security logs for details
   - Ensure proper JSON format

2. **RAG Issues**:
   - Verify Ollama is running
   - Check embedding model availability
   - Review RAG configuration files

3. **Performance Issues**:
   - Monitor rate limits
   - Check document count limits
   - Review system resources

### Debug Mode
Enable detailed logging by setting log level in code:
```python
logging.basicConfig(level=logging.DEBUG)
```

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Implement security-first design
4. Add comprehensive tests
5. Update documentation
6. Submit pull request

## 📞 Support

For support and questions:
- Check troubleshooting section
- Review security logs
- Open GitHub issues
- Contact administrators

---

**⚠️ Security Notice**: This bot handles personal data and requires proper security practices. Always review and test security configurations before production use.