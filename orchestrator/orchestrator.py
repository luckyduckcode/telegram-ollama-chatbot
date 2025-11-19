"""
Automation Orchestrator API
Manages and executes automation modules controlled by AI
"""

import json
import os
import importlib.util
import threading
import time
import uuid
from datetime import datetime
from typing import Dict, List, Any
from dataclasses import dataclass, asdict
import requests

# Simple HTTP server implementation
try:
    from http.server import HTTPServer, BaseHTTPRequestHandler
except ImportError:
    from BaseHTTPServer import HTTPServer, BaseHTTPRequestHandler

@dataclass
class AutomationTask:
    id: str
    automation_id: str
    status: str  # pending, running, completed, failed
    created_at: str
    completed_at: str = None
    result: Dict = None
    error: str = None
    parameters: Dict = None

class AutomationModule:
    """Base class for automation modules"""
    def __init__(self):
        self.name = ""
        self.description = ""
        self.parameters = {}
    
    def execute(self, parameters=None):
        """Execute the automation - override this"""
        raise NotImplementedError

class AutomationOrchestrator:
    def __init__(self):
        self.modules = {}
        self.tasks = {}
        self.ai_model = os.getenv('ORCHESTRATOR_AI_MODEL', 'llama3.1:8b')
        self.ollama_url = os.getenv('OLLAMA_API_URL', 'http://localhost:11434/api/generate')
        
        # Load automation modules
        self.load_modules()
        
        print(f"🤖 Orchestrator initialized with {len(self.modules)} modules")
    
    def load_modules(self):
        """Dynamically load automation modules"""
        modules_dir = os.path.join(os.path.dirname(__file__), '../automation_modules')
        
        if not os.path.exists(modules_dir):
            print("⚠️ Automation modules directory not found")
            return
        
        for filename in os.listdir(modules_dir):
            if filename.endswith('.py') and not filename.startswith('__'):
                try:
                    module_path = os.path.join(modules_dir, filename)
                    spec = importlib.util.spec_from_file_location(
                        filename[:-3], module_path
                    )
                    module = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(module)
                    
                    # Look for automation classes
                    for attr_name in dir(module):
                        attr = getattr(module, attr_name)
                        if (isinstance(attr, type) and 
                            issubclass(attr, AutomationModule) and 
                            attr != AutomationModule):
                            
                            instance = attr()
                            module_id = filename[:-3]
                            self.modules[module_id] = instance
                            print(f"  ✅ Loaded: {instance.name}")
                            
                except Exception as e:
                    print(f"  ❌ Error loading {filename}: {e}")
    
    def get_ai_decision(self, prompt):
        """Get AI decision for automation tasks"""
        try:
            decision_prompt = f"""
You are an automation orchestrator AI. Analyze this request and provide a structured response.

Request: {prompt}

Consider:
1. What type of automation is needed?
2. What parameters are required?
3. Are there any safety concerns?
4. What's the expected outcome?

Respond in a clear, structured way.
"""
            
            data = {
                "model": self.ai_model,
                "prompt": decision_prompt,
                "stream": False,
                "options": {"temperature": 0.3, "max_tokens": 500}
            }
            
            response = requests.post(self.ollama_url, json=data, timeout=30)
            if response.status_code == 200:
                return response.json().get('response', 'No response')
            else:
                return "AI decision service unavailable"
                
        except Exception as e:
            print(f"AI decision error: {e}")
            return "Error getting AI decision"
    
    def get_modules(self):
        """Get list of available automation modules"""
        modules_list = []
        for module_id, module in self.modules.items():
            modules_list.append({
                'id': module_id,
                'name': module.name,
                'description': module.description,
                'parameters': module.parameters,
                'status': 'available'
            })
        return modules_list
    
    def create_task(self, automation_id, parameters=None):
        """Create a new automation task"""
        if automation_id not in self.modules:
            return {"error": f"Automation '{automation_id}' not found"}
        
        task_id = str(uuid.uuid4())[:8]
        task = AutomationTask(
            id=task_id,
            automation_id=automation_id,
            status="pending",
            created_at=datetime.now().isoformat(),
            parameters=parameters or {}
        )
        
        self.tasks[task_id] = task
        
        # Execute task in background
        threading.Thread(target=self._execute_task, args=(task_id,), daemon=True).start()
        
        return {
            "task_id": task_id,
            "status": "created",
            "automation": automation_id
        }
    
    def _execute_task(self, task_id):
        """Execute a task in background"""
        task = self.tasks.get(task_id)
        if not task:
            return
        
        try:
            # Update status
            task.status = "running"
            
            # Get the automation module
            module = self.modules[task.automation_id]
            
            print(f"🚀 Executing: {module.name} (Task: {task_id})")
            
            # Execute the automation
            result = module.execute(task.parameters)
            
            # Update task with result
            task.status = "completed"
            task.completed_at = datetime.now().isoformat()
            task.result = result
            
            print(f"✅ Completed: {module.name} (Task: {task_id})")
            
        except Exception as e:
            task.status = "failed"
            task.error = str(e)
            task.completed_at = datetime.now().isoformat()
            print(f"❌ Failed: {task.automation_id} (Task: {task_id}) - {e}")
    
    def get_task_status(self, task_id):
        """Get status of a specific task"""
        task = self.tasks.get(task_id)
        if not task:
            return {"error": "Task not found"}
        
        return asdict(task)
    
    def get_health(self):
        """Get system health information"""
        active_tasks = len([t for t in self.tasks.values() if t.status == "running"])
        completed_tasks = len([t for t in self.tasks.values() if t.status == "completed"])
        failed_tasks = len([t for t in self.tasks.values() if t.status == "failed"])
        
        return {
            "status": "healthy",
            "modules_loaded": len(self.modules),
            "active_tasks": active_tasks,
            "completed_tasks": completed_tasks,
            "failed_tasks": failed_tasks,
            "ai_model": self.ai_model
        }

