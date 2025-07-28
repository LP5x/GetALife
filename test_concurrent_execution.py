#!/usr/bin/env python3
"""
Concurrent execution test for Discord bot commands
Tests multiple users executing commands simultaneously

Requirements tested:
- 3.3: WHEN multiple users interact simultaneously THEN the system SHALL handle concurrent operations properly
"""

import asyncio
import logging
import os
import sys
import time
import random
from unittest.mock import Mock, AsyncMock
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Set a dummy token for testing if not present
if not os.getenv("DISCORD_BOT_TOKEN"):
    os.environ["DISCORD_BOT_TOKEN"] = "dummy_token_for_testing"

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MockInteraction:
    """Mock Discord interaction for concurrent testing"""
    def __init__(self, user_id, command_name="test"):
        self.id = f"interaction_{user_id}_{command_name}_{int(time.time() * 1000)}"
        self.user = Mock()
        self.user.id = user_id
        self.user.name = f"User{user_id}"
        self.user.mention = f"<@{user_id}>"
        self.guild = Mock()
        self.guild.id = 987654321
        self.guild_id = 987654321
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

class ConcurrentExecutionTester:
    """Tests concurrent command execution"""
    
    def __init__(self):
        self.results = []
        self.bot = None
    
    async def setup_bot(self):
        """Setup bot with all commands"""
        try:
            from core.bot_setup import create_bot
            from commands.basic import setup_basic_commands
            from commands.banking import setup_banking_commands
            from commands.trading import setup_trading_commands
            from commands.games import setup_gaming_commands
            
            self.bot = create_bot()
            
            # Setup all command modules
            setup_basic_commands(self.bot)
            setup_banking_commands(self.bot)
            setup_trading_commands(self.bot)
            setup_gaming_commands(self.bot)
            
            logger.info(f"✅ Bot setup complete with {len(self.bot.tree.get_commands())} slash commands")
            return True
            
        except Exception as e:
            logger.error(f"❌ Bot setup failed: {e}")
            return False
    
    async def test_concurrent_balance_commands(self, num_users=20):
        """Test multiple users checking balance simultaneously"""
        logger.info(f"🔍 Testing {num_users} concurrent balance commands...")
        
        # Find balance command
        balance_cmd = None
        for cmd in self.bot.tree.get_commands():
            if cmd.name == 'balance':
                balance_cmd = cmd
                break
        
        if not balance_cmd:
            logger.error("❌ Balance command not found")
            return False
        
        # Create interactions for different users
        interactions = [MockInteraction(user_id=1000 + i, command_name="balance") for i in range(num_users)]
        
        # Execute concurrently
        start_time = time.time()
        tasks = [balance_cmd.callback(interaction) for interaction in interactions]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        end_time = time.time()
        
        # Analyze results
        successful = sum(1 for result in results if not isinstance(result, Exception))
        failed = len(results) - successful
        duration = end_time - start_time
        
        logger.info(f"✅ Balance concurrent test: {successful}/{num_users} successful in {duration:.3f}s")
        
        self.results.append({
            'test': 'concurrent_balance',
            'users': num_users,
            'successful': successful,
            'failed': failed,
            'duration': duration,
            'avg_time_per_user': duration / num_users
        })
        
        return failed == 0
    
    async def test_concurrent_mixed_commands(self, num_users=15):
        """Test mixed commands executing concurrently"""
        logger.info(f"🔍 Testing {num_users} concurrent mixed commands...")
        
        # Find various commands
        commands = {}
        for cmd in self.bot.tree.get_commands():
            if cmd.name in ['balance', 'dice', 'portfolio', 'deposit_bank']:
                commands[cmd.name] = cmd
        
        if len(commands) < 2:
            logger.error("❌ Not enough commands found for mixed test")
            return False
        
        # Create mixed tasks
        tasks = []
        command_names = list(commands.keys())
        
        for i in range(num_users):
            user_id = 2000 + i
            command_name = random.choice(command_names)
            interaction = MockInteraction(user_id=user_id, command_name=command_name)
            
            if command_name == 'dice':
                # Dice command needs amount parameter
                tasks.append(commands[command_name].callback(interaction, amount="100"))
            elif command_name == 'deposit_bank':
                # Deposit command needs amount parameter
                tasks.append(commands[command_name].callback(interaction, amount="500"))
            else:
                tasks.append(commands[command_name].callback(interaction))
        
        # Execute concurrently
        start_time = time.time()
        results = await asyncio.gather(*tasks, return_exceptions=True)
        end_time = time.time()
        
        # Analyze results
        successful = sum(1 for result in results if not isinstance(result, Exception))
        failed = len(results) - successful
        duration = end_time - start_time
        
        logger.info(f"✅ Mixed concurrent test: {successful}/{num_users} successful in {duration:.3f}s")
        
        self.results.append({
            'test': 'concurrent_mixed',
            'users': num_users,
            'successful': successful,
            'failed': failed,
            'duration': duration,
            'avg_time_per_user': duration / num_users
        })
        
        return failed == 0
    
    async def test_database_concurrent_access(self, num_operations=30):
        """Test concurrent database operations"""
        logger.info(f"🔍 Testing {num_operations} concurrent database operations...")
        
        try:
            from utils.database import get_db_manager
            db_manager = get_db_manager()
            
            # Create tasks that read and write to database
            async def db_operation(user_id):
                try:
                    # Read user data
                    user_data = await db_manager.get_user_data(user_id)
                    
                    # Modify data
                    user_data['concurrent_test_timestamp'] = time.time()
                    user_data['concurrent_test_id'] = user_id
                    
                    # Write back
                    success = await db_manager.update_user_data(user_id, user_data)
                    return success
                except Exception as e:
                    logger.error(f"Database operation failed for user {user_id}: {e}")
                    return False
            
            # Create concurrent database operations
            user_ids = [3000 + i for i in range(num_operations)]
            
            start_time = time.time()
            tasks = [db_operation(user_id) for user_id in user_ids]
            results = await asyncio.gather(*tasks, return_exceptions=True)
            end_time = time.time()
            
            # Analyze results
            successful = sum(1 for result in results if result is True)
            failed = len(results) - successful
            duration = end_time - start_time
            
            logger.info(f"✅ Database concurrent test: {successful}/{num_operations} successful in {duration:.3f}s")
            
            self.results.append({
                'test': 'concurrent_database',
                'operations': num_operations,
                'successful': successful,
                'failed': failed,
                'duration': duration,
                'avg_time_per_operation': duration / num_operations
            })
            
            return failed == 0
            
        except Exception as e:
            logger.error(f"❌ Database concurrent test failed: {e}")
            return False
    
    async def test_high_load_scenario(self, num_users=50):
        """Test high load scenario with many concurrent users"""
        logger.info(f"🔍 Testing high load scenario with {num_users} users...")
        
        # Find balance command
        balance_cmd = None
        for cmd in self.bot.tree.get_commands():
            if cmd.name == 'balance':
                balance_cmd = cmd
                break
        
        if not balance_cmd:
            logger.error("❌ Balance command not found")
            return False
        
        # Create many concurrent tasks
        interactions = [MockInteraction(user_id=4000 + i, command_name="balance") for i in range(num_users)]
        
        # Execute in batches to avoid overwhelming the system
        batch_size = 10
        all_results = []
        total_duration = 0
        
        for i in range(0, num_users, batch_size):
            batch = interactions[i:i + batch_size]
            
            start_time = time.time()
            tasks = [balance_cmd.callback(interaction) for interaction in batch]
            batch_results = await asyncio.gather(*tasks, return_exceptions=True)
            end_time = time.time()
            
            all_results.extend(batch_results)
            total_duration += (end_time - start_time)
            
            # Small delay between batches
            await asyncio.sleep(0.1)
        
        # Analyze results
        successful = sum(1 for result in all_results if not isinstance(result, Exception))
        failed = len(all_results) - successful
        
        logger.info(f"✅ High load test: {successful}/{num_users} successful in {total_duration:.3f}s")
        
        self.results.append({
            'test': 'high_load',
            'users': num_users,
            'successful': successful,
            'failed': failed,
            'duration': total_duration,
            'avg_time_per_user': total_duration / num_users
        })
        
        return failed == 0
    
    def print_results(self):
        """Print detailed test results"""
        logger.info("\n" + "=" * 60)
        logger.info("CONCURRENT EXECUTION TEST RESULTS")
        logger.info("=" * 60)
        
        total_tests = len(self.results)
        passed_tests = sum(1 for result in self.results if result['failed'] == 0)
        
        logger.info(f"📊 Tests run: {total_tests}")
        logger.info(f"✅ Tests passed: {passed_tests}")
        logger.info(f"❌ Tests failed: {total_tests - passed_tests}")
        
        logger.info("\n📋 Detailed Results:")
        for result in self.results:
            status = "✅ PASS" if result['failed'] == 0 else "❌ FAIL"
            logger.info(f"   {status} {result['test']}: {result['successful']}/{result.get('users', result.get('operations', 0))} successful")
            logger.info(f"      Duration: {result['duration']:.3f}s, Avg: {result.get('avg_time_per_user', result.get('avg_time_per_operation', 0)):.3f}s")
        
        # Performance analysis
        logger.info("\n📈 Performance Analysis:")
        for result in self.results:
            if result['duration'] > 5.0:
                logger.warning(f"   ⚠️ {result['test']} took {result['duration']:.3f}s (may be slow)")
            elif result['duration'] < 1.0:
                logger.info(f"   🚀 {result['test']} completed in {result['duration']:.3f}s (fast)")
        
        return passed_tests == total_tests

async def main():
    """Main test runner"""
    logger.info("🚀 Starting concurrent execution tests...")
    
    tester = ConcurrentExecutionTester()
    
    # Setup bot
    if not await tester.setup_bot():
        logger.error("❌ Failed to setup bot")
        return False
    
    # Run all concurrent tests
    tests = [
        ("Concurrent Balance Commands", lambda: tester.test_concurrent_balance_commands(20)),
        ("Concurrent Mixed Commands", lambda: tester.test_concurrent_mixed_commands(15)),
        ("Database Concurrent Access", lambda: tester.test_database_concurrent_access(30)),
        ("High Load Scenario", lambda: tester.test_high_load_scenario(50)),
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
    
    # Print detailed results
    success = tester.print_results()
    
    if success:
        logger.info("\n🎉 All concurrent execution tests passed!")
        logger.info("✅ Bot handles concurrent operations properly")
    else:
        logger.error("\n❌ Some concurrent execution tests failed!")
        logger.error("⚠️ Please review the issues above")
    
    return success

if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)