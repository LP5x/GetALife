import discord
from discord.ext import commands
from discord import app_commands
from datetime import datetime
import asyncio

class ClanChannels:
    def __init__(self, bot, clan_system):
        self.bot = bot
        self.clan_system = clan_system
        self.category_name = "🛡️ Clan Channels"
        
    async def ensure_clan_category(self, guild):
        """Ensure the clan category exists"""
        try:
            # Check if clan category exists
            clan_category = None
            for category in guild.categories:
                if category.name == self.category_name:
                    clan_category = category
                    break
            
            # Create category if it doesn't exist
            if not clan_category:
                clan_category = await guild.create_category(
                    name=self.category_name,
                    overwrites={
                        guild.default_role: discord.PermissionOverwrite(read_messages=False)
                    }
                )
            
            return clan_category
            
        except Exception as e:
            print(f"Error creating clan category: {e}")
            return None

    async def create_clan_channel(self, guild, clan_id, clan_name, clan_tag=None):
        """Create a clan-specific text channel"""
        try:
            # Ensure clan category exists
            clan_category = await self.ensure_clan_category(guild)
            if not clan_category:
                return None
            
            # Create channel name
            channel_name = f"{clan_tag.lower()}-{clan_name.lower()}" if clan_tag else clan_name.lower()
            channel_name = channel_name.replace(" ", "-").replace("'", "").replace("\"", "")
            
            # Limit channel name length
            if len(channel_name) > 100:
                channel_name = channel_name[:97] + "..."
            
            # Create the channel
            channel = await guild.create_text_channel(
                name=channel_name,
                category=clan_category,
                topic=f"Private chat for {clan_name} clan members",
                overwrites={
                    guild.default_role: discord.PermissionOverwrite(read_messages=False)
                }
            )
            
            # Store channel ID in clan data
            self.clan_system.update_clan_data(clan_id, {
                'discord_channel_id': channel.id,
                'discord_guild_id': guild.id
            })
            
            # Send welcome message
            embed = discord.Embed(
                title=f"🎉 Welcome to {clan_name}!",
                description=f"This is your private clan chat channel. Only {clan_name} members can see this.",
                color=discord.Color.green()
            )
            
            embed.add_field(
                name="📋 Channel Rules",
                value="• Stay respectful to clan members\n• Coordinate clan activities here\n• Share achievements and progress\n• Ask for help with strategies",
                inline=False
            )
            
            embed.add_field(
                name="🎯 What to Expect",
                value="• Event notifications\n• Quest completion updates\n• Battle results\n• Reward announcements",
                inline=False
            )
            
            embed.set_footer(text="This channel is automatically managed by the GetAlife bot")
            
            await channel.send(embed=embed)
            
            return channel
            
        except Exception as e:
            print(f"Error creating clan channel: {e}")
            return None

    async def add_member_to_channel(self, guild, clan_id, user_id):
        """Add a member to the clan channel"""
        try:
            clan_data = self.clan_system.get_clan_data(clan_id)
            channel_id = clan_data.get('discord_channel_id')
            
            if not channel_id:
                return False
            
            channel = guild.get_channel(channel_id)
            if not channel:
                return False
            
            member = guild.get_member(user_id)
            if not member:
                return False
            
            # Add read/write permissions for the member
            await channel.set_permissions(
                member, 
                read_messages=True, 
                send_messages=True,
                read_message_history=True
            )
            
            # Send welcome message for new member
            embed = discord.Embed(
                title="👋 New Member!",
                description=f"Welcome {member.mention} to the clan chat!",
                color=discord.Color.blue()
            )
            
            await channel.send(embed=embed)
            
            return True
            
        except Exception as e:
            print(f"Error adding member to channel: {e}")
            return False

    async def remove_member_from_channel(self, guild, clan_id, user_id):
        """Remove a member from the clan channel"""
        try:
            clan_data = self.clan_system.get_clan_data(clan_id)
            channel_id = clan_data.get('discord_channel_id')
            
            if not channel_id:
                return False
            
            channel = guild.get_channel(channel_id)
            if not channel:
                return False
            
            member = guild.get_member(user_id)
            if not member:
                return False
            
            # Remove permissions for the member
            await channel.set_permissions(member, overwrite=None)
            
            return True
            
        except Exception as e:
            print(f"Error removing member from channel: {e}")
            return False

    async def delete_clan_channel(self, guild, clan_id):
        """Delete a clan's channel"""
        try:
            clan_data = self.clan_system.get_clan_data(clan_id)
            channel_id = clan_data.get('discord_channel_id')
            
            if not channel_id:
                return False
            
            channel = guild.get_channel(channel_id)
            if not channel:
                return False
            
            await channel.delete()
            
            # Remove channel ID from clan data
            self.clan_system.update_clan_data(clan_id, {
                'discord_channel_id': None,
                'discord_guild_id': None
            })
            
            return True
            
        except Exception as e:
            print(f"Error deleting clan channel: {e}")
            return False

    async def send_clan_notification(self, clan_id, embed):
        """Send a notification to the clan channel"""
        try:
            clan_data = self.clan_system.get_clan_data(clan_id)
            channel_id = clan_data.get('discord_channel_id')
            guild_id = clan_data.get('discord_guild_id')
            
            if not channel_id or not guild_id:
                return False
            
            guild = self.bot.get_guild(guild_id)
            if not guild:
                return False
            
            channel = guild.get_channel(channel_id)
            if not channel:
                return False
            
            await channel.send(embed=embed)
            return True
            
        except Exception as e:
            print(f"Error sending clan notification: {e}")
            return False

    async def notify_quest_completion(self, clan_id, quest_name, rewards):
        """Send quest completion notification"""
        try:
            embed = discord.Embed(
                title="🎫 Quest Completed!",
                description=f"**{quest_name}** has been completed!",
                color=discord.Color.gold()
            )
            
            reward_text = []
            if rewards.get('clan_xp'):
                reward_text.append(f"⭐ {rewards['clan_xp']} Clan XP")
            if rewards.get('gems_per_member'):
                reward_text.append(f"💎 {rewards['gems_per_member']} Gems per member")
            if rewards.get('clan_bank'):
                reward_text.append(f"🏦 ${rewards['clan_bank']:,} to clan bank")
            
            if reward_text:
                embed.add_field(
                    name="🎁 Rewards Earned",
                    value="\n".join(reward_text),
                    inline=False
                )
            
            embed.set_footer(text="Great teamwork! Keep completing quests together!")
            
            await self.send_clan_notification(clan_id, embed)
            
        except Exception as e:
            print(f"Error sending quest notification: {e}")

    async def notify_battle_result(self, clan_id, battle_result, opponent_name):
        """Send battle result notification"""
        try:
            if battle_result == "victory":
                embed = discord.Embed(
                    title="⚔️ Battle Victory!",
                    description=f"We defeated **{opponent_name}**!",
                    color=discord.Color.green()
                )
                embed.add_field(
                    name="🏆 Result",
                    value="Victory! Well fought, clan warriors!",
                    inline=False
                )
            else:
                embed = discord.Embed(
                    title="⚔️ Battle Result",
                    description=f"We fought bravely against **{opponent_name}**",
                    color=discord.Color.orange()
                )
                embed.add_field(
                    name="🛡️ Result",
                    value="We'll get them next time! Keep training!",
                    inline=False
                )
            
            embed.set_footer(text="Check /clan_battles for more details")
            
            await self.send_clan_notification(clan_id, embed)
            
        except Exception as e:
            print(f"Error sending battle notification: {e}")

    async def notify_level_up(self, clan_id, old_level, new_level):
        """Send level up notification"""
        try:
            embed = discord.Embed(
                title="🎉 Clan Level Up!",
                description=f"Your clan has reached **Level {new_level}**!",
                color=discord.Color.purple()
            )
            
            embed.add_field(
                name="📈 Progress",
                value=f"Level {old_level} → Level {new_level}",
                inline=True
            )
            
            # Get new perks
            new_perks = self.clan_system.level_perks.get(new_level, {}).get('perks', [])
            old_perks = self.clan_system.level_perks.get(old_level, {}).get('perks', [])
            unlocked_perks = [perk for perk in new_perks if perk not in old_perks]
            
            if unlocked_perks:
                perk_descriptions = {
                    'daily_bonus': '💰 +10% daily salary',
                    'reduced_cooldowns': '⏰ -20% command cooldowns',
                    'stock_bonus': '📈 +5% stock profits',
                    'passive_income': '💎 Daily passive income',
                    'gem_multiplier': '💎 +50% gem rewards',
                    'battle_advantage': '⚔️ +20% battle power',
                    'mission_boost': '🎯 +25% mission progress',
                    'elite_access': '🌟 Elite clan features',
                    'legendary_status': '👑 Legendary clan status'
                }
                
                perk_text = []
                for perk in unlocked_perks:
                    desc = perk_descriptions.get(perk, f"• {perk.replace('_', ' ').title()}")
                    perk_text.append(desc)
                
                embed.add_field(
                    name="🎁 New Perks Unlocked",
                    value="\n".join(perk_text),
                    inline=False
                )
            
            embed.set_footer(text="Keep earning XP to unlock more perks!")
            
            await self.send_clan_notification(clan_id, embed)
            
        except Exception as e:
            print(f"Error sending level up notification: {e}")

    async def notify_new_member(self, clan_id, member_name, inviter_name):
        """Send new member notification"""
        try:
            embed = discord.Embed(
                title="🎉 New Clan Member!",
                description=f"**{member_name}** has joined the clan!",
                color=discord.Color.green()
            )
            
            embed.add_field(
                name="👋 Welcome",
                value=f"Invited by: {inviter_name}",
                inline=False
            )
            
            embed.set_footer(text="Welcome to the family!")
            
            await self.send_clan_notification(clan_id, embed)
            
        except Exception as e:
            print(f"Error sending new member notification: {e}")

def setup_clan_channels(bot, clan_system):
    """Setup clan channels system"""
    
    channels_system = ClanChannels(bot, clan_system)
    
    # Attach to clan system for cross-referencing
    clan_system.channels_system = channels_system
    
    return channels_system
