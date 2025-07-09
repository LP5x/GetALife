import discord
from discord.ext import commands
from discord import app_commands
from datetime import datetime, timedelta, timezone
import uuid

class ClanUpgrades:
    def __init__(self, clan_system):
        self.clan_system = clan_system
        
        # Available clan base upgrades
        self.upgrades = {
            "stock_terminal": {
                "name": "Stock Terminal",
                "description": "Advanced trading terminal that boosts stock returns",
                "emoji": "📈",
                "cost": 5000000,  # $5M
                "effect": "stock_returns",
                "bonus": 0.02,  # +2% stock returns
                "category": "trading",
                "max_level": 5,
                "cost_multiplier": 1.5,
                "requirements": {
                    "clan_level": 3,
                    "net_worth": 10000000
                }
            },
            "casino_lounge": {
                "name": "Casino Lounge",
                "description": "Luxurious casino area providing daily casino tokens",
                "emoji": "🎰",
                "cost": 3000000,  # $3M
                "effect": "daily_casino_token",
                "bonus": 1,  # +1 daily casino token
                "category": "gambling",
                "max_level": 3,
                "cost_multiplier": 2.0,
                "requirements": {
                    "clan_level": 2,
                    "members": 15
                }
            },
            "minting_station": {
                "name": "Minting Station",
                "description": "Advanced NFT minting equipment for higher rarity chances",
                "emoji": "🖼️",
                "cost": 7000000,  # $7M
                "effect": "nft_rarity_boost",
                "bonus": 0.10,  # +10% chance for higher rarity NFT
                "category": "nft",
                "max_level": 4,
                "cost_multiplier": 1.8,
                "requirements": {
                    "clan_level": 4,
                    "total_nfts": 50
                }
            },
            "research_lab": {
                "name": "Research Lab",
                "description": "Increases clan XP gain from all activities",
                "emoji": "🧪",
                "cost": 4000000,  # $4M
                "effect": "xp_multiplier",
                "bonus": 0.15,  # +15% clan XP gain
                "category": "general",
                "max_level": 5,
                "cost_multiplier": 1.6,
                "requirements": {
                    "clan_level": 3,
                    "missions_completed": 5
                }
            },
            "gem_refinery": {
                "name": "Gem Refinery",
                "description": "Processes gems more efficiently for better rewards",
                "emoji": "💎",
                "cost": 2500000,  # $2.5M
                "effect": "gem_multiplier",
                "bonus": 0.25,  # +25% gem rewards
                "category": "general",
                "max_level": 4,
                "cost_multiplier": 1.7,
                "requirements": {
                    "clan_level": 2,
                    "total_gems": 1000
                }
            },
            "salary_office": {
                "name": "Salary Office",
                "description": "Streamlined payroll system for enhanced salary bonuses",
                "emoji": "💼",
                "cost": 1500000,  # $1.5M
                "effect": "salary_multiplier",
                "bonus": 0.10,  # +10% salary for all members
                "category": "general",
                "max_level": 3,
                "cost_multiplier": 1.5,
                "requirements": {
                    "clan_level": 1,
                    "members": 10
                }
            },
            "war_room": {
                "name": "War Room",
                "description": "Strategic command center for clan battles",
                "emoji": "⚔️",
                "cost": 6000000,  # $6M
                "effect": "battle_advantage",
                "bonus": 0.20,  # +20% battle performance
                "category": "battle",
                "max_level": 3,
                "cost_multiplier": 2.2,
                "requirements": {
                    "clan_level": 5,
                    "battles_won": 5
                }
            },
            "bank_vault": {
                "name": "Bank Vault",
                "description": "Secure storage that generates passive income",
                "emoji": "🏦",
                "cost": 8000000,  # $8M
                "effect": "passive_income",
                "bonus": 0.01,  # +1% daily passive income on bank balance
                "category": "financial",
                "max_level": 5,
                "cost_multiplier": 1.9,
                "requirements": {
                    "clan_level": 4,
                    "clan_bank": 5000000
                }
            },
            "member_quarters": {
                "name": "Member Quarters",
                "description": "Comfortable living space that increases member limit",
                "emoji": "🏠",
                "cost": 3500000,  # $3.5M
                "effect": "member_limit",
                "bonus": 5,  # +5 member slots
                "category": "general",
                "max_level": 10,
                "cost_multiplier": 1.4,
                "requirements": {
                    "clan_level": 2,
                    "members": 25
                }
            },
            "training_ground": {
                "name": "Training Ground",
                "description": "Facility for improving member skills and reducing cooldowns",
                "emoji": "🏋️",
                "cost": 2000000,  # $2M
                "effect": "cooldown_reduction",
                "bonus": 0.15,  # -15% cooldown reduction
                "category": "general",
                "max_level": 3,
                "cost_multiplier": 1.8,
                "requirements": {
                    "clan_level": 2,
                    "members": 20
                }
            }
        }
        
        # Upgrade categories for organization
        self.categories = {
            "trading": {
                "name": "Trading",
                "emoji": "📈",
                "description": "Upgrades that boost trading and investment activities"
            },
            "gambling": {
                "name": "Gambling",
                "emoji": "🎰",
                "description": "Upgrades that enhance casino and dice game rewards"
            },
            "nft": {
                "name": "NFT",
                "emoji": "🖼️",
                "description": "Upgrades that improve NFT minting and trading"
            },
            "general": {
                "name": "General",
                "emoji": "⚙️",
                "description": "General purpose upgrades for overall clan improvement"
            },
            "battle": {
                "name": "Battle",
                "emoji": "⚔️",
                "description": "Upgrades that provide advantages in clan battles"
            },
            "financial": {
                "name": "Financial",
                "emoji": "💰",
                "description": "Upgrades that improve financial management and income"
            }
        }

    def get_upgrade_cost(self, upgrade_id, level):
        """Calculate cost for a specific upgrade level"""
        upgrade = self.upgrades.get(upgrade_id)
        if not upgrade:
            return 0
        
        base_cost = upgrade['cost']
        multiplier = upgrade['cost_multiplier']
        
        # Cost increases exponentially with each level
        return int(base_cost * (multiplier ** (level - 1)))

    def get_upgrade_bonus(self, upgrade_id, level):
        """Calculate bonus for a specific upgrade level"""
        upgrade = self.upgrades.get(upgrade_id)
        if not upgrade:
            return 0
        
        base_bonus = upgrade['bonus']
        
        # Bonus increases with each level
        return base_bonus * level

    def check_upgrade_requirements(self, clan_data, upgrade_id):
        """Check if clan meets requirements for an upgrade"""
        upgrade = self.upgrades.get(upgrade_id)
        if not upgrade:
            return False, "Upgrade not found"
        
        requirements = upgrade.get('requirements', {})
        
        # Check clan level
        if 'clan_level' in requirements:
            required_level = requirements['clan_level']
            current_level = clan_data.get('level', {}).get('current_level', 1)
            if current_level < required_level:
                return False, f"Requires clan level {required_level} (current: {current_level})"
        
        # Check member count
        if 'members' in requirements:
            required_members = requirements['members']
            current_members = len(clan_data.get('members', {}))
            if current_members < required_members:
                return False, f"Requires {required_members} members (current: {current_members})"
        
        # Check net worth
        if 'net_worth' in requirements:
            required_net_worth = requirements['net_worth']
            current_net_worth = self.clan_system.calculate_clan_net_worth(clan_data)
            if current_net_worth < required_net_worth:
                return False, f"Requires ${required_net_worth:,} net worth (current: ${current_net_worth:,.0f})"
        
        # Check clan bank balance
        if 'clan_bank' in requirements:
            required_bank = requirements['clan_bank']
            current_bank = clan_data.get('bank', {}).get('balance', 0)
            if current_bank < required_bank:
                return False, f"Requires ${required_bank:,} in clan bank (current: ${current_bank:,.0f})"
        
        # Check total NFTs
        if 'total_nfts' in requirements:
            required_nfts = requirements['total_nfts']
            total_nfts = 0
            members = clan_data.get('members', {})
            for member_id in members:
                try:
                    user_data = self.clan_system.get_user_data(int(member_id))
                    if user_data:
                        total_nfts += len(user_data.get('nfts', {}))
                except:
                    pass
            if total_nfts < required_nfts:
                return False, f"Requires {required_nfts} total NFTs (current: {total_nfts})"
        
        # Check missions completed
        if 'missions_completed' in requirements:
            required_missions = requirements['missions_completed']
            current_missions = clan_data.get('stats', {}).get('missions_completed', 0)
            if current_missions < required_missions:
                return False, f"Requires {required_missions} completed missions (current: {current_missions})"
        
        # Check battles won
        if 'battles_won' in requirements:
            required_battles = requirements['battles_won']
            current_battles = clan_data.get('stats', {}).get('battles_won', 0)
            if current_battles < required_battles:
                return False, f"Requires {required_battles} battles won (current: {current_battles})"
        
        # Check total gems
        if 'total_gems' in requirements:
            required_gems = requirements['total_gems']
            total_gems = 0
            members = clan_data.get('members', {})
            for member_id in members:
                try:
                    user_data = self.clan_system.get_user_data(int(member_id))
                    if user_data:
                        total_gems += user_data.get('gems', 0)
                except:
                    pass
            if total_gems < required_gems:
                return False, f"Requires {required_gems} total gems (current: {total_gems})"
        
        return True, "Requirements met"

    def purchase_upgrade(self, clan_id, upgrade_id):
        """Purchase an upgrade for the clan"""
        try:
            clan_data = self.clan_system.get_clan_data(clan_id)
            if not clan_data:
                return False, "Clan not found"
            
            upgrade = self.upgrades.get(upgrade_id)
            if not upgrade:
                return False, "Upgrade not found"
            
            # Get current upgrade level
            current_upgrades = clan_data.get('upgrades', {})
            current_level = current_upgrades.get(upgrade_id, {}).get('level', 0)
            
            # Check if upgrade is at max level
            if current_level >= upgrade['max_level']:
                return False, f"Upgrade is already at maximum level ({upgrade['max_level']})"
            
            # Check requirements
            can_purchase, requirement_msg = self.check_upgrade_requirements(clan_data, upgrade_id)
            if not can_purchase:
                return False, requirement_msg
            
            # Calculate cost for next level
            next_level = current_level + 1
            cost = self.get_upgrade_cost(upgrade_id, next_level)
            
            # Check clan bank balance
            current_bank = clan_data.get('bank', {}).get('balance', 0)
            if current_bank < cost:
                return False, f"Insufficient clan bank funds! Need ${cost:,} but have ${current_bank:,.0f}"
            
            # Purchase upgrade
            new_bank_balance = current_bank - cost
            
            # Update upgrade data
            if 'upgrades' not in current_upgrades:
                current_upgrades = {}
            
            current_upgrades[upgrade_id] = {
                'level': next_level,
            'purchased_at': datetime.now(timezone.utc).isoformat(),
                'total_spent': current_upgrades.get(upgrade_id, {}).get('total_spent', 0) + cost
            }
            
            # Update clan data
            updates = {
                'bank/balance': new_bank_balance,
                'upgrades': current_upgrades,
            'last_updated': datetime.now(timezone.utc).isoformat()
            }
            
            if self.clan_system.update_clan_data(clan_id, updates):
                # Add clan XP for purchase
                xp_reward = cost // 100000  # 1 XP per $100k spent
                self.clan_system.add_clan_experience(clan_id, xp_reward)
                
                return True, f"Successfully purchased {upgrade['name']} level {next_level}!"
            else:
                return False, "Failed to update clan data"
                
        except Exception as e:
            print(f"Error purchasing upgrade: {e}")
            return False, "An error occurred while purchasing the upgrade"

    def get_active_upgrade_effects(self, clan_data):
        """Get all active upgrade effects for a clan"""
        effects = {}
        upgrades = clan_data.get('upgrades', {})
        
        for upgrade_id, upgrade_data in upgrades.items():
            if upgrade_id in self.upgrades:
                upgrade_config = self.upgrades[upgrade_id]
                level = upgrade_data.get('level', 0)
                
                if level > 0:
                    effect_type = upgrade_config['effect']
                    bonus = self.get_upgrade_bonus(upgrade_id, level)
                    
                    if effect_type not in effects:
                        effects[effect_type] = 0
                    effects[effect_type] += bonus
        
        return effects

