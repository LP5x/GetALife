"""
Database service for GetAlife Discord Bot
Provides cached, optimized database operations
"""

import asyncio
import json
import time
from typing import Any, Dict, Optional
from datetime import datetime, timedelta
from utils.helpers import cache, timing_decorator, error_handler, AsyncCache
from config.constants import CACHE_TTL, MAX_TRANSACTION_HISTORY, MAX_AUDIT_LOG_ENTRIES
import firebase_admin
from firebase_admin import db
import logging

logger = logging.getLogger(__name__)

class DatabaseService:
    """Optimized database service with caching and batch operations"""
    
    def __init__(self, db_reference):
        self.db_ref = db_reference
        self.user_cache = AsyncCache(ttl=CACHE_TTL)
        self.guild_cache = AsyncCache(ttl=CACHE_TTL)
        self.clan_cache = AsyncCache(ttl=CACHE_TTL)
        
    @timing_decorator
    @error_handler
    async def get_user_data(self, user_id: int) -> Dict[str, Any]:
        """Get user data with caching"""
        cache_key = f"user_{user_id}"
        
        # Try cache first
        cached_data = await self.user_cache.get(cache_key)
        if cached_data:
            return cached_data
        
        # Fetch from database
        try:
            user_ref = self.db_ref.child('users').child(str(user_id))
            data = user_ref.get()
            
            if data is None:
                # Initialize new user
                data = {
                    'wallet': 0.0,
                    'bank': 0.0,
                    'stocks': {},
                    'fds': [],
                    'nfts': {},
                    'achievements': {},
                    'streak': 0,
                    'gems': 0,
                    'created_at': datetime.utcnow().isoformat(),
                    'last_salary': None,
                    'last_gem_claim': None,
                    'transactions': [],
                    'social': {},
                    'lootbox_stats': {},
                    'free_boxes': {
                        'last_weekly_claim': None,
                        'streak_boxes_claimed': [],
                        'achievement_boxes_claimed': []
                    }
                }
                # Save to database
                user_ref.set(data)
            
            # Cache the result
            await self.user_cache.set(cache_key, data)
            return data
            
        except Exception as e:
            logger.error(f"Error getting user data for {user_id}: {e}")
            raise
    
    @timing_decorator
    @error_handler
    async def update_user_data(self, user_id: int, data: Dict[str, Any]) -> bool:
        """Update user data with cache invalidation"""
        try:
            # Update database
            user_ref = self.db_ref.child('users').child(str(user_id))
            data['last_updated'] = datetime.utcnow().isoformat()
            user_ref.set(data)
            
            # Update cache
            cache_key = f"user_{user_id}"
            await self.user_cache.set(cache_key, data)
            
            return True
            
        except Exception as e:
            logger.error(f"Error updating user data for {user_id}: {e}")
            return False
    
    @timing_decorator
    @error_handler
    async def get_guild_data(self, guild_id: int) -> Dict[str, Any]:
        """Get guild data with caching"""
        cache_key = f"guild_{guild_id}"
        
        # Try cache first
        cached_data = await self.guild_cache.get(cache_key)
        if cached_data:
            return cached_data
        
        # Fetch from database
        try:
            guild_ref = self.db_ref.child('guilds').child(str(guild_id))
            data = guild_ref.get()
            
            if data is None:
                # Initialize new guild
                data = {
                    'serverbank': 0.0,
                    'contributors': {},
                    'created_at': datetime.utcnow().isoformat(),
                    'settings': {
                        'commands_enabled': True,
                        'prefix': '!',
                        'welcome_channel': None
                    }
                }
                guild_ref.set(data)
            
            # Cache the result
            await self.guild_cache.set(cache_key, data)
            return data
            
        except Exception as e:
            logger.error(f"Error getting guild data for {guild_id}: {e}")
            raise
    
    @timing_decorator
    @error_handler
    async def update_guild_data(self, guild_id: int, data: Dict[str, Any]) -> bool:
        """Update guild data with cache invalidation"""
        try:
            # Update database
            guild_ref = self.db_ref.child('guilds').child(str(guild_id))
            data['last_updated'] = datetime.utcnow().isoformat()
            guild_ref.set(data)
            
            # Update cache
            cache_key = f"guild_{guild_id}"
            await self.guild_cache.set(cache_key, data)
            
            return True
            
        except Exception as e:
            logger.error(f"Error updating guild data for {guild_id}: {e}")
            return False
    
    @timing_decorator
    @error_handler
    async def get_clan_data(self, clan_id: str) -> Dict[str, Any]:
        """Get clan data with caching"""
        cache_key = f"clan_{clan_id}"
        
        # Try cache first
        cached_data = await self.clan_cache.get(cache_key)
        if cached_data:
            return cached_data
        
        # Fetch from database
        try:
            clan_ref = self.db_ref.child('clans').child(clan_id)
            data = clan_ref.get()
            
            if data is None:
                return {}
            
            # Cache the result
            await self.clan_cache.set(cache_key, data)
            return data
            
        except Exception as e:
            logger.error(f"Error getting clan data for {clan_id}: {e}")
            return {}
    
    @timing_decorator
    @error_handler
    async def update_clan_data(self, clan_id: str, data: Dict[str, Any]) -> bool:
        """Update clan data with cache invalidation"""
        try:
            # Update database
            clan_ref = self.db_ref.child('clans').child(clan_id)
            data['last_updated'] = datetime.utcnow().isoformat()
            clan_ref.set(data)
            
            # Update cache
            cache_key = f"clan_{clan_id}"
            await self.clan_cache.set(cache_key, data)
            
            return True
            
        except Exception as e:
            logger.error(f"Error updating clan data for {clan_id}: {e}")
            return False
    
    async def add_transaction(self, user_id: int, amount: float, transaction_type: str, description: str = ""):
        """Add transaction to user's history with automatic cleanup"""
        try:
            data = await self.get_user_data(user_id)
            
            # Add new transaction
            transaction = {
                'amount': amount,
                'type': transaction_type,
                'description': description,
                'timestamp': datetime.utcnow().isoformat(),
                'balance_after': data.get('wallet', 0) + data.get('bank', 0)
            }
            
            transactions = data.setdefault('transactions', [])
            transactions.append(transaction)
            
            # Keep only recent transactions
            if len(transactions) > MAX_TRANSACTION_HISTORY:
                data['transactions'] = transactions[-MAX_TRANSACTION_HISTORY:]
            
            await self.update_user_data(user_id, data)
            
        except Exception as e:
            logger.error(f"Error adding transaction for user {user_id}: {e}")
    
    async def get_leaderboard_data(self, limit: int = 10) -> list:
        """Get leaderboard data with optimized query"""
        try:
            # Try cache first
            cache_key = f"leaderboard_{limit}"
            cached_data = await cache.get(cache_key)
            if cached_data:
                return cached_data
            
            # Fetch all users
            users_ref = self.db_ref.child('users')
            all_users = users_ref.get() or {}
            
            rankings = []
            for user_id, user_data in all_users.items():
                try:
                    wallet = user_data.get('wallet', 0)
                    bank = user_data.get('bank', 0)
                    fd_value = sum(fd.get('amount', 0) for fd in user_data.get('fds', []) if not fd.get('isWithdrawn', False))
                    stock_value = sum(stock.get('invested', 0) for stock in user_data.get('stocks', {}).values())
                    
                    net_worth = wallet + bank + fd_value + stock_value
                    if net_worth > 0:
                        rankings.append({
                            'user_id': user_id,
                            'net_worth': net_worth,
                            'wallet': wallet,
                            'bank': bank,
                            'investments': fd_value + stock_value
                        })
                except Exception:
                    continue
            
            # Sort by net worth
            rankings.sort(key=lambda x: x['net_worth'], reverse=True)
            result = rankings[:limit]
            
            # Cache for 5 minutes
            await cache.set(cache_key, result)
            return result
            
        except Exception as e:
            logger.error(f"Error getting leaderboard data: {e}")
            return []
    
    async def batch_update_users(self, updates: Dict[int, Dict[str, Any]]) -> bool:
        """Batch update multiple users for efficiency"""
        try:
            # Use Firebase batch operations
            batch_updates = {}
            
            for user_id, data in updates.items():
                data['last_updated'] = datetime.utcnow().isoformat()
                batch_updates[f'users/{user_id}'] = data
                
                # Update cache
                cache_key = f"user_{user_id}"
                await self.user_cache.set(cache_key, data)
            
            # Execute batch update
            self.db_ref.update(batch_updates)
            return True
            
        except Exception as e:
            logger.error(f"Error in batch update: {e}")
            return False
    
    async def cleanup_old_data(self):
        """Clean up old data to optimize database size"""
        try:
            # Clean up old transactions
            users_ref = self.db_ref.child('users')
            all_users = users_ref.get() or {}
            
            updates = {}
            for user_id, user_data in all_users.items():
                transactions = user_data.get('transactions', [])
                if len(transactions) > MAX_TRANSACTION_HISTORY:
                    user_data['transactions'] = transactions[-MAX_TRANSACTION_HISTORY:]
                    updates[int(user_id)] = user_data
            
            if updates:
                await self.batch_update_users(updates)
                logger.info(f"Cleaned up transaction history for {len(updates)} users")
            
        except Exception as e:
            logger.error(f"Error cleaning up old data: {e}")
    
    async def get_statistics(self) -> Dict[str, Any]:
        """Get database statistics"""
        try:
            users_ref = self.db_ref.child('users')
            guilds_ref = self.db_ref.child('guilds')
            clans_ref = self.db_ref.child('clans')
            
            user_count = len(users_ref.get() or {})
            guild_count = len(guilds_ref.get() or {})
            clan_count = len(clans_ref.get() or {})
            
            return {
                'users': user_count,
                'guilds': guild_count,
                'clans': clan_count,
                'cache_size': len(self.user_cache.cache) + len(self.guild_cache.cache) + len(self.clan_cache.cache)
            }
            
        except Exception as e:
            logger.error(f"Error getting statistics: {e}")
            return {}
    
    async def invalidate_cache(self, cache_type: str = "all", entity_id: str = None):
        """Invalidate specific cache entries"""
        try:
            if cache_type == "user" and entity_id:
                await self.user_cache.delete(f"user_{entity_id}")
            elif cache_type == "guild" and entity_id:
                await self.guild_cache.delete(f"guild_{entity_id}")
            elif cache_type == "clan" and entity_id:
                await self.clan_cache.delete(f"clan_{entity_id}")
            elif cache_type == "all":
                await self.user_cache.clear()
                await self.guild_cache.clear()
                await self.clan_cache.clear()
                await cache.clear()
            
            logger.info(f"Cache invalidated for {cache_type}")
            
        except Exception as e:
            logger.error(f"Error invalidating cache: {e}")

# Global database service instance
db_service = None

def get_database_service():
    """Get the global database service instance"""
    global db_service
    if db_service is None:
        db_service = DatabaseService(db.reference())
    return db_service
