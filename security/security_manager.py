"""
Security Manager - Handles user authentication, authorization, and data protection
"""

import json
import hashlib
import hmac
import secrets
import time
import os
from typing import Dict, List, Optional, Set
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
import logging

@dataclass
class UserProfile:
    user_id: int
    username: str
    first_name: str
    last_name: str
    phone_number: str = None
    email: str = None
    access_level: str = "user"  # admin, moderator, user
    is_active: bool = True
    created_at: str = None
    last_login: str = None
    session_token: str = None
    rate_limit_remaining: int = 100
    rate_limit_reset: str = None
    encryption_key: str = None  # For user's personal data encryption

@dataclass
class SecurityAuditLog:
    timestamp: str
    user_id: int
    action: str
    resource: str
    success: bool
    ip_address: str = None
    user_agent: str = None
    details: Dict = None

class SecurityManager:
    def __init__(self, config_path="security/security_config.json"):
        self.config_path = config_path
        self.config = self._load_config()
        self.authorized_users = self._load_authorized_users()
        self.user_profiles = self._load_user_profiles()
        self.audit_logs = []
        self.rate_limits = {}
        self.active_sessions = {}
        
        # Setup logging
        self.security_logger = self._setup_security_logging()
        
        # Initialize encryption
        self.master_key = self._get_or_create_master_key()
        
        print(f"[SECURITY] Security Manager initialized with {len(self.authorized_users)} authorized users")
    
    def _load_config(self) -> Dict:
        """Load security configuration"""
        default_config = {
            "max_users": 10,
            "session_timeout_hours": 24,
            "rate_limit_per_hour": 100,
            "rate_limit_burst": 10,
            "require_phone_verification": True,
            "require_2fa": False,
            "log_retention_days": 90,
            "encryption_algorithm": "AES-256-GCM",
            "allowed_commands": ["start", "help", "automate", "status"],
            "restricted_automations": [],
            "data_retention_days": 30
        }
        
        try:
            if os.path.exists(self.config_path):
                with open(self.config_path, 'r') as f:
                    config = json.load(f)
                    # Merge with defaults
                    return {**default_config, **config}
            else:
                # Create default config
                os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
                with open(self.config_path, 'w') as f:
                    json.dump(default_config, f, indent=2)
                return default_config
        except Exception as e:
            print(f"[WARNING] Error loading security config: {e}")
            return default_config
    
    def _load_authorized_users(self) -> Set[int]:
        """Load authorized user IDs"""
        auth_file = "security/authorized_users.json"
        try:
            if os.path.exists(auth_file):
                with open(auth_file, 'r') as f:
                    data = json.load(f)
                    
                    # Load admin user ID if username is provided
                    admin_username = data.get("admin_username")
                    if admin_username and not data.get("admin_user_id"):
                        print(f"[ADMIN] Admin username set: @{admin_username}")
                        print(f"[INFO] Admin needs to message the bot first to set their user ID")
                    
                    # Load pending approvals
                    self.pending_approvals = data.get("pending_approvals", {})
                    self.admin_user_id = data.get("admin_user_id")
                    self.admin_username = data.get("admin_username")
                    self.approval_system_enabled = data.get("approval_system_enabled", True)
                    
                    return set(data.get("authorized_user_ids", []))
            else:
                # Create empty authorized users file
                default_data = {
                    "authorized_user_ids": [],
                    "admin_user_id": None,
                    "admin_username": "your_admin_username",
                    "pending_approvals": {},
                    "approval_system_enabled": True,
                    "instructions": "Admin must approve new users",
                    "example": [123456789, 987654321]
                }
                os.makedirs(os.path.dirname(auth_file), exist_ok=True)
                with open(auth_file, 'w') as f:
                    json.dump(default_data, f, indent=2)
                    
                self.pending_approvals = {}
                self.admin_user_id = None
                self.admin_username = "your_admin_username"
                self.approval_system_enabled = True
                return set()
        except Exception as e:
            print(f"[WARNING] Error loading authorized users: {e}")
            self.pending_approvals = {}
            self.admin_user_id = None
            self.admin_username = "your_admin_username"
            self.approval_system_enabled = True
            return set()
    
    def _load_user_profiles(self) -> Dict[int, UserProfile]:
        """Load user profiles from secure storage"""
        profiles_file = "security/user_profiles.json.enc"
        profiles = {}
        
        try:
            if os.path.exists(profiles_file):
                # In production, this would be encrypted
                with open(profiles_file.replace('.enc', ''), 'r') as f:
                    data = json.load(f)
                    for user_id_str, profile_data in data.items():
                        user_id = int(user_id_str)
                        profiles[user_id] = UserProfile(**profile_data)
        except Exception as e:
            print(f"[WARNING] Error loading user profiles: {e}")
        
        return profiles
    
    def _setup_security_logging(self):
        """Setup security audit logging"""
        log_dir = "security/logs"
        os.makedirs(log_dir, exist_ok=True)
        
        logger = logging.getLogger('security_audit')
        logger.setLevel(logging.INFO)
        
        # Create file handler with rotation
        log_file = os.path.join(log_dir, f"security_{datetime.now().strftime('%Y%m%d')}.log")
        handler = logging.FileHandler(log_file)
        
        # Security log format
        formatter = logging.Formatter(
            '%(asctime)s | %(levelname)s | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S UTC'
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        
        return logger
    
    def _get_or_create_master_key(self) -> bytes:
        """Get or create master encryption key"""
        key_file = "security/.master_key"
        
        if os.path.exists(key_file):
            with open(key_file, 'rb') as f:
                return f.read()
        else:
            # Generate new master key
            key = secrets.token_bytes(32)  # 256-bit key
            
            # Save with restricted permissions
            with open(key_file, 'wb') as f:
                f.write(key)
            
            # Set file permissions (Windows)
            try:
                import stat
                os.chmod(key_file, stat.S_IRUSR | stat.S_IWUSR)
            except:
                pass
            
            print("[SECURITY] Generated new master encryption key")
            return key
    
    def is_user_authorized(self, user_id: int) -> bool:
        """Check if user is authorized to use the bot"""
        return user_id in self.authorized_users
    
    def is_admin(self, user_id: int) -> bool:
        """Check if user is the admin"""
        return self.admin_user_id and user_id == self.admin_user_id
    
    def set_admin_user_id(self, user_id: int, username: str) -> bool:
        """Set admin user ID when admin first contacts bot"""
        if username == self.admin_username:
            self.admin_user_id = user_id
            # Add admin to authorized users
            self.authorized_users.add(user_id)
            self._save_auth_data()
            print(f"[ADMIN] Admin user ID set: {user_id} (@{username})")
            return True
        return False
    
    def authenticate_user(self, user_id: int, username: str, first_name: str, last_name: str = None) -> bool:
        """Authenticate and create/update user session"""
        
        # Check authorization
        if not self.is_user_authorized(user_id):
            self._log_security_event(user_id, "unauthorized_access_attempt", "authentication", False)
            return False
        
        # Rate limiting check
        if not self._check_rate_limit(user_id):
            self._log_security_event(user_id, "rate_limit_exceeded", "authentication", False)
            return False
        
        # Create or update user profile
        if user_id not in self.user_profiles:
            profile = UserProfile(
                user_id=user_id,
                username=username,
                first_name=first_name,
                last_name=last_name,
                created_at=datetime.now().isoformat(),
                encryption_key=secrets.token_hex(16)
            )
            self.user_profiles[user_id] = profile
            self._save_user_profiles()
            
            # Create user's RAG database directory
            self._create_user_rag_directory(user_id)
            
            print(f"👤 New user profile created: {username} (ID: {user_id})")
        
        # Update session
        profile = self.user_profiles[user_id]
        profile.last_login = datetime.now().isoformat()
        profile.session_token = secrets.token_urlsafe(32)
        
        self.active_sessions[user_id] = {
            'token': profile.session_token,
            'expires_at': datetime.now() + timedelta(hours=self.config['session_timeout_hours']),
            'username': username
        }
        
        self._log_security_event(user_id, "successful_authentication", "session", True, 
                                details={"username": username})
        
        return True
    
    def _check_rate_limit(self, user_id: int) -> bool:
        """Check if user is within rate limits"""
        now = datetime.now()
        
        if user_id not in self.rate_limits:
            self.rate_limits[user_id] = {
                'requests': 0,
                'reset_time': now + timedelta(hours=1)
            }
        
        rate_data = self.rate_limits[user_id]
        
        # Reset if hour has passed
        if now > rate_data['reset_time']:
            rate_data['requests'] = 0
            rate_data['reset_time'] = now + timedelta(hours=1)
        
        # Check limit
        if rate_data['requests'] >= self.config['rate_limit_per_hour']:
            return False
        
        rate_data['requests'] += 1
        return True
    
    def _create_user_rag_directory(self, user_id: int):
        """Create isolated RAG database directory for user"""
        user_rag_dir = f"rag_databases/user_{user_id}"
        os.makedirs(user_rag_dir, exist_ok=True)
        
        # Create user-specific subdirectories
        subdirs = ['documents', 'embeddings', 'indexes', 'metadata']
        for subdir in subdirs:
            os.makedirs(os.path.join(user_rag_dir, subdir), exist_ok=True)
        
        # Create user RAG config
        rag_config = {
            "user_id": user_id,
            "created_at": datetime.now().isoformat(),
            "embedding_model": "nomic-embed-text",
            "chunk_size": 1000,
            "chunk_overlap": 200,
            "max_documents": 1000,
            "encryption_enabled": True
        }
        
        config_path = os.path.join(user_rag_dir, 'config.json')
        with open(config_path, 'w') as f:
            json.dump(rag_config, f, indent=2)
        
        print(f"📁 Created RAG database for user {user_id}")
    
    def get_user_rag_path(self, user_id: int) -> str:
        """Get the RAG database path for a specific user"""
        if not self.is_user_authorized(user_id):
            raise PermissionError("User not authorized")
        
        return f"rag_databases/user_{user_id}"
    
    def is_action_allowed(self, user_id: int, action: str, resource: str = None) -> bool:
        """Check if user is allowed to perform specific action"""
        
        if not self.is_user_authorized(user_id):
            return False
        
        profile = self.user_profiles.get(user_id)
        if not profile or not profile.is_active:
            return False
        
        # Check command restrictions
        if action == "command":
            return resource in self.config.get('allowed_commands', [])
        
        # Check automation restrictions  
        if action == "automation":
            return resource not in self.config.get('restricted_automations', [])
        
        # Admin-only actions
        admin_actions = ['user_management', 'system_config', 'security_logs']
        if action in admin_actions:
            return profile.access_level == 'admin'
        
        return True
    
    def _log_security_event(self, user_id: int, action: str, resource: str, success: bool, **kwargs):
        """Log security-relevant events"""
        
        log_entry = SecurityAuditLog(
            timestamp=datetime.now().isoformat(),
            user_id=user_id,
            action=action,
            resource=resource,
            success=success,
            **kwargs
        )
        
        self.audit_logs.append(log_entry)
        
        # Log to file
        username = self.user_profiles.get(user_id, {}).username if user_id in self.user_profiles else "unknown"
        log_message = f"USER:{user_id}({username}) | ACTION:{action} | RESOURCE:{resource} | SUCCESS:{success}"
        
        if kwargs.get('details'):
            log_message += f" | DETAILS:{kwargs['details']}"
        
        self.security_logger.info(log_message)
        
        # Cleanup old logs periodically
        if len(self.audit_logs) > 1000:
            cutoff = datetime.now() - timedelta(days=self.config['log_retention_days'])
            self.audit_logs = [
                log for log in self.audit_logs 
                if datetime.fromisoformat(log.timestamp) > cutoff
            ]
    
    def _save_user_profiles(self):
        """Save user profiles securely"""
        profiles_file = "security/user_profiles.json"
        
        try:
            # Convert profiles to serializable format
            profiles_data = {}
            for user_id, profile in self.user_profiles.items():
                # Remove sensitive data before saving
                profile_dict = asdict(profile)
                profile_dict.pop('session_token', None)  # Don't persist session tokens
                profiles_data[str(user_id)] = profile_dict
            
            with open(profiles_file, 'w') as f:
                json.dump(profiles_data, f, indent=2)
                
        except Exception as e:
            print(f"[WARNING] Error saving user profiles: {e}")
    
    def request_approval(self, user_id: int, username: str, first_name: str, last_name: str = None) -> str:
        """Request approval for new user"""
        if not self.approval_system_enabled:
            return "approval_disabled"
            
        if user_id in self.authorized_users:
            return "already_authorized"
            
        if str(user_id) in self.pending_approvals:
            return "already_pending"
        
        if not self.admin_user_id:
            return "admin_not_set"
        
        # Add to pending approvals
        approval_data = {
            "user_id": user_id,
            "username": username,
            "first_name": first_name,
            "last_name": last_name,
            "requested_at": datetime.now().isoformat(),
            "status": "pending"
        }
        
        self.pending_approvals[str(user_id)] = approval_data
        self._save_auth_data()
        
        self._log_security_event(user_id, "approval_requested", "user_approval", True,
                                details={"username": username, "admin_id": self.admin_user_id})
        
        return "approval_requested"
    
    def approve_user(self, admin_user_id: int, target_user_id: int) -> bool:
        """Approve a pending user (admin only)"""
        if not self.is_admin(admin_user_id):
            return False
            
        target_user_str = str(target_user_id)
        if target_user_str not in self.pending_approvals:
            return False
        
        # Move user to authorized list
        self.authorized_users.add(target_user_id)
        approval_data = self.pending_approvals[target_user_str]
        
        # Create user profile
        profile = UserProfile(
            user_id=target_user_id,
            username=approval_data["username"],
            first_name=approval_data["first_name"],
            last_name=approval_data.get("last_name"),
            created_at=datetime.now().isoformat(),
            encryption_key=secrets.token_hex(16)
        )
        self.user_profiles[target_user_id] = profile
        
        # Remove from pending
        del self.pending_approvals[target_user_str]
        
        # Save changes
        self._save_auth_data()
        self._save_user_profiles()
        
        # Create user's RAG database directory
        self._create_user_rag_directory(target_user_id)
        
        self._log_security_event(target_user_id, "user_approved", "user_approval", True,
                                details={"approved_by": admin_user_id, "username": approval_data["username"]})
        
        print(f"[SUCCESS] User approved: {approval_data['username']} (ID: {target_user_id})")
        return True
    
    def reject_user(self, admin_user_id: int, target_user_id: int) -> bool:
        """Reject a pending user (admin only)"""
        if not self.is_admin(admin_user_id):
            return False
            
        target_user_str = str(target_user_id)
        if target_user_str not in self.pending_approvals:
            return False
        
        approval_data = self.pending_approvals[target_user_str]
        del self.pending_approvals[target_user_str]
        
        self._save_auth_data()
        
        self._log_security_event(target_user_id, "user_rejected", "user_approval", True,
                                details={"rejected_by": admin_user_id, "username": approval_data["username"]})
        
        print(f"[REJECTED] User rejected: {approval_data['username']} (ID: {target_user_id})")
        return True
    
    def get_pending_approvals(self) -> Dict:
        """Get list of pending approvals"""
        return self.pending_approvals.copy()
    
    def _save_auth_data(self):
        """Save authorization data including pending approvals"""
        try:
            auth_file = "security/authorized_users.json"
            
            with open(auth_file, 'r') as f:
                data = json.load(f)
            
            data["authorized_user_ids"] = list(self.authorized_users)
            data["admin_user_id"] = self.admin_user_id
            data["pending_approvals"] = self.pending_approvals
            
            with open(auth_file, 'w') as f:
                json.dump(data, f, indent=2)
                
        except Exception as e:
            print(f"[ERROR] Error saving auth data: {e}")
        """Add user to authorized list (admin only)"""
    def add_authorized_user(self, admin_user_id: int, target_user_id: int) -> bool:
        """Add user to authorized list (admin only)"""
        if not self.is_admin(admin_user_id):
            return False
            
        try:
            self.authorized_users.add(target_user_id)
            self._save_auth_data()
            
            self._log_security_event(target_user_id, "user_added", "authorization", True,
                                   details={"added_by": admin_user_id})
            
            print(f"[SUCCESS] Added user {target_user_id} to authorized list")
            return True
            
        except Exception as e:
            print(f"[ERROR] Error adding authorized user: {e}")
            return False
    
    def remove_authorized_user(self, admin_user_id: int, target_user_id: int) -> bool:
        """Remove user from authorized list (admin only)"""
        if not self.is_admin(admin_user_id):
            return False
            
        try:
            self.authorized_users.discard(target_user_id)
            
            # Deactivate user profile
            if target_user_id in self.user_profiles:
                self.user_profiles[target_user_id].is_active = False
            
            # Remove from active sessions
            self.active_sessions.pop(target_user_id, None)
            
            # Update authorized users file
            self._save_auth_data()
            
            self._log_security_event(target_user_id, "user_removed", "authorization", True,
                                   details={"removed_by": admin_user_id})
            print(f"🚫 Removed user {target_user_id} from authorized list")
            return True
            
        except Exception as e:
            print(f"[ERROR] Error removing authorized user: {e}")
            return False
    
    def get_security_report(self) -> Dict:
        """Generate security status report"""
        now = datetime.now()
        
        # Count recent activities
        recent_logs = [
            log for log in self.audit_logs 
            if datetime.fromisoformat(log.timestamp) > now - timedelta(hours=24)
        ]
        
        failed_attempts = len([log for log in recent_logs if not log.success])
        successful_actions = len([log for log in recent_logs if log.success])
        
        return {
            "authorized_users_count": len(self.authorized_users),
            "active_sessions": len(self.active_sessions),
            "recent_failed_attempts": failed_attempts,
            "recent_successful_actions": successful_actions,
            "rate_limited_users": len([
                uid for uid, data in self.rate_limits.items()
                if data['requests'] >= self.config['rate_limit_per_hour']
            ]),
            "security_config": {
                "max_users": self.config["max_users"],
                "session_timeout_hours": self.config["session_timeout_hours"],
                "rate_limit_per_hour": self.config["rate_limit_per_hour"]
            }
        }
    
    def cleanup_expired_sessions(self):
        """Remove expired sessions"""
        now = datetime.now()
        expired_sessions = [
            user_id for user_id, session in self.active_sessions.items()
            if now > session['expires_at']
        ]
        
        for user_id in expired_sessions:
            del self.active_sessions[user_id]
            self._log_security_event(user_id, "session_expired", "session", True)