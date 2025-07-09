import discord
from discord.ext import commands
from discord import app_commands
from datetime import datetime, timedelta, timezone
import asyncio
import random
import uuid

class ClanRewardsPool:
    def __init__(self, clan_system):
        self.clan_system = clan_system
        
        # Rewards pool configuration
        self.rewards = {
            "salary_bonus": {
                "name": "Salary Bonus",
                "description": "x1.2 salary bonus",
                "emoji": "💼",
                "multiplier": 1.2,
                "duration_days": 7,
                "type": "salary"
            },
            "gem_chance": {
                "name": "Gem Chance Boost",
                "description": "+10% gem chance",
                "emoji": "💎",
                "bonus": 0.10,
                "duration_days": 7,
                "type": "gem"
            },
            "free_lootboxes": {
                "name": "Free Lootboxes",
                "description": "Free lootboxes for all members",
                "emoji": "🎁",
                "boxes": 3,
                "duration_days": 3,
                "type": "lootbox"
            },
            "daily_lootbox": {
                "name": "Daily Lootbox",
                "description": "Free daily lootbox (good tier boxes)",
                "emoji": "🎁",
                "box_tier": "gold",  # Good tier boxes
                "duration_days": 7,
                "type": "daily_lootbox"
            }
        }
        
        # Event types that can grant rewards
        self.event_rewards = {
            "trader_war": {
                "name": "Clan Trader War",
                "rewards": ["salary_bonus", "gem_chance"],
                "winner_rewards": ["daily_lootbox", "free_lootboxes"]
            },
            "casino_king": {
                "name": "Casino King",
                "rewards": ["gem_chance", "free_lootboxes"],
                "winner_rewards": ["salary_bonus", "daily_lootbox"]
            },
            "nft_flipper": {
                "name": "NFT Flippers",
                "rewards": ["salary_bonus", "free_lootboxes"],
                "winner_rewards": ["gem_chance", "daily_lootbox"]
            },
            "gem_collector": {
                "name": "Gem Collectors",
                "rewards": ["gem_chance", "salary_bonus"],
                "winner_rewards": ["daily_lootbox", "free_lootboxes"]
            },
            "salary_farmer": {
                "name": "Salary Farmers",
                "rewards": ["salary_bonus", "gem_chance"],
                "winner_rewards": ["daily_lootbox", "free_lootboxes"]
            },
            "clan_battle": {
                "name": "Clan Battle",
                "rewards": ["gem_chance"],
                "winner_rewards": ["salary_bonus", "gem_chance", "daily_lootbox"]
            }
        }

    def get_clan_active_rewards(self, clan_data):
        """Get all active rewards for a clan"""
        try:
            active_rewards = []
            rewards_data = clan_data.get('rewards_pool', {})
            
            current_time = datetime.now(timezone.utc)
            
            for reward_id, reward_data in rewards_data.items():
                # Check if reward is still active
                expires_at = datetime.fromisoformat(reward_data['expires_at'])
                if current_time < expires_at:
                    active_rewards.append({
                        'id': reward_id,
                        'data': reward_data,
                        'config': self.rewards.get(reward_id, {}),
                        'expires_at': expires_at
                    })
            
            return active_rewards
        except Exception as e:
            print(f"Error getting active rewards: {e}")
            return []

    def grant_clan_rewards(self, clan_id, event_type, is_winner=False):
        """Grant rewards to a clan based on event participation or winning"""
        try:
            clan_data = self.clan_system.get_clan_data(clan_id)
            if not clan_data:
                return False, "Clan not found"
            
            event_config = self.event_rewards.get(event_type)
            if not event_config:
                return False, "Event type not found"
            
            # Determine which rewards to grant
            rewards_to_grant = event_config.get('rewards', [])
            if is_winner:
                rewards_to_grant.extend(event_config.get('winner_rewards', []))
            
            # Remove duplicates
            rewards_to_grant = list(set(rewards_to_grant))
            
            # Initialize rewards_pool if it doesn't exist
            if 'rewards_pool' not in clan_data:
                clan_data['rewards_pool'] = {}
            
            current_time = datetime.now(timezone.utc)
            granted_rewards = []
            
            for reward_id in rewards_to_grant:
                reward_config = self.rewards.get(reward_id)
                if not reward_config:
                    continue
                
                # Calculate expiration time
                expires_at = current_time + timedelta(days=reward_config['duration_days'])
                
                # Grant the reward
                clan_data['rewards_pool'][reward_id] = {
                    'granted_at': current_time.isoformat(),
                    'expires_at': expires_at.isoformat(),
                    'event_type': event_type,
                    'is_winner_reward': is_winner,
                    'claimed_by': {}  # Track which members have claimed benefits
                }
                
                granted_rewards.append(reward_config['name'])
                
                # Special handling for free lootboxes
                if reward_id == "free_lootboxes":
                    self._grant_free_lootboxes(clan_data, reward_config)
                elif reward_id == "daily_lootbox":
                    self._setup_daily_lootbox(clan_data, reward_config)
            
            # Update clan data
            self.clan_system.update_clan_data(clan_id, {
                'rewards_pool': clan_data['rewards_pool'],
                'last_reward_granted': current_time.isoformat()
            })
            
            return True, granted_rewards
            
        except Exception as e:
            print(f"Error granting clan rewards: {e}")
            return False, str(e)

    def _grant_free_lootboxes(self, clan_data, reward_config):
        """Grant free lootboxes to all clan members"""
        try:
            members = clan_data.get('members', {})
            boxes_to_grant = reward_config.get('boxes', 3)
            
            for member_id in members:
                try:
                    user_data = self.clan_system.get_user_data(int(member_id))
                    if user_data:
                        # Grant free lootboxes (implementation depends on your lootbox system)
                        if 'free_lootboxes' not in user_data:
                            user_data['free_lootboxes'] = {}
                        
                        # Add bronze lootboxes as free boxes
                        current_free = user_data['free_lootboxes'].get('bronze', 0)
                        user_data['free_lootboxes']['bronze'] = current_free + boxes_to_grant
                        
                        self.clan_system.update_user_data(int(member_id), user_data)
                except Exception as e:
                    print(f"Error granting free lootboxes to member {member_id}: {e}")
                    continue
                    
        except Exception as e:
            print(f"Error in _grant_free_lootboxes: {e}")
    
    def _setup_daily_lootbox(self, clan_data, reward_config):
        """Setup daily lootbox access for clan members"""
        try:
            members = clan_data.get('members', {})
            box_tier = reward_config.get('box_tier', 'gold')
            
            for member_id in members:
                try:
                    user_data = self.clan_system.get_user_data(int(member_id))
                    if user_data:
                        # Setup daily lootbox access
                        if 'clan_rewards' not in user_data:
                            user_data['clan_rewards'] = {}
                        
                        # Set up daily lootbox claim tracking
                        user_data['clan_rewards']['daily_lootbox'] = {
                            'active': True,
                            'tier': box_tier,
                            'last_claimed': None,
                            'expires_at': (datetime.now(timezone.utc) + timedelta(days=reward_config.get('duration_days', 7))).isoformat()
                        }
                        
                        self.clan_system.update_user_data(int(member_id), user_data)
                except Exception as e:
                    print(f"Error setting up daily lootbox for member {member_id}: {e}")
                    continue
                    
        except Exception as e:
            print(f"Error in _setup_daily_lootbox: {e}")
    
    def claim_daily_lootbox(self, user_id):
        """Claim daily lootbox if available"""
        try:
            user_data = self.clan_system.get_user_data(user_id)
            if not user_data:
                return False, "User data not found"
            
            clan_id, clan_data = self.clan_system.get_user_clan(user_id)
            if not clan_id:
                return False, "You're not in a clan"
            
            # Check if user has daily lootbox access
            clan_rewards = user_data.get('clan_rewards', {})
            daily_lootbox = clan_rewards.get('daily_lootbox', {})
            
            if not daily_lootbox.get('active', False):
                return False, "No daily lootbox available"
            
            # Check if expired
            expires_at = datetime.fromisoformat(daily_lootbox.get('expires_at'))
            if datetime.now(timezone.utc) > expires_at:
                return False, "Daily lootbox has expired"
            
            # Check if already claimed today
            last_claimed = daily_lootbox.get('last_claimed')
            if last_claimed:
                last_claimed_time = datetime.fromisoformat(last_claimed)
                if (datetime.now(timezone.utc) - last_claimed_time).days < 1:
                    hours_left = 24 - (datetime.now(timezone.utc) - last_claimed_time).seconds // 3600
                    return False, f"Daily lootbox already claimed! Try again in {hours_left} hours"
            
            # Update last claimed time
            daily_lootbox['last_claimed'] = datetime.now(timezone.utc).isoformat()
            user_data['clan_rewards']['daily_lootbox'] = daily_lootbox
            self.clan_system.update_user_data(user_id, user_data)
            
            return True, daily_lootbox.get('tier', 'gold')
            
        except Exception as e:
            print(f"Error claiming daily lootbox: {e}")
            return False, str(e)

    def apply_salary_bonus(self, user_id, base_salary):
        """Apply salary bonus if clan has active salary reward"""
        try:
            clan_id, clan_data = self.clan_system.get_user_clan(user_id)
            if not clan_id:
                return base_salary
            
            active_rewards = self.get_clan_active_rewards(clan_data)
            
            for reward in active_rewards:
                if reward['id'] == 'salary_bonus':
                    multiplier = reward['config'].get('multiplier', 1.0)
                    return base_salary * multiplier
            
            return base_salary
            
        except Exception as e:
            print(f"Error applying salary bonus: {e}")
            return base_salary

    def apply_gem_chance_bonus(self, user_id, base_chance):
        """Apply gem chance bonus if clan has active gem reward"""
        try:
            clan_id, clan_data = self.clan_system.get_user_clan(user_id)
            if not clan_id:
                return base_chance
            
            active_rewards = self.get_clan_active_rewards(clan_data)
            
            for reward in active_rewards:
                if reward['id'] == 'gem_chance':
                    bonus = reward['config'].get('bonus', 0.0)
                    return min(base_chance + bonus, 1.0)  # Cap at 100%
            
            return base_chance
            
        except Exception as e:
            print(f"Error applying gem chance bonus: {e}")
            return base_chance

    def cleanup_expired_rewards(self, clan_id):
        """Remove expired rewards from a clan"""
        try:
            clan_data = self.clan_system.get_clan_data(clan_id)
            if not clan_data:
                return False
            
            rewards_data = clan_data.get('rewards_pool', {})
            if not rewards_data:
                return True
            
            current_time = datetime.now(timezone.utc)
            expired_rewards = []
            
            for reward_id, reward_data in rewards_data.items():
                expires_at = datetime.fromisoformat(reward_data['expires_at'])
                if current_time >= expires_at:
                    expired_rewards.append(reward_id)
            
            # Remove expired rewards
            for reward_id in expired_rewards:
                del rewards_data[reward_id]
            
            if expired_rewards:
                self.clan_system.update_clan_data(clan_id, {
                    'rewards_pool': rewards_data
                })
            
            return True
            
        except Exception as e:
            print(f"Error cleaning up expired rewards: {e}")
            return False

    def create_rewards_embed(self, clan_data):
        """Create an embed showing clan's active rewards"""
        try:
            active_rewards = self.get_clan_active_rewards(clan_data)
            
            if not active_rewards:
                embed = discord.Embed(
                    title="🎁 Clan Rewards Pool",
                    description="No active rewards at the moment.\nParticipate in clan events to earn rewards!",
                    color=discord.Color.orange()
                )
                return embed
            
            embed = discord.Embed(
                title="🎁 Clan Rewards Pool",
                description="Active rewards for all clan members:",
                color=discord.Color.gold()
            )
            
            for reward in active_rewards:
                config = reward['config']
                expires_at = reward['expires_at']
                
                # Calculate time remaining
                now = datetime.now(timezone.utc)
                time_remaining = expires_at - now
                
                if time_remaining.total_seconds() > 0:
                    days = time_remaining.days
                    hours = time_remaining.seconds // 3600
                    
                    time_str = f"{days}d {hours}h" if days > 0 else f"{hours}h"
                    
                    embed.add_field(
                        name=f"{config['emoji']} {config['name']}",
                        value=f"{config['description']}\n⏰ Expires in: {time_str}",
                        inline=True
                    )
            
            embed.set_footer(text="Rewards are automatically applied to all clan members")
            return embed
            
        except Exception as e:
            print(f"Error creating rewards embed: {e}")
            return discord.Embed(
                title="🎁 Clan Rewards Pool",
                description="Error loading rewards information.",
                color=discord.Color.red()
            )

