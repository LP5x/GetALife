"""
Database error handling utilities for GetAlife Discord Bot
Provides consistent error handling patterns for async database operations
"""

import logging
import discord
import functools
from typing import Optional, Dict, Any, Callable, Union

logger = logging.getLogger(__name__)

class DatabaseErrorHandler:
    """Centralized database error handling utilities"""
    
    @staticmethod
    async def safe_get_user_data(db_manager, user_id: int, default_data: dict = None) -> dict:
        """
        Safely get user data with comprehensive error handling
        
        Args:
            db_manager: Database manager instance
            user_id: User ID to get data for
            default_data: Default data to return on error
            
        Returns:
            User data dict or default data on error
        """
        try:
            return await db_manager.get_user_data(user_id)
        except ConnectionError as e:
            logger.error(f"Database connection error getting user data for {user_id}: {e}")
            return default_data or db_manager._create_default_user_data()
        except TimeoutError as e:
            logger.error(f"Database timeout getting user data for {user_id}: {e}")
            return default_data or db_manager._create_default_user_data()
        except Exception as e:
            logger.error(f"Unexpected error getting user data for {user_id}: {e}")
            return default_data or db_manager._create_default_user_data()
    
    @staticmethod
    async def safe_update_user_data(db_manager, user_id: int, user_data: dict) -> bool:
        """
        Safely update user data with comprehensive error handling
        
        Args:
            db_manager: Database manager instance
            user_id: User ID to update data for
            user_data: User data to save
            
        Returns:
            True if successful, False otherwise
        """
        try:
            return await db_manager.update_user_data(user_id, user_data)
        except ConnectionError as e:
            logger.error(f"Database connection error updating user data for {user_id}: {e}")
            return False
        except TimeoutError as e:
            logger.error(f"Database timeout updating user data for {user_id}: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error updating user data for {user_id}: {e}")
            return False
    
    @staticmethod
    async def safe_get_guild_data(db_manager, guild_id: int, default_data: dict = None) -> dict:
        """
        Safely get guild data with comprehensive error handling
        
        Args:
            db_manager: Database manager instance
            guild_id: Guild ID to get data for
            default_data: Default data to return on error
            
        Returns:
            Guild data dict or default data on error
        """
        try:
            return await db_manager.get_guild_data(guild_id)
        except ConnectionError as e:
            logger.error(f"Database connection error getting guild data for {guild_id}: {e}")
            return default_data or db_manager._create_default_guild_data()
        except TimeoutError as e:
            logger.error(f"Database timeout getting guild data for {guild_id}: {e}")
            return default_data or db_manager._create_default_guild_data()
        except Exception as e:
            logger.error(f"Unexpected error getting guild data for {guild_id}: {e}")
            return default_data or db_manager._create_default_guild_data()
    
    @staticmethod
    async def safe_update_guild_data(db_manager, guild_id: int, guild_data: dict) -> bool:
        """
        Safely update guild data with comprehensive error handling
        
        Args:
            db_manager: Database manager instance
            guild_id: Guild ID to update data for
            guild_data: Guild data to save
            
        Returns:
            True if successful, False otherwise
        """
        try:
            return await db_manager.update_guild_data(guild_id, guild_data)
        except ConnectionError as e:
            logger.error(f"Database connection error updating guild data for {guild_id}: {e}")
            return False
        except TimeoutError as e:
            logger.error(f"Database timeout updating guild data for {guild_id}: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error updating guild data for {guild_id}: {e}")
            return False
    
    @staticmethod
    def create_database_error_embed(operation: str, user_friendly: bool = True) -> discord.Embed:
        """
        Create error embed for database operation failures
        
        Args:
            operation: The operation that failed
            user_friendly: Whether to show user-friendly message
            
        Returns:
            Discord embed with error information
        """
        if user_friendly:
            embed = discord.Embed(
                title="⚠️ Service Temporarily Unavailable",
                description=(
                    "We're experiencing temporary database issues. "
                    "Please try again in a few moments.\n\n"
                    "If this problem persists, please contact support."
                ),
                color=discord.Color.orange()
            )
        else:
            embed = discord.Embed(
                title="❌ Database Error",
                description=f"Failed to {operation}. Please try again later.",
                color=discord.Color.red()
            )
        
        embed.set_footer(text="Our team has been notified of this issue")
        return embed
    
    @staticmethod
    def create_connection_error_embed() -> discord.Embed:
        """Create standardized connection error embed"""
        return discord.Embed(
            title="⚠️ Connection Error",
            description="Unable to connect to database. Please try again in a moment.",
            color=discord.Color.orange()
        )
    
    @staticmethod
    def create_generic_error_embed(operation: str) -> discord.Embed:
        """Create standardized generic error embed"""
        embed = discord.Embed(
            title="❌ Operation Failed",
            description=f"An error occurred while {operation}. Please try again later.",
            color=discord.Color.red()
        )
        embed.set_footer(text="If this problem persists, please contact support")
        return embed

