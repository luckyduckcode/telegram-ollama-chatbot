"""
Base class for all automation modules
"""

class AutomationModule:
    """Base class for automation modules"""
    def __init__(self):
        self.name = "Base Automation"
        self.description = "Base automation module"
        self.parameters = {}
    
    def execute(self, parameters=None):
        """Execute the automation - override this method"""
        raise NotImplementedError("Subclasses must implement execute method")
    
    def validate_parameters(self, parameters):
        """Validate input parameters"""
        return True
    
    def log(self, message):
        """Log automation activity"""
        from datetime import datetime
        timestamp = datetime.now().strftime('%H:%M:%S')
        print(f"[{timestamp}] {self.name}: {message}")