def setup_clan_rewards(bot, clan_system):
    """Setup clan rewards system commands"""
    
    rewards_system = ClanRewardsPool(clan_system)
    
    @bot.tree.command(name="clan_rewards", description="View your clan's active rewards")
    async def clan_rewards(interaction: discord.Interaction):
        """Display clan's active rewards"""
        try:
            user_id = interaction.user.id
            clan_id, clan_data = clan_system.get_user_clan(user_id)
            
            if not clan_id:
                await interaction.response.send_message(
                    "❌ You're not in a clan! Join one to access clan rewards.",
                    ephemeral=True
                )
                return
            
            # Cleanup expired rewards first
            rewards_system.cleanup_expired_rewards(clan_id)
            
            # Get updated clan data
            clan_data = clan_system.get_clan_data(clan_id)
            
            embed = rewards_system.create_rewards_embed(clan_data)
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            print(f"Error in clan_rewards command: {e}")
            await interaction.response.send_message(
                "❌ An error occurred while fetching clan rewards!",
                ephemeral=True
            )

    @bot.tree.command(name="grant_clan_rewards", description="Grant rewards to a clan (Admin only)")
    @app_commands.describe(
        clan_name="Name of the clan to grant rewards to",
        event_type="Type of event (trader_war, casino_king, nft_flipper, gem_collector, salary_farmer)",
        is_winner="Whether the clan won the event (grants additional rewards)"
    )
    async def grant_clan_rewards(interaction: discord.Interaction, clan_name: str, event_type: str, is_winner: bool = False):
        """Grant rewards to a clan (Admin only)"""
        try:
            # Check if user is admin (you may need to adjust this based on your permission system)
            if not interaction.user.guild_permissions.administrator:
                await interaction.response.send_message(
                    "❌ Only administrators can grant clan rewards!",
                    ephemeral=True
                )
                return
            
            # Find clan by name
            clans_ref = clan_system.db_ref.child('clans')
            all_clans = clans_ref.get() or {}
            
            target_clan_id = None
            for clan_id, clan_data in all_clans.items():
                if isinstance(clan_data, dict) and clan_data.get('name', '').lower() == clan_name.lower():
                    target_clan_id = clan_id
                    break
            
            if not target_clan_id:
                await interaction.response.send_message(
                    f"❌ Clan '{clan_name}' not found!",
                    ephemeral=True
                )
                return
            
            # Grant rewards
            success, result = rewards_system.grant_clan_rewards(target_clan_id, event_type, is_winner)
            
            if success:
                reward_list = "\n".join([f"• {reward}" for reward in result])
                embed = discord.Embed(
                    title="🎁 Clan Rewards Granted!",
                    description=f"Successfully granted rewards to **{clan_name}**",
                    color=discord.Color.green()
                )
                
                embed.add_field(
                    name="📋 Event Type",
                    value=event_type.replace('_', ' ').title(),
                    inline=True
                )
                
                embed.add_field(
                    name="🏆 Winner Status",
                    value="Winner" if is_winner else "Participant",
                    inline=True
                )
                
                embed.add_field(
                    name="🎁 Rewards Granted",
                    value=reward_list,
                    inline=False
                )
                
                await interaction.response.send_message(embed=embed)
            else:
                await interaction.response.send_message(
                    f"❌ Failed to grant rewards: {result}",
                    ephemeral=True
                )
                
        except Exception as e:
            print(f"Error in grant_clan_rewards command: {e}")
            await interaction.response.send_message(
                "❌ An error occurred while granting clan rewards!",
                ephemeral=True
            )

    @bot.tree.command(name="cleanup_clan_rewards", description="Remove expired rewards from all clans (Admin only)")
    async def cleanup_clan_rewards(interaction: discord.Interaction):
        """Cleanup expired rewards from all clans (Admin only)"""
        try:
            # Check if user is admin
            if not interaction.user.guild_permissions.administrator:
                await interaction.response.send_message(
                    "❌ Only administrators can cleanup clan rewards!",
                    ephemeral=True
                )
                return
            
            # Get all clans
            clans_ref = clan_system.db_ref.child('clans')
            all_clans = clans_ref.get() or {}
            
            cleaned_clans = 0
            for clan_id in all_clans.keys():
                if rewards_system.cleanup_expired_rewards(clan_id):
                    cleaned_clans += 1
            
            embed = discord.Embed(
                title="🧹 Clan Rewards Cleanup",
                description=f"Successfully cleaned up expired rewards from {cleaned_clans} clans.",
                color=discord.Color.blue()
            )
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            print(f"Error in cleanup_clan_rewards command: {e}")
            await interaction.response.send_message(
                "❌ An error occurred while cleaning up clan rewards!",
                ephemeral=True
            )

    return rewards_system
