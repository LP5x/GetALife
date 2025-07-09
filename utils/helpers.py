"""
Utility functions for GetAlife Discord Bot
"""

import asyncio
import functools
import time
from typing import Any, Callable, Dict, List, Optional, Union
from datetime import datetime, timedelta
from config.constants import ADMIN_IDS, AMOUNT_MULTIPLIERS, COLORS
import discord
import logging

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def timing_decorator(func: Callable) -> Callable:
    """Decorator to measure execution time of functions"""
    @functools.wraps(func)
    async def async_wrapper(*args, **kwargs):
        start_time = time.time()
        try:
            result = await func(*args, **kwargs)
            execution_time = time.time() - start_time
            logger.info(f"{func.__name__} executed in {execution_time:.4f} seconds")
            return result
        except Exception as e:
            execution_time = time.time() - start_time
            logger.error(f"{func.__name__} failed after {execution_time:.4f} seconds: {e}")
            raise
    
    @functools.wraps(func)
    def sync_wrapper(*args, **kwargs):
        start_time = time.time()
        try:
            result = func(*args, **kwargs)
            execution_time = time.time() - start_time
            logger.info(f"{func.__name__} executed in {execution_time:.4f} seconds")
            return result
        except Exception as e:
            execution_time = time.time() - start_time
            logger.error(f"{func.__name__} failed after {execution_time:.4f} seconds: {e}")
            raise
    
    return async_wrapper if asyncio.iscoroutinefunction(func) else sync_wrapper

def admin_required(func: Callable) -> Callable:
    """Decorator to check if user is admin"""
    @functools.wraps(func)
    async def wrapper(interaction: discord.Interaction, *args, **kwargs):
        if str(interaction.user.id) not in ADMIN_IDS:
            await interaction.response.send_message(
                "❌ You are not authorized to use this command.", 
                ephemeral=True
            )
            return
        return await func(interaction, *args, **kwargs)
    return wrapper

def rate_limit(cooldown_seconds: int):
    """Decorator to add rate limiting to commands"""
    def decorator(func: Callable) -> Callable:
        last_used = {}
        
        @functools.wraps(func)
        async def wrapper(interaction: discord.Interaction, *args, **kwargs):
            user_id = interaction.user.id
            current_time = time.time()
            
            if user_id in last_used:
                time_since_last = current_time - last_used[user_id]
                if time_since_last < cooldown_seconds:
                    remaining = cooldown_seconds - time_since_last
                    await interaction.response.send_message(
                        f"⏱️ Command on cooldown. Try again in {remaining:.1f} seconds.",
                        ephemeral=True
                    )
                    return
            
            last_used[user_id] = current_time
            return await func(interaction, *args, **kwargs)
        
        return wrapper
    return decorator

def parse_amount(amount_str: Union[str, int, float]) -> float:
    """
    Parse amount string with k, m, b, t suffixes.
    Examples: "5k" -> 5000, "2.5m" -> 2500000, "1b" -> 1000000000
    """
    if isinstance(amount_str, (int, float)):
        return float(amount_str)
    
    amount_str = str(amount_str).lower().strip()
    
    if not amount_str:
        raise ValueError("Amount cannot be empty")
    
    # Remove any commas
    amount_str = amount_str.replace(',', '')
    
    # Check if string ends with a suffix
    if len(amount_str) > 1 and amount_str[-1] in AMOUNT_MULTIPLIERS:
        suffix = amount_str[-1]
        number_part = amount_str[:-1]
        
        if not number_part:
            raise ValueError(f"Invalid amount format: {amount_str}")
            
        try:
            base_amount = float(number_part)
            if base_amount < 0:
                raise ValueError("Amount cannot be negative")
            return base_amount * AMOUNT_MULTIPLIERS[suffix]
        except ValueError as e:
            if "negative" in str(e):
                raise e
            raise ValueError(f"Invalid amount format: {amount_str}")
    else:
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

def format_large_number(number: Union[int, float]) -> str:
    """Format large numbers with k, m, b, t suffixes"""
    if number >= 1_000_000_000_000:
        return f"{number / 1_000_000_000_000:.1f}t"
    elif number >= 1_000_000_000:
        return f"{number / 1_000_000_000:.1f}b"
    elif number >= 1_000_000:
        return f"{number / 1_000_000:.1f}m"
    elif number >= 1_000:
        return f"{number / 1_000:.1f}k"
    else:
        return str(int(number))

