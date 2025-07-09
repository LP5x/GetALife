import discord
from discord.ext import commands
from discord import app_commands
from datetime import datetime
import uuid

class ClanAchievements:
    def __init__(self, clan_system):
        self.clan_system = clan_system
        
        # Define clan achievements
        self.achievements = {
            "first_10m_net_worth": {
                "name": "Wealthy Clan",
                "description": "Reach $10,000,000 in combined net worth",
                "emoji": "💰",
                "target": 10000000,
                "metric": "net_worth",
                "rarity": "rare",
                "rewards": {
                    "clan_xp": 5000,
                    "clan_bank": 200000,
                    "gems_per_member": 100,
                    "title": "Wealthy Clan",
                    "perk": "wealth_bonus"
                }
            },
            "hundred_nfts": {
                "name": "NFT Collectors",
                "description": "Collect 100 NFTs across all clan members",
                "emoji": "🖼️",
                "target": 100,
                "metric": "total_nfts",
                "rarity": "epic",
                "rewards": {
                    "clan_xp": 3000,
                    "clan_bank": 100000,
                    "gems_per_member": 75,
                    "title": "NFT Collectors",
                    "perk": "nft_boost"
                }
            },
            "five_event_wins": {
                "name": "Event Champions",
                "description": "Win 5 clan events",
                "emoji": "🏆",
                "target": 5,
                "metric": "events_won",
                "rarity": "legendary",
                "rewards": {
                    "clan_xp": 7500,
                    "clan_bank": 300000,
                    "gems_per_member": 150,
                    "title": "Event Champions",
                    "perk": "event_master"
                }
            },
            "thousand_salary_claims": {
                "name": "Salary Farmers",
                "description": "Make 1,000 combined salary claims",
                "emoji": "💼",
                "target": 1000,
                "metric": "total_salary_claims",
                "rarity": "uncommon",
                "rewards": {
                    "clan_xp": 2500,
                    "clan_bank": 75000,
                    "gems_per_member": 50,
                    "title": "Salary Farmers",
                    "perk": "salary_boost"
                }
            },
            "fifty_members": {
                "name": "Popular Clan",
                "description": "Have 50 members in your clan",
                "emoji": "👥",
                "target": 50,
                "metric": "max_members_reached",
                "rarity": "rare",
                "rewards": {
                    "clan_xp": 4000,
                    "clan_bank": 150000,
                    "gems_per_member": 80,
                    "title": "Popular Clan",
                    "perk": "member_boost"
                }
            },
            "level_ten_clan": {
                "name": "Elite Clan",
                "description": "Reach clan level 10",
                "emoji": "⭐",
                "target": 10,
                "metric": "clan_level",
                "rarity": "legendary",
                "rewards": {
                    "clan_xp": 10000,
                    "clan_bank": 500000,
                    "gems_per_member": 200,
                    "title": "Elite Clan",
                    "perk": "elite_status"
                }
            },
            "million_contributions": {
                "name": "Generous Clan",
                "description": "Members contribute $1,000,000 to clan bank",
                "emoji": "💎",
                "target": 1000000,
                "metric": "total_contributions",
                "rarity": "epic",
                "rewards": {
                    "clan_xp": 6000,
                    "clan_bank": 250000,
                    "gems_per_member": 120,
                    "title": "Generous Clan",
                    "perk": "contribution_bonus"
                }
            },
            "ten_battles_won": {
                "name": "Battle Masters",
                "description": "Win 10 clan battles",
                "emoji": "⚔️",
                "target": 10,
                "metric": "battles_won",
                "rarity": "epic",
                "rewards": {
                    "clan_xp": 8000,
                    "clan_bank": 400000,
                    "gems_per_member": 160,
                    "title": "Battle Masters",
                    "perk": "battle_master"
                }
            },
            "first_clan_ever": {
                "name": "Pioneer Clan",
                "description": "Be one of the first 10 clans created",
                "emoji": "🚀",
                "target": 10,
                "metric": "creation_order",
                "rarity": "legendary",
                "rewards": {
                    "clan_xp": 5000,
                    "clan_bank": 200000,
                    "gems_per_member": 100,
                    "title": "Pioneer Clan",
                    "perk": "pioneer_bonus"
                }
            },
            "mission_master": {
                "name": "Mission Masters",
                "description": "Complete 25 clan missions",
                "emoji": "🎯",
                "target": 25,
                "metric": "missions_completed",
                "rarity": "epic",
                "rewards": {
                    "clan_xp": 7000,
                    "clan_bank": 350000,
                    "gems_per_member": 140,
                    "title": "Mission Masters",
                    "perk": "mission_expert"
                }
            }
        }
        
        # Achievement perk effects
        self.perk_effects = {
            "wealth_bonus": {
                "name": "Wealth Bonus",
                "description": "+5% to all member earnings",
                "effect": "earning_multiplier",
                "value": 0.05
            },
            "nft_boost": {
                "name": "NFT Boost",
                "description": "+10% NFT value and rare chance",
                "effect": "nft_multiplier",
                "value": 0.10
            },
            "event_master": {
                "name": "Event Master",
                "description": "+20% event points for all members",
                "effect": "event_multiplier",
                "value": 0.20
            },
            "salary_boost": {
                "name": "Salary Boost",
                "description": "+10% salary for all members",
                "effect": "salary_multiplier",
                "value": 0.10
            },
            "member_boost": {
                "name": "Member Boost",
                "description": "+25% XP gain for clan",
                "effect": "xp_multiplier",
                "value": 0.25
            },
            "elite_status": {
                "name": "Elite Status",
                "description": "All bonuses +50%, exclusive features",
                "effect": "elite_multiplier",
                "value": 0.50
            },
            "contribution_bonus": {
                "name": "Contribution Bonus",
                "description": "+15% bonus on clan bank deposits",
                "effect": "deposit_multiplier",
                "value": 0.15
            },
            "battle_master": {
                "name": "Battle Master",
                "description": "+30% battle power and rewards",
                "effect": "battle_multiplier",
                "value": 0.30
            },
            "pioneer_bonus": {
                "name": "Pioneer Bonus",
                "description": "+10% to all clan activities",
                "effect": "general_multiplier",
                "value": 0.10
            },
            "mission_expert": {
                "name": "Mission Expert",
                "description": "+25% mission progress speed",
                "effect": "mission_multiplier",
                "value": 0.25
            }
        }

    def calculate_metric_value(self, clan_data, metric):
        """Calculate current value for a specific metric"""
        try:
            if metric == "net_worth":
                return self.clan_system.calculate_clan_net_worth(clan_data)
            
            elif metric == "total_nfts":
                total_nfts = 0
                members = clan_data.get('members', {})
                for member_id in members:
                    try:
                        user_data = self.clan_system.get_user_data(int(member_id))
                        if user_data:
                            total_nfts += len(user_data.get('nfts', {}))
                    except:
                        pass
                return total_nfts
            
            elif metric == "events_won":
                return clan_data.get('stats', {}).get('events_won', 0)
            
            elif metric == "total_salary_claims":
                # This would need to be tracked separately
                # For now, estimate based on member streaks
                total_claims = 0
                members = clan_data.get('members', {})
                for member_id in members:
                    try:
                        user_data = self.clan_system.get_user_data(int(member_id))
                        if user_data:
                            # Estimate based on streak (rough approximation)
                            total_claims += user_data.get('streak', 0) * 10
                    except:
                        pass
                return total_claims
            
            elif metric == "max_members_reached":
                return clan_data.get('stats', {}).get('max_members_reached', len(clan_data.get('members', {})))
            
            elif metric == "clan_level":
                return clan_data.get('level', {}).get('current_level', 1)
            
            elif metric == "total_contributions":
                total_contributions = 0
                members = clan_data.get('members', {})
                for member_id, member_data in members.items():
                    total_contributions += member_data.get('contributions', {}).get('total_deposited', 0)
                return total_contributions
            
            elif metric == "battles_won":
                return clan_data.get('stats', {}).get('battles_won', 0)
            
            elif metric == "creation_order":
                # This would need to be tracked when clans are created
                return clan_data.get('creation_order', 999)
            
            elif metric == "missions_completed":
                return clan_data.get('stats', {}).get('missions_completed', 0)
            
            return 0
            
        except Exception as e:
            print(f"Error calculating metric {metric}: {e}")
            return 0

    def check_achievements(self, clan_id, clan_data):
        """Check if clan has earned any new achievements"""
        try:
            current_achievements = clan_data.get('achievements', {})
            newly_earned = []
            
            for achievement_id, achievement in self.achievements.items():
                # Skip if already earned
                if achievement_id in current_achievements:
                    continue
                
                # Calculate current metric value
                current_value = self.calculate_metric_value(clan_data, achievement['metric'])
                
                # Check if target is reached
                if current_value >= achievement['target']:
                    newly_earned.append(achievement_id)
            
            return newly_earned
            
        except Exception as e:
            print(f"Error checking achievements: {e}")
            return []

    def award_achievement(self, clan_id, achievement_id, clan_data):
        """Award an achievement to a clan"""
        try:
            achievement = self.achievements[achievement_id]
            
            # Add achievement to clan
            if 'achievements' not in clan_data:
                clan_data['achievements'] = {}
            
            clan_data['achievements'][achievement_id] = {
                'earned_at': datetime.utcnow().isoformat(),
                'name': achievement['name'],
                'description': achievement['description'],
                'emoji': achievement['emoji'],
                'rarity': achievement['rarity']
            }
            
            # Award rewards
            rewards = achievement['rewards']
            
            # Clan XP
            if 'clan_xp' in rewards:
                self.clan_system.add_clan_experience(clan_id, rewards['clan_xp'])
            
            # Clan bank
            if 'clan_bank' in rewards:
                current_bank = clan_data.get('bank', {}).get('balance', 0)
                self.clan_system.update_clan_data(clan_id, {
                    'bank/balance': current_bank + rewards['clan_bank']
                })
            
            # Gems per member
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
            
            # Clan title
            if 'title' in rewards:
                self.clan_system.update_clan_data(clan_id, {
                    'title': rewards['title']
                })
            
            # Unlock perk
            if 'perk' in rewards:
                current_perks = clan_data.get('achievement_perks', [])
                if rewards['perk'] not in current_perks:
                    current_perks.append(rewards['perk'])
                    self.clan_system.update_clan_data(clan_id, {
                        'achievement_perks': current_perks
                    })
            
            # Update clan data
            self.clan_system.update_clan_data(clan_id, {
                'achievements': clan_data['achievements'],
                'last_active': datetime.utcnow().isoformat()
            })
            
            return True
            
        except Exception as e:
            print(f"Error awarding achievement: {e}")
            return False

