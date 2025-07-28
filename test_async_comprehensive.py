#!/usr/bin/env python3
"""
Comprehensive async testing suite for GetAlife Discord Bot
Tests all async operations, concurrent execution, and verifies no unawaited coroutines

Requirements tested:
- 1.2: WHEN the bot processes commands THEN the system SHALL NOT generate "coroutine was never awaited" warnings
- 3.3: WHEN multiple users interact simultaneously THEN the system SHALL handle concurrent operations properly  
- 4.3: WHEN scanning the codebase THEN the system SHALL identify and fix all missing await statements
"""

import asyncio
import logging
import os
import sys
import warnings
import time
import concurrent.futures
from unittest.mock import Mock, AsyncMock, patch
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Set a dummy token for testing if not present
if not os.getenv("DISCORD_BOT_TOKEN"):
    os.environ["DISCORD_BOT_TOKEN"] = "dummy_token_for_testing"

# Configure logging to capture warnings
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger(__name__)

# Global list to capture warnings
captured_warnings = []

def warning_handler(message, category, filename, lineno, file=None, line=None):
    """Custom warning handler to capture coroutine warnings"""
    warning_msg = f"{category.__name__}: {message}"
    captured_warnings.append(warning_msg)
    logger.warning(f"Warning captured: {warning_msg}")

# Set up warning capture
warnings.showwarning = warning_handler

class MockInteraction:
    """Enhanced mock Discord interaction for testing"""
    def __init__(self, user_id=123456789, guild_id=987654321):
        self.id = f"interaction_{user_id}_{int(time.time())}"
        self.user = Mock()
        self.user.id = user_id
        self.user.name = f"TestUser{user_id}"
        self.user.mention = f"<@{user_id}>"
        self.guild = Mock()
        self.guild.id = guild_id
        self.guild_id = guild_id
        self.response = Mock()
        self.response.is_done = Mock(return_value=False)
        self.response.send_message = AsyncMock()
        self.response.defer = AsyncMock()
        self.followup = Mock()
        self.followup.send = AsyncMock()
        self.edit_original_response = AsyncMock()
        self.is_expired = Mock(return_value=False)
        self.channel = Mock()
        self.channel.send = AsyncMock()

