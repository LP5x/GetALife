"""
Premium Economy System for GetAlife Bot
Implements gems, achievements, streaks, and premium rewards
"""

import discord
from discord.ext import commands
from discord import ui
import json
import asyncio
import os
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Optional

class GemsSystem:
    """Premium currency system for GetAlife Bot"""
    
    def __init__(self, bot, db_ref):
        self.bot = bot
        self.db = db_ref
        
        # Gem earning opportunities
        self.gem_sources = {
            'daily_login': {'amount': 5, 'cooldown': 86400},  # 24 hours
            'achievement': {'amount': 10, 'repeatable': False},
            'streak_bonus': {'amount': 2, 'per_streak': True},
            'admin_drop': {'amount': 50, 'admin_only': True},
            'special_event': {'amount': 25, 'event_only': True}
        }
    
    def add_gems(self, user_data: Dict, amount: int, source: str = "unknown") -> bool:
        """Add gems to user account"""
        try:
            user_data.setdefault('gems', 0)
            user_data['gems'] += amount
            
            # Track gem history
            gem_history = user_data.setdefault('gem_history', [])
            gem_history.append({
                'amount': amount,
                'source': source,
                'timestamp': datetime.now(timezone.utc).isoformat(),
                'balance_after': user_data['gems']
            })
            
            # Keep only last 50 transactions
            if len(gem_history) > 50:
                user_data['gem_history'] = gem_history[-50:]
            
            return True
        except Exception as e:
            print(f"Error adding gems: {e}")
            return False
    
    def spend_gems(self, user_data: Dict, amount: int, item: str = "unknown") -> bool:
        """Spend gems from user account"""
        try:
            current_gems = user_data.get('gems', 0)
            if current_gems < amount:
                return False
            
            user_data['gems'] = current_gems - amount
            
            # Track spending
            gem_history = user_data.setdefault('gem_history', [])
            gem_history.append({
                'amount': -amount,
                'source': f"spent_on_{item}",
                'timestamp': datetime.now(timezone.utc).isoformat(),
                'balance_after': user_data['gems']
            })
            
            if len(gem_history) > 50:
                user_data['gem_history'] = gem_history[-50:]
            
            return True
        except Exception as e:
            print(f"Error spending gems: {e}")
            return False

