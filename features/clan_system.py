import discord
from discord.ext import commands
from discord import app_commands
import firebase_admin
from firebase_admin import credentials, db as firebase_db
from datetime import datetime, timedelta
import asyncio
import random
import uuid
import logging

logger = logging.getLogger(__name__)

# Firebase should already be initialized in main.py or database.py
# No need to initialize it again here
try:
    # Just check if Firebase is initialized
    if not firebase_admin._apps:
        logger.warning("Firebase not initialized before clan system setup")
    else:
        logger.info("Firebase already initialized for clan system")
except Exception as e:
    logger.error(f"Error checking Firebase initialization: {e}")

class ClanSystem:
    def __init__(self, bot, get_user_data_func, update_user_data_func, db_ref):
        self.bot = bot
        self.get_user_data = get_user_data_func
        self.update_user_data = update_user_data_func
        
        # Debug logging for db_ref parameter
        logger.info(f"ClanSystem.__init__: db_ref type = {type(db_ref)}")
        logger.info(f"ClanSystem.__init__: db_ref = {db_ref}")
        logger.info(f"ClanSystem.__init__: has child method = {hasattr(db_ref, 'child')}")
        
        self.db_ref = db_ref
        
        # Event types and their configurations
        self.event_types = {
            "trader_war": {
                "name": "Clan Trader War",
                "description": "Highest combined stock profit this week",
                "duration_days": 7,
                "reward": {"gems": 500, "coins": 100000, "special": "Rare NFT"}
            },
            "casino_king": {
                "name": "Casino King",
                "description": "Highest casino profit among clan members",
                "duration_days": 7,
                "reward": {"gems": 300, "coins": 50000, "special": "Gold Lootbox"}
            },
            "nft_flipper": {
                "name": "NFT Flippers",
                "description": "Most NFTs bought + sold with profit",
                "duration_days": 7,
                "reward": {"gems": 400, "coins": 75000, "special": "Custom Badge"}
            },
            "gem_collector": {
                "name": "Gem Collectors",
                "description": "Most daily gem claims",
                "duration_days": 7,
                "reward": {"gems": 200, "coins": 25000, "special": "Boost tokens"}
            },
            "salary_farmer": {
                "name": "Salary Farmers",
                "description": "Most salaries claimed",
                "duration_days": 7,
                "reward": {"gems": 250, "coins": 40000, "special": "Bank interest boost"}
            }
        }
        
        # Clan missions
        self.missions = {
            "wealth_10m": {
                "name": "Reach $10M Total Balance",
                "description": "Accumulate $10,000,000 in combined clan net worth",
                "target": 10000000,
                "reward": {"clan_xp": 5000, "clan_bank": 100000, "perk": "passive_income_boost"}
            },
            "mint_50_nfts": {
                "name": "Mint 50 NFTs",
                "description": "Clan members collectively mint 50 NFTs",
                "target": 50,
                "reward": {"clan_xp": 3000, "clan_bank": 50000, "perk": "nft_bonus"}
            },
            "complete_500_trades": {
                "name": "Complete 500 Trades",
                "description": "Clan members make 500 stock trades",
                "target": 500,
                "reward": {"clan_xp": 4000, "clan_bank": 75000, "perk": "trading_bonus"}
            }
        }
        
        # Clan level perks
        self.level_perks = {
            1: {"max_members": 10, "perks": []},
            2: {"max_members": 15, "perks": ["daily_bonus"]},
            3: {"max_members": 20, "perks": ["daily_bonus", "reduced_cooldowns"]},
            4: {"max_members": 25, "perks": ["daily_bonus", "reduced_cooldowns", "stock_bonus"]},
            5: {"max_members": 30, "perks": ["daily_bonus", "reduced_cooldowns", "stock_bonus", "passive_income"]},
            6: {"max_members": 40, "perks": ["daily_bonus", "reduced_cooldowns", "stock_bonus", "passive_income", "gem_multiplier"]},
            7: {"max_members": 50, "perks": ["daily_bonus", "reduced_cooldowns", "stock_bonus", "passive_income", "gem_multiplier", "battle_advantage"]},
            8: {"max_members": 60, "perks": ["daily_bonus", "reduced_cooldowns", "stock_bonus", "passive_income", "gem_multiplier", "battle_advantage", "mission_boost"]},
            9: {"max_members": 75, "perks": ["daily_bonus", "reduced_cooldowns", "stock_bonus", "passive_income", "gem_multiplier", "battle_advantage", "mission_boost", "elite_access"]},
            10: {"max_members": 100, "perks": ["daily_bonus", "reduced_cooldowns", "stock_bonus", "passive_income", "gem_multiplier", "battle_advantage", "mission_boost", "elite_access", "legendary_status"]}
        }

    def get_clan_data(self, clan_id):
        """Get clan data from Firebase with comprehensive error handling"""
        try:
            clan_ref = self.db_ref.child('clans').child(clan_id)
            return clan_ref.get() or {}
        except ConnectionError as e:
            logger.error(f"Database connection error getting clan data for {clan_id}: {e}")
            return {}
        except TimeoutError as e:
            logger.error(f"Database timeout getting clan data for {clan_id}: {e}")
            return {}
        except Exception as e:
            logger.error(f"Unexpected error getting clan data for {clan_id}: {e}")
            return {}
    
    def log_clan_action(self, clan_id, action_type, details):
        """Log an action in the clan audit log with error handling"""
        try:
            log_ref = self.db_ref.child('clans').child(clan_id).child('audit_log')
            log_id = str(uuid.uuid4())
            log_data = {
                'action_type': action_type,
                'details': details,
                'timestamp': datetime.utcnow().isoformat()
            }
            log_ref.child(log_id).set(log_data)
            return True
        except ConnectionError as e:
            logger.error(f"Database connection error logging clan action for {clan_id}: {e}")
            return False
        except TimeoutError as e:
            logger.error(f"Database timeout logging clan action for {clan_id}: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error logging clan action for {clan_id}: {e}")
            return False

    def update_clan_data(self, clan_id, data):
        """Update clan data in Firebase with comprehensive error handling"""
        try:
            clan_ref = self.db_ref.child('clans').child(clan_id)
            clan_ref.update(data)
            return True
        except ConnectionError as e:
            logger.error(f"Database connection error updating clan data for {clan_id}: {e}")
            return False
        except TimeoutError as e:
            logger.error(f"Database timeout updating clan data for {clan_id}: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error updating clan data for {clan_id}: {e}")
            return False

    def create_clan_data(self, clan_id, data):
        """Create new clan data in Firebase with comprehensive error handling"""
        try:
            clan_ref = self.db_ref.child('clans').child(clan_id)
            clan_ref.set(data)
            return True
        except ConnectionError as e:
            logger.error(f"Database connection error creating clan data for {clan_id}: {e}")
            return False
        except TimeoutError as e:
            logger.error(f"Database timeout creating clan data for {clan_id}: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error creating clan data for {clan_id}: {e}")
            return False

    def get_user_clan(self, user_id):
        """Find which clan a user belongs to"""
        try:
            # Comprehensive error reporting
            if not hasattr(self, 'db_ref'):
                logger.error(f"ClanSystem instance missing db_ref attribute")
                print(f"Error finding user clan: ClanSystem instance missing db_ref attribute")
                return None, None
            
            if self.db_ref is None:
                logger.error(f"ClanSystem db_ref is None")
                print(f"Error finding user clan: ClanSystem db_ref is None")
                return None, None
            
            if not hasattr(self.db_ref, 'child'):
                logger.error(f"Firebase reference missing child method. Type: {type(self.db_ref)}, Attributes: {dir(self.db_ref)}")
                print(f"Error finding user clan: Firebase reference missing child method. Type: {type(self.db_ref)}")
                return None, None
            
            clans_ref = self.db_ref.child('clans')
            all_clans = clans_ref.get() or {}
            
            for clan_id, clan_data in all_clans.items():
                if isinstance(clan_data, dict) and 'members' in clan_data:
                    if str(user_id) in clan_data['members']:
                        return clan_id, clan_data
            return None, None
        except Exception as e:
            logger.error(f"Error finding user clan: {e}")
            logger.error(f"db_ref type: {type(self.db_ref) if hasattr(self, 'db_ref') else 'NO_ATTRIBUTE'}")
            print(f"Error finding user clan: {e}")
            return None, None

    def calculate_clan_net_worth(self, clan_data):
        """Calculate total clan net worth"""
        try:
            total_worth = 0
            
            # Add clan bank
            total_worth += clan_data.get('bank', {}).get('balance', 0)
            
            # Add all member net worth
            members = clan_data.get('members', {})
            for member_id in members:
                user_data = self.get_user_data(int(member_id))
                if user_data:
                    # Wallet + Bank
                    total_worth += user_data.get('wallet', 0)
                    total_worth += user_data.get('bank', 0)
                    
                    # FD value
                    fds = user_data.get('fds', [])
                    for fd in fds:
                        if not fd.get('isWithdrawn', False):
                            total_worth += fd.get('amount', 0)
                    
                    # Stock value
                    stocks = user_data.get('stocks', {})
                    for stock_symbol, stock_data in stocks.items():
                        total_worth += stock_data.get('invested', 0)
                    
                    # NFT value
                    nfts = user_data.get('nfts', {})
                    for nft_id, nft_data in nfts.items():
                        total_worth += nft_data.get('value', 0)
            
            return total_worth
        except Exception as e:
            print(f"Error calculating clan net worth: {e}")
            return 0

    def calculate_clan_level(self, clan_data):
        """Calculate clan level based on experience"""
        experience = clan_data.get('level', {}).get('experience', 0)
        
        # Level progression: 1000 XP per level, exponential growth
        level = 1
        required_xp = 1000
        
        while experience >= required_xp and level < 10:
            experience -= required_xp
            level += 1
            required_xp = int(required_xp * 1.5)  # Exponential growth
        
        return level, experience, required_xp

    def add_clan_experience(self, clan_id, experience):
        """Add experience to a clan"""
        try:
            clan_data = self.get_clan_data(clan_id)
            current_level_data = clan_data.get('level', {})
            current_xp = current_level_data.get('experience', 0)
            
            new_xp = current_xp + experience
            new_level, remaining_xp, xp_to_next = self.calculate_clan_level({'level': {'experience': new_xp}})
            
            level_data = {
                'current_level': new_level,
                'experience': new_xp,
                'experience_to_next': xp_to_next,
                'perks_unlocked': self.level_perks.get(new_level, {}).get('perks', [])
            }
            
            self.update_clan_data(clan_id, {'level': level_data})
            leveled_up = new_level > current_level_data.get('current_level', 1)
            
            # Send level up notification to clan channel
            if leveled_up:
                try:
                    if hasattr(self, 'channels_system'):
                        # Note: Channel notifications would need to be implemented separately
                        # as this is a synchronous function
                        print(f"Clan {clan_id} leveled up from {current_level_data.get('current_level', 1)} to {new_level}")
                except Exception as e:
                    print(f"Error sending level up notification: {e}")
            
            return leveled_up
        except Exception as e:
            print(f"Error adding clan experience: {e}")
            return False

    def toggle_clan_public(self, clan_id):
        """Toggle the clan's public status"""
        try:
            clan_data = self.get_clan_data(clan_id)
            if not clan_data:
                return False, "Clan not found"

            is_public = clan_data.get('is_public', False)
            new_status = not is_public
            
            self.update_clan_data(clan_id, {
                'is_public': new_status
            })

            return True, new_status
        except Exception as e:
            print(f"Error toggling clan public status: {e}")
            return False, str(e)

