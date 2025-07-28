"""
Performance monitoring and optimization utilities for GetAlife Discord Bot
Monitors async operations, database performance, and command execution times
"""

import asyncio
import time
import logging
import statistics
from typing import Dict, List, Any, Optional, Callable
from functools import wraps
from collections import defaultdict, deque
import psutil
import threading
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class PerformanceMetrics:
    """Collects and analyzes performance metrics"""
    
    def __init__(self, max_samples: int = 1000):
        self.max_samples = max_samples
        self.command_times = defaultdict(lambda: deque(maxlen=max_samples))
        self.database_times = defaultdict(lambda: deque(maxlen=max_samples))
        self.async_operation_times = defaultdict(lambda: deque(maxlen=max_samples))
        self.error_counts = defaultdict(int)
        self.concurrent_operations = 0
        self.peak_concurrent_operations = 0
        self.start_time = time.time()
        self.total_commands_processed = 0
        self.total_database_operations = 0
        self.memory_usage_history = deque(maxlen=100)
        self.cpu_usage_history = deque(maxlen=100)
        self._lock = threading.Lock()
        
        # Start system monitoring
        self._start_system_monitoring()
    
    def _start_system_monitoring(self):
        """Start background system resource monitoring"""
        def monitor_system():
            while True:
                try:
                    # Get memory usage
                    memory_info = psutil.virtual_memory()
                    memory_percent = memory_info.percent
                    
                    # Get CPU usage
                    cpu_percent = psutil.cpu_percent(interval=1)
                    
                    with self._lock:
                        self.memory_usage_history.append({
                            'timestamp': time.time(),
                            'percent': memory_percent,
                            'used_mb': memory_info.used / (1024 * 1024)
                        })
                        
                        self.cpu_usage_history.append({
                            'timestamp': time.time(),
                            'percent': cpu_percent
                        })
                    
                    time.sleep(30)  # Monitor every 30 seconds
                except Exception as e:
                    logger.error(f"System monitoring error: {e}")
                    time.sleep(60)  # Wait longer on error
        
        monitor_thread = threading.Thread(target=monitor_system, daemon=True)
        monitor_thread.start()
    
    def record_command_time(self, command_name: str, execution_time: float):
        """Record command execution time"""
        with self._lock:
            self.command_times[command_name].append(execution_time)
            self.total_commands_processed += 1
    
    def record_database_time(self, operation: str, execution_time: float):
        """Record database operation time"""
        with self._lock:
            self.database_times[operation].append(execution_time)
            self.total_database_operations += 1
    
    def record_async_operation_time(self, operation: str, execution_time: float):
        """Record async operation time"""
        with self._lock:
            self.async_operation_times[operation].append(execution_time)
    
    def record_error(self, error_type: str):
        """Record error occurrence"""
        with self._lock:
            self.error_counts[error_type] += 1
    
    def start_concurrent_operation(self):
        """Mark start of concurrent operation"""
        with self._lock:
            self.concurrent_operations += 1
            if self.concurrent_operations > self.peak_concurrent_operations:
                self.peak_concurrent_operations = self.concurrent_operations
    
    def end_concurrent_operation(self):
        """Mark end of concurrent operation"""
        with self._lock:
            self.concurrent_operations = max(0, self.concurrent_operations - 1)
    
    def get_command_stats(self) -> Dict[str, Any]:
        """Get command performance statistics"""
        stats = {}
        with self._lock:
            for command, times in self.command_times.items():
                if times:
                    times_list = list(times)
                    stats[command] = {
                        'count': len(times_list),
                        'avg_time': statistics.mean(times_list),
                        'median_time': statistics.median(times_list),
                        'min_time': min(times_list),
                        'max_time': max(times_list),
                        'std_dev': statistics.stdev(times_list) if len(times_list) > 1 else 0
                    }
        return stats
    
    def get_database_stats(self) -> Dict[str, Any]:
        """Get database performance statistics"""
        stats = {}
        with self._lock:
            for operation, times in self.database_times.items():
                if times:
                    times_list = list(times)
                    stats[operation] = {
                        'count': len(times_list),
                        'avg_time': statistics.mean(times_list),
                        'median_time': statistics.median(times_list),
                        'min_time': min(times_list),
                        'max_time': max(times_list),
                        'std_dev': statistics.stdev(times_list) if len(times_list) > 1 else 0
                    }
        return stats
    
    def get_async_operation_stats(self) -> Dict[str, Any]:
        """Get async operation performance statistics"""
        stats = {}
        with self._lock:
            for operation, times in self.async_operation_times.items():
                if times:
                    times_list = list(times)
                    stats[operation] = {
                        'count': len(times_list),
                        'avg_time': statistics.mean(times_list),
                        'median_time': statistics.median(times_list),
                        'min_time': min(times_list),
                        'max_time': max(times_list),
                        'std_dev': statistics.stdev(times_list) if len(times_list) > 1 else 0
                    }
        return stats
    
    def get_system_stats(self) -> Dict[str, Any]:
        """Get system resource statistics"""
        with self._lock:
            uptime = time.time() - self.start_time
            
            # Calculate memory stats
            memory_stats = {}
            if self.memory_usage_history:
                recent_memory = [m['percent'] for m in list(self.memory_usage_history)[-10:]]
                memory_stats = {
                    'current_percent': recent_memory[-1] if recent_memory else 0,
                    'avg_percent': statistics.mean(recent_memory) if recent_memory else 0,
                    'peak_percent': max(m['percent'] for m in self.memory_usage_history),
                    'current_used_mb': self.memory_usage_history[-1]['used_mb'] if self.memory_usage_history else 0
                }
            
            # Calculate CPU stats
            cpu_stats = {}
            if self.cpu_usage_history:
                recent_cpu = [c['percent'] for c in list(self.cpu_usage_history)[-10:]]
                cpu_stats = {
                    'current_percent': recent_cpu[-1] if recent_cpu else 0,
                    'avg_percent': statistics.mean(recent_cpu) if recent_cpu else 0,
                    'peak_percent': max(c['percent'] for c in self.cpu_usage_history)
                }
            
            return {
                'uptime_seconds': uptime,
                'uptime_formatted': str(timedelta(seconds=int(uptime))),
                'total_commands_processed': self.total_commands_processed,
                'total_database_operations': self.total_database_operations,
                'commands_per_second': self.total_commands_processed / uptime if uptime > 0 else 0,
                'database_ops_per_second': self.total_database_operations / uptime if uptime > 0 else 0,
                'current_concurrent_operations': self.concurrent_operations,
                'peak_concurrent_operations': self.peak_concurrent_operations,
                'memory': memory_stats,
                'cpu': cpu_stats,
                'error_counts': dict(self.error_counts)
            }
    
    def get_performance_report(self) -> str:
        """Generate comprehensive performance report"""
        command_stats = self.get_command_stats()
        database_stats = self.get_database_stats()
        async_stats = self.get_async_operation_stats()
        system_stats = self.get_system_stats()
        
        report = []
        report.append("=" * 60)
        report.append("PERFORMANCE MONITORING REPORT")
        report.append("=" * 60)
        
        # System Overview
        report.append(f"\n📊 SYSTEM OVERVIEW:")
        report.append(f"  Uptime: {system_stats['uptime_formatted']}")
        report.append(f"  Commands Processed: {system_stats['total_commands_processed']}")
        report.append(f"  Database Operations: {system_stats['total_database_operations']}")
        report.append(f"  Commands/sec: {system_stats['commands_per_second']:.2f}")
        report.append(f"  DB Ops/sec: {system_stats['database_ops_per_second']:.2f}")
        report.append(f"  Current Concurrent Ops: {system_stats['current_concurrent_operations']}")
        report.append(f"  Peak Concurrent Ops: {system_stats['peak_concurrent_operations']}")
        
        # Resource Usage
        if system_stats['memory']:
            report.append(f"\n💾 MEMORY USAGE:")
            report.append(f"  Current: {system_stats['memory']['current_percent']:.1f}% ({system_stats['memory']['current_used_mb']:.1f} MB)")
            report.append(f"  Average: {system_stats['memory']['avg_percent']:.1f}%")
            report.append(f"  Peak: {system_stats['memory']['peak_percent']:.1f}%")
        
        if system_stats['cpu']:
            report.append(f"\n🔥 CPU USAGE:")
            report.append(f"  Current: {system_stats['cpu']['current_percent']:.1f}%")
            report.append(f"  Average: {system_stats['cpu']['avg_percent']:.1f}%")
            report.append(f"  Peak: {system_stats['cpu']['peak_percent']:.1f}%")
        
        # Command Performance
        if command_stats:
            report.append(f"\n⚡ COMMAND PERFORMANCE (Top 10 by usage):")
            sorted_commands = sorted(command_stats.items(), key=lambda x: x[1]['count'], reverse=True)[:10]
            for cmd, stats in sorted_commands:
                report.append(f"  {cmd}:")
                report.append(f"    Count: {stats['count']}, Avg: {stats['avg_time']:.3f}s, Max: {stats['max_time']:.3f}s")
        
        # Database Performance
        if database_stats:
            report.append(f"\n🗄️  DATABASE PERFORMANCE:")
            for op, stats in database_stats.items():
                report.append(f"  {op}:")
                report.append(f"    Count: {stats['count']}, Avg: {stats['avg_time']:.3f}s, Max: {stats['max_time']:.3f}s")
        
        # Async Operations
        if async_stats:
            report.append(f"\n🔄 ASYNC OPERATIONS:")
            for op, stats in async_stats.items():
                report.append(f"  {op}:")
                report.append(f"    Count: {stats['count']}, Avg: {stats['avg_time']:.3f}s, Max: {stats['max_time']:.3f}s")
        
        # Errors
        if system_stats['error_counts']:
            report.append(f"\n❌ ERROR SUMMARY:")
            for error_type, count in system_stats['error_counts'].items():
                report.append(f"  {error_type}: {count}")
        
        # Performance Recommendations
        report.append(f"\n💡 PERFORMANCE RECOMMENDATIONS:")
        recommendations = self._generate_recommendations(command_stats, database_stats, system_stats)
        for rec in recommendations:
            report.append(f"  • {rec}")
        
        report.append("=" * 60)
        return "\n".join(report)
    
    def _generate_recommendations(self, command_stats: Dict, database_stats: Dict, system_stats: Dict) -> List[str]:
        """Generate performance optimization recommendations"""
        recommendations = []
        
        # Check for slow commands
        slow_commands = []
        for cmd, stats in command_stats.items():
            if stats['avg_time'] > 2.0:  # Commands taking more than 2 seconds
                slow_commands.append((cmd, stats['avg_time']))
        
        if slow_commands:
            recommendations.append(f"Optimize slow commands: {', '.join([f'{cmd} ({time:.2f}s)' for cmd, time in slow_commands])}")
        
        # Check for slow database operations
        slow_db_ops = []
        for op, stats in database_stats.items():
            if stats['avg_time'] > 1.0:  # DB operations taking more than 1 second
                slow_db_ops.append((op, stats['avg_time']))
        
        if slow_db_ops:
            recommendations.append(f"Optimize slow database operations: {', '.join([f'{op} ({time:.2f}s)' for op, time in slow_db_ops])}")
        
        # Check memory usage
        if system_stats.get('memory', {}).get('avg_percent', 0) > 80:
            recommendations.append("High memory usage detected - consider implementing memory optimization")
        
        # Check CPU usage
        if system_stats.get('cpu', {}).get('avg_percent', 0) > 70:
            recommendations.append("High CPU usage detected - consider optimizing CPU-intensive operations")
        
        # Check concurrent operations
        if system_stats['peak_concurrent_operations'] > 50:
            recommendations.append("High concurrent operation count - consider implementing rate limiting")
        
        # Check error rates
        total_operations = system_stats['total_commands_processed'] + system_stats['total_database_operations']
        total_errors = sum(system_stats['error_counts'].values())
        if total_operations > 0 and (total_errors / total_operations) > 0.05:  # More than 5% error rate
            recommendations.append("High error rate detected - review error handling and system stability")
        
        if not recommendations:
            recommendations.append("System performance is within acceptable parameters")
        
        return recommendations

