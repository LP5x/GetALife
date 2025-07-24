"""
Discord Interaction Helper Utilities
Safe handling of Discord interactions to prevent timeout and double response errors
"""

import discord
import logging
from typing import Optional, Union, Any
from discord.ext import commands

logger = logging.getLogger(__name__)

async def safe_defer(interaction: discord.Interaction, ephemeral: bool = False) -> bool:
    """
    Safely defer an interaction to prevent timeouts.
    
    Args:
        interaction: The Discord interaction to defer
        ephemeral: Whether the response should be ephemeral
        
    Returns:
        bool: True if successfully deferred, False otherwise
    """
    try:
        if not interaction.response.is_done():
            await interaction.response.defer(ephemeral=ephemeral)
            return True
        return False
    except discord.errors.InteractionResponded:
        logger.warning(f"Interaction {interaction.id} was already responded to")
        return False
    except Exception as e:
        logger.error(f"Error deferring interaction {interaction.id}: {e}")
        return False

async def safe_respond(
    interaction: discord.Interaction, 
    content: Optional[str] = None,
    embed: Optional[discord.Embed] = None,
    view: Optional[discord.ui.View] = None,
    ephemeral: bool = False,
    fallback_content: str = "❌ An error occurred while processing your request."
) -> bool:
    """
    Safely respond to an interaction with fallback error handling.
    
    Args:
        interaction: The Discord interaction to respond to
        content: Text content of the response
        embed: Discord embed to send
        view: Discord view with components
        ephemeral: Whether the response should be ephemeral
        fallback_content: Content to send if the main response fails
        
    Returns:
        bool: True if successfully responded, False otherwise
    """
    try:
        # Check if interaction is expired
        if interaction.is_expired():
            logger.warning(f"Interaction {interaction.id} has expired")
            return False
            
        # Try to respond normally
        if not interaction.response.is_done():
            await interaction.response.send_message(
                content=content,
                embed=embed,
                view=view,
                ephemeral=ephemeral
            )
            return True
        else:
            # Use followup if already responded
            await interaction.followup.send(
                content=content,
                embed=embed,
                view=view,
                ephemeral=ephemeral
            )
            return True
            
    except discord.errors.InteractionResponded:
        try:
            # Try followup instead
            await interaction.followup.send(
                content=content,
                embed=embed,
                view=view,
                ephemeral=ephemeral
            )
            return True
        except Exception as followup_error:
            logger.error(f"Followup failed for interaction {interaction.id}: {followup_error}")
            return False
            
    except discord.errors.NotFound:
        logger.warning(f"Interaction {interaction.id} not found (404)")
        return False
        
    except Exception as e:
        logger.error(f"Error responding to interaction {interaction.id}: {e}")
        
        # Try to send fallback error message
        try:
            if not interaction.response.is_done():
                await interaction.response.send_message(
                    fallback_content,
                    ephemeral=True
                )
            else:
                await interaction.followup.send(
                    fallback_content,
                    ephemeral=True
                )
            return True
        except Exception as fallback_error:
            logger.error(f"Fallback response failed for interaction {interaction.id}: {fallback_error}")
            return False

async def safe_edit_response(
    interaction: discord.Interaction,
    content: Optional[str] = None,
    embed: Optional[discord.Embed] = None,
    view: Optional[discord.ui.View] = None
) -> bool:
    """
    Safely edit an interaction response.
    
    Args:
        interaction: The Discord interaction to edit
        content: New text content
        embed: New Discord embed
        view: New Discord view with components
        
    Returns:
        bool: True if successfully edited, False otherwise
    """
    try:
        if interaction.response.is_done():
            await interaction.edit_original_response(
                content=content,
                embed=embed,
                view=view
            )
            return True
        else:
            logger.warning(f"Cannot edit interaction {interaction.id} - no initial response")
            return False
            
    except discord.errors.NotFound:
        logger.warning(f"Interaction {interaction.id} not found for editing (404)")
        return False
        
    except Exception as e:
        logger.error(f"Error editing interaction {interaction.id}: {e}")
        return False

def log_interaction_error(interaction: discord.Interaction, error: Exception, command_name: str):
    """
    Log detailed error information for interaction failures.
    
    Args:
        interaction: The Discord interaction that failed
        error: The exception that occurred
        command_name: Name of the command that failed
    """
    logger.error(
        f"Command '{command_name}' failed for user {interaction.user.id} "
        f"({interaction.user.name}) in guild {interaction.guild_id}: {error}",
        exc_info=True
    )

async def ensure_single_response(
    interaction: discord.Interaction,
    response_func,
    *args,
    **kwargs
) -> bool:
    """
    Ensure only one response is sent to an interaction.
    
    Args:
        interaction: The Discord interaction
        response_func: Function to call for the response
        *args: Arguments to pass to response_func
        **kwargs: Keyword arguments to pass to response_func
        
    Returns:
        bool: True if successfully responded, False otherwise
    """
    try:
        if interaction.response.is_done():
            logger.warning(f"Interaction {interaction.id} already responded to")
            return False
            
        await response_func(*args, **kwargs)
        return True
        
    except discord.errors.InteractionResponded:
        logger.warning(f"Interaction {interaction.id} was already responded to during execution")
        return False
        
    except Exception as e:
        logger.error(f"Error in ensure_single_response for interaction {interaction.id}: {e}")
        return False

class InteractionTimeout:
    """Context manager for handling interaction timeouts"""
    
    def __init__(self, interaction: discord.Interaction, timeout: float = 2.5):
        self.interaction = interaction
        self.timeout = timeout
        self.deferred = False
        
    async def __aenter__(self):
        """Automatically defer if we might take too long"""
        import asyncio
        
        # Start a timer to auto-defer if needed
        async def auto_defer():
            await asyncio.sleep(self.timeout)
            if not self.interaction.response.is_done() and not self.deferred:
                await safe_defer(self.interaction)
                self.deferred = True
                
        self.defer_task = asyncio.create_task(auto_defer())
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Clean up the defer task"""
        if hasattr(self, 'defer_task'):
            self.defer_task.cancel()
            try:
                await self.defer_task
            except asyncio.CancelledError:
                pass
