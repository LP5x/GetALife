"""
Error handling and logging system for GetAlife Discord Bot
Provides comprehensive error handling, logging, and user-friendly error messages
"""

import logging
import traceback
import asyncio
import functools
from datetime import datetime, timezone
from typing import Optional, Dict, Any, Union
import discord
from discord.ext import commands

from config.settings import COLORS
from utils.helpers import create_error_embed, create_warning_embed

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bot.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

class BotErrorHandler:
    """Comprehensive error handler for the Discord bot"""
    
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.error_counts = {}
        self.last_errors = {}
        
        # Set up error handlers
        self.bot.on_error = self.on_error
        self.bot.tree.on_error = self.on_app_command_error
    
    async def handle_command_error(self, ctx: commands.Context, error: Exception) -> bool:
        """
        Handle command errors with user-friendly messages
        
        Args:
            ctx: Command context
            error: The error that occurred
            
        Returns:
            True if error was handled, False otherwise
        """
        error_id = self._generate_error_id()
        
        # Log the error
        self.log_error(error, {
            'error_id': error_id,
            'command': ctx.command.name if ctx.command else 'unknown',
            'user': str(ctx.author),
            'guild': str(ctx.guild) if ctx.guild else 'DM',
            'channel': str(ctx.channel)
        })
        
        # Handle specific error types
        if isinstance(error, commands.CommandNotFound):
            return False  # Let Discord handle this silently
        
        elif isinstance(error, commands.MissingRequiredArgument):
            embed = create_error_embed(
                "Missing Arguments",
                f"You're missing required arguments for this command.\n"
                f"Use `!help {ctx.command.name}` for usage information."
            )
            await self._safe_send(ctx, embed=embed)
            return True
        
        elif isinstance(error, commands.BadArgument):
            embed = create_error_embed(
                "Invalid Arguments",
                f"One or more arguments are invalid.\n"
                f"Use `!help {ctx.command.name}` for usage information."
            )
            await self._safe_send(ctx, embed=embed)
            return True
        
        elif isinstance(error, commands.CommandOnCooldown):
            embed = create_warning_embed(
                "Command on Cooldown",
                f"This command is on cooldown. Try again in {error.retry_after:.1f} seconds."
            )
            await self._safe_send(ctx, embed=embed)
            return True
        
        elif isinstance(error, commands.MissingPermissions):
            embed = create_error_embed(
                "Missing Permissions",
                "You don't have the required permissions to use this command."
            )
            await self._safe_send(ctx, embed=embed)
            return True
        
        elif isinstance(error, commands.BotMissingPermissions):
            embed = create_error_embed(
                "Bot Missing Permissions",
                f"I don't have the required permissions: {', '.join(error.missing_permissions)}"
            )
            await self._safe_send(ctx, embed=embed)
            return True
        
        elif isinstance(error, commands.NoPrivateMessage):
            embed = create_error_embed(
                "Server Only Command",
                "This command can only be used in a server, not in DMs."
            )
            await self._safe_send(ctx, embed=embed)
            return True
        
        elif isinstance(error, ValueError):
            embed = create_error_embed(
                "Invalid Input",
                f"Invalid input provided: {str(error)}"
            )
            await self._safe_send(ctx, embed=embed)
            return True
        
        elif isinstance(error, ConnectionError):
            embed = create_error_embed(
                "Connection Error",
                "There was a connection error. Please try again later."
            )
            await self._safe_send(ctx, embed=embed)
            return True
        
        else:
            # Generic error handling
            embed = create_error_embed(
                "Command Error",
                f"An error occurred while executing this command.\n"
                f"Error ID: `{error_id}`\n"
                f"If this persists, please contact support."
            )
            await self._safe_send(ctx, embed=embed)
            return True
    
    async def handle_interaction_error(self, interaction: discord.Interaction, error: Exception) -> bool:
        """
        Handle slash command/interaction errors
        
        Args:
            interaction: Discord interaction
            error: The error that occurred
            
        Returns:
            True if error was handled, False otherwise
        """
        error_id = self._generate_error_id()
        
        # Log the error
        self.log_error(error, {
            'error_id': error_id,
            'command': interaction.command.name if interaction.command else 'unknown',
            'user': str(interaction.user),
            'guild': str(interaction.guild) if interaction.guild else 'DM',
            'channel': str(interaction.channel) if interaction.channel else 'unknown'
        })
        
        # Create error embed
        embed = create_error_embed(
            "Command Error",
            f"An error occurred while executing this command.\n"
            f"Error ID: `{error_id}`\n"
            f"If this persists, please contact support."
        )
        
        # Try to respond to the interaction
        try:
            if interaction.response.is_done():
                await interaction.followup.send(embed=embed, ephemeral=True)
            else:
                await interaction.response.send_message(embed=embed, ephemeral=True)
        except Exception as e:
            logger.error(f"Failed to send error message for interaction: {e}")
        
        return True
    
    async def on_error(self, event: str, *args, **kwargs):
        """Handle general bot errors"""
        error_id = self._generate_error_id()
        
        # Get the current exception
        import sys
        exc_type, exc_value, exc_traceback = sys.exc_info()
        
        if exc_value:
            self.log_error(exc_value, {
                'error_id': error_id,
                'event': event,
                'args': str(args)[:500],  # Limit length
                'kwargs': str(kwargs)[:500]
            })
    
    async def on_app_command_error(self, interaction: discord.Interaction, error: discord.app_commands.AppCommandError):
        """Handle app command errors"""
        await self.handle_interaction_error(interaction, error)
    
    def log_error(self, error: Exception, context: Dict[str, Any] = None):
        """
        Log error with context information
        
        Args:
            error: The exception that occurred
            context: Additional context information
        """
        if context is None:
            context = {}
        
        # Increment error count
        error_type = type(error).__name__
        self.error_counts[error_type] = self.error_counts.get(error_type, 0) + 1
        
        # Store last occurrence
        self.last_errors[error_type] = {
            'timestamp': datetime.now(timezone.utc),
            'context': context,
            'message': str(error)
        }
        
        # Create log message
        log_message = f"Error occurred: {error_type}: {str(error)}"
        if context:
            log_message += f" | Context: {context}"
        
        # Log with appropriate level
        if isinstance(error, (ConnectionError, TimeoutError)):
            logger.warning(log_message)
        else:
            logger.error(log_message)
            logger.error(f"Traceback: {traceback.format_exc()}")
    
    def get_error_stats(self) -> Dict[str, Any]:
        """Get error statistics"""
        return {
            'error_counts': self.error_counts.copy(),
            'last_errors': {
                error_type: {
                    'timestamp': data['timestamp'].isoformat(),
                    'message': data['message'],
                    'context': data['context']
                }
                for error_type, data in self.last_errors.items()
            }
        }
    
    async def _safe_send(self, ctx: commands.Context, **kwargs):
        """Safely send a message, handling potential errors"""
        try:
            await ctx.send(**kwargs)
        except discord.Forbidden:
            logger.warning(f"Missing permissions to send message in {ctx.channel}")
        except discord.HTTPException as e:
            logger.error(f"HTTP error when sending message: {e}")
        except Exception as e:
            logger.error(f"Unexpected error when sending message: {e}")
    
    def _generate_error_id(self) -> str:
        """Generate a unique error ID"""
        import uuid
        return str(uuid.uuid4())[:8]

