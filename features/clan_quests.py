import discord
from discord.ext import commands
from discord import app_commands
from datetime import datetime, timedelta, timezone
import random
import uuid

class ClanQuests:
    def __init__(self, clan_system):
        self.clan_system = clan_system
        
        # Quest templates for daily missions
        self.daily_quest_templates = [
            {
                "name": "Daily Profit Target",
                "description": "Make ${target:,} profit as a clan today",
                "type": "profit",
                "target_range": (50000, 250000),
                "reward": {"clan_xp": 500, "gems_per_member": 10, "clan_bank": 25000}
            },
            {
                "name": "Lootbox Hunters",
                "description": "Open {target} lootboxes together",
                "type": "lootboxes",
                "target_range": (5, 15),
                "reward": {"clan_xp": 300, "gems_per_member": 8, "clan_bank": 15000}
            },
            {
                "name": "Deposit Day",
                "description": "Deposit ${target:,} total to clan bank",
                "type": "deposits",
                "target_range": (100000, 500000),
                "reward": {"clan_xp": 400, "gems_per_member": 12, "clan_bank": 20000}
            },
            {
                "name": "Stock Traders",
                "description": "Complete {target} stock trades as a clan",
                "type": "trades",
                "target_range": (10, 30),
                "reward": {"clan_xp": 350, "gems_per_member": 9, "clan_bank": 18000}
            },
            {
                "name": "Gem Collectors",
                "description": "Collect {target} gems together",
                "type": "gems",
                "target_range": (50, 150),
                "reward": {"clan_xp": 250, "gems_per_member": 15, "clan_bank": 12000}
            },
            {
                "name": "Casino Night",
                "description": "Win {target} casino games as a clan",
                "type": "casino_wins",
                "target_range": (8, 20),
                "reward": {"clan_xp": 300, "gems_per_member": 10, "clan_bank": 16000}
            },
            {
                "name": "Salary Farmers",
                "description": "Claim {target} daily salaries",
                "type": "salaries",
                "target_range": (5, 15),
                "reward": {"clan_xp": 200, "gems_per_member": 8, "clan_bank": 10000}
            }
        ]
        
        # Quest templates for weekly missions
        self.weekly_quest_templates = [
            {
                "name": "Weekly Wealth Builder",
                "description": "Make ${target:,} profit as a clan this week",
                "type": "profit",
                "target_range": (500000, 2000000),
                "reward": {"clan_xp": 2000, "gems_per_member": 50, "clan_bank": 100000}
            },
            {
                "name": "Lootbox Frenzy",
                "description": "Open {target} lootboxes together this week",
                "type": "lootboxes",
                "target_range": (25, 60),
                "reward": {"clan_xp": 1500, "gems_per_member": 40, "clan_bank": 75000}
            },
            {
                "name": "Bank Builders",
                "description": "Deposit ${target:,} total to clan bank this week",
                "type": "deposits",
                "target_range": (1000000, 5000000),
                "reward": {"clan_xp": 1800, "gems_per_member": 45, "clan_bank": 90000}
            },
            {
                "name": "Trading Empire",
                "description": "Complete {target} stock trades as a clan this week",
                "type": "trades",
                "target_range": (50, 120),
                "reward": {"clan_xp": 1600, "gems_per_member": 35, "clan_bank": 80000}
            },
            {
                "name": "NFT Collectors",
                "description": "Obtain {target} NFTs as a clan this week",
                "type": "nfts",
                "target_range": (8, 20),
                "reward": {"clan_xp": 1400, "gems_per_member": 30, "clan_bank": 70000}
            },
            {
                "name": "High Rollers",
                "description": "Win ${target:,} from casino games this week",
                "type": "casino_profit",
                "target_range": (100000, 500000),
                "reward": {"clan_xp": 1700, "gems_per_member": 42, "clan_bank": 85000}
            },
            {
                "name": "Consistent Workers",
                "description": "Maintain {target} combined salary streak days",
                "type": "streak_days",
                "target_range": (50, 150),
                "reward": {"clan_xp": 1200, "gems_per_member": 25, "clan_bank": 60000}
            }
        ]

    def generate_quest(self, quest_type="daily"):
        """Generate a new quest based on type"""
        try:
            templates = self.daily_quest_templates if quest_type == "daily" else self.weekly_quest_templates
            template = random.choice(templates)
            
            # Generate random target within range
            target = random.randint(*template["target_range"])
            
            # Create quest data
            quest = {
                "id": str(uuid.uuid4()),
                "name": template["name"],
                "description": template["description"].format(target=target),
                "type": template["type"],
                "target": target,
                "current_progress": 0,
                "reward": template["reward"],
                "quest_type": quest_type,
                "created_at": datetime.now(timezone.utc).isoformat(),
                "expires_at": self.get_quest_expiry(quest_type).isoformat(),
                "completed": False,
                "completed_at": None
            }
            
            return quest
            
        except Exception as e:
            print(f"Error generating quest: {e}")
            return None

    def get_quest_expiry(self, quest_type):
        """Get expiry time for quest type"""
        now = datetime.now(timezone.utc)
        if quest_type == "daily":
            # Expires at midnight UTC
            return now.replace(hour=23, minute=59, second=59, microsecond=999999)
        else:  # weekly
            # Expires at end of week (Sunday)
            days_until_sunday = (6 - now.weekday()) % 7
            if days_until_sunday == 0:
                days_until_sunday = 7
            return now + timedelta(days=days_until_sunday)

    def get_clan_quests(self, clan_id):
        """Get all active quests for a clan"""
        try:
            quests_ref = self.clan_system.db_ref.child('clans').child(clan_id).child('quests')
            quests_data = quests_ref.get() or {}
            
            # Clean up expired quests
            current_time = datetime.now(timezone.utc)
            active_quests = {}
            
            for quest_id, quest_data in quests_data.items():
                if isinstance(quest_data, dict):
                    expires_at = datetime.fromisoformat(quest_data.get('expires_at', ''))
                    if current_time < expires_at:
                        active_quests[quest_id] = quest_data
            
            return active_quests
            
        except Exception as e:
            print(f"Error getting clan quests: {e}")
            return {}

    def update_quest_progress(self, clan_id, quest_type, amount=1):
        """Update progress for quests of a specific type"""
        try:
            quests = self.get_clan_quests(clan_id)
            updated_quests = []
            
            for quest_id, quest_data in quests.items():
                if quest_data.get('type') == quest_type and not quest_data.get('completed', False):
                    quest_data['current_progress'] += amount
                    
                    # Check if quest is completed
                    if quest_data['current_progress'] >= quest_data['target']:
                        quest_data['completed'] = True
                        quest_data['completed_at'] = datetime.now(timezone.utc).isoformat()
                        updated_quests.append(quest_data)
                        
                        # Award rewards
                        self.award_quest_rewards(clan_id, quest_data)
                    
                    # Update in database
                    self.clan_system.db_ref.child('clans').child(clan_id).child('quests').child(quest_id).set(quest_data)
            
            return updated_quests
            
        except Exception as e:
            print(f"Error updating quest progress: {e}")
            return []

    def award_quest_rewards(self, clan_id, quest_data):
        """Award rewards for completed quest"""
        try:
            clan_data = self.clan_system.get_clan_data(clan_id)
            rewards = quest_data.get('reward', {})
            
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
            
            # Log the quest completion
            self.clan_system.log_clan_action(clan_id, "QUEST_COMPLETED", 
                f"Completed quest: {quest_data['name']} - Earned {rewards.get('clan_xp', 0)} XP")
            
            # Send notification to clan channel
            try:
                if hasattr(self.clan_system, 'channels_system'):
                    # Note: This would need to be called from an async context
                    # For now, we'll skip the async notification
                    pass
            except Exception as e:
                print(f"Error sending quest completion notification: {e}")
            
        except Exception as e:
            print(f"Error awarding quest rewards: {e}")

    def ensure_daily_quests(self, clan_id):
        """Ensure clan has daily quests for today"""
        try:
            quests = self.get_clan_quests(clan_id)
            today = datetime.now(timezone.utc).date()
            
            # Check if we have daily quests for today
            has_daily_quest = False
            for quest_data in quests.values():
                if quest_data.get('quest_type') == 'daily':
                    quest_date = datetime.fromisoformat(quest_data.get('created_at', '')).date()
                    if quest_date == today:
                        has_daily_quest = True
                        break
            
            # Generate new daily quest if needed
            if not has_daily_quest:
                new_quest = self.generate_quest("daily")
                if new_quest:
                    self.clan_system.db_ref.child('clans').child(clan_id).child('quests').child(new_quest['id']).set(new_quest)
                    return new_quest
            
            return None
            
        except Exception as e:
            print(f"Error ensuring daily quests: {e}")
            return None

    def ensure_weekly_quests(self, clan_id):
        """Ensure clan has weekly quests for this week"""
        try:
            quests = self.get_clan_quests(clan_id)
            current_week = datetime.now(timezone.utc).isocalendar()[1]
            
            # Check if we have weekly quests for this week
            has_weekly_quest = False
            for quest_data in quests.values():
                if quest_data.get('quest_type') == 'weekly':
                    quest_week = datetime.fromisoformat(quest_data.get('created_at', '')).isocalendar()[1]
                    if quest_week == current_week:
                        has_weekly_quest = True
                        break
            
            # Generate new weekly quest if needed
            if not has_weekly_quest:
                new_quest = self.generate_quest("weekly")
                if new_quest:
                    self.clan_system.db_ref.child('clans').child(clan_id).child('quests').child(new_quest['id']).set(new_quest)
                    return new_quest
            
            return None
            
        except Exception as e:
            print(f"Error ensuring weekly quests: {e}")
            return None

    def create_quests_embed(self, clan_data, quests):
        """Create an embed showing clan quests"""
        try:
            embed = discord.Embed(
                title=f"🎫 {clan_data.get('name', 'Clan')} Quests",
                description="Complete quests together to earn rewards!",
                color=discord.Color.purple()
            )
            
            if not quests:
                embed.add_field(
                    name="📋 No Active Quests",
                    value="New quests will be generated automatically!",
                    inline=False
                )
                return embed
            
            # Separate daily and weekly quests
            daily_quests = []
            weekly_quests = []
            
            for quest_data in quests.values():
                if quest_data.get('quest_type') == 'daily':
                    daily_quests.append(quest_data)
                else:
                    weekly_quests.append(quest_data)
            
            # Display daily quests
            if daily_quests:
                daily_text = []
                for quest in daily_quests:
                    progress = quest.get('current_progress', 0)
                    target = quest.get('target', 0)
                    percentage = min(100, (progress / target * 100)) if target > 0 else 0
                    
                    status = "✅ COMPLETED" if quest.get('completed', False) else f"📊 {progress}/{target} ({percentage:.1f}%)"
                    
                    daily_text.append(f"**{quest['name']}**\n{quest['description']}\n{status}")
                
                embed.add_field(
                    name="📅 Daily Quests",
                    value="\n\n".join(daily_text),
                    inline=False
                )
            
            # Display weekly quests
            if weekly_quests:
                weekly_text = []
                for quest in weekly_quests:
                    progress = quest.get('current_progress', 0)
                    target = quest.get('target', 0)
                    percentage = min(100, (progress / target * 100)) if target > 0 else 0
                    
                    status = "✅ COMPLETED" if quest.get('completed', False) else f"📊 {progress}/{target} ({percentage:.1f}%)"
                    
                    weekly_text.append(f"**{quest['name']}**\n{quest['description']}\n{status}")
                
                embed.add_field(
                    name="📆 Weekly Quests",
                    value="\n\n".join(weekly_text),
                    inline=False
                )
            
            embed.set_footer(text="Quests reset daily/weekly • Progress tracked automatically")
            return embed
            
        except Exception as e:
            print(f"Error creating quests embed: {e}")
            return discord.Embed(
                title="🎫 Clan Quests",
                description="Error loading quests information.",
                color=discord.Color.red()
            )

def setup_clan_quests(bot, clan_system, get_user_data, update_user_data, db):
    """Setup clan quests system"""
    
    if not clan_system:
        print("⚠️ Clan quests system setup skipped (clan system not available)")
        return None
    
    # Initialize the quests system
    quests_system = ClanQuests(clan_system)
    
    @bot.tree.command(name="clan_quests", description="View your clan's active quests")
    async def clan_quests(interaction: discord.Interaction):
        """Display clan's active quests"""
        try:
            user_id = interaction.user.id
            clan_id, clan_data = clan_system.get_user_clan(user_id)
            
            if not clan_id:
                await interaction.response.send_message(
                    "❌ You're not in a clan! Join one to access clan quests.",
                    ephemeral=True
                )
                return
            
            # Ensure clan has daily and weekly quests
            quests_system.ensure_daily_quests(clan_id)
            quests_system.ensure_weekly_quests(clan_id)
            
            # Get active quests
            quests = quests_system.get_clan_quests(clan_id)
            
            embed = quests_system.create_quests_embed(clan_data, quests)
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            print(f"Error in clan_quests command: {e}")
            await interaction.response.send_message(
                "❌ An error occurred while fetching clan quests!",
                ephemeral=True
            )

    return quests_system

