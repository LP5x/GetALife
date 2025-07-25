#!/usr/bin/env python3
"""
Debug script to analyze registered commands and identify missing slash commands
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

# Configure minimal logging
logging.basicConfig(level=logging.WARNING)
logger = logging.getLogger(__name__)

# Feature flags - same as main.py
FEATURE_FLAGS = {
    'ENABLE_CORE_COMMANDS': os.getenv('ENABLE_CORE_COMMANDS', 'true').lower() == 'true',
    'ENABLE_FEATURE_MODULES': os.getenv('ENABLE_FEATURE_MODULES', 'true').lower() == 'true',
    'ENABLE_CLAN_FEATURES': os.getenv('ENABLE_CLAN_FEATURES', 'true').lower() == 'true',
    'ENABLE_DEBUG_MODE': os.getenv('ENABLE_DEBUG_MODE', 'false').lower() == 'true',
    'GRACEFUL_DEGRADATION': os.getenv('GRACEFUL_DEGRADATION', 'true').lower() == 'true',
}

async def analyze_commands():
    """Analyze registered commands to identify discrepancies"""
    try:
        # Create bot instance
        bot = create_bot()
        bot.feature_flags = FEATURE_FLAGS
        
        # Setup all modules
        await setup_all_modules(bot)
        
        # Get command counts
        prefix_commands = list(bot.commands)
        slash_commands = list(bot.tree.get_commands())
        
        print("=" * 60)
        print("COMMAND ANALYSIS REPORT")
        print("=" * 60)
        
        print(f"Total Prefix Commands: {len(prefix_commands)}")
        print(f"Total Slash Commands: {len(slash_commands)}")
        print()
        
        # Analyze prefix commands
        print("PREFIX COMMANDS:")
        print("-" * 40)
        prefix_names = set()
        for cmd in prefix_commands:
            print(f"  {cmd.name} (module: {cmd.cog.qualified_name if cmd.cog else 'None'})")
            prefix_names.add(cmd.name)
            # Also add aliases
            if hasattr(cmd, 'aliases'):
                for alias in cmd.aliases:
                    prefix_names.add(alias)
        
        print()
        print("SLASH COMMANDS:")
        print("-" * 40)
        slash_names = set()
        for cmd in slash_commands:
            print(f"  {cmd.name} (module: {cmd.module if hasattr(cmd, 'module') else 'Unknown'})")
            slash_names.add(cmd.name)
        
        # Find commands that exist as prefix but not slash
        print()
        print("PREFIX-ONLY COMMANDS (no slash equivalent):")
        print("-" * 40)
        prefix_only = prefix_names - slash_names
        for cmd_name in sorted(prefix_only):
            print(f"  {cmd_name}")
        
        # Find commands that exist as slash but not prefix
        print()
        print("SLASH-ONLY COMMANDS (no prefix equivalent):")
        print("-" * 40)
        slash_only = slash_names - prefix_names
        for cmd_name in sorted(slash_only):
            print(f"  {cmd_name}")
        
        # Module analysis
        print()
        print("MODULES ANALYSIS:")
        print("-" * 40)
        if hasattr(bot, 'loaded_modules'):
            print(f"Successfully loaded modules: {len(bot.loaded_modules)}")
            for module in bot.loaded_modules:
                print(f"  ✓ {module}")
        
        if hasattr(bot, 'failed_modules'):
            print(f"Failed to load modules: {len(bot.failed_modules)}")
            for module in bot.failed_modules:
                print(f"  ✗ {module}")
        
        # Potential issues
        print()
        print("POTENTIAL ISSUES:")
        print("-" * 40)
        
        if len(prefix_only) > 0:
            print(f"• {len(prefix_only)} commands exist only as prefix commands")
            print("  These might need slash command implementations")
        
        if hasattr(bot, 'failed_modules') and bot.failed_modules:
            print(f"• {len(bot.failed_modules)} modules failed to load")
            print("  These might contain missing commands")
        
        expected_slash = 90  # Based on user expectation
        actual_slash = len(slash_commands)
        if actual_slash < expected_slash:
            missing = expected_slash - actual_slash
            print(f"• Expected ~{expected_slash} slash commands, but only {actual_slash} found")
            print(f"  {missing} slash commands might be missing due to:")
            print("    - Commands only implemented as prefix commands")
            print("    - Failed module loading")
            print("    - Registration errors")
        
        print()
        print("=" * 60)
        
        # Don't actually start the bot, just close it
        await bot.close()
        
    except Exception as e:
        print(f"Error during analysis: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(analyze_commands())