# HTTP Request Handler
class OrchestratorRequestHandler(BaseHTTPRequestHandler):
    orchestrator = AutomationOrchestrator()
    
    def _send_response(self, data, status_code=200):
        """Send JSON response"""
        self.send_response(status_code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())
    
    def _send_error(self, message, status_code=400):
        """Send error response"""
        self._send_response({"error": message}, status_code)
    
    def do_GET(self):
        """Handle GET requests"""
        try:
            if self.path == '/health':
                self._send_response(self.orchestrator.get_health())
                
            elif self.path == '/automations':
                self._send_response({
                    "automations": self.orchestrator.get_modules()
                })
                
            elif self.path.startswith('/tasks/'):
                task_id = self.path.split('/')[-1]
                result = self.orchestrator.get_task_status(task_id)
                
                if "error" in result:
                    self._send_error(result["error"], 404)
                else:
                    self._send_response(result)
                    
            elif self.path == '/tasks':
                tasks_list = [asdict(task) for task in self.orchestrator.tasks.values()]
                self._send_response({"tasks": tasks_list})
                
            else:
                self._send_error("Endpoint not found", 404)
                
        except Exception as e:
            self._send_error(f"Server error: {str(e)}", 500)
    
    def do_POST(self):
        """Handle POST requests"""
        try:
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length)
            
            if self.path == '/execute':
                data = json.loads(post_data.decode())
                automation_id = data.get('automation_id')
                parameters = data.get('parameters', {})
                
                if not automation_id:
                    self._send_error("automation_id is required")
                    return
                
                result = self.orchestrator.create_task(automation_id, parameters)
                
                if "error" in result:
                    self._send_error(result["error"])
                else:
                    self._send_response(result)
                    
            elif self.path == '/ai-decision':
                data = json.loads(post_data.decode())
                prompt = data.get('prompt', '')
                
                if not prompt:
                    self._send_error("prompt is required")
                    return
                
                decision = self.orchestrator.get_ai_decision(prompt)
                self._send_response({"decision": decision})
                
            else:
                self._send_error("Endpoint not found", 404)
                
        except json.JSONDecodeError:
            self._send_error("Invalid JSON")
        except Exception as e:
            self._send_error(f"Server error: {str(e)}", 500)
    
    def do_OPTIONS(self):
        """Handle CORS preflight requests"""
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
    
    def log_message(self, format, *args):
        """Override to customize logging"""
        timestamp = datetime.now().strftime('%H:%M:%S')
        print(f"[{timestamp}] {format % args}")

def start_orchestrator_server(port=8001):
    """Start the orchestrator HTTP server"""
    server_address = ('', port)
    httpd = HTTPServer(server_address, OrchestratorRequestHandler)
    
    print(f"🚀 Automation Orchestrator API started on port {port}")
    print(f"🌐 API URL: http://localhost:{port}")
    print("📋 Available endpoints:")
    print("  GET  /health - System health")
    print("  GET  /automations - List modules")
    print("  GET  /tasks - List all tasks")
    print("  GET  /tasks/{id} - Get task status")
    print("  POST /execute - Execute automation")
    print("  POST /ai-decision - Get AI decision")
    print("\n✅ Press Ctrl+C to stop")
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n🛑 Orchestrator stopped")
        httpd.shutdown()

if __name__ == '__main__':
    start_orchestrator_server()