def setup_clan_upgrades(bot, clan_system):
    """Setup clan upgrades system"""
    
    upgrades_system = ClanUpgrades(clan_system)
    
    @bot.tree.command(name="clan_upgrades", description="View and purchase clan base upgrades")
    async def clan_upgrades(interaction: discord.Interaction):
        """Display clan upgrades menu"""
        try:
            user_id = interaction.user.id
            clan_id, clan_data = clan_system.get_user_clan(user_id)
            
            if not clan_id:
                await interaction.response.send_message(
                    "❌ You must be in a clan to view upgrades!",
                    ephemeral=True
                )
                return
            
            # Get current upgrades
            current_upgrades = clan_data.get('upgrades', {})
            clan_bank = clan_data.get('bank', {}).get('balance', 0)
            
            embed = discord.Embed(
                title=f"🏰 {clan_data.get('name', 'Unknown')} Base Upgrades",
                description=f"**Clan Bank:** ${clan_bank:,.2f}",
                color=discord.Color.blue()
            )
            
            # Group upgrades by category
            for category_id, category_info in upgrades_system.categories.items():
                category_upgrades = []
                
                for upgrade_id, upgrade in upgrades_system.upgrades.items():
                    if upgrade['category'] == category_id:
                        current_level = current_upgrades.get(upgrade_id, {}).get('level', 0)
                        max_level = upgrade['max_level']
                        
                        if current_level == 0:
                            # Not purchased yet
                            cost = upgrades_system.get_upgrade_cost(upgrade_id, 1)
                            can_purchase, requirement_msg = upgrades_system.check_upgrade_requirements(clan_data, upgrade_id)
                            
                            if can_purchase and clan_bank >= cost:
                                status = f"💰 ${cost:,} - Available"
                            elif can_purchase:
                                status = f"💸 ${cost:,} - Need more funds"
                            else:
                                status = f"🔒 Locked - {requirement_msg}"
                        elif current_level >= max_level:
                            # Max level
                            bonus = upgrades_system.get_upgrade_bonus(upgrade_id, current_level)
                            status = f"⭐ Level {current_level}/{max_level} - MAX"
                        else:
                            # Can upgrade
                            next_cost = upgrades_system.get_upgrade_cost(upgrade_id, current_level + 1)
                            if clan_bank >= next_cost:
                                status = f"⬆️ Level {current_level}/{max_level} - Upgrade: ${next_cost:,}"
                            else:
                                status = f"📊 Level {current_level}/{max_level} - Need: ${next_cost:,}"
                        
                        category_upgrades.append(
                            f"{upgrade['emoji']} **{upgrade['name']}**\\n"
                            f"   {upgrade['description']}\\n"
                            f"   {status}"
                        )
                
                if category_upgrades:
                    embed.add_field(
                        name=f"{category_info['emoji']} {category_info['name']}",
                        value="\\n\\n".join(category_upgrades),
                        inline=False
                    )
            
            # Show active effects
            active_effects = upgrades_system.get_active_upgrade_effects(clan_data)
            if active_effects:
                effect_text = []
                effect_names = {
                    'stock_returns': '📈 Stock Returns',
                    'daily_casino_token': '🎰 Daily Casino Tokens',
                    'nft_rarity_boost': '🖼️ NFT Rarity Boost',
                    'xp_multiplier': '⭐ XP Multiplier',
                    'gem_multiplier': '💎 Gem Multiplier',
                    'salary_multiplier': '💼 Salary Multiplier',
                    'battle_advantage': '⚔️ Battle Advantage',
                    'passive_income': '🏦 Passive Income',
                    'member_limit': '👥 Member Limit',
                    'cooldown_reduction': '⏰ Cooldown Reduction'
                }
                
                for effect_type, bonus in active_effects.items():
                    effect_name = effect_names.get(effect_type, effect_type)
                    if effect_type in ['member_limit']:
                        effect_text.append(f"{effect_name}: +{bonus:.0f}")
                    else:
                        effect_text.append(f"{effect_name}: +{bonus:.1%}")
                
                embed.add_field(
                    name="🎁 Active Effects",
                    value="\\n".join(effect_text),
                    inline=False
                )
            
            embed.add_field(
                name="💡 How to Purchase",
                value="Use `/clan_purchase_upgrade <upgrade_name>` to buy an upgrade!\\nOnly clan leaders and officers can purchase upgrades.",
                inline=False
            )
            
            embed.set_footer(text="Upgrades provide permanent bonuses to your clan!")
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            print(f"Error in clan_upgrades: {e}")
            await interaction.response.send_message(
                "❌ An error occurred while loading clan upgrades!",
                ephemeral=True
            )

    @bot.tree.command(name="clan_purchase_upgrade", description="Purchase a specific clan upgrade")
    @app_commands.describe(upgrade="Name of the upgrade to purchase")
    @app_commands.choices(upgrade=[
        app_commands.Choice(name="Stock Terminal 📈", value="stock_terminal"),
        app_commands.Choice(name="Casino Lounge 🎰", value="casino_lounge"),
        app_commands.Choice(name="Minting Station 🖼️", value="minting_station"),
        app_commands.Choice(name="Research Lab 🧪", value="research_lab"),
        app_commands.Choice(name="Gem Refinery 💎", value="gem_refinery"),
        app_commands.Choice(name="Salary Office 💼", value="salary_office"),
        app_commands.Choice(name="War Room ⚔️", value="war_room"),
        app_commands.Choice(name="Bank Vault 🏦", value="bank_vault"),
        app_commands.Choice(name="Member Quarters 🏠", value="member_quarters"),
        app_commands.Choice(name="Training Ground 🏋️", value="training_ground")
    ])
    async def clan_purchase_upgrade(interaction: discord.Interaction, upgrade: str):
        """Purchase a clan upgrade"""
        try:
            user_id = interaction.user.id
            clan_id, clan_data = clan_system.get_user_clan(user_id)
            
            if not clan_id:
                await interaction.response.send_message(
                    "❌ You must be in a clan to purchase upgrades!",
                    ephemeral=True
                )
                return
            
            # Check permissions
            user_role = clan_data.get('members', {}).get(str(user_id), {}).get('role', 'member')
            if user_role not in ['leader', 'officer']:
                await interaction.response.send_message(
                    "❌ Only clan leaders and officers can purchase upgrades!",
                    ephemeral=True
                )
                return
            
            # Purchase upgrade
            success, message = upgrades_system.purchase_upgrade(clan_id, upgrade)
            
            if success:
                # Get updated clan data
                updated_clan_data = clan_system.get_clan_data(clan_id)
                upgrade_config = upgrades_system.upgrades[upgrade]
                current_level = updated_clan_data.get('upgrades', {}).get(upgrade, {}).get('level', 0)
                
                embed = discord.Embed(
                    title="✅ Upgrade Purchased!",
                    description=message,
                    color=discord.Color.green()
                )
                
                # Show upgrade details
                bonus = upgrades_system.get_upgrade_bonus(upgrade, current_level)
                embed.add_field(
                    name=f"{upgrade_config['emoji']} {upgrade_config['name']}",
                    value=f"**Level:** {current_level}/{upgrade_config['max_level']}\\n**Effect:** {upgrade_config['description']}\\n**Bonus:** +{bonus:.1%}" if upgrade_config['effect'] != 'member_limit' else f"**Level:** {current_level}/{upgrade_config['max_level']}\\n**Effect:** {upgrade_config['description']}\\n**Bonus:** +{bonus:.0f}",
                    inline=False
                )
                
                # Show new bank balance
                new_bank = updated_clan_data.get('bank', {}).get('balance', 0)
                embed.add_field(
                    name="💰 Clan Bank",
                    value=f"${new_bank:,.2f}",
                    inline=True
                )
                
                # Show if can upgrade again
                if current_level < upgrade_config['max_level']:
                    next_cost = upgrades_system.get_upgrade_cost(upgrade, current_level + 1)
                    embed.add_field(
                        name="⬆️ Next Upgrade",
                        value=f"Level {current_level + 1}: ${next_cost:,}",
                        inline=True
                    )
                
                await interaction.response.send_message(embed=embed)
            else:
                await interaction.response.send_message(
                    f"❌ {message}",
                    ephemeral=True
                )
                
        except Exception as e:
            print(f"Error in clan_purchase_upgrade: {e}")
            await interaction.response.send_message(
                "❌ An error occurred while purchasing the upgrade!",
                ephemeral=True
            )

    # Prefix command versions
    @bot.command(name="clan_upgrades", aliases=["cu"])
    async def clan_upgrades_prefix(ctx):
        """Prefix version of clan upgrades"""
        await ctx.send("Use the slash command `/clan_upgrades` to view your clan's base upgrades!")

    @bot.command(name="clan_purchase_upgrade", aliases=["cpu"])
    async def clan_purchase_upgrade_prefix(ctx, *, upgrade_name):
        """Prefix version of clan purchase upgrade"""
        await ctx.send(f"Use the slash command `/clan_purchase_upgrade` to purchase '{upgrade_name}'!")

    return upgrades_system