# Global performance monitor instance
performance_monitor = PerformanceMetrics()

def monitor_async_operation(operation_name: str):
    """Decorator to monitor async operation performance"""
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            start_time = time.time()
            performance_monitor.start_concurrent_operation()
            
            try:
                result = await func(*args, **kwargs)
                execution_time = time.time() - start_time
                performance_monitor.record_async_operation_time(operation_name, execution_time)
                return result
            except Exception as e:
                performance_monitor.record_error(f"async_{operation_name}_error")
                raise
            finally:
                performance_monitor.end_concurrent_operation()
        
        return wrapper
    return decorator

def monitor_database_operation(operation_name: str):
    """Decorator to monitor database operation performance"""
    def decorator(func: Callable):
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                result = await func(*args, **kwargs)
                execution_time = time.time() - start_time
                performance_monitor.record_database_time(operation_name, execution_time)
                return result
            except Exception as e:
                performance_monitor.record_error(f"database_{operation_name}_error")
                raise
        
        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                result = func(*args, **kwargs)
                execution_time = time.time() - start_time
                performance_monitor.record_database_time(operation_name, execution_time)
                return result
            except Exception as e:
                performance_monitor.record_error(f"database_{operation_name}_error")
                raise
        
        # Return appropriate wrapper based on function type
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper
    
    return decorator

