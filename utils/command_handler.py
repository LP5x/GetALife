"""
Enhanced command handler system for GetAlife Discord Bot
"""

import asyncio
import time
import logging
from typing import Dict, List, Optional, Any, Callable
from functools import wraps
from datetime import datetime, timedelta
import discord
from discord.ext import commands

from utils.helpers import parse_amount, create_embed, cache
from utils.performance import performance_monitor, performance_tracked
from config.constants import ADMIN_IDS, RATE_LIMIT_COMMANDS, COLORS

logger = logging.getLogger(__name__)

class CommandHandler:
    """Enhanced command handler with built-in optimizations"""
    
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.command_cache = {}
        self.rate_limits = {}
        self.command_validators = {}
        self.command_processors = {}
        
    def register_validator(self, command_name: str, validator: Callable):
        """Register a validator for a command"""
        self.command_validators[command_name] = validator
    
    def register_processor(self, command_name: str, processor: Callable):
        """Register a post-processor for a command"""
        self.command_processors[command_name] = processor
    
    def enhanced_command(
        self,
        name: str,
        description: str = "",
        admin_only: bool = False,
        rate_limit: int = 0,
        cache_duration: int = 0,
        validate_amount: bool = False,
        log_usage: bool = True
    ):
        """Enhanced command decorator with multiple optimizations"""
        def decorator(func: Callable) -> Callable:
            @wraps(func)
            async def wrapper(interaction: discord.Interaction, *args, **kwargs):
                start_time = time.time()
                user_id = interaction.user.id
                
                try:
                    # Admin check
                    if admin_only and str(user_id) not in ADMIN_IDS:
                        await interaction.response.send_message(
                            "❌ You are not authorized to use this command.",
                            ephemeral=True
                        )
                        return
                    
                    # Rate limiting
                    if rate_limit > 0:
                        if user_id in self.rate_limits:
                            last_used = self.rate_limits[user_id].get(name, 0)
                            if time.time() - last_used < rate_limit:
                                remaining = rate_limit - (time.time() - last_used)
                                await interaction.response.send_message(
                                    f"⏱️ Command on cooldown. Try again in {remaining:.1f} seconds.",
                                    ephemeral=True
                                )
                                return
                        
                        self.rate_limits.setdefault(user_id, {})[name] = time.time()
                    
                    # Cache check
                    if cache_duration > 0:
                        cache_key = f"{name}_{user_id}_{hash(str(args))}"
                        cached_result = await cache.get(cache_key)
                        if cached_result:
                            performance_monitor.record_cache_hit(True)
                            await interaction.response.send_message(
                                embed=cached_result,
                                ephemeral=True
                            )
                            return
                        performance_monitor.record_cache_hit(False)
                    
                    # Amount validation
                    if validate_amount and args:
                        try:
                            amount_arg = next((arg for arg in args if isinstance(arg, str) and any(c.isdigit() for c in arg)), None)
                            if amount_arg:
                                parsed_amount = parse_amount(amount_arg)
                                if parsed_amount <= 0:
                                    await interaction.response.send_message(
                                        "❌ Amount must be positive!",
                                        ephemeral=True
                                    )
                                    return
                        except ValueError:
                            await interaction.response.send_message(
                                "❌ Invalid amount format! Use numbers or k/m/b/t suffixes.",
                                ephemeral=True
                            )
                            return
                    
                    # Custom validation
                    if name in self.command_validators:
                        validation_result = await self.command_validators[name](interaction, *args, **kwargs)
                        if not validation_result:
                            return
                    
                    # Execute command
                    result = await func(interaction, *args, **kwargs)
                    
                    # Cache result if applicable
                    if cache_duration > 0 and isinstance(result, discord.Embed):
                        await cache.set(cache_key, result)
                    
                    # Post-processing
                    if name in self.command_processors:
                        await self.command_processors[name](interaction, result, *args, **kwargs)
                    
                    # Log usage
                    if log_usage:
                        execution_time = time.time() - start_time
                        performance_monitor.record_command_execution(name, execution_time)
                        logger.info(f"Command {name} executed by {interaction.user} in {execution_time:.3f}s")
                    
                    return result
                    
                except Exception as e:
                    execution_time = time.time() - start_time
                    performance_monitor.record_command_execution(name, execution_time, error=True)
                    logger.error(f"Error in command {name}: {e}")
                    
                    if not interaction.response.is_done():
                        await interaction.response.send_message(
                            "❌ An error occurred while processing your command.",
                            ephemeral=True
                        )
                    raise
            
            return wrapper
        return decorator
    
    def batch_command(self, batch_size: int = 10, delay: float = 0.1):
        """Decorator for commands that process multiple items"""
        def decorator(func: Callable) -> Callable:
            @wraps(func)
            async def wrapper(interaction: discord.Interaction, items: List[Any], *args, **kwargs):
                results = []
                
                for i in range(0, len(items), batch_size):
                    batch = items[i:i + batch_size]
                    batch_results = []
                    
                    for item in batch:
                        try:
                            result = await func(interaction, item, *args, **kwargs)
                            batch_results.append(result)
                        except Exception as e:
                            logger.error(f"Error processing item {item}: {e}")
                            batch_results.append(None)
                    
                    results.extend(batch_results)
                    
                    # Add delay between batches
                    if i + batch_size < len(items):
                        await asyncio.sleep(delay)
                
                return results
            
            return wrapper
        return decorator
    
    def transaction_command(self, requires_balance: bool = True):
        """Decorator for commands that involve financial transactions"""
        def decorator(func: Callable) -> Callable:
            @wraps(func)
            async def wrapper(interaction: discord.Interaction, *args, **kwargs):
                # Import here to avoid circular imports
                from services.database import get_database_service
                
                db_service = get_database_service()
                user_id = interaction.user.id
                
                try:
                    # Get user data
                    user_data = await db_service.get_user_data(user_id)
                    
                    # Check balance if required
                    if requires_balance:
                        # Extract amount from args
                        amount = 0
                        for arg in args:
                            if isinstance(arg, str):
                                try:
                                    amount = parse_amount(arg)
                                    break
                                except:
                                    continue
                        
                        if amount > 0 and user_data.get('wallet', 0) < amount:
                            await interaction.response.send_message(
                                f"❌ Insufficient funds! You have {user_data.get('wallet', 0):,.2f}",
                                ephemeral=True
                            )
                            return
                    
                    # Execute command
                    result = await func(interaction, *args, **kwargs)
                    
                    # Add transaction record
                    if hasattr(result, 'amount') and hasattr(result, 'type'):
                        await db_service.add_transaction(
                            user_id,
                            result.amount,
                            result.type,
                            result.description if hasattr(result, 'description') else ""
                        )
                    
                    return result
                    
                except Exception as e:
                    logger.error(f"Transaction error in {func.__name__}: {e}")
                    if not interaction.response.is_done():
                        await interaction.response.send_message(
                            "❌ Transaction failed. Please try again.",
                            ephemeral=True
                        )
                    raise
            
            return wrapper
        return decorator
    
    def cooldown_command(self, cooldown_type: str = "user", duration: int = 60):
        """Advanced cooldown decorator with different cooldown types"""
        def decorator(func: Callable) -> Callable:
            cooldowns = {}
            
            @wraps(func)
            async def wrapper(interaction: discord.Interaction, *args, **kwargs):
                current_time = time.time()
                
                # Determine cooldown key
                if cooldown_type == "user":
                    key = interaction.user.id
                elif cooldown_type == "guild":
                    key = interaction.guild.id if interaction.guild else interaction.user.id
                elif cooldown_type == "channel":
                    key = interaction.channel.id
                else:
                    key = interaction.user.id
                
                # Check cooldown
                if key in cooldowns:
                    time_left = duration - (current_time - cooldowns[key])
                    if time_left > 0:
                        await interaction.response.send_message(
                            f"⏱️ Command on cooldown. Try again in {time_left:.1f} seconds.",
                            ephemeral=True
                        )
                        return
                
                # Set cooldown
                cooldowns[key] = current_time
                
                # Execute command
                return await func(interaction, *args, **kwargs)
            
            return wrapper
        return decorator
    
    async def get_command_analytics(self) -> Dict[str, Any]:
        """Get comprehensive command analytics"""
        return {
            'performance': performance_monitor.get_performance_summary(),
            'cache_stats': performance_monitor.get_cache_stats(),
            'slow_commands': performance_monitor.get_slow_commands(),
            'error_rates': performance_monitor.get_error_rate(),
            'rate_limit_hits': len(self.rate_limits),
            'cached_commands': len(self.command_cache)
        }
    
    async def optimize_performance(self):
        """Perform automatic performance optimizations"""
        # Clear old rate limits
        current_time = time.time()
        for user_id, commands in list(self.rate_limits.items()):
            for cmd_name, last_used in list(commands.items()):
                if current_time - last_used > 3600:  # 1 hour
                    del commands[cmd_name]
            if not commands:
                del self.rate_limits[user_id]
        
        # Clear old cache entries
        await cache.clear()
        
        # Log performance optimization
        logger.info("Performance optimization completed")

# Global command handler
command_handler = None

def get_command_handler(bot: commands.Bot) -> CommandHandler:
    """Get the global command handler instance"""
    global command_handler
    if command_handler is None:
        command_handler = CommandHandler(bot)
    return command_handler
