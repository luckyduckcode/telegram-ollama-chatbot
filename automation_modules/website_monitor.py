"""
Website Monitor Automation Module
Monitors websites for changes and alerts when updates are detected
"""

import requests
import hashlib
import time
import os
import json
import sys
from datetime import datetime, timedelta

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from orchestrator.orchestrator import AutomationModule

class WebsiteMonitorAutomation(AutomationModule):
    def __init__(self):
        super().__init__()
        self.name = "Website Monitor"
        self.description = "Monitor websites for content changes and send alerts"
        self.parameters = {
            'url': {'type': 'string', 'required': True, 'description': 'Website URL to monitor'},
            'check_interval': {'type': 'integer', 'default': 300, 'description': 'Check interval in seconds'},
            'selector': {'type': 'string', 'default': None, 'description': 'CSS selector for specific content'},
            'alert_method': {'type': 'string', 'default': 'log', 'options': ['log', 'email', 'webhook']},
            'save_snapshots': {'type': 'boolean', 'default': False}
        }
        
        # File to store monitoring state
        self.state_file = os.path.join(os.path.dirname(__file__), 'monitor_state.json')
    
    def execute(self, parameters=None):
        """Execute website monitoring"""
        if not parameters:
            parameters = {}
        
        url = parameters.get('url')
        check_interval = parameters.get('check_interval', 300)
        alert_method = parameters.get('alert_method', 'log')
        save_snapshots = parameters.get('save_snapshots', False)
        
        if not url:
            raise Exception("URL parameter is required")
        
        self.log(f"Starting website monitoring for: {url}")
        
        try:
            # Load previous state
            state = self._load_state()
            
            # Get current content
            current_content = self._fetch_content(url)
            current_hash = hashlib.md5(current_content.encode()).hexdigest()
            
            # Check if this URL was monitored before
            url_state = state.get(url, {})
            previous_hash = url_state.get('last_hash')
            
            result = {
                'url': url,
                'timestamp': datetime.now().isoformat(),
                'content_hash': current_hash,
                'content_length': len(current_content),
                'changed': False
            }
            
            if previous_hash and previous_hash != current_hash:
                # Content changed!
                result['changed'] = True
                result['previous_hash'] = previous_hash
                
                self.log(f"Change detected on {url}")
                self._handle_change_alert(url, current_content, alert_method)
                
                if save_snapshots:
                    snapshot_path = self._save_snapshot(url, current_content)
                    result['snapshot_path'] = snapshot_path
            
            elif not previous_hash:
                self.log(f"First time monitoring {url}, establishing baseline")
            else:
                self.log(f"No changes detected on {url}")
            
            # Update state
            state[url] = {
                'last_hash': current_hash,
                'last_check': datetime.now().isoformat(),
                'check_count': url_state.get('check_count', 0) + 1,
                'last_change': datetime.now().isoformat() if result['changed'] else url_state.get('last_change')
            }
            
            self._save_state(state)
            
            return result
            
        except Exception as e:
            self.log(f"Error monitoring website: {str(e)}")
            raise
    
    def _fetch_content(self, url):
        """Fetch website content"""
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        
        return response.text
    
    def _load_state(self):
        """Load monitoring state from file"""
        if os.path.exists(self.state_file):
            try:
                with open(self.state_file, 'r') as f:
                    return json.load(f)
            except:
                pass
        return {}
    
    def _save_state(self, state):
        """Save monitoring state to file"""
        try:
            with open(self.state_file, 'w') as f:
                json.dump(state, f, indent=2)
        except Exception as e:
            self.log(f"Warning: Could not save state: {e}")
    
    def _handle_change_alert(self, url, content, alert_method):
        """Handle change detection alerts"""
        message = f"Website change detected: {url}"
        
        if alert_method == 'log':
            self.log(f"ALERT: {message}")
            
        elif alert_method == 'email':
            # In a real implementation, you'd send an email here
            self.log(f"EMAIL ALERT: {message}")
            
        elif alert_method == 'webhook':
            # In a real implementation, you'd call a webhook here
            self.log(f"WEBHOOK ALERT: {message}")
    
    def _save_snapshot(self, url, content):
        """Save content snapshot"""
        snapshots_dir = os.path.join(os.path.dirname(__file__), 'snapshots')
        os.makedirs(snapshots_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        domain = url.replace('https://', '').replace('http://', '').replace('/', '_')
        filename = f"{domain}_{timestamp}.html"
        
        snapshot_path = os.path.join(snapshots_dir, filename)
        
        try:
            with open(snapshot_path, 'w', encoding='utf-8') as f:
                f.write(content)
            self.log(f"Snapshot saved: {snapshot_path}")
            return snapshot_path
        except Exception as e:
            self.log(f"Warning: Could not save snapshot: {e}")
            return None