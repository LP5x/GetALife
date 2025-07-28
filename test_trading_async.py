#!/usr/bin/env python3
"""
Test script to verify trading commands work with async patterns
"""

import asyncio
import logging
import os
import sys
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

async def test_trading_async_patterns():
    """Test that trading commands use proper async patterns"""
    try:
        logger.info("Testing trading commands async patterns...")
        
        # Import trading module
        from commands.trading import setup_trading_commands
        from utils.database import get_db_manager
        
        # Test database manager
        db_manager = get_db_manager()
        
        # Test that we can get user data asynchronously
        test_user_id = 987654321
        user_data = await db_manager.get_user_data(test_user_id)
        
        if user_data:
            logger.info("✅ Async get_user_data: OK")
        else:
            logger.error("❌ Async get_user_data: FAILED")
            return False
        
        # Test that we can update user data asynchronously
        user_data['test_async'] = True
        success = await db_manager.update_user_data(test_user_id, user_data)
        
        if success:
            logger.info("✅ Async update_user_data: OK")
        else:
            logger.error("❌ Async update_user_data: FAILED")
            return False
        
        # Test that trading module imports without sync wrapper functions
        import commands.trading as trading_module
        
        # Check that sync wrapper functions are removed
        if hasattr(trading_module, 'get_user_data') and callable(getattr(trading_module, 'get_user_data')):
            logger.error("❌ Sync wrapper get_user_data still exists")
            return False
        
        if hasattr(trading_module, 'update_user_data') and callable(getattr(trading_module, 'update_user_data')):
            logger.error("❌ Sync wrapper update_user_data still exists")
            return False
        
        logger.info("✅ Sync wrapper functions removed: OK")
        
        # Test that create_portfolio_embed_and_view is async
        from commands.trading import create_portfolio_embed_and_view
        import inspect
        
        if inspect.iscoroutinefunction(create_portfolio_embed_and_view):
            logger.info("✅ create_portfolio_embed_and_view is async: OK")
        else:
            logger.error("❌ create_portfolio_embed_and_view is not async")
            return False
        
        # Test calling the async function
        embed, view = await create_portfolio_embed_and_view(test_user_id)
        if embed:
            logger.info("✅ create_portfolio_embed_and_view execution: OK")
        else:
            logger.error("❌ create_portfolio_embed_and_view execution: FAILED")
            return False
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Trading async patterns test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

async def main():
    """Run trading async tests"""
    logger.info("=" * 50)
    logger.info("TRADING COMMANDS ASYNC PATTERN TEST")
    logger.info("=" * 50)
    
    if await test_trading_async_patterns():
        logger.info("✅ All trading async pattern tests passed!")
        logger.info("🎉 Trading commands are properly using async/await patterns")
        return True
    else:
        logger.error("❌ Trading async pattern tests failed!")
        return False

if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)