def monitor_command_execution(command_name: str):
    """Decorator to monitor command execution performance"""
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            start_time = time.time()
            performance_monitor.start_concurrent_operation()
            
            try:
                result = await func(*args, **kwargs)
                execution_time = time.time() - start_time
                performance_monitor.record_command_time(command_name, execution_time)
                return result
            except Exception as e:
                performance_monitor.record_error(f"command_{command_name}_error")
                raise
            finally:
                performance_monitor.end_concurrent_operation()
        
        return wrapper
    return decorator

async def run_performance_test():
    """Run comprehensive performance test"""
    logger.info("Starting performance test...")
    
    # Test database operations
    from utils.database import get_db_manager
    db_manager = get_db_manager()
    
    test_results = {
        'database_operations': [],
        'concurrent_operations': [],
        'memory_usage': []
    }
    
    # Test individual database operations
    test_user_id = 999999999  # Test user ID
    
    # Test get_user_data performance
    start_time = time.time()
    for i in range(10):
        await db_manager.get_user_data(test_user_id)
    avg_get_time = (time.time() - start_time) / 10
    test_results['database_operations'].append(('get_user_data', avg_get_time))
    
    # Test update_user_data performance
    test_data = db_manager._create_default_user_data()
    start_time = time.time()
    for i in range(10):
        await db_manager.update_user_data(test_user_id, test_data)
    avg_update_time = (time.time() - start_time) / 10
    test_results['database_operations'].append(('update_user_data', avg_update_time))
    
    # Test concurrent operations
    async def concurrent_db_operation():
        await db_manager.get_user_data(test_user_id)
        await db_manager.update_user_data(test_user_id, test_data)
    
    start_time = time.time()
    tasks = [concurrent_db_operation() for _ in range(20)]
    await asyncio.gather(*tasks)
    concurrent_time = time.time() - start_time
    test_results['concurrent_operations'].append(('20_concurrent_db_ops', concurrent_time))
    
    # Memory usage test
    import psutil
    process = psutil.Process()
    memory_before = process.memory_info().rss / 1024 / 1024  # MB
    
    # Simulate heavy operations
    large_data = []
    for i in range(1000):
        large_data.append(await db_manager.get_user_data(test_user_id))
    
    memory_after = process.memory_info().rss / 1024 / 1024  # MB
    memory_increase = memory_after - memory_before
    test_results['memory_usage'].append(('1000_operations_memory_increase_mb', memory_increase))
    
    # Clean up
    del large_data
    
    logger.info("Performance test completed")
    return test_results

def get_performance_monitor():
    """Get global performance monitor instance"""
    return performance_monitor