#!/usr/bin/env python3
"""
Test script to check if the bot can start without errors
"""

import asyncio
import logging
import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import core modules
from core.bot_setup import create_bot, setup_all_modules

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger(__name__)

# Feature flags
FEATURE_FLAGS = {
    'ENABLE_CORE_COMMANDS': True,
    'ENABLE_FEATURE_MODULES': True,
    'ENABLE_CLAN_FEATURES': True,
    'ENABLE_DEBUG_MODE': False,
    'GRACEFUL_DEGRADATION': True,
}

async def test_bot_setup():
    """Test bot setup without actually connecting to Discord"""
    try:
        logger.info("Testing bot creation...")
        bot = create_bot()
        bot.feature_flags = FEATURE_FLAGS
        
        logger.info("Testing module setup...")
        await setup_all_modules(bot)
        
        # Count commands
        slash_commands = len(bot.tree.get_commands())
        prefix_commands = len(list(bot.commands))
        
        logger.info(f"✅ Bot setup test completed successfully!")
        logger.info(f"   - Slash commands: {slash_commands}")
        logger.info(f"   - Prefix commands: {prefix_commands}")
        
        if hasattr(bot, 'loaded_modules') and hasattr(bot, 'failed_modules'):
            logger.info(f"   - Loaded modules: {len(bot.loaded_modules)}")
            logger.info(f"   - Failed modules: {len(bot.failed_modules)}")
            
            if bot.failed_modules:
                logger.warning("Failed modules:")
                for module, error in bot.failed_modules:
                    logger.warning(f"   ✗ {module}: {error}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Bot setup test failed: {e}")
        logger.exception("Full traceback:")
        return False

if __name__ == "__main__":
    success = asyncio.run(test_bot_setup())
    sys.exit(0 if success else 1)