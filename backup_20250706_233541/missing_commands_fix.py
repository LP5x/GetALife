"""
Missing Commands Fix for GetAlife Bot
This file contains all the missing commands and fixes for the achievement system
"""

import discord
from discord.ext import commands
from discord import app_commands, ui
from datetime import datetime, timedelta
import json
import os
import asyncio
from typing import Dict, List, Optional
from timezone_fix import get_utc_now, parse_datetime_safe, datetime_to_iso, calculate_time_difference

# Create data directory if it doesn't exist
if not os.path.exists('data'):
    os.makedirs('data')

def setup_missing_commands(bot, get_user_data_func, update_user_data_func, db_ref):
    """Setup all missing commands that should be working"""
    
    # Achievement system fix
    @bot.tree.command(name="achievement_list", description="View all available achievements")
    async def achievement_list(interaction: discord.Interaction):
        """List all available achievements"""
        try:
            achievements = {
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
                }
            }
            
            embed = discord.Embed(
                title="🏆 All Available Achievements",
                description=f"Complete these challenges to earn rewards!",
                color=discord.Color.gold()
            )
            
            # Group by category
            categories = {}
            for achievement_id, achievement in achievements.items():
                category = achievement['category']
                if category not in categories:
                    categories[category] = []
                categories[category].append(achievement)
            
            # Display by category
            for category, category_achievements in categories.items():
                achievement_text = []
                for achievement in category_achievements:
                    rarity_emojis = {
                        'common': '🥉',
                        'uncommon': '🥈',
                        'rare': '🥇',
                        'epic': '💜',
                        'legendary': '👑'
                    }
                    rarity_emoji = rarity_emojis.get(achievement['rarity'], '🏅')
                    achievement_text.append(
                        f"{achievement['emoji']} **{achievement['name']}** {rarity_emoji}\n"
                        f"   {achievement['description']}\n"
                        f"   Rewards: ${achievement['reward_coins']:,} + {achievement['reward_gems']} gems"
                    )
                
                embed.add_field(
                    name=f"📂 {category.title()}",
                    value="\n\n".join(achievement_text),
                    inline=False
                )
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            await interaction.response.send_message("❌ Error loading achievements!", ephemeral=True)
            print(f"Achievement list error: {e}")
    
    @bot.tree.command(name="my_achievements", description="View your earned achievements")
    async def my_achievements(interaction: discord.Interaction):
        """Display user's achievements"""
        try:
            data = get_user_data_func(interaction.user.id)
            user_achievements = data.get('achievements', {})
            
            embed = discord.Embed(
                title="🏆 Your Achievements",
                description=f"You have earned {len(user_achievements)} achievements!",
                color=discord.Color.gold()
            )
            
            if not user_achievements:
                embed.add_field(
                    name="🚀 Get Started",
                    value="You haven't earned any achievements yet! Try:\n• Making your first investment\n• Claiming salary daily\n• Trading stocks",
                    inline=False
                )
            else:
                # Show earned achievements
                achievement_list = []
                for achievement_id, achievement in user_achievements.items():
                    earned_date = parse_datetime_safe(achievement['earned_at'])
                    date_str = earned_date.strftime("%m/%d/%Y") if earned_date else "Unknown"
                    achievement_list.append(
                        f"{achievement['emoji']} **{achievement['name']}**\n"
                        f"   {achievement['description']}\n"
                        f"   Earned: {date_str}"
                    )
                
                # Split into chunks if too many
                chunk_size = 5
                for i in range(0, len(achievement_list), chunk_size):
                    chunk = achievement_list[i:i+chunk_size]
                    embed.add_field(
                        name=f"Achievements {i+1}-{min(i+chunk_size, len(achievement_list))}",
                        value="\n\n".join(chunk),
                        inline=False
                    )
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            await interaction.response.send_message("❌ Error loading your achievements!", ephemeral=True)
            print(f"My achievements error: {e}")
    
    @bot.tree.command(name="check_achievements", description="Check if you've earned any new achievements")
    async def check_achievements(interaction: discord.Interaction):
        """Check and award new achievements"""
        try:
            data = get_user_data_func(interaction.user.id)
            user_achievements = data.get('achievements', {})
            newly_earned = []
            
            # Check net worth achievements
            def calculate_net_worth(user_data):
                wallet = user_data.get('wallet', 0)
                bank = user_data.get('bank', 0)
                fd_value = sum(fd.get('amount', 0) for fd in user_data.get('fds', []) if not fd.get('isWithdrawn', False))
                stock_value = sum(stock.get('invested', 0) for stock in user_data.get('stocks', {}).values())
                nft_value = sum(nft.get('value', 0) for nft in user_data.get('nfts', {}).values())
                return wallet + bank + fd_value + stock_value + nft_value
            
            net_worth = calculate_net_worth(data)
            
            # Check first investment
            if 'first_investment' not in user_achievements and data.get('stocks'):
                newly_earned.append('first_investment')
                user_achievements['first_investment'] = {
                    'earned_at': datetime_to_iso(get_utc_now()),
                    'name': 'First Steps',
                    'description': 'Make your first stock investment',
                    'emoji': '🌱',
                    'rarity': 'common'
                }
                data['wallet'] += 1000
                data['gems'] = data.get('gems', 0) + 10
            
            # Check net worth achievements
            if 'net_worth_10k' not in user_achievements and net_worth >= 10000:
                newly_earned.append('net_worth_10k')
                user_achievements['net_worth_10k'] = {
                    'earned_at': datetime_to_iso(get_utc_now()),
                    'name': 'Rising Star',
                    'description': 'Reach $10,000 net worth',
                    'emoji': '⭐',
                    'rarity': 'uncommon'
                }
                data['wallet'] += 2500
                data['gems'] = data.get('gems', 0) + 25
            
            if 'net_worth_100k' not in user_achievements and net_worth >= 100000:
                newly_earned.append('net_worth_100k')
                user_achievements['net_worth_100k'] = {
                    'earned_at': datetime_to_iso(get_utc_now()),
                    'name': 'Wealthy Investor',
                    'description': 'Reach $100,000 net worth',
                    'emoji': '💎',
                    'rarity': 'rare'
                }
                data['wallet'] += 10000
                data['gems'] = data.get('gems', 0) + 100
            
            if 'net_worth_1m' not in user_achievements and net_worth >= 1000000:
                newly_earned.append('net_worth_1m')
                user_achievements['net_worth_1m'] = {
                    'earned_at': datetime_to_iso(get_utc_now()),
                    'name': 'Millionaire',
                    'description': 'Reach $1,000,000 net worth',
                    'emoji': '👑',
                    'rarity': 'legendary'
                }
                data['wallet'] += 50000
                data['gems'] = data.get('gems', 0) + 500
            
            # Check streak achievement
            if 'streak_30' not in user_achievements and data.get('streak', 0) >= 30:
                newly_earned.append('streak_30')
                user_achievements['streak_30'] = {
                    'earned_at': datetime_to_iso(get_utc_now()),
                    'name': 'Dedicated Worker',
                    'description': 'Maintain 30-day salary streak',
                    'emoji': '🔥',
                    'rarity': 'rare'
                }
                data['wallet'] += 7500
                data['gems'] = data.get('gems', 0) + 75
            
            # Check diversified portfolio
            if 'diversified_portfolio' not in user_achievements and len(data.get('stocks', {})) >= 10:
                newly_earned.append('diversified_portfolio')
                user_achievements['diversified_portfolio'] = {
                    'earned_at': datetime_to_iso(get_utc_now()),
                    'name': 'Diversification Master',
                    'description': 'Own stocks in 10 different companies',
                    'emoji': '🎯',
                    'rarity': 'rare'
                }
                data['wallet'] += 8000
                data['gems'] = data.get('gems', 0) + 80
            
            # Check NFT collector
            if 'nft_collector' not in user_achievements and len(data.get('nfts', {})) >= 25:
                newly_earned.append('nft_collector')
                user_achievements['nft_collector'] = {
                    'earned_at': datetime_to_iso(get_utc_now()),
                    'name': 'NFT Collector',
                    'description': 'Own 25 NFTs',
                    'emoji': '🖼️',
                    'rarity': 'epic'
                }
                data['wallet'] += 12000
                data['gems'] = data.get('gems', 0) + 120
            
            # Update user data
            data['achievements'] = user_achievements
            update_user_data_func(interaction.user.id, data)
            
            if newly_earned:
                embed = discord.Embed(
                    title="🎉 New Achievements Unlocked!",
                    description=f"Congratulations! You've earned {len(newly_earned)} new achievements!",
                    color=discord.Color.gold()
                )
                
                for achievement_id in newly_earned:
                    achievement = user_achievements[achievement_id]
                    embed.add_field(
                        name=f"{achievement['emoji']} {achievement['name']}",
                        value=achievement['description'],
                        inline=False
                    )
                
                embed.add_field(
                    name="💰 Total Rewards",
                    value=f"Check your balance for your rewards!",
                    inline=False
                )
            else:
                embed = discord.Embed(
                    title="🔍 Achievement Check Complete",
                    description="No new achievements earned this time. Keep playing to unlock more!",
                    color=discord.Color.blue()
                )
                
                embed.add_field(
                    name="💡 Tips to Earn Achievements",
                    value="• Increase your net worth\n• Maintain daily salary streaks\n• Diversify your portfolio\n• Collect NFTs\n• Trade actively",
                    inline=False
                )
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            await interaction.response.send_message("❌ Error checking achievements!", ephemeral=True)
            print(f"Check achievements error: {e}")
    
    @bot.tree.command(name="gem_balance", description="Check your gem balance and recent history")
    async def gem_balance(interaction: discord.Interaction):
        """Display gem balance"""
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
                    timestamp = parse_datetime_safe(transaction['timestamp'])
                    time_str = timestamp.strftime("%m/%d %H:%M") if timestamp else "Unknown"
                    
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
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            await interaction.response.send_message("❌ Error loading gem information!", ephemeral=True)
            print(f"Gem balance error: {e}")
    
    @bot.tree.command(name="claim_daily_gems", description="Claim your daily gem bonus")
    async def claim_daily_gems(interaction: discord.Interaction):
        """Claim daily gem bonus"""
        try:
            data = get_user_data_func(interaction.user.id)
            
            # Check last claim time
            last_claim = data.get('last_gem_claim')
            now = get_utc_now()
            
            if last_claim:
                last_claim_time = parse_datetime_safe(last_claim)
                time_diff = calculate_time_difference(last_claim_time, now)
                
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
            
            data.setdefault('gems', 0)
            data['gems'] += total_gems
            
            # Track gem history
            gem_history = data.setdefault('gem_history', [])
            gem_history.append({
                'amount': total_gems,
                'source': 'daily_login',
                'timestamp': datetime_to_iso(now),
                'balance_after': data['gems']
            })
            
            if len(gem_history) > 50:
                data['gem_history'] = gem_history[-50:]
            
            data['last_gem_claim'] = datetime_to_iso(now)
            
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
            print(f"Daily gems error: {e}")
    
    # Add prefix command versions for compatibility
    @bot.command(name="achievements", aliases=["achieve", "badges"])
    async def achievements_prefix(ctx):
        """Prefix version of achievements command"""
        try:
            data = get_user_data_func(ctx.author.id)
            user_achievements = data.get('achievements', {})
            
            embed = discord.Embed(
                title="🏆 Your Achievements",
                description=f"You have earned {len(user_achievements)} achievements!",
                color=discord.Color.gold()
            )
            
            if user_achievements:
                embed.add_field(
                    name="📊 Summary",
                    value=f"You've earned {len(user_achievements)} achievements!\nUse `/my_achievements` to see details.",
                    inline=False
                )
            else:
                embed.add_field(
                    name="🚀 Get Started",
                    value="Complete your first investment or reach $10k net worth to earn achievements!\nUse `/check_achievements` to check progress.",
                    inline=False
                )
            
            await ctx.send(embed=embed)
            
        except Exception as e:
            await ctx.send("❌ Error loading achievements!")
            print(f"Achievements prefix error: {e}")
    
    @bot.command(name="gems")
    async def gems_prefix(ctx):
        """Prefix version of gems command"""
        try:
            data = get_user_data_func(ctx.author.id)
            current_gems = data.get('gems', 0)
            
            embed = discord.Embed(
                title="💎 Your Gem Balance",
                description=f"You have **{current_gems:,}** gems\nUse `/gem_balance` for detailed view.",
                color=discord.Color.purple()
            )
            
            await ctx.send(embed=embed)
            
        except Exception as e:
            await ctx.send("❌ Error loading gem information!")
            print(f"Gems prefix error: {e}")
    
    @bot.command(name="daily_gems", aliases=["dgems", "claim_gems"])
    async def daily_gems_prefix(ctx):
        """Prefix version of daily gems command"""
        try:
            data = get_user_data_func(ctx.author.id)
            
            # Check last claim
            last_claim = data.get('last_gem_claim')
            now = get_utc_now()
            
            if last_claim:
                last_claim_time = parse_datetime_safe(last_claim)
                time_diff = calculate_time_difference(last_claim_time, now)
                if time_diff.total_seconds() < 86400:
                    await ctx.send("💎 You already claimed your daily gems! Come back tomorrow.")
                    return
            
            # Award gems
            base_gems = 5
            streak_bonus = min(data.get('streak', 0) // 5, 10)
            total_gems = base_gems + streak_bonus
            
            data.setdefault('gems', 0)
            data['gems'] += total_gems
            data['last_gem_claim'] = datetime_to_iso(now)
            update_user_data_func(ctx.author.id, data)
            
            await ctx.send(f"💎 You received **{total_gems}** gems! New balance: {data['gems']:,}")
            
        except Exception as e:
            await ctx.send("❌ Error claiming daily gems!")
            print(f"Daily gems prefix error: {e}")
    
    print("✅ Missing commands setup complete!")
    return True
