"""
Bot setup and initialization for GetAlife Discord Bot
Handles bot creation and module loading
"""

import discord
from discord.ext import commands
import logging

from config.settings import COMMAND_PREFIX, DISCORD_INTENTS
from config.database import initialize_firebase, test_database_connection
from utils.database import get_db_manager

logger = logging.getLogger(__name__)

def create_bot() -> commands.Bot:
    """Create and configure the Discord bot instance"""
    
    # Configure intents
    intents = discord.Intents.default()
    for intent_name, enabled in DISCORD_INTENTS.items():
        setattr(intents, intent_name, enabled)
    
    # Create bot instance
    bot = commands.Bot(
        command_prefix=COMMAND_PREFIX,
        intents=intents,
        help_command=None  # We'll implement custom help
    )
    
    # Add bot event handlers
    setup_bot_events(bot)
    
    return bot

def setup_bot_events(bot: commands.Bot):
    """Setup bot event handlers"""
    
    @bot.event
    async def on_ready():
        """Bot ready event handler"""
        logger.info(f'{bot.user} has connected to Discord!')
        logger.info(f'Bot is in {len(bot.guilds)} guilds')
        
        # Test database connection
        if test_database_connection():
            logger.info("Database connection verified")
        else:
            logger.warning("Database connection test failed")
        
        # Detailed command diagnostics
        logger.info("=" * 60)
        logger.info("COMMAND SYNC DIAGNOSTICS")
        logger.info("=" * 60)
        
        # Count and log prefix commands
        prefix_commands = list(bot.commands)
        logger.info(f"PREFIX COMMANDS ({len(prefix_commands)} total):")
        if prefix_commands:
            for cmd in sorted(prefix_commands, key=lambda x: x.name):
                logger.info(f"  • {cmd.name} - {cmd.brief or 'No description'}")
        else:
            logger.info("  (No prefix commands found)")
        
        logger.info("-" * 40)
        
        # Count and log slash commands before sync
        tree_commands = bot.tree.get_commands()
        logger.info(f"SLASH COMMANDS DEFINED ({len(tree_commands)} total):")
        if tree_commands:
            for cmd in sorted(tree_commands, key=lambda x: x.name):
                description = getattr(cmd, 'description', 'No description')
                logger.info(f"  • {cmd.name} - {description}")
        else:
            logger.info("  (No slash commands defined)")
        
        logger.info("-" * 40)
        
        # Sync slash commands and log results
        try:
            synced = await bot.tree.sync()
            logger.info(f"SLASH COMMANDS SYNCED ({len(synced)} total):")
            if synced:
                for cmd in sorted(synced, key=lambda x: x.name):
                    logger.info(f"  ✓ {cmd.name} - {cmd.description}")
            else:
                logger.info("  (No slash commands synced)")
            
            # Check for discrepancies
            defined_count = len(tree_commands)
            synced_count = len(synced)
            if defined_count != synced_count:
                logger.warning(f"SYNC MISMATCH: {defined_count} defined but only {synced_count} synced")
                
                # Find commands that didn't sync
                defined_names = {cmd.name for cmd in tree_commands}
                synced_names = {cmd.name for cmd in synced}
                missing_commands = defined_names - synced_names
                
                if missing_commands:
                    logger.warning(f"Commands that failed to sync: {', '.join(sorted(missing_commands))}")
            else:
                logger.info(f"✓ All {defined_count} defined slash commands synced successfully")
                
        except Exception as e:
            logger.error(f"Failed to sync slash commands: {e}")
        
        logger.info("=" * 60)
        logger.info("DEPLOYMENT SUMMARY:")
        logger.info(f"  - Prefix Commands: {len(prefix_commands)}")
        logger.info(f"  - Slash Commands Defined: {len(tree_commands)}")
        try:
            logger.info(f"  - Slash Commands Synced: {len(synced)}")
        except:
            logger.info(f"  - Slash Commands Synced: 0 (sync failed)")
        logger.info("=" * 60)
        
        # FINAL COMMAND LIST SUMMARY
        logger.info("\n" + "=" * 70)
        logger.info("FINAL COMMAND LIST SUMMARY")
        logger.info("=" * 70)
        
        # Display all slash commands
        logger.info(f"\n📋 SLASH COMMANDS ({len(tree_commands)} total):")
        logger.info("-" * 50)
        if tree_commands:
            slash_names = sorted([cmd.name for cmd in tree_commands])
            for i, name in enumerate(slash_names, 1):
                logger.info(f"  {i:2d}. /{name}")
        else:
            logger.info("  (No slash commands available)")
        
        # Display all prefix commands
        logger.info(f"\n🔧 PREFIX COMMANDS ({len(prefix_commands)} total):")
        logger.info("-" * 50)
        if prefix_commands:
            prefix_names = sorted([cmd.name for cmd in prefix_commands])
            for i, name in enumerate(prefix_names, 1):
                logger.info(f"  {i:2d}. {COMMAND_PREFIX}{name}")
        else:
            logger.info("  (No prefix commands available)")
        
        # Display sync status summary
        logger.info(f"\n✅ SYNC STATUS:")
        logger.info("-" * 50)
        try:
            sync_success_rate = (len(synced) / len(tree_commands) * 100) if tree_commands else 0
            logger.info(f"  • Slash Commands Synced: {len(synced)}/{len(tree_commands)} ({sync_success_rate:.1f}%)")
            if len(synced) == len(tree_commands):
                logger.info("  • Status: ✅ All slash commands synced successfully")
            else:
                logger.info(f"  • Status: ⚠️  {len(tree_commands) - len(synced)} commands failed to sync")
        except:
            logger.info("  • Status: ❌ Sync failed completely")
        
        logger.info(f"\n🚀 BOT READY - {bot.user} is online with {len(bot.guilds)} guild(s)")
        logger.info("=" * 70)
    
    @bot.event
    async def on_command_error(ctx, error):
        """Global command error handler"""
        if isinstance(error, commands.CommandNotFound):
            return  # Ignore command not found errors
        
        logger.error(f"Command error in {ctx.command}: {error}")
        
        # Send user-friendly error message
        embed = discord.Embed(
            title="❌ Command Error",
            description="An error occurred while processing your command.",
            color=0xFF0000
        )
        
        try:
            await ctx.send(embed=embed)
        except:
            pass  # Ignore if we can't send the error message
    
    @bot.event
    async def on_application_command_error(interaction, error):
        """Global slash command error handler"""
        logger.error(f"Slash command error: {error}")
        
        embed = discord.Embed(
            title="❌ Command Error",
            description="An error occurred while processing your command.",
            color=0xFF0000
        )
        
        try:
            if interaction.response.is_done():
                await interaction.followup.send(embed=embed, ephemeral=True)
            else:
                await interaction.response.send_message(embed=embed, ephemeral=True)
        except:
            pass  # Ignore if we can't send the error message

