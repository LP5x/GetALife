"""
Performance monitoring system for GetAlife Discord Bot
"""

import time
import psutil
import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from collections import defaultdict, deque
from utils.helpers import AsyncCache

logger = logging.getLogger(__name__)

class PerformanceMonitor:
    """Monitor bot performance metrics"""
    
    def __init__(self, max_history: int = 1000):
        self.max_history = max_history
        self.command_metrics = defaultdict(lambda: {
            'count': 0,
            'total_time': 0,
            'avg_time': 0,
            'min_time': float('inf'),
            'max_time': 0,
            'recent_times': deque(maxlen=100),
            'errors': 0
        })
        self.system_metrics = {
            'cpu_usage': deque(maxlen=100),
            'memory_usage': deque(maxlen=100),
            'disk_usage': deque(maxlen=100)
        }
        self.cache_metrics = {
            'hits': 0,
            'misses': 0,
            'hit_rate': 0.0
        }
        self.start_time = time.time()
        self.last_cleanup = time.time()
        
    def record_command_execution(self, command_name: str, execution_time: float, error: bool = False):
        """Record command execution metrics"""
        metrics = self.command_metrics[command_name]
        metrics['count'] += 1
        
        if error:
            metrics['errors'] += 1
            return
            
        metrics['total_time'] += execution_time
        metrics['avg_time'] = metrics['total_time'] / metrics['count']
        metrics['min_time'] = min(metrics['min_time'], execution_time)
        metrics['max_time'] = max(metrics['max_time'], execution_time)
        metrics['recent_times'].append(execution_time)
        
        # Log slow commands
        if execution_time > 5.0:  # 5 seconds threshold
            logger.warning(f"Slow command detected: {command_name} took {execution_time:.2f}s")
    
    def record_cache_hit(self, hit: bool):
        """Record cache hit/miss statistics"""
        if hit:
            self.cache_metrics['hits'] += 1
        else:
            self.cache_metrics['misses'] += 1
        
        total = self.cache_metrics['hits'] + self.cache_metrics['misses']
        self.cache_metrics['hit_rate'] = self.cache_metrics['hits'] / total if total > 0 else 0.0
    
    def record_system_metrics(self):
        """Record system resource usage"""
        try:
            cpu_percent = psutil.cpu_percent(interval=1)
            memory_info = psutil.virtual_memory()
            disk_info = psutil.disk_usage('/')
            
            self.system_metrics['cpu_usage'].append(cpu_percent)
            self.system_metrics['memory_usage'].append(memory_info.percent)
            self.system_metrics['disk_usage'].append(disk_info.percent)
            
        except Exception as e:
            logger.error(f"Error recording system metrics: {e}")
    
    def get_command_stats(self, command_name: str = None) -> Dict[str, Any]:
        """Get command execution statistics"""
        if command_name:
            return dict(self.command_metrics.get(command_name, {}))
        
        # Return top 10 most used commands
        sorted_commands = sorted(
            self.command_metrics.items(),
            key=lambda x: x[1]['count'],
            reverse=True
        )[:10]
        
        return {cmd: dict(stats) for cmd, stats in sorted_commands}
    
    def get_system_stats(self) -> Dict[str, Any]:
        """Get system resource statistics"""
        stats = {}
        
        for metric, values in self.system_metrics.items():
            if values:
                stats[metric] = {
                    'current': values[-1],
                    'average': sum(values) / len(values),
                    'min': min(values),
                    'max': max(values)
                }
        
        return stats
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache performance statistics"""
        return dict(self.cache_metrics)
    
    def get_uptime(self) -> Dict[str, Any]:
        """Get bot uptime information"""
        uptime_seconds = time.time() - self.start_time
        uptime_delta = timedelta(seconds=uptime_seconds)
        
        return {
            'uptime_seconds': uptime_seconds,
            'uptime_formatted': str(uptime_delta),
            'start_time': datetime.fromtimestamp(self.start_time).isoformat()
        }
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Get comprehensive performance summary"""
        return {
            'uptime': self.get_uptime(),
            'commands': self.get_command_stats(),
            'system': self.get_system_stats(),
            'cache': self.get_cache_stats(),
            'total_commands': sum(cmd['count'] for cmd in self.command_metrics.values()),
            'total_errors': sum(cmd['errors'] for cmd in self.command_metrics.values())
        }
    
    def cleanup_old_data(self):
        """Clean up old performance data"""
        current_time = time.time()
        if current_time - self.last_cleanup > 3600:  # Cleanup every hour
            # Keep only recent data for commands with low usage
            for cmd_name, metrics in list(self.command_metrics.items()):
                if metrics['count'] < 10 and current_time - self.last_cleanup > 86400:
                    del self.command_metrics[cmd_name]
            
            self.last_cleanup = current_time
    
    def get_slow_commands(self, threshold: float = 2.0) -> List[Dict[str, Any]]:
        """Get commands that are performing slowly"""
        slow_commands = []
        
        for cmd_name, metrics in self.command_metrics.items():
            if metrics['avg_time'] > threshold:
                slow_commands.append({
                    'command': cmd_name,
                    'avg_time': metrics['avg_time'],
                    'max_time': metrics['max_time'],
                    'count': metrics['count']
                })
        
        return sorted(slow_commands, key=lambda x: x['avg_time'], reverse=True)
    
    def get_error_rate(self) -> Dict[str, Any]:
        """Get error rate statistics"""
        total_commands = sum(cmd['count'] for cmd in self.command_metrics.values())
        total_errors = sum(cmd['errors'] for cmd in self.command_metrics.values())
        
        error_rate = total_errors / total_commands if total_commands > 0 else 0.0
        
        # Get commands with highest error rates
        error_commands = []
        for cmd_name, metrics in self.command_metrics.items():
            if metrics['errors'] > 0:
                cmd_error_rate = metrics['errors'] / metrics['count']
                error_commands.append({
                    'command': cmd_name,
                    'error_rate': cmd_error_rate,
                    'errors': metrics['errors'],
                    'total_executions': metrics['count']
                })
        
        return {
            'overall_error_rate': error_rate,
            'total_errors': total_errors,
            'total_commands': total_commands,
            'error_commands': sorted(error_commands, key=lambda x: x['error_rate'], reverse=True)
        }

# Global performance monitor
performance_monitor = PerformanceMonitor()

def performance_tracked(func):
    """Decorator to track function performance"""
    import functools
    
    @functools.wraps(func)
    async def async_wrapper(*args, **kwargs):
        start_time = time.time()
        error = False
        
        try:
            result = await func(*args, **kwargs)
            return result
        except Exception as e:
            error = True
            raise
        finally:
            execution_time = time.time() - start_time
            performance_monitor.record_command_execution(func.__name__, execution_time, error)
    
    @functools.wraps(func)
    def sync_wrapper(*args, **kwargs):
        start_time = time.time()
        error = False
        
        try:
            result = func(*args, **kwargs)
            return result
        except Exception as e:
            error = True
            raise
        finally:
            execution_time = time.time() - start_time
            performance_monitor.record_command_execution(func.__name__, execution_time, error)
    
    return async_wrapper if asyncio.iscoroutinefunction(func) else sync_wrapper

async def start_performance_monitoring():
    """Start background performance monitoring"""
    while True:
        try:
            performance_monitor.record_system_metrics()
            performance_monitor.cleanup_old_data()
            await asyncio.sleep(60)  # Record every minute
        except Exception as e:
            logger.error(f"Error in performance monitoring: {e}")
            await asyncio.sleep(60)
