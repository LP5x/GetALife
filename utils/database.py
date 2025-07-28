"""
Database abstraction layer for GetAlife Discord Bot
Provides a unified interface for all database operations
"""

import logging
import time
from typing import Dict, Any, Optional, List
from functools import lru_cache

from config.database import get_database
from utils.helpers import AsyncCache
from utils.performance_monitor import monitor_database_operation

logger = logging.getLogger(__name__)

class DatabaseManager:
    """Database manager with connection pooling and error handling"""
    
    def __init__(self, cache_ttl: int = 300):
        self.db = None
        self.cache = AsyncCache(ttl=cache_ttl)
        self._initialize_connection()
    
    @property
    def db_ref(self):
        """Get database reference for compatibility with feature modules"""
        if self.db is None:
            self._initialize_connection()
        if self.db is None:
            raise ConnectionError("Database connection not available")
        # Return the root reference - clan system will call .child() on this
        return self.db.reference('/')
    
    def _initialize_connection(self):
        """Initialize database connection"""
        try:
            self.db = get_database()
            if self.db is None:
                logger.error("Failed to initialize database connection")
        except Exception as e:
            logger.error(f"Database initialization error: {e}")
            self.db = None
    
    def _get_reference(self, path: str):
        """Get database reference with error handling"""
        if self.db is None:
            self._initialize_connection()
        
        if self.db is None:
            raise ConnectionError("Database connection not available")
        
        return self.db.reference(path)
    
    # User Data Operations
    @monitor_database_operation("get_user_data")
    async def get_user_data(self, user_id: int) -> Dict[str, Any]:
        """Get user data from Firebase with caching and error handling"""
        cache_key = f"user_{user_id}"
        
        # Try cache first
        cached_data = await self.cache.get(cache_key)
        if cached_data is not None:
            return cached_data
        
        try:
            user_ref = self._get_reference(f'users/{user_id}')
            user_data = user_ref.get()
            
            if user_data is None:
                # Create default user data structure
                user_data = self._create_default_user_data()
                await self.update_user_data(user_id, user_data)
            
            # Cache the data
            await self.cache.set(cache_key, user_data)
            return user_data
            
        except Exception as e:
            logger.error(f"Error getting user data for {user_id}: {e}")
            return self._create_default_user_data()
    
    @monitor_database_operation("update_user_data")
    async def update_user_data(self, user_id: int, user_data: Dict[str, Any]) -> bool:
        """Update user data in Firebase with error handling"""
        try:
            ref = self._get_reference(f'users/{user_id}')
            ref.set(user_data)
            
            # Update cache
            cache_key = f"user_{user_id}"
            await self.cache.set(cache_key, user_data)
            
            logger.info(f"Updated user data for {user_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error updating user data for {user_id}: {e}")
            return False
    
    @monitor_database_operation("get_all_users")
    async def get_all_users(self) -> Dict[str, Any]:
        """Get all users data with caching"""
        cache_key = "all_users"
        
        # Try cache first
        cached_data = await self.cache.get(cache_key)
        if cached_data is not None:
            return cached_data
        
        try:
            data = self._get_reference('users').get() or {}
            
            # Cache for shorter time due to size
            await self.cache.set(cache_key, data)
            return data
            
        except Exception as e:
            logger.error(f"Error getting all users data: {e}")
            return {}
    
    @monitor_database_operation("save_all_users")
    async def save_all_users(self, data: Dict[str, Any]) -> bool:
        """Save all users data"""
        try:
            self._get_reference('users').set(data)
            
            # Clear cache
            await self.cache.delete("all_users")
            
            return True
        except Exception as e:
            logger.error(f"Error saving all users data: {e}")
            return False
    
    # Guild/Server Operations
    async def get_guild_data(self, guild_id: int) -> Dict[str, Any]:
        """Get guild data with caching"""
        cache_key = f"guild_{guild_id}"
        
        # Try cache first
        cached_data = await self.cache.get(cache_key)
        if cached_data is not None:
            return cached_data
        
        try:
            guild_ref = self._get_reference(f'guilds/{guild_id}')
            guild_data = guild_ref.get() or self._create_default_guild_data()
            
            # Cache the data
            await self.cache.set(cache_key, guild_data)
            return guild_data
            
        except Exception as e:
            logger.error(f"Error getting guild data for {guild_id}: {e}")
            return self._create_default_guild_data()
    
    async def update_guild_data(self, guild_id: int, guild_data: Dict[str, Any]) -> bool:
        """Update guild data"""
        try:
            guild_ref = self._get_reference(f'guilds/{guild_id}')
            guild_ref.set(guild_data)
            
            # Update cache
            cache_key = f"guild_{guild_id}"
            await self.cache.set(cache_key, guild_data)
            
            return True
        except Exception as e:
            logger.error(f"Error updating guild data for {guild_id}: {e}")
            return False
    
    # Marketplace Operations
    async def get_marketplace_data(self) -> Dict[str, Any]:
        """Get marketplace data with caching"""
        cache_key = "marketplace"
        
        # Try cache first
        cached_data = await self.cache.get(cache_key)
        if cached_data is not None:
            return cached_data
        
        try:
            marketplace_ref = self._get_reference('marketplace')
            marketplace_data = marketplace_ref.get() or {}
            
            # Cache for shorter time due to frequent updates
            await self.cache.set(cache_key, marketplace_data)
            return marketplace_data
            
        except Exception as e:
            logger.error(f"Error getting marketplace data: {e}")
            return {}
    
    async def add_marketplace_listing(self, listing_id: str, listing_data: Dict[str, Any]) -> bool:
        """Add a new marketplace listing"""
        try:
            marketplace_ref = self._get_reference('marketplace')
            marketplace_ref.child(listing_id).set(listing_data)
            
            # Clear marketplace cache
            await self.cache.delete("marketplace")
            
            return True
        except Exception as e:
            logger.error(f"Error adding marketplace listing {listing_id}: {e}")
            return False
    
    async def update_marketplace_listing(self, listing_id: str, updates: Dict[str, Any]) -> bool:
        """Update a marketplace listing"""
        try:
            marketplace_ref = self._get_reference('marketplace')
            marketplace_ref.child(listing_id).update(updates)
            
            # Clear marketplace cache
            await self.cache.delete("marketplace")
            
            return True
        except Exception as e:
            logger.error(f"Error updating marketplace listing {listing_id}: {e}")
            return False
    
    async def remove_marketplace_listing(self, listing_id: str) -> bool:
        """Remove a marketplace listing"""
        try:
            marketplace_ref = self._get_reference('marketplace')
            marketplace_ref.child(listing_id).delete()
            
            # Clear marketplace cache
            await self.cache.delete("marketplace")
            
            return True
        except Exception as e:
            logger.error(f"Error removing marketplace listing {listing_id}: {e}")
            return False
    
    # Helper methods for compatibility with existing code
    async def get_marketplace_reference(self):
        """Get marketplace reference for compatibility"""
        return self._get_reference('marketplace')
    
    async def get_guild_reference(self, guild_id: int):
        """Get guild reference for compatibility"""
        return self._get_reference(f'guilds/{guild_id}')
    
    async def get_users_reference(self):
        """Get users reference for compatibility"""
        return self._get_reference('users')
    
    # Utility Methods
    def _create_default_user_data(self) -> Dict[str, Any]:
        """Create default user data structure"""
        return {
            "wallet": 1000,
            "bank": 0,
            "stocks": {},
            "gambling": {
                "games_played": 0,
                "total_won": 0,
                "total_lost": 0,
                "rps_games": 0,
                "rps_wins": 0,
                "rps_losses": 0,
                "rps_ties": 0
            },
            "nfts": {},
            "achievements": [],
            "level": 1,
            "xp": 0,
            "last_salary": 0,
            "last_daily_gems": 0,
            "career": None,
            "trading_stats": {
                "total_trades": 0,
                "successful_trades": 0,
                "total_profit": 0
            },
            "transaction_history": []
        }
    
    def _create_default_guild_data(self) -> Dict[str, Any]:
        """Create default guild data structure"""
        return {
            "serverbank": 0,
            "shared_fund": 0,
            "contributors": {},
            "settings": {}
        }
    
    # Cache Management
    async def clear_user_cache(self, user_id: int):
        """Clear cache for specific user"""
        cache_key = f"user_{user_id}"
        await self.cache.delete(cache_key)
    
    async def clear_guild_cache(self, guild_id: int):
        """Clear cache for specific guild"""
        cache_key = f"guild_{guild_id}"
        await self.cache.delete(cache_key)
    
    async def clear_all_cache(self):
        """Clear all cached data"""
        await self.cache.clear()
    
    # Health Check
    def test_connection(self) -> bool:
        """Test database connection"""
        try:
            if self.db is None:
                return False
            
            # Try a simple read operation
            ref = self._get_reference('/')
            ref.get()
            return True
        except Exception as e:
            logger.error(f"Database connection test failed: {e}")
            return False

