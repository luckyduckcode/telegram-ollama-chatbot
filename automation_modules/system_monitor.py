"""
System Health Monitor Automation Module
Monitors system resources and performance metrics
"""

import psutil
import os
import json
import sys
from datetime import datetime

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from orchestrator.orchestrator import AutomationModule

class SystemMonitorAutomation(AutomationModule):
    def __init__(self):
        super().__init__()
        self.name = "System Monitor"
        self.description = "Monitor system health metrics (CPU, Memory, Disk, Network)"
        self.parameters = {
            'metrics': {'type': 'array', 'default': ['cpu', 'memory', 'disk'], 'options': ['cpu', 'memory', 'disk', 'network', 'processes']},
            'threshold_cpu': {'type': 'float', 'default': 80.0, 'description': 'CPU usage alert threshold (%)'},
            'threshold_memory': {'type': 'float', 'default': 85.0, 'description': 'Memory usage alert threshold (%)'},
            'threshold_disk': {'type': 'float', 'default': 90.0, 'description': 'Disk usage alert threshold (%)'},
            'save_report': {'type': 'boolean', 'default': False}
        }
    
    def execute(self, parameters=None):
        """Execute system monitoring"""
        if not parameters:
            parameters = {}
        
        metrics_to_check = parameters.get('metrics', ['cpu', 'memory', 'disk'])
        thresholds = {
            'cpu': parameters.get('threshold_cpu', 80.0),
            'memory': parameters.get('threshold_memory', 85.0),
            'disk': parameters.get('threshold_disk', 90.0)
        }
        save_report = parameters.get('save_report', False)
        
        self.log("Starting system health monitoring")
        
        try:
            report = {
                'timestamp': datetime.now().isoformat(),
                'hostname': os.environ.get('COMPUTERNAME', 'Unknown'),
                'metrics': {},
                'alerts': [],
                'status': 'healthy'
            }
            
            # Check each requested metric
            for metric in metrics_to_check:
                if metric == 'cpu':
                    report['metrics']['cpu'] = self._check_cpu(thresholds.get('cpu', 80.0), report['alerts'])
                elif metric == 'memory':
                    report['metrics']['memory'] = self._check_memory(thresholds.get('memory', 85.0), report['alerts'])
                elif metric == 'disk':
                    report['metrics']['disk'] = self._check_disk(thresholds.get('disk', 90.0), report['alerts'])
                elif metric == 'network':
                    report['metrics']['network'] = self._check_network()
                elif metric == 'processes':
                    report['metrics']['processes'] = self._check_processes()
            
            # Set overall status
            if report['alerts']:
                report['status'] = 'warning' if any('critical' not in alert.get('level', '') for alert in report['alerts']) else 'critical'
            
            # Log results
            self.log(f"System status: {report['status']}")
            if report['alerts']:
                for alert in report['alerts']:
                    self.log(f"ALERT: {alert['message']} ({alert['level']})")
            
            # Save report if requested
            if save_report:
                report_path = self._save_report(report)
                report['report_path'] = report_path
            
            return report
            
        except Exception as e:
            self.log(f"Error during system monitoring: {str(e)}")
            raise
    
    def _check_cpu(self, threshold, alerts):
        """Check CPU usage"""
        cpu_percent = psutil.cpu_percent(interval=1)
        cpu_count = psutil.cpu_count()
        cpu_freq = psutil.cpu_freq()
        
        cpu_data = {
            'usage_percent': cpu_percent,
            'core_count': cpu_count,
            'frequency_mhz': cpu_freq.current if cpu_freq else None,
            'status': 'normal'
        }
        
        if cpu_percent > threshold:
            level = 'critical' if cpu_percent > threshold + 10 else 'warning'
            cpu_data['status'] = level
            alerts.append({
                'metric': 'cpu',
                'level': level,
                'message': f'High CPU usage: {cpu_percent:.1f}% (threshold: {threshold}%)',
                'value': cpu_percent,
                'threshold': threshold
            })
        
        self.log(f"CPU: {cpu_percent:.1f}% ({cpu_count} cores)")
        return cpu_data
    
    def _check_memory(self, threshold, alerts):
        """Check memory usage"""
        memory = psutil.virtual_memory()
        swap = psutil.swap_memory()
        
        memory_data = {
            'total_gb': round(memory.total / (1024**3), 2),
            'available_gb': round(memory.available / (1024**3), 2),
            'used_gb': round(memory.used / (1024**3), 2),
            'usage_percent': memory.percent,
            'swap_used_gb': round(swap.used / (1024**3), 2),
            'swap_percent': swap.percent,
            'status': 'normal'
        }
        
        if memory.percent > threshold:
            level = 'critical' if memory.percent > threshold + 5 else 'warning'
            memory_data['status'] = level
            alerts.append({
                'metric': 'memory',
                'level': level,
                'message': f'High memory usage: {memory.percent:.1f}% (threshold: {threshold}%)',
                'value': memory.percent,
                'threshold': threshold
            })
        
        self.log(f"Memory: {memory.percent:.1f}% ({memory_data['used_gb']}GB / {memory_data['total_gb']}GB)")
        return memory_data
    
    def _check_disk(self, threshold, alerts):
        """Check disk usage"""
        disk_data = {}
        
        # Check all disk partitions
        for partition in psutil.disk_partitions():
            try:
                usage = psutil.disk_usage(partition.mountpoint)
                
                partition_data = {
                    'total_gb': round(usage.total / (1024**3), 2),
                    'used_gb': round(usage.used / (1024**3), 2),
                    'free_gb': round(usage.free / (1024**3), 2),
                    'usage_percent': round((usage.used / usage.total) * 100, 1),
                    'filesystem': partition.fstype,
                    'status': 'normal'
                }
                
                if partition_data['usage_percent'] > threshold:
                    level = 'critical' if partition_data['usage_percent'] > threshold + 5 else 'warning'
                    partition_data['status'] = level
                    alerts.append({
                        'metric': 'disk',
                        'level': level,
                        'message': f'High disk usage on {partition.mountpoint}: {partition_data["usage_percent"]:.1f}% (threshold: {threshold}%)',
                        'value': partition_data['usage_percent'],
                        'threshold': threshold,
                        'partition': partition.mountpoint
                    })
                
                disk_data[partition.mountpoint] = partition_data
                self.log(f"Disk {partition.mountpoint}: {partition_data['usage_percent']:.1f}% ({partition_data['used_gb']}GB / {partition_data['total_gb']}GB)")
                
            except PermissionError:
                # Skip inaccessible partitions
                continue
        
        return disk_data
    
    def _check_network(self):
        """Check network statistics"""
        network_stats = psutil.net_io_counters()
        
        return {
            'bytes_sent': network_stats.bytes_sent,
            'bytes_received': network_stats.bytes_recv,
            'packets_sent': network_stats.packets_sent,
            'packets_received': network_stats.packets_recv,
            'errors_in': network_stats.errin,
            'errors_out': network_stats.errout,
            'drops_in': network_stats.dropin,
            'drops_out': network_stats.dropout
        }
    
    def _check_processes(self):
        """Check running processes"""
        processes = []
        
        # Get top 10 processes by CPU usage
        for proc in sorted(psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']), 
                          key=lambda x: x.info['cpu_percent'] or 0, reverse=True)[:10]:
            try:
                processes.append({
                    'pid': proc.info['pid'],
                    'name': proc.info['name'],
                    'cpu_percent': proc.info['cpu_percent'] or 0,
                    'memory_percent': round(proc.info['memory_percent'] or 0, 2)
                })
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        
        return {
            'total_processes': len(psutil.pids()),
            'top_cpu_processes': processes
        }
    
    def _save_report(self, report):
        """Save monitoring report to file"""
        reports_dir = os.path.join(os.path.dirname(__file__), 'reports')
        os.makedirs(reports_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"system_report_{timestamp}.json"
        report_path = os.path.join(reports_dir, filename)
        
        try:
            with open(report_path, 'w') as f:
                json.dump(report, f, indent=2)
            self.log(f"Report saved: {report_path}")
            return report_path
        except Exception as e:
            self.log(f"Warning: Could not save report: {e}")
            return None