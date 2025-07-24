"""
Clan System Integration
This file integrates the clan system with the main bot
"""

from features.clan_system import setup_clan_system
from features.clan_events import setup_clan_events
from features.clan_achievements import setup_clan_achievements
from features.clan_battles import setup_clan_battles
from features.clan_quests import setup_clan_quests
from features.clan_channels import setup_clan_channels
import discord
from discord.ext import commands
from discord import app_commands
from datetime import datetime, timezone

def setup_complete_clan_system(bot, get_user_data_func, update_user_data_func, db_ref):
    """
    Setup the complete clan system with all features
    """
    
    # Initialize core clan system
    clan_system = setup_clan_system(bot, get_user_data_func, update_user_data_func, db_ref)
    
    # Setup clan events
    setup_clan_events(bot, clan_system)
    
    # Setup clan achievements
    achievements_system = setup_clan_achievements(bot, clan_system)
    
    # Setup clan battles
    battles_system = setup_clan_battles(bot, clan_system)
    
    # Setup clan quests
    quests_system = setup_clan_quests(bot, clan_system, get_user_data_func, update_user_data_func, db_ref)
    
    # Setup clan channels
    channels_system = setup_clan_channels(bot, clan_system)
    
    # Attach systems to clan system for cross-referencing
    clan_system.quests_system = quests_system
    clan_system.channels_system = channels_system
    
    # Additional clan management commands
    
    @bot.tree.command(name="clan_leave", description="Leave your current clan")
    async def clan_leave(interaction: discord.Interaction):
        """Leave current clan"""
        try:
            user_id = interaction.user.id
            clan_id, clan_data = clan_system.get_user_clan(user_id)
            
            if not clan_id:
                await interaction.response.send_message(
                    "❌ You're not in a clan!",
                    ephemeral=True
                )
                return
            
            # Check if user is the leader
            if clan_data.get('leader') == str(user_id):
                await interaction.response.send_message(
                    "❌ Clan leaders cannot leave! Transfer leadership first or disband the clan.",
                    ephemeral=True
                )
                return
            
            # Remove user from clan
            clan_system.update_clan_data(clan_id, {
                f'members/{user_id}': None,
                'stats/member_count': len(clan_data.get('members', {})) - 1,
                'last_active': datetime.now(timezone.utc).isoformat()
            })
            
            # Remove member from clan channel
            try:
                if hasattr(clan_system, 'channels_system') and interaction.guild:
                    await clan_system.channels_system.remove_member_from_channel(
                        interaction.guild, clan_id, user_id
                    )
            except Exception as e:
                print(f"Error removing member from clan channel: {e}")
            
            # Log the leave action
            clan_system.log_clan_action(clan_id, "MEMBER_LEFT", f"<@{user_id}> left the clan")
            
            embed = discord.Embed(
                title="👋 Left Clan",
                description=f"You have left **{clan_data.get('name', 'Unknown')}**",
                color=discord.Color.orange()
            )
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            print(f"Error in clan_leave: {e}")
            try:
                # First try the standard response
                await interaction.response.send_message(
                    "❌ An error occurred while leaving the clan!",
                    ephemeral=True
                )
            except discord.errors.InteractionResponded:
                # If the interaction was already responded to, use followup
                try:
                    await interaction.followup.send(
                        "❌ An error occurred while leaving the clan!",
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
                        "❌ An error occurred while leaving the clan!",
                        ephemeral=True
                    )
                except Exception:
                    # If all else fails, just log the error
                    print("Failed to send error message to user")

    @bot.tree.command(name="clan_kick", description="Kick a member from your clan")
    @app_commands.describe(user="User to kick from the clan")
    async def clan_kick(interaction: discord.Interaction, user: discord.User):
        """Kick a member from clan"""
        try:
            user_id = interaction.user.id
            target_id = user.id
            
            clan_id, clan_data = clan_system.get_user_clan(user_id)
            
            if not clan_id:
                await interaction.response.send_message(
                    "❌ You're not in a clan!",
                    ephemeral=True
                )
                return
            
            # Check permissions
            kicker_role = clan_data.get('members', {}).get(str(user_id), {}).get('role', 'member')
            if kicker_role not in ['leader', 'officer']:
                await interaction.response.send_message(
                    "❌ Only leaders and officers can kick members!",
                    ephemeral=True
                )
                return
            
            # Check if target is in the clan
            if str(target_id) not in clan_data.get('members', {}):
                await interaction.response.send_message(
                    f"❌ {user.mention} is not in your clan!",
                    ephemeral=True
                )
                return
            
            # Cannot kick the leader
            if clan_data.get('leader') == str(target_id):
                await interaction.response.send_message(
                    "❌ Cannot kick the clan leader!",
                    ephemeral=True
                )
                return
            
            # Officers cannot kick other officers unless they're the leader
            target_role = clan_data.get('members', {}).get(str(target_id), {}).get('role', 'member')
            if kicker_role == 'officer' and target_role == 'officer':
                await interaction.response.send_message(
                    "❌ Officers cannot kick other officers!",
                    ephemeral=True
                )
                return
            
            # Remove user from clan
            clan_system.update_clan_data(clan_id, {
                f'members/{target_id}': None,
                'stats/member_count': len(clan_data.get('members', {})) - 1,
                'last_active': datetime.now(timezone.utc).isoformat()
            })
            
            # Remove member from clan channel
            try:
                if hasattr(clan_system, 'channels_system') and interaction.guild:
                    await clan_system.channels_system.remove_member_from_channel(
                        interaction.guild, clan_id, target_id
                    )
            except Exception as e:
                print(f"Error removing member from clan channel: {e}")
            
            # Log the kick action
            clan_system.log_clan_action(clan_id, "MEMBER_KICKED", f"<@{user_id}> kicked <@{target_id}> from the clan")
            
            embed = discord.Embed(
                title="👢 Member Kicked",
                description=f"{user.mention} has been kicked from **{clan_data.get('name', 'Unknown')}**",
                color=discord.Color.red()
            )
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            print(f"Error in clan_kick: {e}")
            await interaction.response.send_message(
                "❌ An error occurred while kicking the member!",
                ephemeral=True
            )

    @bot.tree.command(name="clan_promote", description="Promote a member to officer")
    @app_commands.describe(user="User to promote to officer")
    async def clan_promote(interaction: discord.Interaction, user: discord.User):
        """Promote a member to officer"""
        try:
            user_id = interaction.user.id
            target_id = user.id
            
            clan_id, clan_data = clan_system.get_user_clan(user_id)
            
            if not clan_id:
                await interaction.response.send_message(
                    "❌ You're not in a clan!",
                    ephemeral=True
                )
                return
            
            # Only leaders can promote
            if clan_data.get('leader') != str(user_id):
                await interaction.response.send_message(
                    "❌ Only the clan leader can promote members!",
                    ephemeral=True
                )
                return
            
            # Check if target is in the clan
            if str(target_id) not in clan_data.get('members', {}):
                await interaction.response.send_message(
                    f"❌ {user.mention} is not in your clan!",
                    ephemeral=True
                )
                return
            
            # Check if already an officer
            current_role = clan_data.get('members', {}).get(str(target_id), {}).get('role', 'member')
            if current_role == 'officer':
                await interaction.response.send_message(
                    f"❌ {user.mention} is already an officer!",
                    ephemeral=True
                )
                return
            
            # Promote to officer
            clan_system.update_clan_data(clan_id, {
                f'members/{target_id}/role': 'officer',
                'last_active': datetime.now(timezone.utc).isoformat()
            })
            
            # Add to officers list
            officers = clan_data.get('officers', [])
            if str(target_id) not in officers:
                officers.append(str(target_id))
                clan_system.update_clan_data(clan_id, {'officers': officers})
            
            # Log the promotion action
            clan_system.log_clan_action(clan_id, "MEMBER_PROMOTED", f"<@{user_id}> promoted <@{target_id}> to Officer")
            
            embed = discord.Embed(
                title="⭐ Member Promoted",
                description=f"{user.mention} has been promoted to **Officer** in **{clan_data.get('name', 'Unknown')}**!",
                color=discord.Color.green()
            )
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            print(f"Error in clan_promote: {e}")
            await interaction.response.send_message(
                "❌ An error occurred while promoting the member!",
                ephemeral=True
            )

    @bot.tree.command(name="clan_demote", description="Demote an officer to member")
    @app_commands.describe(user="Officer to demote to member")
    async def clan_demote(interaction: discord.Interaction, user: discord.User):
        """Demote an officer to member"""
        try:
            user_id = interaction.user.id
            target_id = user.id
            
            clan_id, clan_data = clan_system.get_user_clan(user_id)
            
            if not clan_id:
                await interaction.response.send_message(
                    "❌ You're not in a clan!",
                    ephemeral=True
                )
                return
            
            # Only leaders can demote
            if clan_data.get('leader') != str(user_id):
                await interaction.response.send_message(
                    "❌ Only the clan leader can demote officers!",
                    ephemeral=True
                )
                return
            
            # Check if target is in the clan
            if str(target_id) not in clan_data.get('members', {}):
                await interaction.response.send_message(
                    f"❌ {user.mention} is not in your clan!",
                    ephemeral=True
                )
                return
            
            # Check if they're an officer
            current_role = clan_data.get('members', {}).get(str(target_id), {}).get('role', 'member')
            if current_role != 'officer':
                await interaction.response.send_message(
                    f"❌ {user.mention} is not an officer!",
                    ephemeral=True
                )
                return
            
            # Demote to member
            clan_system.update_clan_data(clan_id, {
                f'members/{target_id}/role': 'member',
                'last_active': datetime.now(timezone.utc).isoformat()
            })
            
            # Remove from officers list
            officers = clan_data.get('officers', [])
            if str(target_id) in officers:
                officers.remove(str(target_id))
                clan_system.update_clan_data(clan_id, {'officers': officers})
            
            # Log the demotion action
            clan_system.log_clan_action(clan_id, "MEMBER_DEMOTED", f"<@{user_id}> demoted <@{target_id}> to Member")
            
            embed = discord.Embed(
                title="📉 Officer Demoted",
                description=f"{user.mention} has been demoted to **Member** in **{clan_data.get('name', 'Unknown')}**",
                color=discord.Color.orange()
            )
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            print(f"Error in clan_demote: {e}")
            await interaction.response.send_message(
                "❌ An error occurred while demoting the officer!",
                ephemeral=True
            )

    @bot.tree.command(name="clan_members", description="View all members in your clan")
    async def clan_members(interaction: discord.Interaction):
        """View clan members"""
        try:
            user_id = interaction.user.id
            clan_id, clan_data = clan_system.get_user_clan(user_id)
            
            if not clan_id:
                await interaction.response.send_message(
                    "❌ You're not in a clan!",
                    ephemeral=True
                )
                return
            
            members = clan_data.get('members', {})
            
            embed = discord.Embed(
                title=f"👥 {clan_data.get('name', 'Unknown')} Members",
                description=f"**{len(members)}** members in total",
                color=discord.Color.blue()
            )
            
            # Group members by role
            leaders = []
            officers = []
            regular_members = []
            
            for member_id, member_data in members.items():
                role = member_data.get('role', 'member')
                contributions = member_data.get('contributions', {}).get('total_deposited', 0)
                
                member_text = f"<@{member_id}> - ${contributions:,.0f} contributed"
                
                if role == 'leader':
                    leaders.append(member_text)
                elif role == 'officer':
                    officers.append(member_text)
                else:
                    regular_members.append(member_text)
            
            # Add fields for each role
            if leaders:
                embed.add_field(
                    name="👑 Leader",
                    value="\\n".join(leaders),
                    inline=False
                )
            
            if officers:
                embed.add_field(
                    name="⭐ Officers",
                    value="\\n".join(officers),
                    inline=False
                )
            
            if regular_members:
                # Split into chunks if too many members
                chunk_size = 10
                for i in range(0, len(regular_members), chunk_size):
                    chunk = regular_members[i:i+chunk_size]
                    embed.add_field(
                        name=f"👤 Members ({i+1}-{min(i+chunk_size, len(regular_members))})",
                        value="\\n".join(chunk),
                        inline=False
                    )
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            print(f"Error in clan_members: {e}")
            await interaction.response.send_message(
                "❌ An error occurred while loading clan members!",
                ephemeral=True
            )

    @bot.tree.command(name="clan_level", description="View your clan's level and perks")
    async def clan_level(interaction: discord.Interaction):
        """View clan level and perks"""
        try:
            user_id = interaction.user.id
            clan_id, clan_data = clan_system.get_user_clan(user_id)
            
            if not clan_id:
                await interaction.response.send_message(
                    "❌ You're not in a clan!",
                    ephemeral=True
                )
                return
            
            level_data = clan_data.get('level', {})
            current_level = level_data.get('current_level', 1)
            current_xp = level_data.get('experience', 0)
            xp_to_next = level_data.get('experience_to_next', 1000)
            
            embed = discord.Embed(
                title=f"⭐ {clan_data.get('name', 'Unknown')} - Level {current_level}",
                description=f"**{current_xp:,}** / **{xp_to_next:,}** XP to next level",
                color=discord.Color.purple()
            )
            
            # Current level perks
            current_perks = clan_system.level_perks.get(current_level, {})
            max_members = current_perks.get('max_members', 10)
            active_perks = current_perks.get('perks', [])
            
            embed.add_field(
                name="📊 Current Level Benefits",
                value=f"**Max Members:** {max_members}\\n**Active Perks:** {len(active_perks)}",
                inline=True
            )
            
            if active_perks:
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
                for perk in active_perks:
                    desc = perk_descriptions.get(perk, f"• {perk.replace('_', ' ').title()}")
                    perk_text.append(desc)
                
                embed.add_field(
                    name="🎁 Active Perks",
                    value="\\n".join(perk_text),
                    inline=False
                )
            
            # Next level preview
            if current_level < 10:
                next_level_perks = clan_system.level_perks.get(current_level + 1, {})
                next_max_members = next_level_perks.get('max_members', max_members)
                next_perks = next_level_perks.get('perks', [])
                
                new_perks = [perk for perk in next_perks if perk not in active_perks]
                
                next_level_text = f"**Max Members:** {next_max_members}"
                if new_perks:
                    next_level_text += f"\\n**New Perks:** {len(new_perks)}"
                
                embed.add_field(
                    name=f"⬆️ Level {current_level + 1} Preview",
                    value=next_level_text,
                    inline=True
                )
            
            # XP sources
            embed.add_field(
                name="⭐ How to Gain XP",
                value="• New members: +100 XP\\n• Deposits: +1 XP per $1000\\n• Win events: +1000 XP\\n• Complete missions: +500-5000 XP",
                inline=False
            )
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            print(f"Error in clan_level: {e}")
            await interaction.response.send_message(
                "❌ An error occurred while loading clan level info!",
                ephemeral=True
            )

    # Add prefix command versions for compatibility
    @bot.command(name="clan_create", aliases=["cc"])
    async def clan_create_prefix(ctx, *, name):
        """Prefix version of clan create"""
        await ctx.send(f"Use the slash command `/clan_create name:{name}` to create a clan!")

    @bot.command(name="clan_invite", aliases=["cinv"])
    async def clan_invite_prefix(ctx, user: discord.User):
        """Prefix version of clan invite"""
        await ctx.send(f"Use the slash command `/clan_invite user:{user.display_name}` to invite a user!")

    @bot.command(name="clan_info", aliases=["ci", "clan"]) 
    async def clan_info_prefix(ctx):
        """Prefix version of clan info"""
        await ctx.send("Use the slash command `/clan_info` to view your clan!")

    @bot.command(name="clan_leaderboard", aliases=["clb"])
    async def clan_leaderboard_prefix(ctx):
        """Prefix version of clan leaderboard"""
        await ctx.send("Use the slash command `/clan_leaderboard` to see the rankings!")

    @bot.command(name="clan_deposit", aliases=["cd"])
    async def clan_deposit_prefix(ctx, amount: float):
        """Prefix version of clan deposit"""
        await ctx.send(f"Use the slash command `/clan_deposit amount:{amount}` to deposit funds!")

    @bot.command(name="clan_withdraw", aliases=["cw"])
    async def clan_withdraw_prefix(ctx, amount: float):
        """Prefix version of clan withdraw"""
        await ctx.send(f"Use the slash command `/clan_withdraw amount:{amount}` to withdraw funds!")

    @bot.command(name="clan_leave", aliases=["cl"])
    async def clan_leave_prefix(ctx):
        """Prefix version of clan leave"""
        await ctx.send("Use the slash command `/clan_leave` to leave your clan!")

    @bot.command(name="clan_kick", aliases=["ck"])
    async def clan_kick_prefix(ctx, user: discord.User):
        """Prefix version of clan kick"""
        await ctx.send(f"Use the slash command `/clan_kick user:{user.display_name}` to kick a member!")

    @bot.command(name="clan_promote", aliases=["cp"])
    async def clan_promote_prefix(ctx, user: discord.User):
        """Prefix version of clan promote"""
        await ctx.send(f"Use the slash command `/clan_promote user:{user.display_name}` to promote a member!")

    @bot.command(name="clan_demote", aliases=["cdm"])
    async def clan_demote_prefix(ctx, user: discord.User):
        """Prefix version of clan demote"""
        await ctx.send(f"Use the slash command `/clan_demote user:{user.display_name}` to demote an officer!")

    @bot.command(name="clan_members", aliases=["cm"])
    async def clan_members_prefix(ctx):
        """Prefix version of clan members"""
        await ctx.send("Use the slash command `/clan_members` to view clan members!")

    @bot.command(name="clan_level", aliases=["clv"])
    async def clan_level_prefix(ctx):
        """Prefix version of clan level"""
        await ctx.send("Use the slash command `/clan_level` to view clan level and perks!")

    # Event prefix commands
    @bot.command(name="event_start", aliases=["es"])
    async def event_start_prefix(ctx, *, event_name):
        """Prefix version of event start"""
        await ctx.send(f"Use the slash command `/event_start` to start an event! Available events: trader_war, casino_king, nft_flipper, gem_collector, salary_farmer")

    @bot.command(name="event_status", aliases=["est"])
    async def event_status_prefix(ctx):
        """Prefix version of event status"""
        await ctx.send("Use the slash command `/event_status` to view event progress!")

    @bot.command(name="event_end", aliases=["ee"])
    async def event_end_prefix(ctx):
        """Prefix version of event end"""
        await ctx.send("Use the slash command `/event_end` to end the current event!")

    return clan_system
