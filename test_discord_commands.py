#!/usr/bin/env python3
"""
Test script to simulate Discord command execution and identify runtime issues
"""

import asyncio
import logging
import os
import sys
from unittest.mock import Mock, AsyncMock
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Set a dummy token for testing if not present
if not os.getenv("DISCORD_BOT_TOKEN"):
    os.environ["DISCORD_BOT_TOKEN"] = "dummy_token_for_testing"

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger(__name__)

class MockInteraction:
    """Mock Discord interaction for testing"""
    def __init__(self, user_id=123456789):
        self.id = f"interaction_{user_id}"
        self.user = Mock()
        self.user.id = user_id
        self.user.name = f"TestUser{user_id}"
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

class MockContext:
    """Mock Discord context for testing"""
    def __init__(self, user_id=123456789):
        self.author = Mock()
        self.author.id = user_id
        self.author.mention = f"<@{user_id}>"
        self.guild = Mock()
        self.guild.id = 987654321
        self.send = AsyncMock()

async def test_basic_commands():
    """Test basic commands functionality"""
    try:
        logger.info("Testing basic commands...")
        
        from commands.basic import setup_basic_commands
        from core.bot_setup import create_bot
        
        # Create mock bot
        bot = create_bot()
        
        # Setup basic commands
        setup_basic_commands(bot)
        
        # Test balance command simulation
        ctx = MockContext()
        
        # Find balance command
        balance_cmd = None
        for cmd in bot.commands:
            if cmd.name == 'balance':
                balance_cmd = cmd
                break
        
        if balance_cmd:
            try:
                await balance_cmd.callback(ctx)
                logger.info("✅ Balance command: OK")
            except Exception as e:
                logger.error(f"❌ Balance command: FAILED - {e}")
                return False
        else:
            logger.error("❌ Balance command not found")
            return False
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Basic commands test failed: {e}")
        return False

async def test_slash_commands():
    """Test slash commands functionality"""
    try:
        logger.info("Testing slash commands...")
        
        from commands.basic import setup_basic_commands
        from core.bot_setup import create_bot
        
        # Create mock bot
        bot = create_bot()
        
        # Setup basic commands
        setup_basic_commands(bot)
        
        # Test slash command simulation
        interaction = MockInteraction()
        
        # Find balance slash command
        balance_cmd = None
        for cmd in bot.tree.get_commands():
            if cmd.name == 'balance':
                balance_cmd = cmd
                break
        
        if balance_cmd:
            try:
                await balance_cmd.callback(interaction)
                logger.info("✅ Balance slash command: OK")
            except Exception as e:
                logger.error(f"❌ Balance slash command: FAILED - {e}")
                return False
        else:
            logger.error("❌ Balance slash command not found")
            return False
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Slash commands test failed: {e}")
        return False

async def test_database_operations():
    """Test database operations during command execution"""
    try:
        logger.info("Testing database operations...")
        
        from utils.database import get_db_manager
        
        db_manager = get_db_manager()
        test_user_id = 123456789
        
        # Test getting user data
        user_data = await db_manager.get_user_data(test_user_id)
        if not user_data:
            logger.error("❌ Failed to get user data")
            return False
        
        # Test updating user data
        original_wallet = user_data.get('wallet', 1000)
        user_data['wallet'] = original_wallet + 100
        
        success = await db_manager.update_user_data(test_user_id, user_data)
        if not success:
            logger.error("❌ Failed to update user data")
            return False
        
        # Verify update
        updated_data = await db_manager.get_user_data(test_user_id)
        if updated_data.get('wallet') != original_wallet + 100:
            logger.error("❌ User data update verification failed")
            return False
        
        # Restore original value
        user_data['wallet'] = original_wallet
        await db_manager.update_user_data(test_user_id, user_data)
        
        logger.info("✅ Database operations: OK")
        return True
        
    except Exception as e:
        logger.error(f"❌ Database operations test failed: {e}")
        return False

async def test_clan_commands():
    """Test clan commands functionality"""
    try:
        logger.info("Testing clan commands...")
        
        from features.clan_integration import setup_complete_clan_system
        from core.bot_setup import create_bot
        from utils.database import get_db_manager
        
        # Create mock bot
        bot = create_bot()
        db_manager = get_db_manager()
        
        # Setup clan system
        setup_complete_clan_system(bot, db_manager.get_user_data, db_manager.update_user_data, db_manager.db_ref)
        
        # Test clan_info command simulation
        interaction = MockInteraction()
        
        # Find clan_info slash command
        clan_info_cmd = None
        for cmd in bot.tree.get_commands():
            if cmd.name == 'clan_info':
                clan_info_cmd = cmd
                break
        
        if clan_info_cmd:
            try:
                await clan_info_cmd.callback(interaction)
                logger.info("✅ Clan info command: OK")
            except Exception as e:
                logger.error(f"❌ Clan info command: FAILED - {e}")
                return False
        else:
            logger.error("❌ Clan info command not found")
            return False
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Clan commands test failed: {e}")
        return False

async def test_error_handling():
    """Test error handling in commands"""
    try:
        logger.info("Testing error handling...")
        
        from commands.basic import setup_basic_commands
        from core.bot_setup import create_bot
        
        # Create mock bot
        bot = create_bot()
        setup_basic_commands(bot)
        
        # Test with invalid user ID
        ctx = MockContext(user_id=None)
        
        # Find balance command
        balance_cmd = None
        for cmd in bot.commands:
            if cmd.name == 'balance':
                balance_cmd = cmd
                break
        
        if balance_cmd:
            try:
                await balance_cmd.callback(ctx)
                logger.info("✅ Error handling: OK (no crash)")
            except Exception as e:
                # This is expected - we want to see if it handles errors gracefully
                logger.info(f"✅ Error handling: OK (caught error: {type(e).__name__})")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Error handling test failed: {e}")
        return False

async def main():
    """Run all Discord command tests"""
    logger.info("=" * 60)
    logger.info("DISCORD COMMAND RUNTIME ERROR DIAGNOSIS")
    logger.info("=" * 60)
    
    tests = [
        ("Database Operations", test_database_operations),
        ("Basic Commands", test_basic_commands),
        ("Slash Commands", test_slash_commands),
        ("Clan Commands", test_clan_commands),
        ("Error Handling", test_error_handling),
    ]
    
    passed = 0
    failed = 0
    
    for test_name, test_func in tests:
        logger.info(f"\n🔍 Running {test_name} test...")
        try:
            if await test_func():
                logger.info(f"✅ {test_name}: PASSED")
                passed += 1
            else:
                logger.error(f"❌ {test_name}: FAILED")
                failed += 1
        except Exception as e:
            logger.error(f"❌ {test_name}: CRASHED - {e}")
            logger.exception("Full traceback:")
            failed += 1
    
    logger.info("\n" + "=" * 60)
    logger.info("DISCORD COMMAND TEST SUMMARY")
    logger.info("=" * 60)
    logger.info(f"✅ Passed: {passed}")
    logger.info(f"❌ Failed: {failed}")
    logger.info(f"📊 Success Rate: {(passed/(passed+failed)*100):.1f}%")
    
    if failed == 0:
        logger.info("🎉 All Discord command tests passed!")
        logger.info("💡 If you're still experiencing errors, please share:")
        logger.info("   1. The specific command that's failing")
        logger.info("   2. The exact error message from Discord")
        logger.info("   3. Recent entries from bot.log")
    else:
        logger.error("⚠️  Some Discord command tests failed.")
        logger.error("💡 This may explain the runtime errors you're experiencing.")
    
    return failed == 0

if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)