class GracefulErrorRecovery:
    """Handles graceful error recovery for critical operations"""
    
    @staticmethod
    async def with_retry(func, max_retries: int = 3, delay: float = 1.0, 
                        backoff_factor: float = 2.0):
        """
        Execute function with retry logic
        
        Args:
            func: Async function to execute
            max_retries: Maximum number of retries
            delay: Initial delay between retries
            backoff_factor: Multiplier for delay on each retry
            
        Returns:
            Function result or raises last exception
        """
        last_exception = None
        current_delay = delay
        
        for attempt in range(max_retries + 1):
            try:
                return await func()
            except Exception as e:
                last_exception = e
                logger.warning(f"Attempt {attempt + 1} failed: {e}")
                
                if attempt < max_retries:
                    await asyncio.sleep(current_delay)
                    current_delay *= backoff_factor
                else:
                    logger.error(f"All {max_retries + 1} attempts failed")
        
        raise last_exception
    
    @staticmethod
    async def safe_database_operation(operation, fallback_value=None):
        """
        Safely execute database operation with fallback
        
        Args:
            operation: Database operation to execute
            fallback_value: Value to return if operation fails
            
        Returns:
            Operation result or fallback value
        """
        try:
            return await GracefulErrorRecovery.with_retry(operation)
        except Exception as e:
            logger.error(f"Database operation failed: {e}")
            return fallback_value
    
    @staticmethod
    async def safe_api_call(api_call, fallback_value=None):
        """
        Safely execute API call with fallback
        
        Args:
            api_call: API call to execute
            fallback_value: Value to return if call fails
            
        Returns:
            API response or fallback value
        """
        try:
            return await GracefulErrorRecovery.with_retry(api_call, max_retries=2)
        except Exception as e:
            logger.error(f"API call failed: {e}")
            return fallback_value

# Decorator for error handling
def handle_errors(fallback_value=None, log_errors=True):
    """
    Decorator to handle errors in functions
    
    Args:
        fallback_value: Value to return if function fails
        log_errors: Whether to log errors
    """
    def decorator(func):
        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            try:
                return await func(*args, **kwargs)
            except Exception as e:
                if log_errors:
                    logger.error(f"Error in {func.__name__}: {e}")
                return fallback_value
        return wrapper
    return decorator

# Context manager for error handling
class ErrorContext:
    """Context manager for handling errors in code blocks"""
    
    def __init__(self, operation_name: str, fallback_value=None, 
                 suppress_errors: bool = False):
        self.operation_name = operation_name
        self.fallback_value = fallback_value
        self.suppress_errors = suppress_errors
        self.error = None
    
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None:
            self.error = exc_val
            logger.error(f"Error in {self.operation_name}: {exc_val}")
            
            if self.suppress_errors:
                return True  # Suppress the exception
        
        return False  # Don't suppress the exception
    
    def get_result(self, default_result=None):
        """Get result or fallback value if error occurred"""
        if self.error:
            return self.fallback_value if self.fallback_value is not None else default_result
        return default_result

# Global error handler instance
error_handler = None

def setup_error_handler(bot: commands.Bot) -> BotErrorHandler:
    """Set up global error handler"""
    global error_handler
    error_handler = BotErrorHandler(bot)
    return error_handler

def get_error_handler() -> Optional[BotErrorHandler]:
    """Get global error handler instance"""
    return error_handler