def create_embed(
    title: str,
    description: str = "",
    color: Union[int, str] = "INFO",
    fields: List[Dict[str, Any]] = None,
    footer: str = None,
    timestamp: bool = False
) -> discord.Embed:
    """Create a standardized embed"""
    if isinstance(color, str):
        color = COLORS.get(color.upper(), COLORS['INFO'])
    
    embed = discord.Embed(
        title=title,
        description=description,
        color=color
    )
    
    if fields:
        for field in fields:
            embed.add_field(
                name=field.get('name', ''),
                value=field.get('value', ''),
                inline=field.get('inline', False)
            )
    
    if footer:
        embed.set_footer(text=footer)
    
    if timestamp:
        embed.timestamp = datetime.utcnow()
    
    return embed

def validate_amount(amount: float, min_amount: float = 0, max_amount: float = float('inf')) -> bool:
    """Validate if amount is within acceptable range"""
    return min_amount <= amount <= max_amount

def calculate_percentage_change(old_value: float, new_value: float) -> float:
    """Calculate percentage change between two values"""
    if old_value == 0:
        return 0.0
    return ((new_value - old_value) / old_value) * 100

def truncate_string(text: str, max_length: int = 1000) -> str:
    """Truncate string to fit Discord embed limits"""
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."

def get_time_until_next_day() -> int:
    """Get seconds until next day (UTC)"""
    now = datetime.utcnow()
    next_day = now.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)
    return int((next_day - now).total_seconds())

def is_valid_discord_user(user_id: Union[str, int]) -> bool:
    """Check if user ID is valid Discord user ID format"""
    try:
        user_id = int(user_id)
        return 17 <= len(str(user_id)) <= 19  # Discord snowflake length
    except (ValueError, TypeError):
        return False

def chunks(lst: List, n: int) -> List[List]:
    """Yield successive n-sized chunks from lst"""
    for i in range(0, len(lst), n):
        yield lst[i:i + n]

def safe_divide(numerator: float, denominator: float, default: float = 0.0) -> float:
    """Safely divide two numbers, returning default if division by zero"""
    try:
        return numerator / denominator if denominator != 0 else default
    except (TypeError, ZeroDivisionError):
        return default

def clamp(value: float, min_val: float, max_val: float) -> float:
    """Clamp value between min and max"""
    return max(min_val, min(value, max_val))

class AsyncCache:
    """Simple async cache implementation"""
    
    def __init__(self, ttl: int = 300):
        self.cache = {}
        self.ttl = ttl
    
    async def get(self, key: str) -> Any:
        """Get value from cache"""
        if key in self.cache:
            value, timestamp = self.cache[key]
            if time.time() - timestamp < self.ttl:
                return value
            else:
                del self.cache[key]
        return None
    
    async def set(self, key: str, value: Any) -> None:
        """Set value in cache"""
        self.cache[key] = (value, time.time())
    
    async def delete(self, key: str) -> None:
        """Delete value from cache"""
        if key in self.cache:
            del self.cache[key]
    
    async def clear(self) -> None:
        """Clear all cache"""
        self.cache.clear()

# Global cache instance
cache = AsyncCache()

def batch_process(items: List[Any], batch_size: int = 10, delay: float = 0.1):
    """Decorator for batch processing to avoid rate limits"""
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            results = []
            for batch in chunks(items, batch_size):
                batch_results = []
                for item in batch:
                    result = await func(item, *args, **kwargs)
                    batch_results.append(result)
                results.extend(batch_results)
                await asyncio.sleep(delay)
            return results
        return wrapper
    return decorator

def error_handler(func: Callable) -> Callable:
    """Decorator to handle common errors gracefully"""
    @functools.wraps(func)
    async def wrapper(*args, **kwargs):
        try:
            return await func(*args, **kwargs)
        except discord.NotFound:
            logger.error(f"Discord entity not found in {func.__name__}")
            return None
        except discord.Forbidden:
            logger.error(f"Missing permissions in {func.__name__}")
            return None
        except discord.HTTPException as e:
            logger.error(f"Discord HTTP error in {func.__name__}: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error in {func.__name__}: {e}")
            raise
    return wrapper
