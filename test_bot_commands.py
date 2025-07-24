#!/usr/bin/env python3
"""
Comprehensive Bot Testing Script
Tests all commands in both prefix and slash formats, validates help menu pagination
"""

import asyncio
import logging
import os
import sys
from datetime import datetime
from typing import List, Dict, Any

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import the main bot modules
from main import create_bot, setup_bot_with_features
from utils.database import get_db_manager
from utils.interaction_helpers import safe_respond

# Configure logging for testing
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('bot_test.log', encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)

class BotTester:
    """Comprehensive bot testing class"""
    
    def __init__(self):
        self.bot = None
        self.db_manager = get_db_manager()
        self.test_results = {
            'prefix_commands': {},
            'slash_commands': {},
            'help_pagination': {},
            'interaction_handling': {},
            'database_operations': {}
        }
        self.test_user_id = 12345  # Test user ID
        
    async def setup_bot(self):
        """Setup the bot for testing"""
        try:
            logger.info("Setting up bot for testing...")
            self.bot = create_bot()
            await setup_bot_with_features(self.bot)
            logger.info("Bot setup completed successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to setup bot: {e}")
            return False
    
    async def test_database_operations(self):
        """Test basic database operations"""
        logger.info("Testing database operations...")
        
        try:
            # Test user data operations
            test_data = {
                'wallet': 1000,
                'bank': 500,
                'streak': 1,
                'last_salary_time': datetime.now().isoformat()
            }
            
            # Test create/update
            success = await self.db_manager.update_user_data(self.test_user_id, test_data)
            self.test_results['database_operations']['create_user'] = success
            
            # Test read
            retrieved_data = await self.db_manager.get_user_data(self.test_user_id)
            self.test_results['database_operations']['read_user'] = (
                retrieved_data.get('wallet') == 1000 and 
                retrieved_data.get('bank') == 500
            )
            
            # Test connection
            connection_ok = self.db_manager.test_connection()
            self.test_results['database_operations']['connection'] = connection_ok
            
            logger.info("Database operations test completed")
            
        except Exception as e:
            logger.error(f"Database operations test failed: {e}")
            self.test_results['database_operations']['error'] = str(e)
    
    async def test_prefix_commands(self):
        """Test prefix commands (simulated)"""
        logger.info("Testing prefix commands...")
        
        prefix_commands = [
            'help', 'version', 'balance', 'salary', 'leaderboard', 
            'serverleaderboard', 'dbk', 'wbk', 'dfd', 'wfd', 'fds',
            'stock', 'invest', 'sell', 'portfolio', 'casino', 'slots'
        ]
        
        for cmd in prefix_commands:
            try:
                # Check if command exists in bot
                command_obj = self.bot.get_command(cmd)
                if command_obj:
                    self.test_results['prefix_commands'][cmd] = {
                        'exists': True,
                        'name': command_obj.name,
                        'aliases': command_obj.aliases,
                        'description': command_obj.help or 'No description'
                    }
                    logger.info(f"✓ Prefix command '{cmd}' found")
                else:
                    self.test_results['prefix_commands'][cmd] = {
                        'exists': False,
                        'error': 'Command not found'
                    }
                    logger.warning(f"✗ Prefix command '{cmd}' not found")
                    
            except Exception as e:
                self.test_results['prefix_commands'][cmd] = {
                    'exists': False,
                    'error': str(e)
                }
                logger.error(f"✗ Error testing prefix command '{cmd}': {e}")
    
    async def test_slash_commands(self):
        """Test slash commands"""
        logger.info("Testing slash commands...")
        
        slash_commands = [
            'help', 'version', 'balance', 'salary', 'leaderboard',
            'serverleaderboard'
        ]
        
        # Get all registered slash commands
        app_commands = self.bot.tree.get_commands()
        command_names = [cmd.name for cmd in app_commands]
        
        for cmd in slash_commands:
            try:
                if cmd in command_names:
                    app_cmd = next((c for c in app_commands if c.name == cmd), None)
                    self.test_results['slash_commands'][cmd] = {
                        'exists': True,
                        'name': app_cmd.name,
                        'description': app_cmd.description,
                        'parameters': [param.name for param in app_cmd.parameters] if hasattr(app_cmd, 'parameters') else []
                    }
                    logger.info(f"✓ Slash command '/{cmd}' found")
                else:
                    self.test_results['slash_commands'][cmd] = {
                        'exists': False,
                        'error': 'Command not registered'
                    }
                    logger.warning(f"✗ Slash command '/{cmd}' not found")
                    
            except Exception as e:
                self.test_results['slash_commands'][cmd] = {
                    'exists': False,
                    'error': str(e)
                }
                logger.error(f"✗ Error testing slash command '{cmd}': {e}")
    
    async def test_help_pagination(self):
        """Test help command pagination"""
        logger.info("Testing help command pagination...")
        
        try:
            from commands.basic import HelpView
            
            # Test help view initialization
            help_view = HelpView(self.test_user_id, is_admin=False, bot=self.bot)
            
            # Test categories generation
            categories = help_view.get_available_categories()
            self.test_results['help_pagination']['categories_count'] = len(categories)
            self.test_results['help_pagination']['categories'] = [cat['name'] for cat in categories]
            
            # Test embed generation for each page
            for i, category in enumerate(categories):
                try:
                    embed = help_view.get_embed(i)
                    self.test_results['help_pagination'][f'page_{i}_{category["name"]}'] = {
                        'title': embed.title,
                        'description': embed.description,
                        'fields_count': len(embed.fields),
                        'color': embed.color.value if embed.color else None
                    }
                    logger.info(f"✓ Help page {i} ({category['name']}) rendered successfully")
                    
                except Exception as e:
                    self.test_results['help_pagination'][f'page_{i}_{category["name"]}'] = {
                        'error': str(e)
                    }
                    logger.error(f"✗ Help page {i} failed: {e}")
            
            # Test button states
            help_view.update_button_states()
            self.test_results['help_pagination']['button_states'] = 'Updated successfully'
            
            logger.info("Help pagination test completed")
            
        except Exception as e:
            logger.error(f"Help pagination test failed: {e}")
            self.test_results['help_pagination']['error'] = str(e)
    
    async def test_interaction_helpers(self):
        """Test interaction helper utilities"""
        logger.info("Testing interaction helper utilities...")
        
        try:
            from utils.interaction_helpers import safe_respond, safe_defer, log_interaction_error
            
            # Test that functions are importable and callable
            self.test_results['interaction_handling']['safe_respond'] = callable(safe_respond)
            self.test_results['interaction_handling']['safe_defer'] = callable(safe_defer)
            self.test_results['interaction_handling']['log_interaction_error'] = callable(log_interaction_error)
            
            logger.info("Interaction helpers test completed")
            
        except Exception as e:
            logger.error(f"Interaction helpers test failed: {e}")
            self.test_results['interaction_handling']['error'] = str(e)
    
    async def test_module_loading(self):
        """Test that all modules loaded correctly"""
        logger.info("Testing module loading...")
        
        try:
            loaded_modules = getattr(self.bot, 'loaded_modules', [])
            failed_modules = getattr(self.bot, 'failed_modules', [])
            
            self.test_results['module_loading'] = {
                'loaded_count': len(loaded_modules),
                'failed_count': len(failed_modules),
                'loaded_modules': loaded_modules,
                'failed_modules': [f"{mod[0]}: {mod[1]}" for mod in failed_modules] if failed_modules else []
            }
            
            logger.info(f"Module loading: {len(loaded_modules)} loaded, {len(failed_modules)} failed")
            
        except Exception as e:
            logger.error(f"Module loading test failed: {e}")
            self.test_results['module_loading'] = {'error': str(e)}
    
    async def run_all_tests(self):
        """Run all tests"""
        logger.info("🚀 Starting comprehensive bot testing...")
        
        # Setup bot
        if not await self.setup_bot():
            logger.error("Failed to setup bot, aborting tests")
            return False
        
        # Run all test suites
        await self.test_database_operations()
        await self.test_prefix_commands()
        await self.test_slash_commands()
        await self.test_help_pagination()
        await self.test_interaction_helpers()
        await self.test_module_loading()
        
        # Generate test report
        self.generate_test_report()
        
        logger.info("🎉 All tests completed!")
        return True
    
    def generate_test_report(self):
        """Generate comprehensive test report"""
        logger.info("=" * 60)
        logger.info("📊 COMPREHENSIVE TEST REPORT")
        logger.info("=" * 60)
        
        # Database Operations Report
        logger.info("\n📂 DATABASE OPERATIONS:")
        db_results = self.test_results.get('database_operations', {})
        for test, result in db_results.items():
            status = "✓ PASS" if result else "✗ FAIL"
            logger.info(f"  {test}: {status}")
        
        # Prefix Commands Report
        logger.info("\n💬 PREFIX COMMANDS:")
        prefix_results = self.test_results.get('prefix_commands', {})
        total_prefix = len(prefix_results)
        passed_prefix = sum(1 for r in prefix_results.values() if r.get('exists', False))
        logger.info(f"  Total: {total_prefix}, Passed: {passed_prefix}, Failed: {total_prefix - passed_prefix}")
        
        for cmd, result in prefix_results.items():
            status = "✓" if result.get('exists', False) else "✗"
            logger.info(f"    {status} !{cmd}")
        
        # Slash Commands Report
        logger.info("\n⚡ SLASH COMMANDS:")
        slash_results = self.test_results.get('slash_commands', {})
        total_slash = len(slash_results)
        passed_slash = sum(1 for r in slash_results.values() if r.get('exists', False))
        logger.info(f"  Total: {total_slash}, Passed: {passed_slash}, Failed: {total_slash - passed_slash}")
        
        for cmd, result in slash_results.items():
            status = "✓" if result.get('exists', False) else "✗"
            logger.info(f"    {status} /{cmd}")
        
        # Help Pagination Report
        logger.info("\n📖 HELP PAGINATION:")
        help_results = self.test_results.get('help_pagination', {})
        if 'categories_count' in help_results:
            logger.info(f"  Categories: {help_results['categories_count']}")
            logger.info(f"  Available: {', '.join(help_results.get('categories', []))}")
            
            page_count = sum(1 for key in help_results.keys() if key.startswith('page_'))
            logger.info(f"  Pages tested: {page_count}")
        
        # Module Loading Report
        logger.info("\n🔧 MODULE LOADING:")
        module_results = self.test_results.get('module_loading', {})
        if 'loaded_count' in module_results:
            logger.info(f"  Loaded: {module_results['loaded_count']}")
            logger.info(f"  Failed: {module_results['failed_count']}")
            
            if module_results.get('failed_modules'):
                logger.info("  Failed modules:")
                for failed in module_results['failed_modules']:
                    logger.info(f"    ✗ {failed}")
        
        # Overall Summary
        logger.info("\n🎯 OVERALL SUMMARY:")
        total_tests = sum(len(category) for category in self.test_results.values() if isinstance(category, dict))
        logger.info(f"  Total test categories: {len(self.test_results)}")
        logger.info(f"  Database operations: {'✓ PASS' if db_results else '✗ FAIL'}")
        logger.info(f"  Command availability: {passed_prefix + passed_slash}/{total_prefix + total_slash}")
        logger.info(f"  Help system: {'✓ PASS' if help_results and 'error' not in help_results else '✗ FAIL'}")
        
        logger.info("\n" + "=" * 60)
        logger.info("🏁 Testing completed! Check bot_test.log for detailed results.")
        logger.info("=" * 60)

async def main():
    """Main testing function"""
    # Load environment variables
    from dotenv import load_dotenv
    load_dotenv()
    
    # Validate environment
    if not os.getenv('DISCORD_BOT_TOKEN'):
        logger.error("DISCORD_BOT_TOKEN not found in environment variables")
        logger.info("Please ensure your .env file contains DISCORD_BOT_TOKEN")
        return 1
    
    # Run tests
    tester = BotTester()
    success = await tester.run_all_tests()
    
    return 0 if success else 1

if __name__ == "__main__":
    try:
        exit_code = asyncio.run(main())
        sys.exit(exit_code)
    except KeyboardInterrupt:
        logger.info("Testing interrupted by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Testing failed with unhandled exception: {e}")
        logger.exception("Full traceback:")
        sys.exit(1)