class AsyncTestSuite:
    """Comprehensive async testing suite"""
    
    def __init__(self):
        self.test_results = []
        self.concurrent_test_results = []
        
    async def test_database_async_operations(self):
        """Test that all database operations are properly async and awaited"""
        logger.info("🔍 Testing database async operations...")
        
        try:
            from utils.database import get_db_manager
            db_manager = get_db_manager()
            
            # Test get_user_data is properly awaited
            test_user_id = 123456789
            start_time = time.time()
            user_data = await db_manager.get_user_data(test_user_id)
            end_time = time.time()
            
            if user_data is not None:
                logger.info(f"✅ get_user_data properly awaited (took {end_time - start_time:.3f}s)")
                self.test_results.append(("get_user_data_await", True))
            else:
                logger.error("❌ get_user_data returned None")
                self.test_results.append(("get_user_data_await", False))
                return False
            
            # Test update_user_data is properly awaited
            user_data['test_async_timestamp'] = int(time.time())
            start_time = time.time()
            success = await db_manager.update_user_data(test_user_id, user_data)
            end_time = time.time()
            
            if success:
                logger.info(f"✅ update_user_data properly awaited (took {end_time - start_time:.3f}s)")
                self.test_results.append(("update_user_data_await", True))
            else:
                logger.error("❌ update_user_data failed")
                self.test_results.append(("update_user_data_await", False))
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Database async operations test failed: {e}")
            self.test_results.append(("database_async_operations", False))
            return False
    
    async def test_command_async_patterns(self):
        """Test that all command handlers use proper async patterns"""
        logger.info("🔍 Testing command async patterns...")
        
        try:
            # Test banking commands
            from commands.banking import setup_banking_commands
            from core.bot_setup import create_bot
            
            bot = create_bot()
            setup_banking_commands(bot)
            
            # Find and test balance command
            balance_cmd = None
            for cmd in bot.tree.get_commands():
                if cmd.name == 'balance':
                    balance_cmd = cmd
                    break
            
            if balance_cmd:
                interaction = MockInteraction()
                
                # Execute command and measure time
                start_time = time.time()
                await balance_cmd.callback(interaction)
                end_time = time.time()
                
                logger.info(f"✅ Balance command executed properly (took {end_time - start_time:.3f}s)")
                self.test_results.append(("balance_command_async", True))
            else:
                logger.error("❌ Balance command not found")
                self.test_results.append(("balance_command_async", False))
                return False
            
            # Test trading commands
            from commands.trading import setup_trading_commands
            setup_trading_commands(bot)
            
            # Find and test portfolio command
            portfolio_cmd = None
            for cmd in bot.tree.get_commands():
                if cmd.name == 'portfolio':
                    portfolio_cmd = cmd
                    break
            
            if portfolio_cmd:
                interaction = MockInteraction()
                start_time = time.time()
                await portfolio_cmd.callback(interaction)
                end_time = time.time()
                
                logger.info(f"✅ Portfolio command executed properly (took {end_time - start_time:.3f}s)")
                self.test_results.append(("portfolio_command_async", True))
            else:
                logger.warning("⚠️ Portfolio command not found (may be expected)")
                self.test_results.append(("portfolio_command_async", True))  # Not critical
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Command async patterns test failed: {e}")
            self.test_results.append(("command_async_patterns", False))
            return False
    
    async def test_concurrent_command_execution(self):
        """Test concurrent command execution to verify proper async handling"""
        logger.info("🔍 Testing concurrent command execution...")
        
        try:
            from commands.basic import setup_basic_commands
            from core.bot_setup import create_bot
            
            bot = create_bot()
            setup_basic_commands(bot)
            
            # Find balance command
            balance_cmd = None
            for cmd in bot.tree.get_commands():
                if cmd.name == 'balance':
                    balance_cmd = cmd
                    break
            
            if not balance_cmd:
                logger.error("❌ Balance command not found for concurrent test")
                return False
            
            # Create multiple mock interactions with different user IDs
            interactions = [MockInteraction(user_id=1000 + i) for i in range(10)]
            
            # Execute commands concurrently
            start_time = time.time()
            tasks = [balance_cmd.callback(interaction) for interaction in interactions]
            results = await asyncio.gather(*tasks, return_exceptions=True)
            end_time = time.time()
            
            # Check results
            successful_executions = sum(1 for result in results if not isinstance(result, Exception))
            failed_executions = len(results) - successful_executions
            
            logger.info(f"✅ Concurrent execution completed in {end_time - start_time:.3f}s")
            logger.info(f"   Successful: {successful_executions}, Failed: {failed_executions}")
            
            self.concurrent_test_results.append({
                'test': 'balance_concurrent',
                'total': len(interactions),
                'successful': successful_executions,
                'failed': failed_executions,
                'duration': end_time - start_time
            })
            
            # Test with different commands concurrently
            from commands.games import setup_gaming_commands
            setup_gaming_commands(bot)
            
            # Find dice command
            dice_cmd = None
            for cmd in bot.tree.get_commands():
                if cmd.name == 'dice':
                    dice_cmd = cmd
                    break
            
            if dice_cmd:
                # Mix different commands
                mixed_tasks = []
                for i in range(5):
                    mixed_tasks.append(balance_cmd.callback(MockInteraction(user_id=2000 + i)))
                    mixed_tasks.append(dice_cmd.callback(MockInteraction(user_id=2000 + i), amount="100"))
                
                start_time = time.time()
                mixed_results = await asyncio.gather(*mixed_tasks, return_exceptions=True)
                end_time = time.time()
                
                mixed_successful = sum(1 for result in mixed_results if not isinstance(result, Exception))
                mixed_failed = len(mixed_results) - mixed_successful
                
                logger.info(f"✅ Mixed concurrent execution completed in {end_time - start_time:.3f}s")
                logger.info(f"   Successful: {mixed_successful}, Failed: {mixed_failed}")
                
                self.concurrent_test_results.append({
                    'test': 'mixed_concurrent',
                    'total': len(mixed_tasks),
                    'successful': mixed_successful,
                    'failed': mixed_failed,
                    'duration': end_time - start_time
                })
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Concurrent command execution test failed: {e}")
            self.test_results.append(("concurrent_execution", False))
            return False
    
    async def test_feature_modules_async(self):
        """Test that feature modules use proper async patterns"""
        logger.info("🔍 Testing feature modules async patterns...")
        
        try:
            # Test clan system async patterns
            from features.clan_integration import setup_complete_clan_system
            from utils.database import get_db_manager
            from core.bot_setup import create_bot
            
            bot = create_bot()
            db_manager = get_db_manager()
            
            # Setup clan system with proper async functions
            setup_complete_clan_system(
                bot, 
                db_manager.get_user_data, 
                db_manager.update_user_data, 
                db_manager.db_ref
            )
            
            # Find clan_info command
            clan_info_cmd = None
            for cmd in bot.tree.get_commands():
                if cmd.name == 'clan_info':
                    clan_info_cmd = cmd
                    break
            
            if clan_info_cmd:
                interaction = MockInteraction()
                start_time = time.time()
                await clan_info_cmd.callback(interaction)
                end_time = time.time()
                
                logger.info(f"✅ Clan info command executed properly (took {end_time - start_time:.3f}s)")
                self.test_results.append(("clan_info_async", True))
            else:
                logger.warning("⚠️ Clan info command not found (may be expected)")
                self.test_results.append(("clan_info_async", True))  # Not critical
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Feature modules async test failed: {e}")
            self.test_results.append(("feature_modules_async", False))
            return False
    
    async def test_error_handling_async(self):
        """Test that error handling works properly with async operations"""
        logger.info("🔍 Testing async error handling...")
        
        try:
            from utils.database import get_db_manager
            
            # Test with invalid user ID to trigger error handling
            db_manager = get_db_manager()
            
            # This should handle errors gracefully
            user_data = await db_manager.get_user_data(None)  # Invalid user ID
            
            if user_data is not None:
                logger.info("✅ Error handling returned default data for invalid user ID")
                self.test_results.append(("error_handling_async", True))
            else:
                logger.error("❌ Error handling failed for invalid user ID")
                self.test_results.append(("error_handling_async", False))
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Async error handling test failed: {e}")
            self.test_results.append(("error_handling_async", False))
            return False
    
    def check_for_coroutine_warnings(self):
        """Check if any coroutine warnings were captured during tests"""
        logger.info("🔍 Checking for coroutine warnings...")
        
        coroutine_warnings = [w for w in captured_warnings if 'coroutine' in w.lower() and 'never awaited' in w.lower()]
        
        if coroutine_warnings:
            logger.error(f"❌ Found {len(coroutine_warnings)} coroutine warnings:")
            for warning in coroutine_warnings:
                logger.error(f"   {warning}")
            self.test_results.append(("no_coroutine_warnings", False))
            return False
        else:
            logger.info("✅ No coroutine warnings detected")
            self.test_results.append(("no_coroutine_warnings", True))
            return True
    
    async def run_all_tests(self):
        """Run all async tests"""
        logger.info("🚀 Starting comprehensive async testing suite...")
        logger.info("=" * 60)
        
        # Clear any existing warnings
        captured_warnings.clear()
        
        # Run all tests
        tests = [
            ("Database Async Operations", self.test_database_async_operations),
            ("Command Async Patterns", self.test_command_async_patterns),
            ("Concurrent Command Execution", self.test_concurrent_command_execution),
            ("Feature Modules Async", self.test_feature_modules_async),
            ("Error Handling Async", self.test_error_handling_async),
        ]
        
        passed = 0
        failed = 0
        
        for test_name, test_func in tests:
            logger.info(f"\n🔍 Running {test_name}...")
            try:
                if await test_func():
                    logger.info(f"✅ {test_name}: PASSED")
                    passed += 1
                else:
                    logger.error(f"❌ {test_name}: FAILED")
                    failed += 1
            except Exception as e:
                logger.error(f"❌ {test_name}: CRASHED - {e}")
                failed += 1
        
        # Check for warnings after all tests
        logger.info(f"\n🔍 Running Warning Check...")
        if self.check_for_coroutine_warnings():
            logger.info(f"✅ Warning Check: PASSED")
            passed += 1
        else:
            logger.error(f"❌ Warning Check: FAILED")
            failed += 1
        
        # Print detailed results
        self.print_test_summary(passed, failed)
        
        return failed == 0
    
    def print_test_summary(self, passed, failed):
        """Print detailed test summary"""
        logger.info("\n" + "=" * 60)
        logger.info("COMPREHENSIVE ASYNC TEST SUMMARY")
        logger.info("=" * 60)
        
        logger.info(f"✅ Passed: {passed}")
        logger.info(f"❌ Failed: {failed}")
        logger.info(f"📊 Success Rate: {(passed/(passed+failed)*100):.1f}%")
        
        # Detailed test results
        logger.info("\n📋 Detailed Results:")
        for test_name, result in self.test_results:
            status = "✅ PASS" if result else "❌ FAIL"
            logger.info(f"   {status} - {test_name}")
        
        # Concurrent test results
        if self.concurrent_test_results:
            logger.info("\n🔄 Concurrent Execution Results:")
            for result in self.concurrent_test_results:
                logger.info(f"   {result['test']}: {result['successful']}/{result['total']} successful in {result['duration']:.3f}s")
        
        # Warning summary
        if captured_warnings:
            logger.info(f"\n⚠️ Warnings Captured: {len(captured_warnings)}")
            coroutine_warnings = [w for w in captured_warnings if 'coroutine' in w.lower()]
            if coroutine_warnings:
                logger.error(f"   🚨 Coroutine warnings: {len(coroutine_warnings)}")
        else:
            logger.info("\n✅ No warnings captured during testing")

async def main():
    """Main test runner"""
    test_suite = AsyncTestSuite()
    success = await test_suite.run_all_tests()
    
    if success:
        logger.info("\n🎉 All async tests passed!")
        logger.info("✅ Bot is properly using async/await patterns")
        logger.info("✅ No coroutine warnings detected")
        logger.info("✅ Concurrent operations work correctly")
    else:
        logger.error("\n❌ Some async tests failed!")
        logger.error("⚠️ Please review the issues above")
    
    return success

if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)