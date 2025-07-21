"""
Helper utilities for GetAlife Discord Bot
Contains utility functions and classes used throughout the bot
"""

import time
import re
import discord
import asyncio
import functools
from typing import Any, Optional, Union
import logging

from config.settings import COLORS

logger = logging.getLogger(__name__)

class AsyncCache:
    """Simple async cache implementation with TTL support"""
    
    def __init__(self, ttl: int = 300):
        self.cache = {}
        self.ttl = ttl

    async def get(self, key: str) -> Optional[Any]:
        """Get value from cache if not expired"""
        if key in self.cache:
            value, timestamp = self.cache[key]
            if time.time() - timestamp < self.ttl:
                return value
            else:
                del self.cache[key]
        return None

    async def set(self, key: str, value: Any):
        """Set value in cache with current timestamp"""
        self.cache[key] = (value, time.time())

    async def delete(self, key: str):
        """Delete specific key from cache"""
        if key in self.cache:
            del self.cache[key]

    async def clear(self):
        """Clear all cached data"""
        self.cache.clear()

def parse_amount(amount_str):
    """
    Parse amount string with k, m, b, t suffixes.
    Examples: "5k" -> 5000, "2.5m" -> 2500000, "1b" -> 1000000000
    """
    if isinstance(amount_str, (int, float)):
        return float(amount_str)
    
    amount_str = str(amount_str).lower().strip()
    
    # Handle empty string
    if not amount_str:
        raise ValueError("Amount cannot be empty")
    
    # Remove any commas
    amount_str = amount_str.replace(',', '')
    
    # Define multipliers
    multipliers = {
        'k': 1_000,
        'm': 1_000_000, 
        'b': 1_000_000_000,
        't': 1_000_000_000_000
    }
    
    # Check if string ends with a suffix
    if len(amount_str) > 1 and amount_str[-1] in multipliers:
        suffix = amount_str[-1]
        number_part = amount_str[:-1]
        
        # Check if number part is empty (e.g., just "k")
        if not number_part:
            raise ValueError(f"Invalid amount format: {amount_str}")
            
        try:
            base_amount = float(number_part)
            if base_amount < 0:
                raise ValueError("Amount cannot be negative")
            return base_amount * multipliers[suffix]
        except ValueError as e:
            if "negative" in str(e):
                raise e
            raise ValueError(f"Invalid amount format: {amount_str}")
    else:
        # No suffix, just parse as regular number
        try:
            result = float(amount_str)
            if result < 0:
                raise ValueError("Amount cannot be negative")
            return result
        except ValueError as e:
            if "negative" in str(e):
                raise e
            raise ValueError(f"Invalid amount format: {amount_str}")

def format_currency(amount: float) -> str:
    """Format currency with proper comma separation"""
    return f"${amount:,.2f}"

def create_embed(title: str, description: str = "", color: int = None):
    """Create a standardized embed"""
    if color is None:
        color = COLORS['INFO']
    return discord.Embed(title=title, description=description, color=color)

def create_error_embed(title: str, description: str) -> discord.Embed:
    """Create an error embed with consistent styling"""
    return discord.Embed(title=title, description=description, color=COLORS["ERROR"])

def create_success_embed(title: str, description: str) -> discord.Embed:
    """Create a success embed with consistent styling"""
    return discord.Embed(title=title, description=description, color=COLORS["SUCCESS"])

def create_warning_embed(title: str, description: str) -> discord.Embed:
    """Create a warning embed with consistent styling"""
    return discord.Embed(title=title, description=description, color=COLORS["WARNING"])

def validate_stock_symbol(symbol: str) -> Optional[str]:
    """Validate and normalize stock symbol"""
    if not symbol:
        return None
    
    # Remove whitespace and convert to uppercase
    symbol = symbol.strip().upper()
    
    # Basic validation - alphanumeric characters only, 1-5 characters
    if not re.match(r'^[A-Z]{1,5}$', symbol):
        return None
    
    return symbol

def timing_decorator(func):
    """Simple timing decorator for functions"""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        logger.debug(f"{func.__name__} took {end_time - start_time:.4f} seconds")
        return result
    return wrapper

async def start_performance_monitoring():
    """Simple performance monitoring placeholder"""
    while True:
        try:
            await asyncio.sleep(60)  # Check every minute
            # Add performance monitoring logic here
        except Exception as e:
            logger.error(f"Performance monitoring error: {e}")
            await asyncio.sleep(60)

def validate_amount(amount: Union[str, float, int], min_amount: float = 0) -> Optional[float]:
    """Validate amount input"""
    if isinstance(amount, str):
        try:
            parsed_amount = parse_amount(amount)
            amount = parsed_amount
        except ValueError:
            return None
    
    try:
        amount = float(amount)
        if amount < min_amount:
            return None
        return amount
    except (ValueError, TypeError):
        return None

def get_user_mention(user_id: int) -> str:
    """Get user mention string"""
    return f"<@{user_id}>"

def truncate_string(text: str, max_length: int = 100) -> str:
    """Truncate string to max length with ellipsis"""
    if len(text) <= max_length:
        return text
    return text[:max_length-3] + "..."

def format_percentage(value: float) -> str:
    """Format percentage with appropriate color indicators"""
    if value > 0:
        return f"+{value:.2f}%"
    else:
        return f"{value:.2f}%"

def calculate_percentage_change(old_value: float, new_value: float) -> float:
    """Calculate percentage change between two values"""
    if old_value == 0:
        return 0
    return ((new_value - old_value) / old_value) * 100

def is_admin(user_id: int) -> bool:
    """Check if user is an admin"""
    from config.settings import ADMIN_IDS
    return str(user_id) in ADMIN_IDS

def sanitize_input(text: str, max_length: int = 1000) -> str:
    """Sanitize user input to prevent injection attacks"""
    if not text:
        return ""
    
    # Remove potentially dangerous characters
    sanitized = re.sub(r'[<>@&]', '', text)
    
    # Truncate to max length
    sanitized = truncate_string(sanitized, max_length)
    
    return sanitized.strip()

def format_time_delta(seconds: int) -> str:
    """Format time delta in human readable format"""
    if seconds < 60:
        return f"{seconds}s"
    elif seconds < 3600:
        minutes = seconds // 60
        return f"{minutes}m"
    elif seconds < 86400:
        hours = seconds // 3600
        return f"{hours}h"
    else:
        days = seconds // 86400
        return f"{days}d"