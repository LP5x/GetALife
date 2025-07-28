#!/usr/bin/env python3
"""
Performance validation test suite for GetAlife Discord Bot
Tests async operation performance and validates no regressions after async fixes
"""

import asyncio
import time
import logging
import sys
import warnings
from typing import Dict, List, Any
import psutil
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging to capture warnings
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Capture warnings to detect "coroutine was never awaited" issues
warnings.filterwarnings('error', category=RuntimeWarning, message='.*coroutine.*never awaited.*')

class PerformanceValidator:
    """Validates bot performance after async fixes"""
    
    def __init__(self):
        self.test_results = {}
        self.warnings_detected = []
        self.errors_detected = []
        self.performance_benchmarks = {
            'database_get_user_data': 0.5,  # Max 500ms
            'database_update_user_data': 0.8,  # Max 800ms
            'command_execution': 2.0,  # Max 2 seconds
            'concurrent_operations': 5.0,  # Max 5 seconds for 20 concurrent ops
        }
    
    async def setup_test_environment(self):
        """Setup test environment"""
        logger.info("Setting up test environment...")
        
        try:
            # Initialize database connection
            from config.database import initialize_firebase, test_database_connection
            initialize_firebase()
            
            if not test_database_connection():
                raise Exception("Database connection test failed")
            
            # Initialize database manager
            from utils.database import get_db_manager
            self.db_manager = get_db_manager()
            
            # Initialize performance monitor
            from utils.performance_monitor import get_performance_monitor
            self.performance_monitor = get_performance_monitor()
            
            logger.info("Test environment setup completed")
            return True
            
        except Exception as e:
            logger.error(f"Failed to setup test environment: {e}")
            return False
    
    async def test_database_performance(self) -> Dict[str, Any]:
        """Test database operation performance"""
        logger.info("Testing database performance...")
        
        test_user_id = 999999999  # Test user ID
        results = {}
        
        try:
            # Test get_user_data performance
            start_time = time.time()
            for i in range(10):
                user_data = await self.db_manager.get_user_data(test_user_id)
                if not isinstance(user_data, dict):
                    raise Exception(f"get_user_data returned invalid type: {type(user_data)}")
            
            avg_get_time = (time.time() - start_time) / 10
            results['get_user_data_avg_time'] = avg_get_time
            results['get_user_data_passed'] = avg_get_time < self.performance_benchmarks['database_get_user_data']
            
            # Test update_user_data performance
            test_data = self.db_manager._create_default_user_data()
            test_data['test_field'] = 'performance_test'
            
            start_time = time.time()
            for i in range(10):
                success = await self.db_manager.update_user_data(test_user_id, test_data)
                if not success:
                    raise Exception("update_user_data returned False")
            
            avg_update_time = (time.time() - start_time) / 10
            results['update_user_data_avg_time'] = avg_update_time
            results['update_user_data_passed'] = avg_update_time < self.performance_benchmarks['database_update_user_data']
            
            # Test concurrent database operations
            async def concurrent_db_operation():
                await self.db_manager.get_user_data(test_user_id)
                await self.db_manager.update_user_data(test_user_id, test_data)
            
            start_time = time.time()
            tasks = [concurrent_db_operation() for _ in range(20)]
            await asyncio.gather(*tasks)
            concurrent_time = time.time() - start_time
            
            results['concurrent_operations_time'] = concurrent_time
            results['concurrent_operations_passed'] = concurrent_time < self.performance_benchmarks['concurrent_operations']
            
            logger.info(f"Database performance test completed: {results}")
            return results
            
        except Exception as e:
            logger.error(f"Database performance test failed: {e}")
            self.errors_detected.append(f"Database performance test: {e}")
            return {'error': str(e)}
    
    async def test_async_await_compliance(self) -> Dict[str, Any]:
        """Test that all async operations are properly awaited"""
        logger.info("Testing async/await compliance...")
        
        results = {
            'warnings_detected': 0,
            'compliance_passed': True,
            'tested_operations': []
        }
        
        # Capture warnings during test
        original_warning_handler = warnings.showwarning
        captured_warnings = []
        
        def warning_handler(message, category, filename, lineno, file=None, line=None):
            captured_warnings.append({
                'message': str(message),
                'category': category.__name__,
                'filename': filename,
                'lineno': lineno
            })
            original_warning_handler(message, category, filename, lineno, file, line)
        
        warnings.showwarning = warning_handler
        
        try:
            test_user_id = 888888888
            
            # Test database operations
            await self.db_manager.get_user_data(test_user_id)
            results['tested_operations'].append('get_user_data')
            
            test_data = self.db_manager._create_default_user_data()
            await self.db_manager.update_user_data(test_user_id, test_data)
            results['tested_operations'].append('update_user_data')
            
            await self.db_manager.get_all_users()
            results['tested_operations'].append('get_all_users')
            
            # Test concurrent operations
            tasks = []
            for i in range(5):
                tasks.append(self.db_manager.get_user_data(test_user_id + i))
            await asyncio.gather(*tasks)
            results['tested_operations'].append('concurrent_get_user_data')
            
            # Check for coroutine warnings
            coroutine_warnings = [w for w in captured_warnings if 'coroutine' in w['message'].lower() and 'never awaited' in w['message'].lower()]
            results['warnings_detected'] = len(coroutine_warnings)
            results['compliance_passed'] = len(coroutine_warnings) == 0
            
            if coroutine_warnings:
                logger.warning(f"Detected {len(coroutine_warnings)} coroutine warnings:")
                for warning in coroutine_warnings:
                    logger.warning(f"  {warning['message']} at {warning['filename']}:{warning['lineno']}")
                    self.warnings_detected.append(warning)
            
        except Exception as e:
            logger.error(f"Async/await compliance test failed: {e}")
            results['error'] = str(e)
            results['compliance_passed'] = False
        finally:
            warnings.showwarning = original_warning_handler
        
        logger.info(f"Async/await compliance test completed: {results}")
        return results
    
    async def test_command_simulation(self) -> Dict[str, Any]:
        """Simulate command execution to test performance"""
        logger.info("Testing command simulation performance...")
        
        results = {}
        
        try:
            # Simulate banking command
            start_time = time.time()
            test_user_id = 777777777
            
            # Simulate balance check (typical banking command flow)
            user_data = await self.db_manager.get_user_data(test_user_id)
            balance = user_data.get('wallet', 0)
            
            # Simulate transaction
            user_data['wallet'] = balance + 100
            await self.db_manager.update_user_data(test_user_id, user_data)
            
            command_time = time.time() - start_time
            results['simulated_command_time'] = command_time
            results['simulated_command_passed'] = command_time < self.performance_benchmarks['command_execution']
            
            # Test multiple concurrent command simulations
            async def simulate_command():
                user_data = await self.db_manager.get_user_data(test_user_id)
                user_data['wallet'] = user_data.get('wallet', 0) + 1
                await self.db_manager.update_user_data(test_user_id, user_data)
            
            start_time = time.time()
            tasks = [simulate_command() for _ in range(10)]
            await asyncio.gather(*tasks)
            concurrent_commands_time = time.time() - start_time
            
            results['concurrent_commands_time'] = concurrent_commands_time
            results['concurrent_commands_passed'] = concurrent_commands_time < 3.0  # 10 commands in 3 seconds
            
            logger.info(f"Command simulation test completed: {results}")
            return results
            
        except Exception as e:
            logger.error(f"Command simulation test failed: {e}")
            self.errors_detected.append(f"Command simulation test: {e}")
            return {'error': str(e)}
    
    async def test_memory_usage(self) -> Dict[str, Any]:
        """Test memory usage during operations"""
        logger.info("Testing memory usage...")
        
        results = {}
        
        try:
            process = psutil.Process()
            initial_memory = process.memory_info().rss / 1024 / 1024  # MB
            
            # Perform memory-intensive operations
            test_user_id = 666666666
            operations_data = []
            
            for i in range(100):
                user_data = await self.db_manager.get_user_data(test_user_id + i)
                operations_data.append(user_data)
                
                # Update some data
                user_data['test_iteration'] = i
                await self.db_manager.update_user_data(test_user_id + i, user_data)
            
            peak_memory = process.memory_info().rss / 1024 / 1024  # MB
            memory_increase = peak_memory - initial_memory
            
            # Clean up
            del operations_data
            
            final_memory = process.memory_info().rss / 1024 / 1024  # MB
            memory_cleanup = peak_memory - final_memory
            
            results['initial_memory_mb'] = initial_memory
            results['peak_memory_mb'] = peak_memory
            results['final_memory_mb'] = final_memory
            results['memory_increase_mb'] = memory_increase
            results['memory_cleanup_mb'] = memory_cleanup
            results['memory_test_passed'] = memory_increase < 50  # Less than 50MB increase
            
            logger.info(f"Memory usage test completed: {results}")
            return results
            
        except Exception as e:
            logger.error(f"Memory usage test failed: {e}")
            self.errors_detected.append(f"Memory usage test: {e}")
            return {'error': str(e)}
    
    async def run_comprehensive_validation(self) -> Dict[str, Any]:
        """Run comprehensive performance validation"""
        logger.info("Starting comprehensive performance validation...")
        
        if not await self.setup_test_environment():
            return {'error': 'Failed to setup test environment'}
        
        validation_results = {
            'timestamp': time.time(),
            'overall_passed': True,
            'tests': {}
        }
        
        # Run all tests
        test_functions = [
            ('database_performance', self.test_database_performance),
            ('async_await_compliance', self.test_async_await_compliance),
            ('command_simulation', self.test_command_simulation),
            ('memory_usage', self.test_memory_usage)
        ]
        
        for test_name, test_func in test_functions:
            try:
                logger.info(f"Running {test_name} test...")
                test_result = await test_func()
                validation_results['tests'][test_name] = test_result
                
                # Check if test passed
                if 'error' in test_result:
                    validation_results['overall_passed'] = False
                elif test_name == 'async_await_compliance':
                    if not test_result.get('compliance_passed', False):
                        validation_results['overall_passed'] = False
                else:
                    # Check if any performance benchmarks failed
                    passed_checks = [k for k, v in test_result.items() if k.endswith('_passed') and v]
                    failed_checks = [k for k, v in test_result.items() if k.endswith('_passed') and not v]
                    if failed_checks:
                        validation_results['overall_passed'] = False
                        logger.warning(f"Performance benchmarks failed in {test_name}: {failed_checks}")
                
            except Exception as e:
                logger.error(f"Test {test_name} crashed: {e}")
                validation_results['tests'][test_name] = {'error': str(e)}
                validation_results['overall_passed'] = False
        
        # Add summary information
        validation_results['warnings_detected'] = len(self.warnings_detected)
        validation_results['errors_detected'] = len(self.errors_detected)
        validation_results['performance_benchmarks'] = self.performance_benchmarks
        
        logger.info(f"Comprehensive validation completed. Overall passed: {validation_results['overall_passed']}")
        return validation_results
    
    def generate_validation_report(self, results: Dict[str, Any]) -> str:
        """Generate human-readable validation report"""
        report = []
        report.append("=" * 70)
        report.append("PERFORMANCE VALIDATION REPORT")
        report.append("=" * 70)
        
        # Overall status
        status = "✅ PASSED" if results['overall_passed'] else "❌ FAILED"
        report.append(f"\nOVERALL STATUS: {status}")
        report.append(f"Validation Time: {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(results['timestamp']))}")
        report.append(f"Warnings Detected: {results['warnings_detected']}")
        report.append(f"Errors Detected: {results['errors_detected']}")
        
        # Test results
        report.append(f"\n📊 TEST RESULTS:")
        report.append("-" * 50)
        
        for test_name, test_result in results['tests'].items():
            if 'error' in test_result:
                report.append(f"❌ {test_name.upper()}: ERROR - {test_result['error']}")
            else:
                # Determine test status
                if test_name == 'async_await_compliance':
                    status = "✅ PASSED" if test_result.get('compliance_passed', False) else "❌ FAILED"
                    report.append(f"{status} {test_name.upper()}:")
                    report.append(f"    Warnings: {test_result.get('warnings_detected', 0)}")
                    report.append(f"    Operations Tested: {len(test_result.get('tested_operations', []))}")
                else:
                    # Performance tests
                    passed_checks = [k for k, v in test_result.items() if k.endswith('_passed') and v]
                    failed_checks = [k for k, v in test_result.items() if k.endswith('_passed') and not v]
                    
                    if failed_checks:
                        report.append(f"❌ {test_name.upper()}: PERFORMANCE ISSUES")
                        for check in failed_checks:
                            metric_name = check.replace('_passed', '')
                            if metric_name in test_result:
                                report.append(f"    {metric_name}: {test_result[metric_name]:.3f}s (benchmark: {self.performance_benchmarks.get(metric_name, 'N/A')})")
                    else:
                        report.append(f"✅ {test_name.upper()}: PASSED")
                        # Show key metrics
                        for key, value in test_result.items():
                            if key.endswith('_time') or key.endswith('_mb'):
                                report.append(f"    {key}: {value:.3f}")
        
        # Performance benchmarks
        report.append(f"\n⚡ PERFORMANCE BENCHMARKS:")
        report.append("-" * 50)
        for benchmark, limit in results['performance_benchmarks'].items():
            report.append(f"  {benchmark}: < {limit}s")
        
        # Recommendations
        report.append(f"\n💡 RECOMMENDATIONS:")
        report.append("-" * 50)
        
        if results['overall_passed']:
            report.append("  • System performance is within acceptable parameters")
            report.append("  • All async operations are properly awaited")
            report.append("  • No performance regressions detected")
        else:
            if results['warnings_detected'] > 0:
                report.append("  • Fix coroutine warnings - ensure all async functions are properly awaited")
            if results['errors_detected'] > 0:
                report.append("  • Address detected errors to improve system stability")
            
            # Check specific performance issues
            for test_name, test_result in results['tests'].items():
                if 'error' not in test_result:
                    failed_checks = [k for k, v in test_result.items() if k.endswith('_passed') and not v]
                    for check in failed_checks:
                        metric_name = check.replace('_passed', '')
                        report.append(f"  • Optimize {metric_name} - currently exceeds benchmark")
        
        report.append("=" * 70)
        return "\n".join(report)

async def main():
    """Main function to run performance validation"""
    validator = PerformanceValidator()
    
    try:
        # Run comprehensive validation
        results = await validator.run_comprehensive_validation()
        
        # Generate and display report
        report = validator.generate_validation_report(results)
        print(report)
        
        # Save report to file
        with open('performance_validation_report.txt', 'w') as f:
            f.write(report)
        
        logger.info("Performance validation report saved to performance_validation_report.txt")
        
        # Exit with appropriate code
        exit_code = 0 if results['overall_passed'] else 1
        return exit_code
        
    except Exception as e:
        logger.error(f"Performance validation failed with exception: {e}")
        return 1

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)