async def setup_all_modules(bot: commands.Bot):
    """Setup all bot modules and commands with graceful degradation"""
    
    # Get feature flags from bot instance (set by main.py)
    feature_flags = getattr(bot, 'feature_flags', {})
    
    # Module configuration with feature flags
    modules_config = {
        'core_commands': {
            'enabled': feature_flags.get('ENABLE_CORE_COMMANDS', True),
            'critical': True,
            'modules': [
                ('commands.basic', 'setup_basic_commands'),
                ('commands.banking', 'setup_banking_commands'),
                ('commands.games', 'setup_gaming_commands'),
                ('commands.trading', 'setup_trading_commands'),
            ]
        },
        'feature_modules': {
            'enabled': feature_flags.get('ENABLE_FEATURE_MODULES', True),
            'critical': False,
            'modules': [
                # Do not include clan_system here as it's already loaded by clan_integration
                ('features.nft_system', 'setup_nft_system'),
                ('features.enhanced_games', 'setup_enhanced_games'),
                ('features.premium_economy', 'setup_premium_economy'),
                ('features.community_features', 'setup_community_features'),
                ('features.advanced_trading', 'setup_advanced_trading'),
                ('features.stock_news', 'setup_stock_news_commands'),
            ]
        },
        'clan_features': {
            'enabled': feature_flags.get('ENABLE_CLAN_FEATURES', True),
            'critical': False,
            'modules': [
                # Note: clan_integration provides comprehensive clan system
                ('features.clan_integration', 'setup_complete_clan_system'),
            ]
        }
    }
    
    try:
        # Initialize database
        logger.info("Initializing database...")
        initialize_firebase()
        
        # Initialize database manager
        db_manager = get_db_manager()
        if not db_manager.test_connection():
            logger.warning("Database connection test failed during setup")
        
        # Setup modules with graceful degradation
        successful_modules = []
        failed_modules = []
        
        for category_name, category_config in modules_config.items():
            if not category_config['enabled']:
                logger.info(f"Skipping disabled module category: {category_name}")
                continue
                
            logger.info(f"Setting up {category_name}...")
            
            for module_path, setup_function_name in category_config['modules']:
                try:
                    # Dynamic import
                    module = __import__(module_path, fromlist=[setup_function_name])
                    setup_function = getattr(module, setup_function_name)
                    
                    # Count commands before setup
                    commands_before = len(bot.tree.get_commands())
                    
                    # Call setup function with appropriate parameters
                    if category_name == 'core_commands':
                        setup_function(bot)
                    elif category_name == 'feature_modules':
                        # Most feature modules need these parameters
                        if setup_function_name in ['setup_clan_system', 'setup_nft_system', 
                                                 'setup_enhanced_games', 'setup_premium_economy']:
                            # Import synchronous wrappers for clan system compatibility
                            from utils.database import sync_get_user_data, sync_update_user_data
                            setup_function(bot, sync_get_user_data, sync_update_user_data, db_manager.db_ref)
                        elif setup_function_name == 'setup_community_features':
                            # This one needs an additional parameter
                            setup_function(bot, db_manager.get_user_data, 
                                         db_manager.update_user_data, db_manager.db_ref, None)
                        elif setup_function_name == 'setup_advanced_trading':
                            # This one needs finnhub API key
                            import os
                            finnhub_key = os.getenv('FINNHUB_API_KEY', '')
                            setup_function(bot, db_manager.get_user_data, 
                                         db_manager.update_user_data, db_manager.db_ref, finnhub_key)
                        elif setup_function_name == 'setup_stock_news_commands':
                            setup_function(bot)
                    elif category_name == 'clan_features':
                        setup_function(bot, db_manager.get_user_data, 
                                     db_manager.update_user_data, db_manager.db_ref)
                    
                    # Count commands after setup
                    commands_after = len(bot.tree.get_commands())
                    commands_added = commands_after - commands_before
                    logger.info(f"  Module {module_path} added {commands_added} slash commands")
                    
                    successful_modules.append(f"{module_path}.{setup_function_name}")
                    logger.info(f"✓ Successfully loaded: {module_path}")
                    
                except ImportError as e:
                    error_msg = f"Import error in {module_path}: {e}"
                    failed_modules.append((f"{module_path}.{setup_function_name}", error_msg))
                    
                    if category_config['critical']:
                        logger.error(f"Critical module failed: {error_msg}")
                        raise
                    else:
                        logger.warning(f"Optional module failed: {error_msg}")
                        
                except AttributeError as e:
                    error_msg = f"Setup function not found in {module_path}: {e}"
                    failed_modules.append((f"{module_path}.{setup_function_name}", error_msg))
                    
                    if category_config['critical']:
                        logger.error(f"Critical module setup failed: {error_msg}")
                        raise
                    else:
                        logger.warning(f"Optional module setup failed: {error_msg}")
                        
                except Exception as e:
                    error_msg = f"Unexpected error in {module_path}: {e}"
                    failed_modules.append((f"{module_path}.{setup_function_name}", error_msg))
                    
                    if category_config['critical']:
                        logger.error(f"Critical module crashed: {error_msg}")
                        raise
                    else:
                        logger.warning(f"Optional module crashed: {error_msg}")
        
        # Log summary
        logger.info(f"Module setup completed: {len(successful_modules)} successful, {len(failed_modules)} failed")
        
        if successful_modules:
            logger.info("Successfully loaded modules:")
            for module in successful_modules:
                logger.info(f"  ✓ {module}")
        
        if failed_modules:
            logger.warning("Failed modules (gracefully degraded):")
            for module, error in failed_modules:
                logger.warning(f"  ✗ {module}: {error}")
        
        # Store module status for runtime access
        bot.loaded_modules = successful_modules
        bot.failed_modules = failed_modules
        
        logger.info("All modules setup completed with graceful degradation")
        
    except Exception as e:
        logger.error(f"Critical failure during module setup: {e}")
        raise