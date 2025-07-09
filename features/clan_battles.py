import discord
from discord.ext import commands
from discord import app_commands
from datetime import datetime, timedelta
import uuid
import random

class ClanBattles:
    def __init__(self, clan_system):
        self.clan_system = clan_system
        
        # Battle formats and their configurations
        self.battle_formats = {
            "total_profit": {
                "name": "Total Profit",
                "description": "Combined profit from all trading activities",
                "emoji": "💰",
                "metric": "total_profit",
                "duration_hours": [24, 48, 72],
                "difficulty": "medium"
            },
            "stock_roi": {
                "name": "Stock ROI",
                "description": "Best return on investment percentage",
                "emoji": "📈",
                "metric": "stock_roi",
                "duration_hours": [24, 48, 72],
                "difficulty": "hard"
            },
            "dice_streaks": {
                "name": "Dice Streaks",
                "description": "Longest winning streaks in dice games",
                "emoji": "🎲",
                "metric": "dice_streaks",
                "duration_hours": [12, 24, 48],
                "difficulty": "easy"
            },
            "gem_collection": {
                "name": "Gem Collection",
                "description": "Total gems collected by all members",
                "emoji": "💎",
                "metric": "gem_collection",
                "duration_hours": [24, 48, 72],
                "difficulty": "medium"
            },
            "nft_trading": {
                "name": "NFT Trading",
                "description": "Most NFTs traded with profit",
                "emoji": "🖼️",
                "metric": "nft_trading",
                "duration_hours": [48, 72, 96],
                "difficulty": "hard"
            },
            "salary_farming": {
                "name": "Salary Farming",
                "description": "Total salary claims by all members",
                "emoji": "💼",
                "metric": "salary_farming",
                "duration_hours": [24, 48, 72],
                "difficulty": "easy"
            }
        }
        
        # Battle buffs that winners can receive
        self.battle_buffs = {
            "salary_bonus": {
                "name": "Salary Bonus",
                "description": "1.2x salary bonus",
                "emoji": "💸",
                "effect": "salary_bonus",
                "value": 0.2
            },
            "gem_chance": {
                "name": "Gem Chance",
                "description": "+10% gem chance",
                "emoji": "💎",
                "effect": "gem_chance",
                "value": 0.10
            },
            "daily_lootbox": {
                "name": "Daily Lootbox",
                "description": "Free daily lootbox",
                "emoji": "🎁",
                "effect": "daily_lootbox",
                "value": 1
            }
        }
        
        # Battle rewards based on duration and difficulty
        self.battle_rewards = {
            "winner": {
                "easy": {
                    12: {"clan_xp": 500, "clan_bank": 25000, "gems_per_member": 20, "buff_duration": 24},
                    24: {"clan_xp": 1000, "clan_bank": 50000, "gems_per_member": 30, "buff_duration": 48},
                    48: {"clan_xp": 2000, "clan_bank": 100000, "gems_per_member": 50, "buff_duration": 72}
                },
                "medium": {
                    24: {"clan_xp": 1500, "clan_bank": 75000, "gems_per_member": 40, "buff_duration": 48},
                    48: {"clan_xp": 3000, "clan_bank": 150000, "gems_per_member": 60, "buff_duration": 72},
                    72: {"clan_xp": 4500, "clan_bank": 225000, "gems_per_member": 80, "buff_duration": 96}
                },
                "hard": {
                    24: {"clan_xp": 2500, "clan_bank": 125000, "gems_per_member": 60, "buff_duration": 72},
                    48: {"clan_xp": 5000, "clan_bank": 250000, "gems_per_member": 100, "buff_duration": 96},
                    72: {"clan_xp": 7500, "clan_bank": 375000, "gems_per_member": 150, "buff_duration": 120},
                    96: {"clan_xp": 10000, "clan_bank": 500000, "gems_per_member": 200, "buff_duration": 144}
                }
            },
            "loser": {
                "easy": {
                    12: {"clan_xp": 100, "clan_bank": 5000, "gems_per_member": 5},
                    24: {"clan_xp": 200, "clan_bank": 10000, "gems_per_member": 10},
                    48: {"clan_xp": 400, "clan_bank": 20000, "gems_per_member": 15}
                },
                "medium": {
                    24: {"clan_xp": 300, "clan_bank": 15000, "gems_per_member": 10},
                    48: {"clan_xp": 600, "clan_bank": 30000, "gems_per_member": 20},
                    72: {"clan_xp": 900, "clan_bank": 45000, "gems_per_member": 25}
                },
                "hard": {
                    24: {"clan_xp": 500, "clan_bank": 25000, "gems_per_member": 15},
                    48: {"clan_xp": 1000, "clan_bank": 50000, "gems_per_member": 30},
                    72: {"clan_xp": 1500, "clan_bank": 75000, "gems_per_member": 40},
                    96: {"clan_xp": 2000, "clan_bank": 100000, "gems_per_member": 50}
                }
            }
        }
        
        # Additional battle buffs
        self.battle_buffs.update({
            "profit_boost": {
                "name": "Profit Boost",
                "description": "+25% to all trading profits",
                "emoji": "💰",
                "effect": "trading_multiplier",
                "value": 0.25
            },
            "gem_multiplier": {
                "name": "Gem Multiplier",
                "description": "+50% gem rewards",
                "emoji": "💎",
                "effect": "gem_multiplier",
                "value": 0.50
            },
            "salary_boost": {
                "name": "Salary Boost",
                "description": "+20% salary for all members",
                "emoji": "💼",
                "effect": "salary_multiplier",
                "value": 0.20
            },
            "xp_boost": {
                "name": "XP Boost",
                "description": "+30% clan XP gain",
                "emoji": "⭐",
                "effect": "xp_multiplier",
                "value": 0.30
            },
            "lucky_streak": {
                "name": "Lucky Streak",
                "description": "+15% success rate on all activities",
                "emoji": "🍀",
                "effect": "luck_multiplier",
                "value": 0.15
            }
        })

    def get_battle_data(self, battle_id):
        """Get battle data from Firebase"""
        try:
            battle_ref = self.clan_system.db_ref.child('clan_battles').child(battle_id)
            return battle_ref.get() or {}
        except Exception as e:
            print(f"Error getting battle data: {e}")
            return {}

    def update_battle_data(self, battle_id, data):
        """Update battle data in Firebase"""
        try:
            battle_ref = self.clan_system.db_ref.child('clan_battles').child(battle_id)
            battle_ref.update(data)
            return True
        except Exception as e:
            print(f"Error updating battle data: {e}")
            return False

    def create_battle_data(self, battle_id, data):
        """Create new battle data in Firebase"""
        try:
            battle_ref = self.clan_system.db_ref.child('clan_battles').child(battle_id)
            battle_ref.set(data)
            return True
        except Exception as e:
            print(f"Error creating battle data: {e}")
            return False

    def calculate_battle_score(self, clan_data, battle_format, start_time):
        """Calculate clan's score for a specific battle format"""
        try:
            members = clan_data.get('members', {})
            total_score = 0
            
            # This is a simplified scoring system
            # In a real implementation, you'd track actual metrics during battle period
            
            if battle_format == "total_profit":
                # Calculate total profit from all sources
                for member_id in members:
                    # This would track actual profits during battle period
                    total_score += random.randint(1000, 10000)
            
            elif battle_format == "stock_roi":
                # Calculate best ROI percentage
                best_roi = 0
                for member_id in members:
                    member_roi = random.uniform(0.05, 0.50)  # 5% to 50% ROI
                    if member_roi > best_roi:
                        best_roi = member_roi
                total_score = int(best_roi * 10000)  # Convert to points
            
            elif battle_format == "dice_streaks":
                # Calculate longest winning streaks
                for member_id in members:
                    streak = random.randint(1, 15)
                    total_score += streak
            
            elif battle_format == "gem_collection":
                # Calculate total gems collected
                for member_id in members:
                    total_score += random.randint(10, 100)
            
            elif battle_format == "nft_trading":
                # Calculate NFT trading profits
                for member_id in members:
                    total_score += random.randint(500, 5000)
            
            elif battle_format == "salary_farming":
                # Calculate total salary claims
                for member_id in members:
                    total_score += random.randint(1, 5)  # Claims during battle
            
            return total_score
            
        except Exception as e:
            print(f"Error calculating battle score: {e}")
            return 0

    def get_clan_by_name(self, clan_name):
        """Find clan by name"""
        try:
            clans_ref = self.clan_system.db_ref.child('clans')
            all_clans = clans_ref.get() or {}
            
            for clan_id, clan_data in all_clans.items():
                if isinstance(clan_data, dict):
                    if clan_data.get('name', '').lower() == clan_name.lower():
                        return clan_id, clan_data
                    # Also check by tag
                    if clan_data.get('tag', '').lower() == clan_name.lower():
                        return clan_id, clan_data
            
            return None, None
        except Exception as e:
            print(f"Error finding clan by name: {e}")
            return None, None

    def award_battle_rewards(self, clan_id, rewards, is_winner=True):
        """Award battle rewards to a clan"""
        try:
            clan_data = self.clan_system.get_clan_data(clan_id)
            
            # Award clan XP
            if 'clan_xp' in rewards:
                self.clan_system.add_clan_experience(clan_id, rewards['clan_xp'])
            
            # Award clan bank
            if 'clan_bank' in rewards:
                current_bank = clan_data.get('bank', {}).get('balance', 0)
                self.clan_system.update_clan_data(clan_id, {
                    'bank/balance': current_bank + rewards['clan_bank']
                })
            
            # Award gems per member
            if 'gems_per_member' in rewards:
                members = clan_data.get('members', {})
                for member_id in members:
                    try:
                        user_data = self.clan_system.get_user_data(int(member_id))
                        if user_data:
                            user_data['gems'] = user_data.get('gems', 0) + rewards['gems_per_member']
                            self.clan_system.update_user_data(int(member_id), user_data)
                    except:
                        pass
            
            # Award temporary buffs (only for winners)
            if is_winner and 'buff_duration' in rewards:
                buff_types = list(self.battle_buffs.keys())
                buff_expires = datetime.utcnow() + timedelta(hours=rewards['buff_duration'])
                
                current_buffs = clan_data.get('active_buffs', {})
                for buff_type in buff_types:
                    current_buffs[buff_type] = {
                        'expires_at': buff_expires.isoformat(),
                        'duration_hours': rewards['buff_duration'],
                        'effect': self.battle_buffs[buff_type]
                    }
                
                self.clan_system.update_clan_data(clan_id, {
                    'active_buffs': current_buffs
                })
            
            # Update battle stats
            if is_winner:
                wins = clan_data.get('stats', {}).get('battles_won', 0)
                self.clan_system.update_clan_data(clan_id, {'stats/battles_won': wins + 1})
            else:
                losses = clan_data.get('stats', {}).get('battles_lost', 0)
                self.clan_system.update_clan_data(clan_id, {'stats/battles_lost': losses + 1})
            
            return True
            
        except Exception as e:
            print(f"Error awarding battle rewards: {e}")
            return False

