#!/usr/bin/env python3
"""
Test script to identify which commands are failing and why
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

async def test_database_functions():
    """Test database functions"""
    try:
        logger.info("Testing database functions...")
        
        # Test database manager
        from utils.database import get_db_manager
        db_manager = get_db_manager()
        
        # Test connection
        if db_manager.test_connection():
            logger.info("✅ Database connection: OK")
        else:
            logger.error("❌ Database connection: FAILED")
            return False
        
        # Test user data operations
        test_user_id = 123456789
        
        # Test get_user_data
        user_data = await db_manager.get_user_data(test_user_id)
        if user_data:
            logger.info("✅ get_user_data: OK")
        else:
            logger.error("❌ get_user_data: FAILED")
            return False
        
        # Test update_user_data
        user_data['test_field'] = 'test_value'
        success = await db_manager.update_user_data(test_user_id, user_data)
        if success:
            logger.info("✅ update_user_data: OK")
        else:
            logger.error("❌ update_user_data: FAILED")
            return False
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Database test failed: {e}")
        return False

async def test_helper_functions():
    """Test helper functions"""
    try:
        logger.info("Testing helper functions...")
        
        from utils.helpers import parse_amount, format_currency, validate_amount
        
        # Test parse_amount
        test_cases = [
            ("1000", 1000),
            ("5k", 5000),
            ("2.5m", 2500000),
            ("1b", 1000000000)
        ]
        
        for input_val, expected in test_cases:
            result = parse_amount(input_val)
            if abs(result - expected) < 0.01:
                logger.info(f"✅ parse_amount('{input_val}'): OK")
            else:
                logger.error(f"❌ parse_amount('{input_val}'): Expected {expected}, got {result}")
                return False
        
        # Test format_currency
        formatted = format_currency(1234.56)
        if formatted == "$1,234.56":
            logger.info("✅ format_currency: OK")
        else:
            logger.error(f"❌ format_currency: Expected '$1,234.56', got '{formatted}'")
            return False
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Helper functions test failed: {e}")
        return False

async def test_command_imports():
    """Test if all command modules can be imported"""
    try:
        logger.info("Testing command module imports...")
        
        modules_to_test = [
            'commands.basic',
            'commands.banking', 
            'commands.games',
            'commands.trading',
            'features.nft_system',
            'features.enhanced_games',
            'features.premium_economy',
            'features.community_features',
            'features.advanced_trading',
            'features.stock_news',
            'features.clan_integration'
        ]
        
        for module_name in modules_to_test:
            try:
                __import__(module_name)
                logger.info(f"✅ Import {module_name}: OK")
            except Exception as e:
                logger.error(f"❌ Import {module_name}: FAILED - {e}")
                return False
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Command imports test failed: {e}")
        return False

async def test_config_files():
    """Test if all config files are accessible"""
    try:
        logger.info("Testing config files...")
        
        # Test settings
        try:
            from config.settings import COMMAND_PREFIX, DISCORD_INTENTS, COLORS
            logger.info("✅ Config settings: OK")
        except Exception as e:
            logger.error(f"❌ Config settings: FAILED - {e}")
            return False
        
        # Test database config
        try:
            from config.database import initialize_firebase, get_database
            logger.info("✅ Database config: OK")
        except Exception as e:
            logger.error(f"❌ Database config: FAILED - {e}")
            return False
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Config files test failed: {e}")
        return False

async def main():
    """Run all tests"""
    logger.info("=" * 50)
    logger.info("COMMAND RUNTIME ERROR DIAGNOSIS")
    logger.info("=" * 50)
    
    tests = [
        ("Config Files", test_config_files),
        ("Helper Functions", test_helper_functions),
        ("Command Imports", test_command_imports),
        ("Database Functions", test_database_functions),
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
            failed += 1
    
    logger.info("\n" + "=" * 50)
    logger.info("TEST SUMMARY")
    logger.info("=" * 50)
    logger.info(f"✅ Passed: {passed}")
    logger.info(f"❌ Failed: {failed}")
    logger.info(f"📊 Success Rate: {(passed/(passed+failed)*100):.1f}%")
    
    if failed == 0:
        logger.info("🎉 All tests passed! Commands should work properly.")
    else:
        logger.error("⚠️  Some tests failed. This may explain command runtime errors.")
    
    return failed == 0

if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)