def handle_database_errors(operation_name: str = "database operation", 
                          send_error_message: bool = True,
                          return_value=None):
    """
    Decorator to handle database operation errors consistently
    
    Args:
        operation_name: Name of the operation for logging and user messages
        send_error_message: Whether to send error message to user
        return_value: Value to return on error
    """
    def decorator(func):
        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            try:
                return await func(*args, **kwargs)
            except ConnectionError as e:
                logger.error(f"Database connection error in {operation_name}: {e}")
                if send_error_message and len(args) > 0:
                    # Try to find context or interaction in args
                    ctx_or_interaction = None
                    for arg in args:
                        if hasattr(arg, 'send') or hasattr(arg, 'response'):
                            ctx_or_interaction = arg
                            break
                    
                    if ctx_or_interaction:
                        embed = DatabaseErrorHandler.create_connection_error_embed()
                        try:
                            if hasattr(ctx_or_interaction, 'send'):
                                await ctx_or_interaction.send(embed=embed)
                            elif hasattr(ctx_or_interaction, 'response'):
                                if ctx_or_interaction.response.is_done():
                                    await ctx_or_interaction.followup.send(embed=embed, ephemeral=True)
                                else:
                                    await ctx_or_interaction.response.send_message(embed=embed, ephemeral=True)
                        except:
                            pass  # Ignore send errors
                return return_value
            except TimeoutError as e:
                logger.error(f"Database timeout in {operation_name}: {e}")
                if send_error_message and len(args) > 0:
                    # Try to find context or interaction in args
                    ctx_or_interaction = None
                    for arg in args:
                        if hasattr(arg, 'send') or hasattr(arg, 'response'):
                            ctx_or_interaction = arg
                            break
                    
                    if ctx_or_interaction:
                        embed = DatabaseErrorHandler.create_generic_error_embed(operation_name)
                        try:
                            if hasattr(ctx_or_interaction, 'send'):
                                await ctx_or_interaction.send(embed=embed)
                            elif hasattr(ctx_or_interaction, 'response'):
                                if ctx_or_interaction.response.is_done():
                                    await ctx_or_interaction.followup.send(embed=embed, ephemeral=True)
                                else:
                                    await ctx_or_interaction.response.send_message(embed=embed, ephemeral=True)
                        except:
                            pass  # Ignore send errors
                return return_value
            except Exception as e:
                logger.error(f"Unexpected error in {operation_name}: {e}")
                if send_error_message and len(args) > 0:
                    # Try to find context or interaction in args
                    ctx_or_interaction = None
                    for arg in args:
                        if hasattr(arg, 'send') or hasattr(arg, 'response'):
                            ctx_or_interaction = arg
                            break
                    
                    if ctx_or_interaction:
                        embed = DatabaseErrorHandler.create_generic_error_embed(operation_name)
                        try:
                            if hasattr(ctx_or_interaction, 'send'):
                                await ctx_or_interaction.send(embed=embed)
                            elif hasattr(ctx_or_interaction, 'response'):
                                if ctx_or_interaction.response.is_done():
                                    await ctx_or_interaction.followup.send(embed=embed, ephemeral=True)
                                else:
                                    await ctx_or_interaction.response.send_message(embed=embed, ephemeral=True)
                        except:
                            pass  # Ignore send errors
                return return_value
        return wrapper
    return decorator

class AsyncDatabaseContext:
    """Context manager for safe database operations"""
    
    def __init__(self, operation_name: str, ctx_or_interaction=None):
        self.operation_name = operation_name
        self.ctx_or_interaction = ctx_or_interaction
        self.error = None
        self.success = True
    
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None:
            self.error = exc_val
            self.success = False
            
            # Log the error
            if isinstance(exc_val, ConnectionError):
                logger.error(f"Database connection error in {self.operation_name}: {exc_val}")
            elif isinstance(exc_val, TimeoutError):
                logger.error(f"Database timeout in {self.operation_name}: {exc_val}")
            else:
                logger.error(f"Unexpected error in {self.operation_name}: {exc_val}")
            
            # Send error message if context/interaction provided
            if self.ctx_or_interaction:
                try:
                    if isinstance(exc_val, ConnectionError):
                        embed = DatabaseErrorHandler.create_connection_error_embed()
                    else:
                        embed = DatabaseErrorHandler.create_generic_error_embed(self.operation_name)
                    
                    if hasattr(self.ctx_or_interaction, 'send'):
                        await self.ctx_or_interaction.send(embed=embed)
                    elif hasattr(self.ctx_or_interaction, 'response'):
                        if self.ctx_or_interaction.response.is_done():
                            await self.ctx_or_interaction.followup.send(embed=embed, ephemeral=True)
                        else:
                            await self.ctx_or_interaction.response.send_message(embed=embed, ephemeral=True)
                except:
                    pass  # Ignore send errors
            
            return True  # Suppress the exception
        
        return False
    
    def is_success(self) -> bool:
        """Check if the operation was successful"""
        return self.success
    
    def get_error(self) -> Optional[Exception]:
        """Get the error that occurred, if any"""
        return self.error

# Convenience functions for common patterns
async def safe_database_transaction(db_manager, user_id: int, operation: Callable, 
                                  ctx_or_interaction=None, operation_name: str = "database transaction"):
    """
    Safely execute a database transaction with automatic rollback on failure
    
    Args:
        db_manager: Database manager instance
        user_id: User ID for the transaction
        operation: Function that performs the database operations
        ctx_or_interaction: Discord context or interaction for error messages
        operation_name: Name of the operation for logging
        
    Returns:
        Tuple of (success: bool, result: Any)
    """
    async with AsyncDatabaseContext(operation_name, ctx_or_interaction) as db_ctx:
        # Get initial user data
        initial_data = await DatabaseErrorHandler.safe_get_user_data(db_manager, user_id)
        if not initial_data:
            return False, None
        
        # Perform the operation
        result = await operation(initial_data)
        
        # Update the data if operation was successful
        if result is not None:
            success = await DatabaseErrorHandler.safe_update_user_data(db_manager, user_id, initial_data)
            return success, result
        
        return False, None
    
    return db_ctx.is_success(), None