def setup_clan_battles(bot, clan_system):
    """Setup clan battles system"""
    
    battles_system = ClanBattles(clan_system)
    
    @bot.tree.command(name="clan_challenge", description="Challenge another clan to battle")
    @app_commands.describe(
        clan_name="Name or tag of the clan to challenge",
        battle_format="Type of battle to challenge them to",
        duration_hours="Duration of the battle in hours"
    )
    @app_commands.choices(battle_format=[
        app_commands.Choice(name="Total Profit 💰", value="total_profit"),
        app_commands.Choice(name="Stock ROI 📈", value="stock_roi"),
        app_commands.Choice(name="Dice Streaks 🎲", value="dice_streaks"),
        app_commands.Choice(name="Gem Collection 💎", value="gem_collection"),
        app_commands.Choice(name="NFT Trading 🖼️", value="nft_trading"),
        app_commands.Choice(name="Salary Farming 💼", value="salary_farming")
    ])
    @app_commands.choices(duration_hours=[
        app_commands.Choice(name="12 hours", value=12),
        app_commands.Choice(name="24 hours", value=24),
        app_commands.Choice(name="48 hours", value=48),
        app_commands.Choice(name="72 hours", value=72),
        app_commands.Choice(name="96 hours", value=96)
    ])
    async def clan_challenge(interaction: discord.Interaction, clan_name: str, battle_format: str, duration_hours: int):
        """Challenge another clan to battle"""
        try:
            user_id = interaction.user.id
            
            # Check if user is in a clan
            challenger_clan_id, challenger_clan_data = clan_system.get_user_clan(user_id)
            if not challenger_clan_id:
                await interaction.response.send_message(
                    "❌ You must be in a clan to challenge other clans!",
                    ephemeral=True
                )
                return
            
            # Check if user has permission to challenge
            user_role = challenger_clan_data.get('members', {}).get(str(user_id), {}).get('role', 'member')
            if user_role not in ['leader', 'officer']:
                await interaction.response.send_message(
                    "❌ Only clan leaders and officers can challenge other clans!",
                    ephemeral=True
                )
                return
            
            # Find target clan
            target_clan_id, target_clan_data = battles_system.get_clan_by_name(clan_name)
            if not target_clan_id:
                await interaction.response.send_message(
                    f"❌ Clan '{clan_name}' not found!",
                    ephemeral=True
                )
                return
            
            # Check if challenging own clan
            if target_clan_id == challenger_clan_id:
                await interaction.response.send_message(
                    "❌ You cannot challenge your own clan!",
                    ephemeral=True
                )
                return
            
            # Check if battle format is valid
            if battle_format not in battles_system.battle_formats:
                await interaction.response.send_message(
                    "❌ Invalid battle format!",
                    ephemeral=True
                )
                return
            
            # Check if duration is valid for this format
            format_config = battles_system.battle_formats[battle_format]
            if duration_hours not in format_config['duration_hours']:
                valid_durations = ", ".join([f"{h}h" for h in format_config['duration_hours']])
                await interaction.response.send_message(
                    f"❌ Invalid duration for {format_config['name']}! Valid durations: {valid_durations}",
                    ephemeral=True
                )
                return
            
            # Check if either clan is already in a battle
            active_battles = clan_system.db_ref.child('clan_battles').order_by_child('status').equal_to('active').get() or {}
            
            for battle_id, battle_data in active_battles.items():
                if isinstance(battle_data, dict):
                    if (battle_data.get('challenger_clan_id') == challenger_clan_id or 
                        battle_data.get('opponent_clan_id') == challenger_clan_id or
                        battle_data.get('challenger_clan_id') == target_clan_id or 
                        battle_data.get('opponent_clan_id') == target_clan_id):
                        await interaction.response.send_message(
                            "❌ One of the clans is already in an active battle!",
                            ephemeral=True
                        )
                        return
            
            # Create battle challenge
            battle_id = str(uuid.uuid4())
            battle_data = {
                'battle_id': battle_id,
                'challenger_clan_id': challenger_clan_id,
                'challenger_clan_name': challenger_clan_data.get('name', 'Unknown'),
                'opponent_clan_id': target_clan_id,
                'opponent_clan_name': target_clan_data.get('name', 'Unknown'),
                'battle_format': battle_format,
                'duration_hours': duration_hours,
                'status': 'pending',
                'created_at': datetime.utcnow().isoformat(),
                'created_by': str(user_id),
                'expires_at': (datetime.utcnow() + timedelta(hours=24)).isoformat(),  # 24h to accept
                'challenger_score': 0,
                'opponent_score': 0
            }
            
            if battles_system.create_battle_data(battle_id, battle_data):
                format_info = battles_system.battle_formats[battle_format]
                
                embed = discord.Embed(
                    title="⚔️ Clan Battle Challenge Sent!",
                    description=f"**{challenger_clan_data.get('name')}** has challenged **{target_clan_data.get('name')}** to battle!",
                    color=discord.Color.orange()
                )
                
                embed.add_field(
                    name="🎯 Battle Details",
                    value=f"**Format:** {format_info['emoji']} {format_info['name']}\\n**Duration:** {duration_hours} hours\\n**Description:** {format_info['description']}",
                    inline=False
                )
                
                # Show potential rewards
                difficulty = format_info['difficulty']
                winner_rewards = battles_system.battle_rewards['winner'][difficulty].get(duration_hours, {})
                
                embed.add_field(
                    name="🏆 Winner Rewards",
                    value=f"**Clan XP:** {winner_rewards.get('clan_xp', 0):,}\\n**Clan Bank:** ${winner_rewards.get('clan_bank', 0):,}\\n**Gems per Member:** {winner_rewards.get('gems_per_member', 0)}\\n**Temporary Buff:** {winner_rewards.get('buff_duration', 0)} hours",
                    inline=True
                )
                
                embed.add_field(
                    name="⏰ Next Steps",
                    value=f"The target clan has 24 hours to accept this challenge using `/clan_accept_challenge {battle_id}`",
                    inline=False
                )
                
                embed.set_footer(text=f"Battle ID: {battle_id}")
                
                await interaction.response.send_message(embed=embed)
            else:
                await interaction.response.send_message(
                    "❌ Failed to create battle challenge. Please try again later.",
                    ephemeral=True
                )
                
        except Exception as e:
            print(f"Error in clan_challenge: {e}")
            await interaction.response.send_message(
                "❌ An error occurred while creating the challenge!",
                ephemeral=True
            )

    @bot.tree.command(name="clan_accept_challenge", description="Accept a clan battle challenge")
    @app_commands.describe(battle_id="ID of the battle challenge to accept")
    async def clan_accept_challenge(interaction: discord.Interaction, battle_id: str):
        """Accept a clan battle challenge"""
        try:
            user_id = interaction.user.id
            
            # Check if user is in a clan
            user_clan_id, user_clan_data = clan_system.get_user_clan(user_id)
            if not user_clan_id:
                await interaction.response.send_message(
                    "❌ You must be in a clan to accept battle challenges!",
                    ephemeral=True
                )
                return
            
            # Check if user has permission
            user_role = user_clan_data.get('members', {}).get(str(user_id), {}).get('role', 'member')
            if user_role not in ['leader', 'officer']:
                await interaction.response.send_message(
                    "❌ Only clan leaders and officers can accept battle challenges!",
                    ephemeral=True
                )
                return
            
            # Get battle data
            battle_data = battles_system.get_battle_data(battle_id)
            if not battle_data:
                await interaction.response.send_message(
                    f"❌ Battle challenge '{battle_id}' not found!",
                    ephemeral=True
                )
                return
            
            # Check if battle is pending
            if battle_data.get('status') != 'pending':
                await interaction.response.send_message(
                    f"❌ This battle challenge is no longer pending!",
                    ephemeral=True
                )
                return
            
            # Check if user's clan is the opponent
            if battle_data.get('opponent_clan_id') != user_clan_id:
                await interaction.response.send_message(
                    "❌ This challenge is not for your clan!",
                    ephemeral=True
                )
                return
            
            # Check if challenge has expired
            try:
                expires_at = datetime.fromisoformat(battle_data.get('expires_at', ''))
                if datetime.utcnow() > expires_at:
                    await interaction.response.send_message(
                        "❌ This challenge has expired!",
                        ephemeral=True
                    )
                    return
            except:
                pass
            
            # Start the battle
            start_time = datetime.utcnow()
            end_time = start_time + timedelta(hours=battle_data['duration_hours'])
            
            battle_updates = {
                'status': 'active',
                'accepted_at': start_time.isoformat(),
                'accepted_by': str(user_id),
                'starts_at': start_time.isoformat(),
                'ends_at': end_time.isoformat()
            }
            
            if battles_system.update_battle_data(battle_id, battle_updates):
                format_info = battles_system.battle_formats[battle_data['battle_format']]
                
                embed = discord.Embed(
                    title="⚔️ Battle Accepted!",
                    description=f"**{battle_data['opponent_clan_name']}** has accepted the challenge!",
                    color=discord.Color.green()
                )
                
                embed.add_field(
                    name="🥊 Battle Info",
                    value=f"**Format:** {format_info['emoji']} {format_info['name']}\\n**Duration:** {battle_data['duration_hours']} hours\\n**Ends:** <t:{int(end_time.timestamp())}:R>",
                    inline=False
                )
                
                embed.add_field(
                    name="📊 How to Win",
                    value=format_info['description'],
                    inline=False
                )
                
                embed.add_field(
                    name="🚀 Let the Battle Begin!",
                    value="Both clans can now compete! Use `/clan_battle_status` to check progress.",
                    inline=False
                )
                
                embed.set_footer(text=f"Battle ID: {battle_id} • Good luck!")
                
                await interaction.response.send_message(embed=embed)
            else:
                await interaction.response.send_message(
                    "❌ Failed to start the battle. Please try again later.",
                    ephemeral=True
                )
                
        except Exception as e:
            print(f"Error in clan_accept_challenge: {e}")
            await interaction.response.send_message(
                "❌ An error occurred while accepting the challenge!",
                ephemeral=True
            )

    @bot.tree.command(name="clan_battle_status", description="Check the status of current clan battles")
    async def clan_battle_status(interaction: discord.Interaction):
        """Check current battle status"""
        try:
            user_id = interaction.user.id
            
            # Check if user is in a clan
            user_clan_id, user_clan_data = clan_system.get_user_clan(user_id)
            if not user_clan_id:
                await interaction.response.send_message(
                    "❌ You must be in a clan to check battle status!",
                    ephemeral=True
                )
                return
            
            # Find active battles involving user's clan
            active_battles = clan_system.db_ref.child('clan_battles').order_by_child('status').equal_to('active').get() or {}
            
            user_battles = []
            for battle_id, battle_data in active_battles.items():
                if isinstance(battle_data, dict):
                    if (battle_data.get('challenger_clan_id') == user_clan_id or 
                        battle_data.get('opponent_clan_id') == user_clan_id):
                        user_battles.append((battle_id, battle_data))
            
            if not user_battles:
                # Check for pending challenges
                pending_battles = clan_system.db_ref.child('clan_battles').order_by_child('status').equal_to('pending').get() or {}
                
                pending_for_user = []
                pending_from_user = []
                
                for battle_id, battle_data in pending_battles.items():
                    if isinstance(battle_data, dict):
                        if battle_data.get('opponent_clan_id') == user_clan_id:
                            pending_for_user.append((battle_id, battle_data))
                        elif battle_data.get('challenger_clan_id') == user_clan_id:
                            pending_from_user.append((battle_id, battle_data))
                
                if not pending_for_user and not pending_from_user:
                    await interaction.response.send_message(
                        "❌ Your clan is not in any active battles or pending challenges!",
                        ephemeral=True
                    )
                    return
                
                embed = discord.Embed(
                    title="⚔️ Clan Battle Status",
                    description="No active battles, but you have pending challenges:",
                    color=discord.Color.orange()
                )
                
                if pending_for_user:
                    challenge_text = []
                    for battle_id, battle_data in pending_for_user:
                        format_info = battles_system.battle_formats[battle_data['battle_format']]
                        challenge_text.append(
                            f"**{battle_data['challenger_clan_name']}** challenges you to {format_info['name']}\n" +
                            f"Duration: {battle_data['duration_hours']}h | Use `/clan_accept_challenge {battle_id}` to accept"
                        )
                    
                    embed.add_field(
                        name="📨 Challenges for You",
                        value="\n\n".join(challenge_text),
                        inline=False
                    )
                
                if pending_from_user:
                    sent_text = []
                    for battle_id, battle_data in pending_from_user:
                        format_info = battles_system.battle_formats[battle_data['battle_format']]
                        sent_text.append(
                            f"Challenge to **{battle_data['opponent_clan_name']}** for {format_info['name']}\n" +
                            f"Duration: {battle_data['duration_hours']}h | Waiting for response..."
                        )
                    
                    embed.add_field(
                        name="📤 Challenges Sent",
                        value="\n\n".join(sent_text),
                        inline=False
                    )
                
                await interaction.response.send_message(embed=embed)
                return
            
            # Show active battle status
            battle_id, battle_data = user_battles[0]  # Show first active battle
            
            # Calculate current scores
            challenger_clan_data = clan_system.get_clan_data(battle_data['challenger_clan_id'])
            opponent_clan_data = clan_system.get_clan_data(battle_data['opponent_clan_id'])
            
            challenger_score = battles_system.calculate_battle_score(
                challenger_clan_data, battle_data['battle_format'], battle_data['starts_at']
            )
            opponent_score = battles_system.calculate_battle_score(
                opponent_clan_data, battle_data['battle_format'], battle_data['starts_at']
            )
            
            # Update scores in battle data
            battles_system.update_battle_data(battle_id, {
                'challenger_score': challenger_score,
                'opponent_score': opponent_score,
                'last_updated': datetime.utcnow().isoformat()
            })
            
            # Create status embed
            format_info = battles_system.battle_formats[battle_data['battle_format']]
            
            embed = discord.Embed(
                title=f"⚔️ Active Battle: {format_info['name']}",
                description=f"**{battle_data['challenger_clan_name']}** vs **{battle_data['opponent_clan_name']}**",
                color=discord.Color.red()
            )
            
            # Show time remaining
            try:
                end_time = datetime.fromisoformat(battle_data['ends_at'])
                time_remaining = end_time - datetime.utcnow()
                
                if time_remaining.total_seconds() <= 0:
                    time_text = "⏰ Battle has ended!"
                else:
                    hours = int(time_remaining.total_seconds() // 3600)
                    minutes = int((time_remaining.total_seconds() % 3600) // 60)
                    time_text = f"⏰ {hours}h {minutes}m remaining"
            except:
                time_text = "⏰ Time remaining unknown"
            
            embed.add_field(
                name="📊 Current Scores",
                value=f"**{battle_data['challenger_clan_name']}:** {challenger_score:,}\n**{battle_data['opponent_clan_name']}:** {opponent_score:,}\n\n{time_text}",
                inline=False
            )
            
            # Show who's winning
            if challenger_score > opponent_score:
                leader = battle_data['challenger_clan_name']
                lead_amount = challenger_score - opponent_score
            elif opponent_score > challenger_score:
                leader = battle_data['opponent_clan_name']
                lead_amount = opponent_score - challenger_score
            else:
                leader = "Tied!"
                lead_amount = 0
            
            embed.add_field(
                name="👑 Current Leader",
                value=f"**{leader}**" + (f" (by {lead_amount:,})" if lead_amount > 0 else ""),
                inline=True
            )
            
            embed.add_field(
                name="🎯 Battle Format",
                value=f"{format_info['emoji']} {format_info['description']}",
                inline=True
            )
            
            embed.set_footer(text=f"Battle ID: {battle_id} • Scores update in real-time")
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            print(f"Error in clan_battle_status: {e}")
            await interaction.response.send_message(
                "❌ An error occurred while checking battle status!",
                ephemeral=True
            )

    @bot.tree.command(name="clan_battle_history", description="View your clan's battle history")
    async def clan_battle_history(interaction: discord.Interaction):
        """View clan battle history"""
        try:
            user_id = interaction.user.id
            
            # Check if user is in a clan
            user_clan_id, user_clan_data = clan_system.get_user_clan(user_id)
            if not user_clan_id:
                await interaction.response.send_message(
                    "❌ You must be in a clan to view battle history!",
                    ephemeral=True
                )
                return
            
            # Get completed battles
            completed_battles = clan_system.db_ref.child('clan_battles').order_by_child('status').equal_to('completed').get() or {}
            
            clan_battles = []
            for battle_id, battle_data in completed_battles.items():
                if isinstance(battle_data, dict):
                    if (battle_data.get('challenger_clan_id') == user_clan_id or 
                        battle_data.get('opponent_clan_id') == user_clan_id):
                        clan_battles.append((battle_id, battle_data))
            
            # Sort by completion time (most recent first)
            clan_battles.sort(key=lambda x: x[1].get('completed_at', ''), reverse=True)
            
            if not clan_battles:
                embed = discord.Embed(
                    title="📜 Clan Battle History",
                    description="Your clan hasn't completed any battles yet!",
                    color=discord.Color.blue()
                )
                
                embed.add_field(
                    name="🚀 Get Started",
                    value="Use `/clan_challenge` to challenge other clans to battle!",
                    inline=False
                )
                
                await interaction.response.send_message(embed=embed)
                return
            
            # Show battle history
            embed = discord.Embed(
                title=f"📜 {user_clan_data.get('name', 'Unknown')} Battle History",
                description=f"**{len(clan_battles)}** battles completed",
                color=discord.Color.blue()
            )
            
            # Show stats
            wins = 0
            losses = 0
            
            for battle_id, battle_data in clan_battles:
                winner_clan_id = battle_data.get('winner_clan_id')
                if winner_clan_id == user_clan_id:
                    wins += 1
                else:
                    losses += 1
            
            embed.add_field(
                name="📊 Battle Record",
                value=f"**Wins:** {wins} 🏆\\n**Losses:** {losses} 💔\\n**Win Rate:** {(wins / len(clan_battles) * 100):.1f}%",
                inline=True
            )
            
            # Show recent battles
            recent_battles = clan_battles[:5]  # Show last 5 battles
            battle_text = []
            
            for battle_id, battle_data in recent_battles:
                format_info = battles_system.battle_formats.get(battle_data['battle_format'], {})
                
                # Determine opponent and result
                if battle_data.get('challenger_clan_id') == user_clan_id:
                    opponent = battle_data.get('opponent_clan_name', 'Unknown')
                    user_score = battle_data.get('challenger_score', 0)
                    opponent_score = battle_data.get('opponent_score', 0)
                else:
                    opponent = battle_data.get('challenger_clan_name', 'Unknown')
                    user_score = battle_data.get('opponent_score', 0)
                    opponent_score = battle_data.get('challenger_score', 0)
                
                # Determine result
                if battle_data.get('winner_clan_id') == user_clan_id:
                    result = "🏆 Victory"
                    result_color = "WIN"
                else:
                    result = "💔 Defeat"
                    result_color = "LOSS"
                
                try:
                    completed_date = datetime.fromisoformat(battle_data.get('completed_at', ''))
                    date_str = completed_date.strftime('%m/%d/%Y')
                except:
                    date_str = 'Unknown'
                
                battle_text.append(
                    f"**vs {opponent}** ({date_str})\\n"\n                    f"{format_info.get('emoji', '⚔️')} {format_info.get('name', 'Unknown')} | {result}\\n"\n                    f"Score: {user_score:,} - {opponent_score:,}"\n                )
            
            if battle_text:
                embed.add_field(
                    name="⚔️ Recent Battles",
                    value="\\n\\n".join(battle_text),
                    inline=False
                )
            
            embed.set_footer(text="Use /clan_challenge to start a new battle!")
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            print(f"Error in clan_battle_history: {e}")
            await interaction.response.send_message(
                "❌ An error occurred while loading battle history!",
                ephemeral=True
            )

    # Prefix command versions
    @bot.command(name="clan_challenge", aliases=["cc"])
    async def clan_challenge_prefix(ctx, clan_name, battle_format, duration_hours: int):
        """Prefix version of clan challenge"""
        await ctx.send(f"Use the slash command `/clan_challenge` to challenge {clan_name} to battle!")

    @bot.command(name="clan_accept_challenge", aliases=["cac"])
    async def clan_accept_challenge_prefix(ctx, battle_id):
        """Prefix version of clan accept challenge"""
        await ctx.send(f"Use the slash command `/clan_accept_challenge battle_id:{battle_id}` to accept the challenge!")

    @bot.command(name="clan_battle_status", aliases=["cbs"])
    async def clan_battle_status_prefix(ctx):
        """Prefix version of clan battle status"""
        await ctx.send("Use the slash command `/clan_battle_status` to check battle progress!")

    @bot.command(name="clan_battle_history", aliases=["cbh"])
    async def clan_battle_history_prefix(ctx):
        """Prefix version of clan battle history"""
        await ctx.send("Use the slash command `/clan_battle_history` to view your battle history!")

    return battles_system