def setup_clan_achievements(bot, clan_system):
    """Setup clan achievements system"""
    
    achievements_system = ClanAchievements(clan_system)
    
    @bot.tree.command(name="clan_achievements", description="View your clan's achievements and progress")
    async def clan_achievements(interaction: discord.Interaction):
        """Display clan achievements"""
        try:
            user_id = interaction.user.id
            clan_id, clan_data = clan_system.get_user_clan(user_id)
            
            if not clan_id:
                await interaction.response.send_message(
                    "❌ You're not in a clan! Join or create one first.",
                    ephemeral=True
                )
                return
            
            # Check for new achievements
            newly_earned = achievements_system.check_achievements(clan_id, clan_data)
            
            # Award new achievements
            for achievement_id in newly_earned:
                achievements_system.award_achievement(clan_id, achievement_id, clan_data)
            
            # Refresh clan data after potential updates
            clan_data = clan_system.get_clan_data(clan_id)
            
            earned_achievements = clan_data.get('achievements', {})
            
            embed = discord.Embed(
                title=f"🏅 {clan_data.get('name', 'Unknown')} Achievements",
                description=f"**{len(earned_achievements)}** / **{len(achievements_system.achievements)}** achievements earned",
                color=discord.Color.gold()
            )
            
            # Show newly earned achievements
            if newly_earned:
                new_achievements_text = []
                for achievement_id in newly_earned:
                    achievement = achievements_system.achievements[achievement_id]
                    new_achievements_text.append(f"{achievement['emoji']} **{achievement['name']}**")
                
                embed.add_field(
                    name="🎉 New Achievements Unlocked!",
                    value="\\n".join(new_achievements_text),
                    inline=False
                )
            
            # Show earned achievements by rarity
            rarity_order = ["legendary", "epic", "rare", "uncommon", "common"]
            
            for rarity in rarity_order:
                rarity_achievements = []
                for achievement_id, achievement_data in earned_achievements.items():
                    if achievement_data.get('rarity') == rarity:
                        achievement_config = achievements_system.achievements.get(achievement_id, {})
                        rarity_achievements.append(
                            f"{achievement_data['emoji']} **{achievement_data['name']}**\\n"
                            f"   {achievement_data['description']}"
                        )
                
                if rarity_achievements:
                    rarity_emojis = {
                        "legendary": "👑",
                        "epic": "💜",
                        "rare": "🥇",
                        "uncommon": "🥈",
                        "common": "🥉"
                    }
                    
                    embed.add_field(
                        name=f"{rarity_emojis.get(rarity, '🏅')} {rarity.title()} Achievements",
                        value="\\n\\n".join(rarity_achievements),
                        inline=False
                    )
            
            # Show progress towards next achievements
            progress_text = []
            for achievement_id, achievement in achievements_system.achievements.items():
                if achievement_id not in earned_achievements:
                    current_value = achievements_system.calculate_metric_value(clan_data, achievement['metric'])
                    target = achievement['target']
                    progress_percent = min((current_value / target) * 100, 100)
                    
                    progress_text.append(
                        f"{achievement['emoji']} **{achievement['name']}**\\n"
                        f"   {current_value:,} / {target:,} ({progress_percent:.1f}%)"
                    )
                    
                    if len(progress_text) >= 3:  # Show only top 3
                        break
            
            if progress_text:
                embed.add_field(
                    name="🎯 Progress Towards Next",
                    value="\\n\\n".join(progress_text),
                    inline=False
                )
            
            # Show active perks
            active_perks = clan_data.get('achievement_perks', [])
            if active_perks:
                perk_text = []
                for perk_id in active_perks:
                    perk = achievements_system.perk_effects.get(perk_id, {})
                    perk_text.append(f"• **{perk.get('name', perk_id)}** - {perk.get('description', 'Unknown effect')}")
                
                embed.add_field(
                    name="🎁 Active Achievement Perks",
                    value="\\n".join(perk_text),
                    inline=False
                )
            
            # Show clan title if earned
            clan_title = clan_data.get('title')
            if clan_title:
                embed.add_field(
                    name="👑 Clan Title",
                    value=f"**{clan_title}**",
                    inline=True
                )
            
            embed.set_footer(text=f"Achievements unlock exclusive perks and bonuses!")
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            print(f"Error in clan_achievements: {e}")
            await interaction.response.send_message(
                "❌ An error occurred while loading clan achievements!",
                ephemeral=True
            )

    @bot.tree.command(name="achievement_list", description="View all available clan achievements")
    async def achievement_list(interaction: discord.Interaction):
        """Display all available clan achievements"""
        try:
            embed = discord.Embed(
                title="🏅 All Clan Achievements",
                description="Complete these challenges to unlock exclusive rewards and perks!",
                color=discord.Color.gold()
            )
            
            # Group achievements by rarity
            rarity_order = ["legendary", "epic", "rare", "uncommon", "common"]
            
            for rarity in rarity_order:
                rarity_achievements = []
                for achievement_id, achievement in achievements_system.achievements.items():
                    if achievement.get('rarity') == rarity:
                        rewards = achievement['rewards']
                        reward_text = f"XP: {rewards.get('clan_xp', 0)}, Bank: ${rewards.get('clan_bank', 0):,}, Gems: {rewards.get('gems_per_member', 0)}"
                        
                        rarity_achievements.append(
                            f"{achievement['emoji']} **{achievement['name']}**\\n"
                            f"   {achievement['description']}\\n"
                            f"   Rewards: {reward_text}"
                        )
                
                if rarity_achievements:
                    rarity_emojis = {
                        "legendary": "👑",
                        "epic": "💜", 
                        "rare": "🥇",
                        "uncommon": "🥈",
                        "common": "🥉"
                    }
                    
                    embed.add_field(
                        name=f"{rarity_emojis.get(rarity, '🏅')} {rarity.title()} Achievements",
                        value="\\n\\n".join(rarity_achievements),
                        inline=False
                    )
            
            embed.set_footer(text="Use /clan_achievements to check your progress!")
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            print(f"Error in achievement_list: {e}")
            await interaction.response.send_message(
                "❌ An error occurred while loading achievement list!",
                ephemeral=True
            )

    # Prefix command versions
    @bot.command(name="clan_achievements", aliases=["ca"])
    async def clan_achievements_prefix(ctx):
        """Prefix version of clan achievements"""
        await ctx.send("Use the slash command `/clan_achievements` to view your clan's achievements!")

    @bot.command(name="achievement_list", aliases=["al"])
    async def achievement_list_prefix(ctx):
        """Prefix version of achievement list"""
        await ctx.send("Use the slash command `/achievement_list` to view all available achievements!")

    return achievements_system
