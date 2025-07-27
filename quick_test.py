#!/usr/bin/env python3
"""
Quick test to check if main.py can start without errors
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

# Import main function
from main import setup_bot_with_features, create_bot

async def quick_test():
    """Quick test of bot setup"""
    try:
        print("Creating bot...")
        bot = create_bot()
        
        print("Setting up modules...")
        bot.feature_flags = {
            'ENABLE_CORE_COMMANDS': True,
            'ENABLE_FEATURE_MODULES': True,
            'ENABLE_CLAN_FEATURES': True,
            'ENABLE_DEBUG_MODE': False,
            'GRACEFUL_DEGRADATION': True,
        }
        
        success = await setup_bot_with_features(bot)
        
        if success:
            print("✅ Bot setup completed successfully!")
            print(f"   - Slash commands: {len(bot.tree.get_commands())}")
            print(f"   - Prefix commands: {len(list(bot.commands))}")
            return True
        else:
            print("❌ Bot setup failed")
            return False
            
    except Exception as e:
        print(f"❌ Error during setup: {e}")
        return False

if __name__ == "__main__":
    success = asyncio.run(quick_test())
    print("Test completed:", "PASSED" if success else "FAILED")