class AchievementSystem:
    """Achievement and badge system"""
    
    def __init__(self, bot, db_ref):
        self.bot = bot
        self.db = db_ref
        self.achievements_file = os.path.join('data', 'achievements.json')
        self.load_achievement_definitions()
    
    def load_achievement_definitions(self):
        """Load achievement definitions from JSON config"""
        default_achievements = {
            "first_investment": {
                "name": "First Steps",
                "description": "Make your first stock investment",
                "emoji": "🌱",
                "reward_coins": 1000,
                "reward_gems": 10,
                "category": "trading",
                "rarity": "common"
            },
            "net_worth_10k": {
                "name": "Rising Star",
                "description": "Reach $10,000 net worth",
                "emoji": "⭐",
                "reward_coins": 2500,
                "reward_gems": 25,
                "category": "wealth",
                "rarity": "uncommon"
            },
            "net_worth_100k": {
                "name": "Wealthy Investor",
                "description": "Reach $100,000 net worth",
                "emoji": "💎",
                "reward_coins": 10000,
                "reward_gems": 100,
                "category": "wealth",
                "rarity": "rare"
            },
            "net_worth_1m": {
                "name": "Millionaire",
                "description": "Reach $1,000,000 net worth",
                "emoji": "👑",
                "reward_coins": 50000,
                "reward_gems": 500,
                "category": "wealth",
                "rarity": "legendary"
            },
            "trades_50": {
                "name": "Active Trader",
                "description": "Complete 50 stock trades",
                "emoji": "📈",
                "reward_coins": 5000,
                "reward_gems": 50,
                "category": "trading",
                "rarity": "uncommon"
            },
            "streak_30": {
                "name": "Dedicated Worker",
                "description": "Maintain 30-day salary streak",
                "emoji": "🔥",
                "reward_coins": 7500,
                "reward_gems": 75,
                "category": "consistency",
                "rarity": "rare"
            },
            "profitable_month": {
                "name": "Monthly Profit",
                "description": "Be profitable for 30 consecutive days",
                "emoji": "📊",
                "reward_coins": 15000,
                "reward_gems": 150,
                "category": "performance",
                "rarity": "epic"
            },
            "diversified_portfolio": {
                "name": "Diversification Master",
                "description": "Own stocks in 10 different companies",
                "emoji": "🎯",
                "reward_coins": 8000,
                "reward_gems": 80,
                "category": "strategy",
                "rarity": "rare"
            },
            "casino_high_roller": {
                "name": "High Roller",
                "description": "Bet $10,000+ in a single casino game",
                "emoji": "🎰",
                "reward_coins": 5000,
                "reward_gems": 50,
                "category": "gambling",
                "rarity": "uncommon"
            },
            "nft_collector": {
                "name": "NFT Collector",
                "description": "Own 25 NFTs",
                "emoji": "🖼️",
                "reward_coins": 12000,
                "reward_gems": 120,
                "category": "collecting",
                "rarity": "epic"
            },
            "social_trader": {
                "name": "Social Butterfly",
                "description": "Complete 10 social trades",
                "emoji": "🤝",
                "reward_coins": 6000,
                "reward_gems": 60,
                "category": "social",
                "rarity": "rare"
            },
            "risk_master": {
                "name": "Risk Master",
                "description": "Make a 500% return on a single trade",
                "emoji": "🚀",
                "reward_coins": 25000,
                "reward_gems": 250,
                "category": "performance",
                "rarity": "legendary"
            }
        }
        
        # Create achievements file if it doesn't exist
        os.makedirs('data', exist_ok=True)
        if not os.path.exists(self.achievements_file):
            with open(self.achievements_file, 'w') as f:
                json.dump(default_achievements, f, indent=2)
        
        # Load achievements
        try:
            with open(self.achievements_file, 'r') as f:
                self.achievements = json.load(f)
        except:
            self.achievements = default_achievements
    
    def check_achievement(self, user_id: int, achievement_id: str, user_data: Dict, get_user_data_func, update_user_data_func) -> bool:
        """Check if user earned an achievement"""
        if achievement_id not in self.achievements:
            return False
        
        user_achievements = user_data.setdefault('achievements', {})
        
        # Check if already earned
        if achievement_id in user_achievements:
            return False
        
        achievement = self.achievements[achievement_id]
        earned = False
        
        # Check achievement conditions
        if achievement_id == "first_investment":
            earned = len(user_data.get('stocks', {})) > 0
        
        elif achievement_id == "net_worth_10k":
            earned = self.calculate_net_worth(user_data) >= 10000
        
        elif achievement_id == "net_worth_100k":
            earned = self.calculate_net_worth(user_data) >= 100000
        
        elif achievement_id == "net_worth_1m":
            earned = self.calculate_net_worth(user_data) >= 1000000
        
        elif achievement_id == "trades_50":
            trading_history = user_data.get('analytics', {}).get('trading_history', [])
            earned = len([t for t in trading_history if t.get('type') in ['BUY', 'SELL']]) >= 50
        
        elif achievement_id == "streak_30":
            earned = user_data.get('streak', 0) >= 30
        
        elif achievement_id == "diversified_portfolio":
            earned = len(user_data.get('stocks', {})) >= 10
        
        elif achievement_id == "casino_high_roller":
            gambling_stats = user_data.get('gambling', {})
            # This would need to be tracked in gambling system
            earned = gambling_stats.get('highest_bet', 0) >= 10000
        
        elif achievement_id == "nft_collector":
            earned = len(user_data.get('nfts', {})) >= 25
        
        if earned:
            return self.award_achievement(user_id, achievement_id, user_data, update_user_data_func)
        
        return False
    
    def award_achievement(self, user_id: int, achievement_id: str, user_data: Dict, update_user_data_func) -> bool:
        """Award achievement to user"""
        try:
            achievement = self.achievements[achievement_id]
            
            # Add to user achievements
            user_achievements = user_data.setdefault('achievements', {})
            user_achievements[achievement_id] = {
                'earned_at': datetime.now(timezone.utc).isoformat(),
                'name': achievement['name'],
                'description': achievement['description'],
                'emoji': achievement['emoji'],
                'rarity': achievement['rarity']
            }
            
            # Award rewards
            user_data['wallet'] += achievement['reward_coins']
            user_data.setdefault('gems', 0)
            user_data['gems'] += achievement['reward_gems']
            
            # Update user data
            update_user_data_func(user_id, user_data)
            
            return True
        except Exception as e:
            print(f"Error awarding achievement: {e}")
            return False
    
    def calculate_net_worth(self, user_data: Dict) -> float:
        """Calculate user's total net worth"""
        wallet = user_data.get('wallet', 0)
        bank = user_data.get('bank', 0)
        
        # FD value
        fd_value = 0
        for fd in user_data.get('fds', []):
            if not fd.get('isWithdrawn', False):
                fd_value += fd.get('amount', 0)
        
        # Stock value (using invested amount as approximation)
        stock_value = sum(stock.get('invested', 0) for stock in user_data.get('stocks', {}).values())
        
        # NFT value
        nft_value = sum(nft.get('value', 0) for nft in user_data.get('nfts', {}).values())
        
        return wallet + bank + fd_value + stock_value + nft_value
    
    def get_user_achievements(self, user_data: Dict) -> Dict:
        """Get user's achievements with statistics"""
        user_achievements = user_data.get('achievements', {})
        
        # Calculate statistics
        total_earned = len(user_achievements)
        total_available = len(self.achievements)
        
        # Group by rarity
        rarity_counts = {}
        for achievement in user_achievements.values():
            rarity = achievement.get('rarity', 'common')
            rarity_counts[rarity] = rarity_counts.get(rarity, 0) + 1
        
        # Calculate completion percentage
        completion_rate = (total_earned / total_available * 100) if total_available > 0 else 0
        
        return {
            'achievements': user_achievements,
            'stats': {
                'total_earned': total_earned,
                'total_available': total_available,
                'completion_rate': completion_rate,
                'rarity_counts': rarity_counts
            }
        }

