"""
Fixed Leaderboard and Achievement System
This file provides working implementations for both systems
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

def setup_leaderboard_achievement_fix(bot, get_user_data_func, update_user_data_func, db_ref):
    """Setup fixed leaderboard and achievement systems"""
    
    # Achievement definitions
    ACHIEVEMENTS = {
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
        "trading_pro": {
            "name": "Trading Pro",
            "description": "Complete 50 stock trades",
            "emoji": "📈",
            "reward_coins": 5000,
            "reward_gems": 50,
            "category": "trading",
            "rarity": "uncommon"
        },
        "high_roller": {
            "name": "High Roller",
            "description": "Bet $10,000+ in gambling games",
            "emoji": "🎰",
            "reward_coins": 5000,
            "reward_gems": 50,
            "category": "gambling",
            "rarity": "uncommon"
        }
    }
    
    def calculate_net_worth(user_data):
        """Calculate user's total net worth"""
        wallet = user_data.get('wallet', 0)
        bank = user_data.get('bank', 0)
        
        # FD value
        fd_value = 0
        for fd in user_data.get('fds', []):
            if not fd.get('isWithdrawn', False):
                fd_value += fd.get('amount', 0)
        
        # Stock value
        stock_value = sum(stock.get('invested', 0) for stock in user_data.get('stocks', {}).values())
        
        # NFT value
        nft_value = sum(nft.get('value', 0) for nft in user_data.get('nfts', {}).values())
        
        return wallet + bank + fd_value + stock_value + nft_value
    
    def check_and_award_achievements(user_id):
        """Check and award achievements for a user"""
        try:
            data = get_user_data_func(user_id)
            user_achievements = data.get('achievements', {})
            newly_earned = []
            
            # Calculate current stats
            net_worth = calculate_net_worth(data)
            stocks = data.get('stocks', {})
            streak = data.get('streak', 0)
            trading_history = data.get('analytics', {}).get('trading_history', [])
            gambling_stats = data.get('gambling', {})
            
            # Check achievements
            achievements_to_check = [
                ('first_investment', len(stocks) > 0),
                ('net_worth_10k', net_worth >= 10000),
                ('net_worth_100k', net_worth >= 100000),
                ('net_worth_1m', net_worth >= 1000000),
                ('streak_30', streak >= 30),
                ('diversified_portfolio', len(stocks) >= 10),
                ('trading_pro', len(trading_history) >= 50),
                ('high_roller', gambling_stats.get('highest_bet', 0) >= 10000)
            ]
            
            for achievement_id, condition in achievements_to_check:
                if achievement_id not in user_achievements and condition:
                    # Award achievement
                    achievement = ACHIEVEMENTS[achievement_id]
                    user_achievements[achievement_id] = {
                        'earned_at': datetime_to_iso(get_utc_now()),
                        'name': achievement['name'],
                        'description': achievement['description'],
                        'emoji': achievement['emoji'],
                        'rarity': achievement['rarity']
                    }
                    
                    # Award rewards
                    data['wallet'] += achievement['reward_coins']
                    data.setdefault('gems', 0)
                    data['gems'] += achievement['reward_gems']
                    
                    newly_earned.append(achievement_id)
            
            # Update user data if achievements were earned
            if newly_earned:
                data['achievements'] = user_achievements
                update_user_data_func(user_id, data)
            
            return newly_earned
            
        except Exception as e:
            print(f"Error checking achievements for user {user_id}: {e}")
            return []
    
    # FIXED LEADERBOARD COMMAND
    @bot.tree.command(name="leaderboard_fixed", description="View the wealth leaderboard (WORKING VERSION)")
    async def leaderboard_fixed(interaction: discord.Interaction):
        """Fixed leaderboard command"""
        try:
            await interaction.response.defer()
            
            # Get all users from database
            all_users_data = db_ref.child('users').get()
            
            if not all_users_data:
                await interaction.followup.send("🚫 No user data found in database!")
                return
            
            rankings = []
            
            for user_id_str, user_data in all_users_data.items():
                try:
                    user_id = int(user_id_str)
                    
                    # Try to get user object
                    try:
                        user = await bot.fetch_user(user_id)
                        if user.bot:
                            continue
                        display_name = user.display_name
                    except:
                        display_name = f"User {user_id}"
                    
                    # Calculate net worth
                    net_worth = calculate_net_worth(user_data)
                    
                    if net_worth > 0:
                        rankings.append((display_name, net_worth, user_id))
                        
                except Exception as e:
                    print(f"Error processing user {user_id_str}: {e}")
                    continue
            
            if not rankings:
                await interaction.followup.send("🚫 No users with financial data found!")
                return
            
            # Sort by net worth
            rankings.sort(key=lambda x: x[1], reverse=True)
            
            embed = discord.Embed(
                title="🏆 Wealth Leaderboard",
                description="Top 10 richest users by total net worth",
                color=discord.Color.gold()
            )
            
            # Add top 10 users
            for i, (name, net_worth, user_id) in enumerate(rankings[:10], 1):
                if i == 1:
                    medal = "🥇"
                elif i == 2:
                    medal = "🥈"
                elif i == 3:
                    medal = "🥉"
                else:
                    medal = f"{i}."
                
                embed.add_field(
                    name=f"{medal} {name}",
                    value=f"**Net Worth:** ${net_worth:,.2f}",
                    inline=False
                )
            
            # Add footer with stats
            total_users = len(rankings)
            total_wealth = sum(r[1] for r in rankings)
            avg_wealth = total_wealth / total_users if total_users > 0 else 0
            
            embed.set_footer(text=f"Total Users: {total_users} | Total Wealth: ${total_wealth:,.0f} | Avg: ${avg_wealth:,.0f}")
            
            await interaction.followup.send(embed=embed)
            
        except Exception as e:
            print(f"Leaderboard error: {e}")
            await interaction.followup.send("❌ Error loading leaderboard! Check logs for details.")
    
    # FIXED ACHIEVEMENTS COMMAND
    @bot.tree.command(name="achievements_fixed", description="View your achievements (WORKING VERSION)")
    async def achievements_fixed(interaction: discord.Interaction):
        """Fixed achievements command"""
        try:
            data = get_user_data_func(interaction.user.id)
            user_achievements = data.get('achievements', {})
            
            embed = discord.Embed(
                title="🏆 Your Achievements",
                description=f"You have earned {len(user_achievements)} out of {len(ACHIEVEMENTS)} achievements",
                color=discord.Color.gold()
            )
            
            if not user_achievements:
                embed.add_field(
                    name="🚀 Get Started",
                    value="You haven't earned any achievements yet!\n\n**How to earn:**\n• Make your first investment\n• Claim salary daily to build streak\n• Diversify your portfolio\n• Build net worth",
                    inline=False
                )
                
                # Show progress towards first achievements
                net_worth = calculate_net_worth(data)
                stocks_count = len(data.get('stocks', {}))
                streak = data.get('streak', 0)
                
                progress_text = []
                if net_worth < 10000:
                    progress = (net_worth / 10000) * 100
                    progress_text.append(f"⭐ Rising Star: {progress:.1f}% (${net_worth:,.0f}/$10,000)")
                if stocks_count == 0:
                    progress_text.append("🌱 First Steps: Make your first investment!")
                if streak < 30:
                    progress_text.append(f"🔥 Dedicated Worker: {streak}/30 day streak")
                
                if progress_text:
                    embed.add_field(
                        name="🎯 Progress Towards Next",
                        value="\n".join(progress_text[:3]),
                        inline=False
                    )
            else:
                # Show earned achievements
                rarity_counts = {}
                achievement_list = []
                
                for achievement_id, achievement_data in user_achievements.items():
                    rarity = achievement_data.get('rarity', 'common')
                    rarity_counts[rarity] = rarity_counts.get(rarity, 0) + 1
                    
                    earned_date = parse_datetime_safe(achievement_data['earned_at'])
                    date_str = earned_date.strftime("%m/%d") if earned_date else "Unknown"
                    
                    achievement_list.append(
                        f"{achievement_data['emoji']} **{achievement_data['name']}**\n"
                        f"   {achievement_data['description']}\n"
                        f"   Earned: {date_str}"
                    )
                
                # Show achievements in chunks
                chunk_size = 3
                for i in range(0, len(achievement_list), chunk_size):
                    chunk = achievement_list[i:i+chunk_size]
                    embed.add_field(
                        name=f"🏆 Achievements {i+1}-{min(i+chunk_size, len(achievement_list))}",
                        value="\n\n".join(chunk),
                        inline=False
                    )
                
                # Show rarity breakdown
                rarity_emojis = {
                    'common': '🥉',
                    'uncommon': '🥈',
                    'rare': '🥇',
                    'epic': '💜',
                    'legendary': '👑'
                }
                
                rarity_text = []
                for rarity, count in rarity_counts.items():
                    emoji = rarity_emojis.get(rarity, '🏅')
                    rarity_text.append(f"{emoji} {rarity.title()}: {count}")
                
                if rarity_text:
                    embed.add_field(
                        name="📊 By Rarity",
                        value="\n".join(rarity_text),
                        inline=True
                    )
                
                # Show completion rate
                completion_rate = (len(user_achievements) / len(ACHIEVEMENTS)) * 100
                embed.add_field(
                    name="📈 Completion",
                    value=f"{completion_rate:.1f}%",
                    inline=True
                )
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            print(f"Achievements error: {e}")
            await interaction.response.send_message("❌ Error loading achievements! Check logs for details.", ephemeral=True)
    
    # ACHIEVEMENT CHECK COMMAND
    @bot.tree.command(name="check_achievements_fixed", description="Check for new achievements (WORKING VERSION)")
    async def check_achievements_fixed(interaction: discord.Interaction):
        """Check and award new achievements"""
        try:
            await interaction.response.defer()
            
            newly_earned = check_and_award_achievements(interaction.user.id)
            
            if newly_earned:
                embed = discord.Embed(
                    title="🎉 New Achievements Unlocked!",
                    description=f"Congratulations! You've earned {len(newly_earned)} new achievements!",
                    color=discord.Color.gold()
                )
                
                total_coins = 0
                total_gems = 0
                
                for achievement_id in newly_earned:
                    achievement = ACHIEVEMENTS[achievement_id]
                    embed.add_field(
                        name=f"{achievement['emoji']} {achievement['name']}",
                        value=f"{achievement['description']}\n💰 +${achievement['reward_coins']:,} | 💎 +{achievement['reward_gems']} gems",
                        inline=False
                    )
                    total_coins += achievement['reward_coins']
                    total_gems += achievement['reward_gems']
                
                embed.add_field(
                    name="💰 Total Rewards",
                    value=f"${total_coins:,} coins and {total_gems} gems added to your account!",
                    inline=False
                )
                
            else:
                data = get_user_data_func(interaction.user.id)
                net_worth = calculate_net_worth(data)
                
                embed = discord.Embed(
                    title="🔍 Achievement Check Complete",
                    description="No new achievements earned this time. Keep playing to unlock more!",
                    color=discord.Color.blue()
                )
                
                # Show progress
                progress_text = []
                user_achievements = data.get('achievements', {})
                
                if 'first_investment' not in user_achievements:
                    stocks_count = len(data.get('stocks', {}))
                    if stocks_count == 0:
                        progress_text.append("🌱 Make your first investment to unlock 'First Steps'!")
                
                if 'net_worth_10k' not in user_achievements and net_worth < 10000:
                    progress = (net_worth / 10000) * 100
                    progress_text.append(f"⭐ Rising Star: {progress:.1f}% complete (${net_worth:,.0f}/$10,000)")
                
                if 'streak_30' not in user_achievements:
                    streak = data.get('streak', 0)
                    if streak < 30:
                        progress_text.append(f"🔥 Dedicated Worker: {streak}/30 day streak")
                
                if progress_text:
                    embed.add_field(
                        name="🎯 Progress Towards Next",
                        value="\n".join(progress_text[:3]),
                        inline=False
                    )
                
                embed.add_field(
                    name="💡 Tips",
                    value="• Invest in stocks to increase net worth\n• Claim salary daily for streaks\n• Diversify your portfolio\n• Try gambling games",
                    inline=False
                )
            
            await interaction.followup.send(embed=embed)
            
        except Exception as e:
            print(f"Check achievements error: {e}")
            await interaction.followup.send("❌ Error checking achievements! Check logs for details.")
    
    # VIEW ALL ACHIEVEMENTS COMMAND
    @bot.tree.command(name="all_achievements", description="View all available achievements")
    async def all_achievements(interaction: discord.Interaction):
        """View all available achievements"""
        try:
            embed = discord.Embed(
                title="🏆 All Available Achievements",
                description=f"Complete these challenges to earn rewards! ({len(ACHIEVEMENTS)} total)",
                color=discord.Color.gold()
            )
            
            # Group by category
            categories = {}
            for achievement_id, achievement in ACHIEVEMENTS.items():
                category = achievement['category']
                if category not in categories:
                    categories[category] = []
                categories[category].append(achievement)
            
            category_emojis = {
                'trading': '📈',
                'wealth': '💰',
                'consistency': '🔥',
                'strategy': '🎯',
                'gambling': '🎰'
            }
            
            for category, achievements in categories.items():
                category_emoji = category_emojis.get(category, '📋')
                achievement_text = []
                
                for achievement in achievements:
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
                    name=f"{category_emoji} {category.title()}",
                    value="\n\n".join(achievement_text),
                    inline=False
                )
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            print(f"All achievements error: {e}")
            await interaction.response.send_message("❌ Error loading achievements list!", ephemeral=True)
    
    # Prefix command versions
    @bot.command(name="leaderboard_fixed", aliases=["lb_fixed"])
    async def leaderboard_prefix_fixed(ctx):
        """Fixed prefix leaderboard command"""
        try:
            all_users_data = db_ref.child('users').get()
            if not all_users_data:
                await ctx.send("🚫 No user data found!")
                return
            
            rankings = []
            for user_id_str, user_data in all_users_data.items():
                try:
                    user_id = int(user_id_str)
                    try:
                        user = await bot.fetch_user(user_id)
                        if user.bot:
                            continue
                        display_name = user.display_name
                    except:
                        display_name = f"User {user_id}"
                    
                    net_worth = calculate_net_worth(user_data)
                    if net_worth > 0:
                        rankings.append((display_name, net_worth))
                except:
                    continue
            
            if not rankings:
                await ctx.send("🚫 No users with financial data found!")
                return
            
            rankings.sort(key=lambda x: x[1], reverse=True)
            
            # Show top 5 for prefix command
            leaderboard_text = "🏆 **WEALTH LEADERBOARD** 🏆\n\n"
            for i, (name, net_worth) in enumerate(rankings[:5], 1):
                medal = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f"{i}."
                leaderboard_text += f"{medal} **{name}**: ${net_worth:,.2f}\n"
            
            leaderboard_text += f"\nTotal Users: {len(rankings)}"
            await ctx.send(leaderboard_text)
            
        except Exception as e:
            print(f"Leaderboard prefix error: {e}")
            await ctx.send("❌ Error loading leaderboard!")
    
    # Auto-check achievements when user gets salary
    def auto_check_achievements(user_id):
        """Automatically check achievements (called from other commands)"""
        try:
            return check_and_award_achievements(user_id)
        except Exception as e:
            print(f"Auto-check achievements error: {e}")
            return []
    
    print("✅ Fixed leaderboard and achievement systems loaded!")
    
    return {
        'check_achievements': auto_check_achievements,
        'calculate_net_worth': calculate_net_worth,
        'achievements': ACHIEVEMENTS
    }