def setup_clan_system(bot, get_user_data_func, update_user_data_func, db_ref):
    """Setup clan system commands"""
    
    logger.info(f"setup_clan_system: db_ref type = {type(db_ref)}")
    logger.info(f"setup_clan_system: db_ref = {db_ref}")
    logger.info(f"setup_clan_system: has child method = {hasattr(db_ref, 'child')}")
    
    clan_system = ClanSystem(bot, get_user_data_func, update_user_data_func, db_ref)
    
    # Helper function for safe interaction responses
    async def safe_interaction_response(interaction, content=None, embed=None, ephemeral=False):
        """Safely send interaction response or followup"""
        try:
            if not interaction.response.is_done():
                await interaction.response.send_message(content=content, embed=embed, ephemeral=ephemeral)
            else:
                await interaction.followup.send(content=content, embed=embed, ephemeral=ephemeral)
        except Exception as e:
            print(f"Error sending interaction response: {e}")
    
    # Only register commands if not already registered (avoid duplicates)
    command_names = [cmd.name for cmd in bot.tree.get_commands()]
    register_commands = "clan_create" not in command_names
    
    if register_commands:
        @bot.tree.command(name="clan_create", description="Create a new clan")
        @app_commands.describe(name="Name of the clan", tag="3-4 letter clan tag (optional)")
        async def clan_create(interaction: discord.Interaction, name: str, tag: str = None):
            """Create a new clan"""
            try:
                user_id = interaction.user.id
                
                # Check if user is already in a clan
                existing_clan_id, existing_clan = clan_system.get_user_clan(user_id)
                if existing_clan_id:
                    await safe_interaction_response(
                        interaction,
                        f"❌ You're already in clan '{existing_clan.get('name', 'Unknown')}'! Leave your current clan first.",
                        ephemeral=True
                    )
                    return
                
                # Validate clan name
                if len(name) < 3 or len(name) > 30:
                    await safe_interaction_response(
                        interaction,
                        "❌ Clan name must be between 3 and 30 characters!",
                        ephemeral=True
                    )
                    return
                
                # Validate tag if provided
                if tag:
                    if len(tag) < 2 or len(tag) > 5:
                        await safe_interaction_response(
                            interaction,
                            "❌ Clan tag must be between 2 and 5 characters!",
                            ephemeral=True
                        )
                        return
                    tag = tag.upper()
                
                # Check if clan name already exists
                clans_ref = clan_system.db_ref.child('clans')
                all_clans = clans_ref.get() or {}
                
                for clan_id, clan_data in all_clans.items():
                    if isinstance(clan_data, dict):
                        if clan_data.get('name', '').lower() == name.lower():
                            await safe_interaction_response(
                                interaction,
                                f"❌ Clan name '{name}' is already taken!",
                                ephemeral=True
                            )
                            return
                        if tag and clan_data.get('tag', '').upper() == tag:
                            await safe_interaction_response(
                                interaction,
                                f"❌ Clan tag '{tag}' is already taken!",
                                ephemeral=True
                            )
                            return
                
                # Create clan
                clan_id = str(uuid.uuid4())
                clan_data = {
                    'name': name,
                    'tag': tag or '',
                    'description': f"Welcome to {name}!",
                    'leader': str(user_id),
                    'officers': [],
                    'created_at': datetime.utcnow().isoformat(),
                    'last_active': datetime.utcnow().isoformat(),
                    'members': {
                        str(user_id): {
                            'role': 'leader',
                            'joined_at': datetime.utcnow().isoformat(),
                            'contributions': {
                                'total_deposited': 0,
                                'weekly_deposits': 0,
                                'last_deposit': None
                            },
                            'activity': {
                                'last_seen': datetime.utcnow().isoformat(),
                                'commands_used': 0,
                                'event_participations': 0
                            }
                        }
                    },
                    'bank': {
                        'balance': 0,
                        'total_deposits': 0,
                        'total_withdrawals': 0,
                        'weekly_deposits': 0,
                        'last_transaction': None
                    },
                    'level': {
                        'current_level': 1,
                        'experience': 0,
                        'experience_to_next': 1000,
                        'perks_unlocked': []
                    },
                    'stats': {
                        'total_net_worth': 0,
                        'member_count': 1,
                        'max_members': 10,
                        'events_won': 0,
                        'missions_completed': 0,
                        'battles_won': 0,
                        'battles_lost': 0
                    },
                    'current_event': None,
                    'missions': {
                        'active': {},
                        'completed': {}
                    },
                    'battle_data': {
                        'current_battle': None,
                        'battle_history': []
                    },
                    'settings': {
                        'is_recruiting': True,
                        'auto_accept_invites': False,
                        'min_net_worth_requirement': 0,
                        'max_daily_withdrawals': 50000,
                        'officer_permissions': {
                            'can_invite': True,
                            'can_kick': False,
                            'can_withdraw': True,
                            'withdraw_limit': 25000
                        }
                    },
                    'is_public': False  # Default to private
                }
                
                if clan_system.create_clan_data(clan_id, clan_data):
                    # Create clan channel if channels system is available
                    channel_created = False
                    try:
                        if hasattr(clan_system, 'channels_system') and interaction.guild:
                            channel = await clan_system.channels_system.create_clan_channel(
                                interaction.guild, clan_id, name, tag
                            )
                            if channel:
                                channel_created = True
                    except Exception as e:
                        print(f"Error creating clan channel: {e}")
                    
                    embed = discord.Embed(
                        title="🛡️ Clan Created Successfully!",
                        description=f"**{name}** has been established!",
                        color=discord.Color.green()
                    )
                    
                    embed.add_field(
                        name="📋 Clan Details",
                        value=f"**Name:** {name}\n**Tag:** {tag or 'None'}\n**Leader:** {interaction.user.mention}\n**Max Members:** 10",
                        inline=False
                    )
                    
                    next_steps = "• Use `/clan_invite` to invite members\n• Deposit money with `/clan_deposit`\n• Start competing in events!"
                    
                    if channel_created:
                        next_steps += "\n• Check your private clan channel for updates!"
                    
                    embed.add_field(
                        name="🚀 Next Steps",
                        value=next_steps,
                        inline=False
                    )
                    
                    embed.set_footer(text="Use /clan_info to view your clan anytime")
                    
                    await safe_interaction_response(interaction, embed=embed)
                else:
                    await safe_interaction_response(
                        interaction,
                        "❌ Failed to create clan. Please try again later.",
                        ephemeral=True
                    )
                    
            except Exception as e:
                print(f"Error in clan_create: {e}")
                await safe_interaction_response(
                    interaction,
                    "❌ An error occurred while creating the clan!",
                    ephemeral=True
                )

    @bot.tree.command(name="clan_info", description="View information about your clan")
    async def clan_info(interaction: discord.Interaction):
        """Display clan information"""
        response_sent = False
        
        try:
            user_id = interaction.user.id
            clan_id, clan_data = clan_system.get_user_clan(user_id)
            
            if not clan_id:
                await interaction.response.send_message(
                    "❌ You're not in a clan! Use `/clan_create` to create one or get invited to join.",
                    ephemeral=True
                )
                response_sent = True
                return
            
            # Calculate clan net worth
            net_worth = clan_system.calculate_clan_net_worth(clan_data)
            
            # Get level info
            level_data = clan_data.get('level', {})
            current_level = level_data.get('current_level', 1)
            current_xp = level_data.get('experience', 0)
            xp_to_next = level_data.get('experience_to_next', 1000)
            
            # Get member count
            member_count = len(clan_data.get('members', {}))
            max_members = clan_system.level_perks.get(current_level, {}).get('max_members', 10)
            
            embed = discord.Embed(
                title=f"🛡️ {clan_data.get('name', 'Unknown Clan')}",
                description=clan_data.get('description', 'No description'),
                color=discord.Color.blue()
            )
            
            if clan_data.get('tag'):
                embed.add_field(
                    name="🏷️ Tag",
                    value=f"[{clan_data['tag']}]",
                    inline=True
                )
            
            embed.add_field(
                name="👑 Leader",
                value=f"<@{clan_data.get('leader', 'Unknown')}>",
                inline=True
            )
            
            embed.add_field(
                name="👥 Members",
                value=f"{member_count}/{max_members}",
                inline=True
            )
            
            embed.add_field(
                name="💰 Clan Bank",
                value=f"${clan_data.get('bank', {}).get('balance', 0):,.2f}",
                inline=True
            )
            
            embed.add_field(
                name="💎 Net Worth",
                value=f"${net_worth:,.2f}",
                inline=True
            )
            
            embed.add_field(
                name="⭐ Level",
                value=f"Level {current_level}\n{current_xp:,}/{xp_to_next:,} XP",
                inline=True
            )
            
            # Show stats
            stats = clan_data.get('stats', {})
            embed.add_field(
                name="📊 Statistics",
                value=f"🏆 Events Won: {stats.get('events_won', 0)}\n✅ Missions: {stats.get('missions_completed', 0)}\n⚔️ Battles: {stats.get('battles_won', 0)}W/{stats.get('battles_lost', 0)}L",
                inline=True
            )
            
            # Show current event
            current_event = clan_data.get('current_event')
            if current_event:
                embed.add_field(
                    name="🎯 Current Event",
                    value=f"{current_event.get('name', 'Unknown')}\nPoints: {current_event.get('points', 0):,}",
                    inline=True
                )
            
            # Show perks
            perks = level_data.get('perks_unlocked', [])
            if perks:
                perk_text = '\n'.join([f"• {perk.replace('_', ' ').title()}" for perk in perks])
                embed.add_field(
                    name="🎁 Active Perks",
                    value=perk_text,
                    inline=False
                )
            
            embed.set_footer(text=f"Created: {clan_data.get('created_at', 'Unknown')[:10]}")
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            print(f"Error in clan_info: {e}")
            if not response_sent:
                try:
                    # First try the standard response
                    await interaction.response.send_message(
                        "❌ An error occurred while fetching clan information!",
                        ephemeral=True
                    )
                except discord.errors.InteractionResponded:
                    # If the interaction was already responded to, use followup
                    try:
                        await interaction.followup.send(
                            "❌ An error occurred while fetching clan information!",
                            ephemeral=True
                        )
                    except Exception as followup_error:
                        # If followup also fails, just log it
                        print(f"Error sending followup: {followup_error}")
                except Exception as interaction_error:
                    # Handle any other interaction response errors
                    print(f"Error responding to interaction: {interaction_error}")
                    try:
                        # Try using followup as a fallback
                        await interaction.followup.send(
                            "❌ An error occurred while fetching clan information!",
                            ephemeral=True
                        )
                    except Exception:
                        # If all else fails, just log the error
                        print("Failed to send error message to user")

    @bot.tree.command(name="clan_invite", description="Invite a user to your clan")
    @app_commands.describe(user="User to invite to your clan")
    async def clan_invite(interaction: discord.Interaction, user: discord.User):
        """Invite a user to the clan"""
        response_sent = False
        
        try:
            user_id = interaction.user.id
            target_id = user.id
            
            # Check if inviter is in a clan
            clan_id, clan_data = clan_system.get_user_clan(user_id)
            if not clan_id:
                await interaction.response.send_message(
                    "❌ You're not in a clan! Create one first with `/clan_create`.",
                    ephemeral=True
                )
                response_sent = True
                return
            
            # Check if user has permission to invite
            member_role = clan_data.get('members', {}).get(str(user_id), {}).get('role', 'member')
            if member_role not in ['leader', 'officer']:
                await interaction.response.send_message(
                    "❌ Only clan leaders and officers can invite members!",
                    ephemeral=True
                )
                return
            
            # Check if target is already in a clan
            target_clan_id, target_clan = clan_system.get_user_clan(target_id)
            if target_clan_id:
                await interaction.response.send_message(
                    f"❌ {user.mention} is already in clan '{target_clan.get('name', 'Unknown')}'!",
                    ephemeral=True
                )
                return
            
            # Check if clan is full
            current_members = len(clan_data.get('members', {}))
            max_members = clan_system.level_perks.get(
                clan_data.get('level', {}).get('current_level', 1), 
                {}
            ).get('max_members', 10)
            
            if current_members >= max_members:
                await interaction.response.send_message(
                    f"❌ Clan is full! ({current_members}/{max_members} members)\nLevel up your clan to increase member limit.",
                    ephemeral=True
                )
                return
            
            # Add user to clan
            new_member_data = {
                'role': 'member',
                'joined_at': datetime.utcnow().isoformat(),
                'contributions': {
                    'total_deposited': 0,
                    'weekly_deposits': 0,
                    'last_deposit': None
                },
                'activity': {
                    'last_seen': datetime.utcnow().isoformat(),
                    'commands_used': 0,
                    'event_participations': 0
                }
            }
            
            # Update clan data
            updates = {
                f'members/{target_id}': new_member_data,
                'stats/member_count': current_members + 1,
                'last_active': datetime.utcnow().isoformat()
            }
            
            if clan_system.update_clan_data(clan_id, updates):
                # Log the member join action
                clan_system.log_clan_action(clan_id, "MEMBER_JOINED", f"<@{target_id}> joined the clan (invited by <@{user_id}>)")
                
                # Add member to clan channel
                try:
                    if hasattr(clan_system, 'channels_system') and interaction.guild:
                        await clan_system.channels_system.add_member_to_channel(
                            interaction.guild, clan_id, target_id
                        )
                        
                        # Send notification to clan channel
                        await clan_system.channels_system.notify_new_member(
                            clan_id, user.display_name, interaction.user.display_name
                        )
                except Exception as e:
                    print(f"Error adding member to clan channel: {e}")
                
                # Add clan XP for new member
                clan_system.add_clan_experience(clan_id, 100)
                
                embed = discord.Embed(
                    title="🎉 Member Invited Successfully!",
                    description=f"{user.mention} has been invited to **{clan_data.get('name', 'Unknown')}**!",
                    color=discord.Color.green()
                )
                
                embed.add_field(
                    name="📋 Clan Info",
                    value=f"**Members:** {current_members + 1}/{max_members}\n**Clan Level:** {clan_data.get('level', {}).get('current_level', 1)}",
                    inline=False
                )
                
                embed.add_field(
                    name="🎁 Welcome Bonus",
                    value="• +100 Clan XP earned\n• Access to clan events\n• Clan bank privileges",
                    inline=False
                )
                
                await interaction.response.send_message(embed=embed)
            else:
                await interaction.response.send_message(
                    "❌ Failed to invite user. Please try again later.",
                    ephemeral=True
                )
                
        except Exception as e:
            print(f"Error in clan_invite: {e}")
            if not response_sent:
                try:
                    # First try the standard response
                    await interaction.response.send_message(
                        "❌ An error occurred while inviting the user!",
                        ephemeral=True
                    )
                except discord.errors.InteractionResponded:
                    # If the interaction was already responded to, use followup
                    try:
                        await interaction.followup.send(
                            "❌ An error occurred while inviting the user!",
                            ephemeral=True
                        )
                    except Exception as followup_error:
                        # If followup also fails, just log it
                        print(f"Error sending followup: {followup_error}")
                except Exception as interaction_error:
                    # Handle any other interaction response errors
                    print(f"Error responding to interaction: {interaction_error}")
                    try:
                        # Try using followup as a fallback
                        await interaction.followup.send(
                            "❌ An error occurred while inviting the user!",
                            ephemeral=True
                        )
                    except Exception:
                        # If all else fails, just log the error
                        print("Failed to send error message to user")

    @bot.tree.command(name="clan_deposit", description="Deposit money into your clan bank")
    @app_commands.describe(amount="Amount to deposit into clan bank")
    async def clan_deposit(interaction: discord.Interaction, amount: float):
        """Deposit money into clan bank"""
        response_sent = False
        
        try:
            user_id = interaction.user.id
            
            # Check if user is in a clan
            clan_id, clan_data = clan_system.get_user_clan(user_id)
            if not clan_id:
                await interaction.response.send_message(
                    "❌ You're not in a clan! Join one first.",
                    ephemeral=True
                )
                response_sent = True
                return
            
            # Validate amount
            if amount <= 0:
                await interaction.response.send_message(
                    "❌ Amount must be greater than 0!",
                    ephemeral=True
                )
                response_sent = True
                return
            
            # Check user's wallet balance
            user_data = clan_system.get_user_data(user_id)
            if not user_data or user_data.get('wallet', 0) < amount:
                await interaction.response.send_message(
                    f"❌ Insufficient funds! You have ${user_data.get('wallet', 0):,.2f} in your wallet.",
                    ephemeral=True
                )
                response_sent = True
                return
            
            # Check daily withdrawal limits
            settings = clan_data.get('settings', {})
            max_daily_deposit = settings.get('max_daily_deposits', 100000)
            
            # Get today's deposits for user
            today = datetime.utcnow().date().isoformat()
            member_data = clan_data.get('members', {}).get(str(user_id), {})
            daily_deposits = member_data.get('contributions', {}).get('daily_deposits', {})
            today_deposits = daily_deposits.get(today, 0)
            
            if today_deposits + amount > max_daily_deposit:
                await interaction.response.send_message(
                    f"❌ Daily deposit limit exceeded! You can deposit ${max_daily_deposit - today_deposits:,.2f} more today.",
                    ephemeral=True
                )
                response_sent = True
                return
            
            # Update user's wallet
            user_data['wallet'] -= amount
            clan_system.update_user_data(user_id, user_data)
            
            # Update clan bank and member contributions
            current_bank = clan_data.get('bank', {}).get('balance', 0)
            total_deposits = clan_data.get('bank', {}).get('total_deposits', 0)
            weekly_deposits = clan_data.get('bank', {}).get('weekly_deposits', 0)
            
            # Update member contribution data
            member_contributions = member_data.get('contributions', {})
            member_contributions['total_deposited'] = member_contributions.get('total_deposited', 0) + amount
            member_contributions['weekly_deposits'] = member_contributions.get('weekly_deposits', 0) + amount
            member_contributions['last_deposit'] = datetime.utcnow().isoformat()
            
            # Update daily deposits tracking
            if 'daily_deposits' not in member_contributions:
                member_contributions['daily_deposits'] = {}
            member_contributions['daily_deposits'][today] = today_deposits + amount
            
            # Update clan data
            updates = {
                'bank/balance': current_bank + amount,
                'bank/total_deposits': total_deposits + amount,
                'bank/weekly_deposits': weekly_deposits + amount,
                'bank/last_transaction': datetime.utcnow().isoformat(),
                f'members/{user_id}/contributions': member_contributions,
                'last_active': datetime.utcnow().isoformat()
            }
            
            if clan_system.update_clan_data(clan_id, updates):
                # Log the deposit action
                clan_system.log_clan_action(clan_id, "DEPOSIT", f"<@{user_id}> deposited ${amount:,.2f} to clan bank")
                
                # Update quest progress for deposits
                try:
                    if hasattr(clan_system, 'quests_system'):
                        clan_system.quests_system.update_quest_progress(clan_id, "deposits", amount)
                except:
                    pass
                
                # Add clan XP for contribution
                xp_gained = int(amount / 1000)  # 1 XP per $1000 deposited
                if xp_gained > 0:
                    clan_system.add_clan_experience(clan_id, xp_gained)
                
                embed = discord.Embed(
                    title="💰 Deposit Successful!",
                    description=f"You deposited **${amount:,.2f}** into the clan bank!",
                    color=discord.Color.green()
                )
                
                embed.add_field(
                    name="🏦 Clan Bank",
                    value=f"**New Balance:** ${current_bank + amount:,.2f}\n**Your Total Contributions:** ${member_contributions['total_deposited']:,.2f}",
                    inline=False
                )
                
                embed.add_field(
                    name="💎 Your Wallet",
                    value=f"**Remaining:** ${user_data['wallet']:,.2f}",
                    inline=True
                )
                
                if xp_gained > 0:
                    embed.add_field(
                        name="⭐ Clan XP Gained",
                        value=f"+{xp_gained:,} XP",
                        inline=True
                    )
                
                await interaction.response.send_message(embed=embed)
                response_sent = True
            else:
                # Refund user if clan update failed
                user_data['wallet'] += amount
                clan_system.update_user_data(user_id, user_data)
                await interaction.response.send_message(
                    "❌ Failed to deposit. Please try again later.",
                    ephemeral=True
                )
                response_sent = True
                
        except Exception as e:
            print(f"Error in clan_deposit: {e}")
            # Only send error response if we haven't already sent one
            if not response_sent:
                try:
                    # First try the standard response
                    await interaction.response.send_message(
                        "❌ An error occurred while depositing!",
                        ephemeral=True
                    )
                except discord.errors.InteractionResponded:
                    # If the interaction was already responded to, use followup
                    try:
                        await interaction.followup.send(
                            "❌ An error occurred while depositing!",
                            ephemeral=True
                        )
                    except Exception as followup_error:
                        # If followup also fails, just log it
                        print(f"Error sending followup: {followup_error}")
                except Exception as interaction_error:
                    # Handle any other interaction response errors
                    print(f"Error responding to interaction: {interaction_error}")
                    try:
                        # Try using followup as a fallback
                        await interaction.followup.send(
                            "❌ An error occurred while depositing!",
                            ephemeral=True
                        )
                    except Exception:
                        # If all else fails, just log the error
                        print("Failed to send error message to user")

    @bot.tree.command(name="clan_withdraw", description="Withdraw money from your clan bank")
    @app_commands.describe(amount="Amount to withdraw from clan bank")
    async def clan_withdraw(interaction: discord.Interaction, amount: float):
        """Withdraw money from clan bank"""
        response_sent = False
        
        try:
            user_id = interaction.user.id
            
            # Check if user is in a clan
            clan_id, clan_data = clan_system.get_user_clan(user_id)
            if not clan_id:
                await interaction.response.send_message(
                    "❌ You're not in a clan! Join one first.",
                    ephemeral=True
                )
                response_sent = True
                return
            
            # Validate amount
            if amount <= 0:
                await interaction.response.send_message(
                    "❌ Amount must be greater than 0!",
                    ephemeral=True
                )
                response_sent = True
                return
            
            # Check user's role and permissions
            member_data = clan_data.get('members', {}).get(str(user_id), {})
            user_role = member_data.get('role', 'member')
            
            settings = clan_data.get('settings', {})
            officer_perms = settings.get('officer_permissions', {})
            
            # Check withdrawal permissions
            if user_role == 'member':
                await interaction.response.send_message(
                    "❌ Only clan leaders and officers can withdraw from the clan bank!",
                    ephemeral=True
                )
                response_sent = True
                return
            
            # Check withdrawal limits for officers
            if user_role == 'officer':
                if not officer_perms.get('can_withdraw', True):
                    await interaction.response.send_message(
                        "❌ Officers don't have withdrawal permissions in this clan!",
                        ephemeral=True
                    )
                    response_sent = True
                    return
                
                withdraw_limit = officer_perms.get('withdraw_limit', 25000)
                if amount > withdraw_limit:
                    await interaction.response.send_message(
                        f"❌ Officers can only withdraw up to ${withdraw_limit:,.2f} at a time!",
                        ephemeral=True
                    )
                    response_sent = True
                    return
            
            # Check clan bank balance
            current_bank = clan_data.get('bank', {}).get('balance', 0)
            if current_bank < amount:
                await interaction.response.send_message(
                    f"❌ Insufficient clan bank funds! Bank balance: ${current_bank:,.2f}",
                    ephemeral=True
                )
                response_sent = True
                return
            
            # Check daily withdrawal limits
            max_daily_withdrawals = settings.get('max_daily_withdrawals', 50000)
            today = datetime.utcnow().date().isoformat()
            
            # Get today's withdrawals
            daily_withdrawals = clan_data.get('bank', {}).get('daily_withdrawals', {})
            today_withdrawals = daily_withdrawals.get(today, 0)
            
            if today_withdrawals + amount > max_daily_withdrawals:
                await interaction.response.send_message(
                    f"❌ Daily withdrawal limit exceeded! ${max_daily_withdrawals - today_withdrawals:,.2f} remaining today.",
                    ephemeral=True
                )
                response_sent = True
                return
            
            # Update user's wallet
            user_data = clan_system.get_user_data(user_id)
            user_data['wallet'] = user_data.get('wallet', 0) + amount
            clan_system.update_user_data(user_id, user_data)
            
            # Update clan bank
            total_withdrawals = clan_data.get('bank', {}).get('total_withdrawals', 0)
            
            # Update daily withdrawals tracking
            if 'daily_withdrawals' not in clan_data.get('bank', {}):
                daily_withdrawals = {}
            daily_withdrawals[today] = today_withdrawals + amount
            
            updates = {
                'bank/balance': current_bank - amount,
                'bank/total_withdrawals': total_withdrawals + amount,
                'bank/last_transaction': datetime.utcnow().isoformat(),
                'bank/daily_withdrawals': daily_withdrawals,
                'last_active': datetime.utcnow().isoformat()
            }
            
            if clan_system.update_clan_data(clan_id, updates):
                # Log the withdrawal action
                clan_system.log_clan_action(clan_id, "WITHDRAW", f"<@{user_id}> withdrew ${amount:,.2f} from clan bank")
                
                embed = discord.Embed(
                    title="💸 Withdrawal Successful!",
                    description=f"You withdrew **${amount:,.2f}** from the clan bank!",
                    color=discord.Color.orange()
                )
                
                embed.add_field(
                    name="🏦 Clan Bank",
                    value=f"**New Balance:** ${current_bank - amount:,.2f}",
                    inline=False
                )
                
                embed.add_field(
                    name="💎 Your Wallet",
                    value=f"**New Balance:** ${user_data['wallet']:,.2f}",
                    inline=True
                )
                
                embed.add_field(
                    name="📊 Daily Limit",
                    value=f"**Used:** ${today_withdrawals + amount:,.2f}/${max_daily_withdrawals:,.2f}",
                    inline=True
                )
                
                await interaction.response.send_message(embed=embed)
                response_sent = True
            else:
                # Refund user if clan update failed
                user_data['wallet'] -= amount
                clan_system.update_user_data(user_id, user_data)
                await interaction.response.send_message(
                    "❌ Failed to withdraw. Please try again later.",
                    ephemeral=True
                )
                response_sent = True
                
        except Exception as e:
            print(f"Error in clan_withdraw: {e}")
            # Only send error response if we haven't already sent one
            if not response_sent:
                try:
                    await interaction.response.send_message(
                        "❌ An error occurred while withdrawing!",
                        ephemeral=True
                    )
                except discord.errors.InteractionResponded:
                    # If interaction was already responded to, use followup
                    await interaction.followup.send(
                        "❌ An error occurred while withdrawing!",
                        ephemeral=True
                    )

    @bot.tree.command(name="clan_leaderboard", description="View the clan leaderboard")
    async def clan_leaderboard(interaction: discord.Interaction):
        """Display clan leaderboard"""
        response_sent = False
        try:
            # Get all clans
            clans_ref = clan_system.db_ref.child('clans')
            all_clans = clans_ref.get() or {}
            
            if not all_clans:
                await interaction.response.send_message(
                    "❌ No clans found! Be the first to create one with `/clan_create`.",
                    ephemeral=True
                )
                response_sent = True
                return
            
            # Calculate net worth for each clan and sort
            clan_rankings = []
            for clan_id, clan_data in all_clans.items():
                if isinstance(clan_data, dict):
                    net_worth = await clan_system.calculate_clan_net_worth(clan_data)
                    clan_rankings.append({
                        'id': clan_id,
                        'name': clan_data.get('name', 'Unknown'),
                        'tag': clan_data.get('tag', ''),
                        'net_worth': net_worth,
                        'members': len(clan_data.get('members', {})),
                        'level': clan_data.get('level', {}).get('current_level', 1),
                        'bank': clan_data.get('bank', {}).get('balance', 0),
                        'events_won': clan_data.get('stats', {}).get('events_won', 0)
                    })
            
            # Sort by net worth
            clan_rankings.sort(key=lambda x: x['net_worth'], reverse=True)
            
            # Create embed
            embed = discord.Embed(
                title="🏆 Clan Leaderboard",
                description="Top clans ranked by total net worth",
                color=discord.Color.gold()
            )
            
            # Add top 10 clans
            leaderboard_text = []
            for i, clan in enumerate(clan_rankings[:10]):
                rank_emoji = ["🥇", "🥈", "🥉"][i] if i < 3 else f"{i+1}."
                tag_text = f"[{clan['tag']}] " if clan['tag'] else ""
                
                leaderboard_text.append(
                    f"{rank_emoji} {tag_text}**{clan['name']}**\n"
                    f"   💎 ${clan['net_worth']:,.0f} • 👥 {clan['members']} • ⭐ Lv.{clan['level']} • 🏆 {clan['events_won']}"
                )
            
            if leaderboard_text:
                embed.add_field(
                    name="🏅 Rankings",
                    value="\n\n".join(leaderboard_text),
                    inline=False
                )
            
            # Add user's clan ranking if they're in one
            user_clan_id, user_clan_data = clan_system.get_user_clan(interaction.user.id)
            if user_clan_id:
                user_clan_rank = None
                for i, clan in enumerate(clan_rankings):
                    if clan['id'] == user_clan_id:
                        user_clan_rank = i + 1
                        break
                
                if user_clan_rank:
                    embed.add_field(
                        name="📍 Your Clan Ranking",
                        value=f"**{user_clan_data.get('name', 'Unknown')}** is ranked #{user_clan_rank} out of {len(clan_rankings)} clans",
                        inline=False
                    )
            
            embed.set_footer(text="Rankings update in real-time based on clan net worth")
            
            await interaction.response.send_message(embed=embed)
            response_sent = True
            
        except Exception as e:
            print(f"Error in clan_leaderboard: {e}")
            # Only send error response if we haven't already sent one
            if not response_sent:
                try:
                    await interaction.response.send_message(
                        "❌ An error occurred while loading the leaderboard!",
                        ephemeral=True
                    )
                except discord.errors.InteractionResponded:
                    # If interaction was already responded to, use followup
                    await interaction.followup.send(
                        "❌ An error occurred while loading the leaderboard!",
                        ephemeral=True
                    )

    return clan_system