def setup_premium_economy(bot, get_user_data_func, update_user_data_func, db_ref):
    """Setup premium economy commands and systems"""
    
    gems_system = GemsSystem(bot, db_ref)
    achievement_system = AchievementSystem(bot, db_ref)
    
    @bot.tree.command(name="gems", description="View your gem balance and history")
    async def gems_command(interaction: discord.Interaction):
        """Display gem balance and recent history"""
        try:
            data = get_user_data_func(interaction.user.id)
            current_gems = data.get('gems', 0)
            gem_history = data.get('gem_history', [])
            
            embed = discord.Embed(
                title="💎 Your Gem Balance",
                description=f"You have **{current_gems:,}** gems",
                color=discord.Color.purple()
            )
            
            # Recent transactions
            if gem_history:
                recent_transactions = gem_history[-5:]  # Last 5
                transaction_text = []
                
                for transaction in recent_transactions:
                    amount = transaction['amount']
                    source = transaction['source']
                    timestamp = datetime.fromisoformat(transaction['timestamp'])
                    time_str = timestamp.strftime("%m/%d %H:%M")
                    
                    emoji = "💚" if amount > 0 else "❤️"
                    transaction_text.append(f"{emoji} {amount:+,} from {source} ({time_str})")
                
                embed.add_field(
                    name="📋 Recent Activity",
                    value="\n".join(transaction_text) if transaction_text else "No recent activity",
                    inline=False
                )
            
            # Gem earning opportunities
            embed.add_field(
                name="💡 How to Earn Gems",
                value=(
                    "🗓️ Daily login bonus: 5 gems\n"
                    "🏆 Complete achievements: 10-500 gems\n"
                    "🔥 Salary streak bonuses: 2 gems per streak\n"
                    "🎯 Complete daily challenges: 5-25 gems\n"
                    "🎁 Special events and admin drops"
                ),
                inline=False
            )
            
            await interaction.response.send_message(embed=embed, ephemeral=True)
            
        except Exception as e:
            await interaction.response.send_message("❌ Error loading gem information!", ephemeral=True)
    
    @bot.tree.command(name="achievements", description="View your achievements and progress")
    async def achievements_command(interaction: discord.Interaction):
        """Display user's achievements"""
        try:
            data = get_user_data_func(interaction.user.id)
            achievement_data = achievement_system.get_user_achievements(data)
            
            user_achievements = achievement_data['achievements']
            stats = achievement_data['stats']
            
            embed = discord.Embed(
                title="🏆 Your Achievements",
                description=f"Progress: {stats['completion_rate']:.1f}% ({stats['total_earned']}/{stats['total_available']})",
                color=discord.Color.gold()
            )
            
            # Achievement statistics
            rarity_counts = stats['rarity_counts']
            rarity_display = []
            rarity_emojis = {
                'common': '🥉',
                'uncommon': '🥈', 
                'rare': '🥇',
                'epic': '💜',
                'legendary': '👑'
            }
            
            for rarity, count in rarity_counts.items():
                emoji = rarity_emojis.get(rarity, '🏅')
                rarity_display.append(f"{emoji} {rarity.title()}: {count}")
            
            if rarity_display:
                embed.add_field(
                    name="📊 Achievements by Rarity",
                    value="\n".join(rarity_display),
                    inline=True
                )
            
            # Recent achievements
            if user_achievements:
                recent_achievements = sorted(
                    user_achievements.items(),
                    key=lambda x: x[1]['earned_at'],
                    reverse=True
                )[:5]
                
                recent_display = []
                for achievement_id, achievement in recent_achievements:
                    earned_date = datetime.fromisoformat(achievement['earned_at'])
                    date_str = earned_date.strftime("%m/%d")
                    recent_display.append(
                        f"{achievement['emoji']} **{achievement['name']}** ({date_str})"
                    )
                
                embed.add_field(
                    name="🆕 Recent Achievements",
                    value="\n".join(recent_display),
                    inline=True
                )
            
            # Progress towards next achievements
            next_achievements = []
            net_worth = achievement_system.calculate_net_worth(data)
            
            if 'net_worth_10k' not in user_achievements and net_worth < 10000:
                progress = (net_worth / 10000) * 100
                next_achievements.append(f"⭐ Rising Star: {progress:.1f}% (${net_worth:,.0f}/$10k)")
            
            if 'net_worth_100k' not in user_achievements and net_worth < 100000:
                progress = (net_worth / 100000) * 100
                next_achievements.append(f"💎 Wealthy Investor: {progress:.1f}% (${net_worth:,.0f}/$100k)")
            
            streak = data.get('streak', 0)
            if 'streak_30' not in user_achievements and streak < 30:
                progress = (streak / 30) * 100
                next_achievements.append(f"🔥 Dedicated Worker: {progress:.1f}% ({streak}/30 days)")
            
            if next_achievements:
                embed.add_field(
                    name="🎯 Progress Towards Next",
                    value="\n".join(next_achievements[:3]),
                    inline=False
                )
            
            view = AchievementView(interaction.user.id, achievement_system)
            await interaction.response.send_message(embed=embed, view=view, ephemeral=True)
            
        except Exception as e:
            await interaction.response.send_message("❌ Error loading achievements!", ephemeral=True)
    
    @bot.tree.command(name="daily_gems", description="Claim your daily gem bonus")
    async def daily_gems(interaction: discord.Interaction):
        """Claim daily gem bonus"""
        try:
            data = get_user_data_func(interaction.user.id)
            
            # Check last claim time
            last_claim = data.get('last_gem_claim')
            now = datetime.now(timezone.utc)
            
            if last_claim:
                last_claim_time = datetime.fromisoformat(last_claim)
                time_diff = now - last_claim_time
                
                if time_diff.total_seconds() < 86400:  # 24 hours
                    remaining = timedelta(seconds=86400) - time_diff
                    hours = int(remaining.total_seconds() // 3600)
                    minutes = int((remaining.total_seconds() % 3600) // 60)
                    
                    await interaction.response.send_message(
                        f"💎 You already claimed your daily gems! Come back in {hours}h {minutes}m",
                        ephemeral=True
                    )
                    return
            
            # Award gems
            base_gems = 5
            streak_bonus = min(data.get('streak', 0) // 5, 10)  # Bonus gem per 5 streak days, max 10
            total_gems = base_gems + streak_bonus
            
            gems_system.add_gems(data, total_gems, "daily_login")
            data['last_gem_claim'] = now.isoformat()
            
            update_user_data_func(interaction.user.id, data)
            
            embed = discord.Embed(
                title="💎 Daily Gems Claimed!",
                description=f"You received **{total_gems}** gems",
                color=discord.Color.purple()
            )
            
            embed.add_field(
                name="💰 Breakdown",
                value=f"Base reward: {base_gems} gems\nStreak bonus: {streak_bonus} gems",
                inline=True
            )
            
            embed.add_field(
                name="💎 New Balance",
                value=f"{data['gems']:,} gems",
                inline=True
            )
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            await interaction.response.send_message("❌ Error claiming daily gems!", ephemeral=True)
    
    # Admin commands for gem management
    @bot.tree.command(name="admin_gems", description="[Admin] Give gems to a user")
    @app_commands.describe(user="User to give gems to", amount="Amount of gems to give")
    async def admin_gems(interaction: discord.Interaction, user: discord.User, amount: int):
        """Admin command to give gems"""
        # Check if user is admin
        ADMIN_IDS = ["727786733500104715", "767963902649958400"]  # From original bot
        if str(interaction.user.id) not in ADMIN_IDS:
            await interaction.response.send_message("❌ You are not authorized to use this command.", ephemeral=True)
            return
        
        try:
            data = get_user_data_func(user.id)
            gems_system.add_gems(data, amount, "admin_drop")
            update_user_data_func(user.id, data)
            
            await interaction.response.send_message(
                f"💎 Gave {amount:,} gems to {user.mention}! New balance: {data['gems']:,}",
                ephemeral=True
            )
            
        except Exception as e:
            await interaction.response.send_message("❌ Error giving gems!", ephemeral=True)
    
    # Prefix command versions
    @bot.command(name="gems")
    async def gems_prefix(ctx):
        """Prefix version of gems command"""
        try:
            data = get_user_data_func(ctx.author.id)
            current_gems = data.get('gems', 0)
            
            embed = discord.Embed(
                title="💎 Your Gem Balance",
                description=f"You have **{current_gems:,}** gems",
                color=discord.Color.purple()
            )
            
            await ctx.send(embed=embed)
            
        except Exception as e:
            await ctx.send("❌ Error loading gem information!")
    
    @bot.command(name="achievements", aliases=["achieve", "badges"])
    async def achievements_prefix(ctx):
        """Prefix version of achievements command"""
        try:
            data = get_user_data_func(ctx.author.id)
            achievement_data = achievement_system.get_user_achievements(data)
            
            stats = achievement_data['stats']
            
            embed = discord.Embed(
                title="🏆 Your Achievements",
                description=f"Progress: {stats['completion_rate']:.1f}% ({stats['total_earned']}/{stats['total_available']})",
                color=discord.Color.gold()
            )
            
            if stats['total_earned'] > 0:
                embed.add_field(
                    name="📊 Summary",
                    value=f"You've earned {stats['total_earned']} achievements!",
                    inline=False
                )
            else:
                embed.add_field(
                    name="🚀 Get Started",
                    value="Complete your first investment or reach $10k net worth to earn achievements!",
                    inline=False
                )
            
            await ctx.send(embed=embed)
            
        except Exception as e:
            await ctx.send("❌ Error loading achievements!")
    
    @bot.command(name="daily_gems", aliases=["dgems", "claim_gems"])
    async def daily_gems_prefix(ctx):
        """Prefix version of daily gems command"""
        try:
            data = get_user_data_func(ctx.author.id)
            
            # Check last claim
            last_claim = data.get('last_gem_claim')
            now = datetime.now(timezone.utc)
            
            if last_claim:
                last_claim_time = datetime.fromisoformat(last_claim)
                if (now - last_claim_time).total_seconds() < 86400:
                    await ctx.send("💎 You already claimed your daily gems! Come back tomorrow.")
                    return
            
            # Award gems
            base_gems = 5
            streak_bonus = min(data.get('streak', 0) // 5, 10)
            total_gems = base_gems + streak_bonus
            
            gems_system.add_gems(data, total_gems, "daily_login")
            data['last_gem_claim'] = now.isoformat()
            update_user_data_func(ctx.author.id, data)
            
            await ctx.send(f"💎 You received **{total_gems}** gems! New balance: {data['gems']:,}")
            
        except Exception as e:
            await ctx.send("❌ Error claiming daily gems!")
    
    # Achievement checking function for other systems to use
    def check_all_achievements(user_id: int):
        """Check all achievements for a user (called after actions)"""
        data = get_user_data_func(user_id)
        
        achievements_to_check = [
            "first_investment", "net_worth_10k", "net_worth_100k", "net_worth_1m",
            "trades_50", "streak_30", "diversified_portfolio", "nft_collector"
        ]
        
        newly_earned = []
        for achievement_id in achievements_to_check:
            if achievement_system.check_achievement(user_id, achievement_id, data, get_user_data_func, update_user_data_func):
                newly_earned.append(achievement_id)
        
        return newly_earned
    
    return {
        'gems_system': gems_system,
        'achievement_system': achievement_system,
        'check_achievements': check_all_achievements
    }

class AchievementView(ui.View):
    """View for browsing achievements"""
    
    def __init__(self, user_id: int, achievement_system):
        super().__init__(timeout=300)
        self.user_id = user_id
        self.achievement_system = achievement_system
        self.current_category = "all"
    
    @ui.select(
        placeholder="Select achievement category...",
        options=[
            discord.SelectOption(label="All Achievements", value="all", emoji="🏆"),
            discord.SelectOption(label="Trading", value="trading", emoji="📈"),
            discord.SelectOption(label="Wealth", value="wealth", emoji="💰"),
            discord.SelectOption(label="Performance", value="performance", emoji="📊"),
            discord.SelectOption(label="Social", value="social", emoji="🤝"),
            discord.SelectOption(label="Collecting", value="collecting", emoji="🖼️")
        ]
    )
    async def category_select(self, interaction: discord.Interaction, select: ui.Select):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your achievement panel!", ephemeral=True)
            return
        
        self.current_category = select.values[0]
        
        # Create filtered achievement embed
        embed = discord.Embed(
            title=f"🏆 Achievements - {select.values[0].title()}",
            color=discord.Color.gold()
        )
        
        # Filter achievements by category
        filtered_achievements = {}
        for achievement_id, achievement in self.achievement_system.achievements.items():
            if self.current_category == "all" or achievement.get("category") == self.current_category:
                filtered_achievements[achievement_id] = achievement
        
        # Display filtered achievements
        achievement_list = []
        for achievement_id, achievement in filtered_achievements.items():
            emoji = achievement['emoji']
            name = achievement['name']
            rarity = achievement['rarity'].title()
            coins = achievement['reward_coins']
            gems = achievement['reward_gems']
            
            achievement_list.append(
                f"{emoji} **{name}** ({rarity})\n"
                f"   {achievement['description']}\n"
                f"   Rewards: ${coins:,} + {gems} gems"
            )
        
        if achievement_list:
            # Split into chunks if too long
            chunk_size = 5
            for i in range(0, len(achievement_list), chunk_size):
                chunk = achievement_list[i:i+chunk_size]
                embed.add_field(
                    name=f"Achievements {i+1}-{min(i+chunk_size, len(achievement_list))}",
                    value="\n\n".join(chunk),
                    inline=False
                )
        else:
            embed.add_field(
                name="No Achievements",
                value="No achievements found in this category.",
                inline=False
            )
        
        await interaction.response.edit_message(embed=embed, view=self)
    
    @ui.button(label="Refresh", style=discord.ButtonStyle.gray, emoji="🔄")
    async def refresh_achievements(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your achievement panel!", ephemeral=True)
            return
        
        await interaction.response.send_message("🔄 Achievement data refreshed!", ephemeral=True)

def setup_premium_economy(bot, get_user_data_func, update_user_data_func, db_ref):
    """Setup premium economy system for the bot"""
    
    # Initialize systems
    gems_system = GemsSystem(bot, db_ref)
    achievement_system = AchievementSystem(bot, db_ref)
    
    # Add enhanced gem balance command
    @bot.tree.command(name="gem_balance", description="View your gem balance and transaction history")
    async def gem_balance_slash(interaction: discord.Interaction):
        """View detailed gem balance information"""
        try:
            user_data = get_user_data_func(interaction.user.id)
            current_gems = user_data.get('gems', 0)
            gem_history = user_data.get('gem_history', [])
            
            embed = discord.Embed(
                title="💎 Your Gem Balance",
                description=f"You have **{current_gems:,}** gems",
                color=discord.Color.purple()
            )
            
            # Recent transactions
            if gem_history:
                recent_transactions = gem_history[-5:]  # Last 5
                transaction_text = []
                
                for transaction in recent_transactions:
                    amount = transaction['amount']
                    source = transaction['source']
                    try:
                        timestamp = datetime.fromisoformat(transaction['timestamp'])
                        time_str = timestamp.strftime("%m/%d %H:%M")
                    except:
                        time_str = "Unknown"
                    
                    emoji = "💚" if amount > 0 else "❤️"
                    transaction_text.append(f"{emoji} {amount:+,} from {source} ({time_str})")
                
                embed.add_field(
                    name="📋 Recent Activity",
                    value="\n".join(transaction_text) if transaction_text else "No recent activity",
                    inline=False
                )
            
            # Gem earning opportunities
            embed.add_field(
                name="💡 How to Earn Gems",
                value=(
                    "🗓️ Daily login bonus: 5 gems\n"
                    "🏆 Complete achievements: 10-500 gems\n"
                    "🔥 Salary streak bonuses: 2 gems per streak\n"
                    "🎯 Complete daily challenges: 5-25 gems\n"
                    "🎁 Special events and admin drops"
                ),
                inline=False
            )
            
            await interaction.response.send_message(embed=embed, ephemeral=True)
            
        except Exception as e:
            await interaction.response.send_message("❌ Error loading gem information!", ephemeral=True)
            print(f"Gem balance error: {e}")
    
    # Add enhanced daily gems command
    @bot.tree.command(name="daily_gems", description="Claim your daily gem bonus")
    async def daily_gems_slash(interaction: discord.Interaction):
        """Claim daily gem bonus"""
        try:
            user_data = get_user_data_func(interaction.user.id)
            
            # Check last claim time
            last_claim = user_data.get('last_gem_claim')
            now = datetime.now(timezone.utc)
            
            if last_claim:
                try:
                    last_claim_time = datetime.fromisoformat(last_claim)
                    time_diff = now - last_claim_time
                    
                    if time_diff.total_seconds() < 86400:  # 24 hours
                        remaining = timedelta(seconds=86400) - time_diff
                        hours = int(remaining.total_seconds() // 3600)
                        minutes = int((remaining.total_seconds() % 3600) // 60)
                        
                        await interaction.response.send_message(
                            f"💎 You already claimed your daily gems! Come back in {hours}h {minutes}m",
                            ephemeral=True
                        )
                        return
                except:
                    pass  # If parsing fails, allow claim
            
            # Award gems
            base_gems = 5
            streak_bonus = min(user_data.get('streak', 0) // 5, 10)  # Bonus gem per 5 streak days, max 10
            total_gems = base_gems + streak_bonus
            
            # Use gems system to add gems
            gems_system.add_gems(user_data, total_gems, 'daily_login')
            user_data['last_gem_claim'] = now.isoformat()
            
            update_user_data_func(interaction.user.id, user_data)
            
            embed = discord.Embed(
                title="💎 Daily Gems Claimed!",
                description=f"You received **{total_gems}** gems",
                color=discord.Color.purple()
            )
            
            embed.add_field(
                name="💰 Breakdown",
                value=f"Base reward: {base_gems} gems\nStreak bonus: {streak_bonus} gems",
                inline=True
            )
            
            embed.add_field(
                name="💎 New Balance",
                value=f"{user_data['gems']:,} gems",
                inline=True
            )
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            await interaction.response.send_message("❌ Error claiming daily gems!", ephemeral=True)
            print(f"Daily gems error: {e}")
    
    # Add achievement list command
    @bot.tree.command(name="achievement_list", description="View all available achievements")
    async def achievement_list_slash(interaction: discord.Interaction):
        """View all available achievements"""
        try:
            view = AchievementView(interaction.user.id, achievement_system)
            
            embed = discord.Embed(
                title="🏆 Available Achievements",
                description="Select a category to view achievements",
                color=discord.Color.gold()
            )
            
            # Add summary stats
            total_achievements = len(achievement_system.achievements)
            total_rewards = sum(ach['reward_coins'] for ach in achievement_system.achievements.values())
            total_gems = sum(ach['reward_gems'] for ach in achievement_system.achievements.values())
            
            embed.add_field(
                name="📊 Summary",
                value=f"**Total Achievements:** {total_achievements}\n**Total Coin Rewards:** ${total_rewards:,}\n**Total Gem Rewards:** {total_gems:,}",
                inline=False
            )
            
            await interaction.response.send_message(embed=embed, view=view)
            
        except Exception as e:
            await interaction.response.send_message("❌ Error loading achievements!", ephemeral=True)
            print(f"Achievement list error: {e}")
    
    # Add prefix commands
    @bot.command(name="gem_balance", aliases=["gems", "gem_bal"])
    async def gem_balance_prefix(ctx):
        """Prefix version of gem balance command"""
        await ctx.send("Use `/gem_balance` to view your detailed gem information!")
    
    @bot.command(name="daily_gems", aliases=["dgems", "claim_gems"])
    async def daily_gems_prefix(ctx):
        """Prefix version of daily gems command"""
        await ctx.send("Use `/daily_gems` to claim your daily gem bonus!")
    
    @bot.command(name="achievement_list", aliases=["achievements", "ach_list"])
    async def achievement_list_prefix(ctx):
        """Prefix version of achievement list command"""
        await ctx.send("Use `/achievement_list` to view all available achievements!")
    
    # Function for other systems to check achievements
    def check_all_achievements(user_id: int):
        """Check all achievements for a user (called after actions)"""
        data = get_user_data_func(user_id)
        
        achievements_to_check = [
            "first_investment", "net_worth_10k", "net_worth_100k", "net_worth_1m",
            "trades_50", "streak_30", "diversified_portfolio", "nft_collector"
        ]
        
        newly_earned = []
        for achievement_id in achievements_to_check:
            if achievement_system.check_achievement(user_id, achievement_id, data, get_user_data_func, update_user_data_func):
                newly_earned.append(achievement_id)
        
        return newly_earned
    
    print("Premium economy system setup complete!")
    
    return {
        'gems_system': gems_system,
        'achievement_system': achievement_system,
        'check_achievements': check_all_achievements
    }