# Global database manager instance
db_manager = None

def get_db_manager() -> DatabaseManager:
    """Get global database manager instance"""
    global db_manager
    if db_manager is None:
        db_manager = DatabaseManager()
    return db_manager

# Synchronous wrapper functions for compatibility with existing systems
def sync_get_user_data(user_id: int) -> Dict[str, Any]:
    """Synchronous wrapper for get_user_data"""
    import asyncio
    db_manager = get_db_manager()
    try:
        # Try to get the current event loop
        loop = asyncio.get_event_loop()
        if loop.is_running():
            # If we're already in an async context, we need to use a different approach
            # For now, use direct Firebase calls as a fallback
            try:
                user_ref = db_manager._get_reference(f'users/{user_id}')
                user_data = user_ref.get()
                if user_data is None:
                    user_data = db_manager._create_default_user_data()
                    user_ref.set(user_data)
                return user_data
            except Exception as e:
                logger.error(f"Error in sync_get_user_data fallback for {user_id}: {e}")
                return db_manager._create_default_user_data()
        else:
            # Not in async context, can run async function
            return loop.run_until_complete(db_manager.get_user_data(user_id))
    except RuntimeError:
        # No event loop, create a new one
        # Use direct Firebase call instead of await in sync function
        try:
            user_ref = db_manager._get_reference(f'users/{user_id}')
            user_data = user_ref.get()
            if user_data is None:
                user_data = db_manager._create_default_user_data()
                user_ref.set(user_data)
            return user_data
        except Exception as e:
            logger.error(f"Error in RuntimeError fallback for {user_id}: {e}")
            return db_manager._create_default_user_data()
    except Exception as e:
        logger.error(f"Error in sync_get_user_data for {user_id}: {e}")
        return db_manager._create_default_user_data()

def sync_update_user_data(user_id: int, user_data: Dict[str, Any]) -> bool:
    """Synchronous wrapper for update_user_data"""
    import asyncio
    db_manager = get_db_manager()
    try:
        # Try to get the current event loop
        loop = asyncio.get_event_loop()
        if loop.is_running():
            # If we're already in an async context, use direct Firebase calls as fallback
            try:
                user_ref = db_manager._get_reference(f'users/{user_id}')
                user_ref.set(user_data)
                logger.info(f"Updated user data for {user_id}")
                return True
            except Exception as e:
                logger.error(f"Error in sync_update_user_data fallback for {user_id}: {e}")
                return False
        else:
            # Not in async context, can run async function
            return loop.run_until_complete(db_manager.update_user_data(user_id, user_data))
    except RuntimeError:
        # No event loop, create a new one
        # Use direct Firebase call instead of await in sync function
        try:
            user_ref = db_manager._get_reference(f'users/{user_id}')
            user_ref.set(user_data)
            logger.info(f"Updated user data for {user_id}")
            return True
        except Exception as e:
            logger.error(f"Error in RuntimeError fallback for {user_id}: {e}")
            return False
    except Exception as e:
        logger.error(f"Error in sync_update_user_data for {user_id}: {e}")
        return False
