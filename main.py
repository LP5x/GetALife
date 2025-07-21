#!/usr/bin/env python3 
"""
GetAlife Discord Bot v3.1
Main entry point for the modular bot structure

Owner: LP5x
Lead Developer: Itz-Affan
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

# Configure logging with more detailed format
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('bot.log', encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)

# Feature flags - can be controlled via environment variables
FEATURE_FLAGS = {
    'ENABLE_CORE_COMMANDS': os.getenv('ENABLE_CORE_COMMANDS', 'true').lower() == 'true',
    'ENABLE_FEATURE_MODULES': os.getenv('ENABLE_FEATURE_MODULES', 'true').lower() == 'true',
    'ENABLE_CLAN_FEATURES': os.getenv('ENABLE_CLAN_FEATURES', 'true').lower() == 'true',
    'ENABLE_DEBUG_MODE': os.getenv('ENABLE_DEBUG_MODE', 'false').lower() == 'true',
    'GRACEFUL_DEGRADATION': os.getenv('GRACEFUL_DEGRADATION', 'true').lower() == 'true',
}

def validate_environment():
    """Validate required environment variables and configuration"""
    required_vars = ['DISCORD_BOT_TOKEN']
    missing_vars = []
    
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        logger.error(f"Missing required environment variables: {', '.join(missing_vars)}")
        return False
    
    # Log feature flag status
    logger.info("Feature flags configuration:")
    for flag, enabled in FEATURE_FLAGS.items():
        status = "ENABLED" if enabled else "DISABLED"
        logger.info(f"  {flag}: {status}")
    
    return True

async def setup_bot_with_features(bot):
    """Setup bot with feature flag support"""
    try:
        # Pass feature flags to setup function
        bot.feature_flags = FEATURE_FLAGS
        
        # Setup all modules with feature flags
        await setup_all_modules(bot)
        
        # Log successful setup
        if hasattr(bot, 'loaded_modules') and hasattr(bot, 'failed_modules'):
            total_modules = len(bot.loaded_modules) + len(bot.failed_modules)
            success_rate = (len(bot.loaded_modules) / total_modules * 100) if total_modules > 0 else 0
            logger.info(f"Bot setup completed with {success_rate:.1f}% success rate")
            
            if bot.failed_modules and not FEATURE_FLAGS['GRACEFUL_DEGRADATION']:
                logger.error("Graceful degradation is disabled and some modules failed")
                raise RuntimeError("Module loading failed with graceful degradation disabled")
        
        return True
        
    except Exception as e:
        logger.error(f"Failed to setup bot modules: {e}")
        if FEATURE_FLAGS['GRACEFUL_DEGRADATION']:
            logger.warning("Continuing with graceful degradation...")
            return True
        else:
            raise

async def main():
    """Main function to initialize and run the bot"""
    logger.info("=" * 50)
    logger.info("GetAlife Discord Bot v3.1 Starting...")
    logger.info("=" * 50)
    
    try:
        # Validate environment
        if not validate_environment():
            logger.error("Environment validation failed")
            return 1
        
        # Enable debug logging if requested
        if FEATURE_FLAGS['ENABLE_DEBUG_MODE']:
            logging.getLogger().setLevel(logging.DEBUG)
            logger.debug("Debug mode enabled")
        
        # Create bot instance
        logger.info("Creating bot instance...")
        bot = create_bot()
        
        # Setup bot with features
        logger.info("Setting up bot modules...")
        setup_success = await setup_bot_with_features(bot)
        
        if not setup_success and not FEATURE_FLAGS['GRACEFUL_DEGRADATION']:
            logger.error("Bot setup failed and graceful degradation is disabled")
            return 1
        
        # Get token from environment
        token = os.getenv("DISCORD_BOT_TOKEN")
        
        # Add graceful shutdown handler
        async def shutdown_handler():
            logger.info("Shutting down bot gracefully...")
            if not bot.is_closed():
                await bot.close()
        
        # Register shutdown handler
        bot.shutdown_handler = shutdown_handler
        
        # Start the bot
        logger.info("Starting GetAlife Discord Bot...")
        logger.info("Bot is ready to connect to Discord!")
        await bot.start(token)
        
    except KeyboardInterrupt:
        logger.info("Bot shutdown requested by user (Ctrl+C)")
        return 0
    except Exception as e:
        logger.error(f"Critical error during bot startup: {e}")
        if FEATURE_FLAGS['ENABLE_DEBUG_MODE']:
            logger.exception("Full traceback:")
        return 1
    finally:
        logger.info("Bot shutdown complete")

def run_bot():
    """Entry point wrapper with proper error handling"""
    try:
        exit_code = asyncio.run(main())
        sys.exit(exit_code or 0)
    except KeyboardInterrupt:
        logger.info("Bot shutdown requested by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Bot crashed with unhandled exception: {e}")
        if FEATURE_FLAGS.get('ENABLE_DEBUG_MODE', False):
            logger.exception("Full traceback:")
        sys.exit(1)

if __name__ == "__main__":
    run_bot()