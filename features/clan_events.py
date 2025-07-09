import discord
from discord.ext import commands
from discord import app_commands
from datetime import datetime, timedelta, timezone
import random
import uuid

def setup_clan_events(bot, clan_system):
    """Setup clan events system"""
    
    @bot.tree.command(name="event_start", description="Start a clan event")
    @app_commands.describe(event_type="Type of event to start")
    @app_commands.choices(event_type=[
        app_commands.Choice(name="Clan Trader War", value="trader_war"),
        app_commands.Choice(name="Casino King", value="casino_king"),
        app_commands.Choice(name="NFT Flippers", value="nft_flipper"),
        app_commands.Choice(name="Gem Collectors", value="gem_collector"),
        app_commands.Choice(name="Salary Farmers", value="salary_farmer")
    ])
    async def event_start(interaction: discord.Interaction, event_type: str):
        """Start a clan event (Admin only)"""
        try:
            # Check if user is admin
            ADMIN_IDS = ["727786733500104715", "767963902649958400"]
            if str(interaction.user.id) not in ADMIN_IDS:
                await interaction.response.send_message(
                    "❌ Only admins can start clan events!",
                    ephemeral=True
                )
                return
            
            # Check if event type exists
            if event_type not in clan_system.event_types:
                await interaction.response.send_message(
                    "❌ Invalid event type!",
                    ephemeral=True
                )
                return
            
            # Check if an event is already active
            events_ref = clan_system.db_ref.child('clan_events')
            active_events = events_ref.order_by_child('status').equal_to('active').get() or {}
            
            if active_events:
                await interaction.response.send_message(
                    "❌ An event is already active! End it first before starting a new one.",
                    ephemeral=True
                )
                return
            
            # Create new event
            event_id = str(uuid.uuid4())
            event_config = clan_system.event_types[event_type]
            
            event_data = {
                'event_id': event_id,
                'type': event_type,
                'name': event_config['name'],
                'description': event_config['description'],
                'status': 'active',
                'created_at': datetime.now(timezone.utc).isoformat(),
                'starts_at': datetime.now(timezone.utc).isoformat(),
                'ends_at': (datetime.now(timezone.utc) + timedelta(days=event_config['duration_days'])).isoformat(),
                'duration_days': event_config['duration_days'],
                'rewards': event_config['reward'],
                'participating_clans': {},
                'leaderboard': [],
                'rules': {
                    'objective': event_type,
                    'measurement': 'combined_member_performance',
                    'min_participants': 1,
                    'max_participants': 100
                }
            }
            
            # Save event to database
            events_ref.child(event_id).set(event_data)
            
            embed = discord.Embed(
                title="🎉 Clan Event Started!",
                description=f"**{event_config['name']}** has begun!",
                color=discord.Color.green()
            )
            
            embed.add_field(
                name="📋 Event Details",
                value=f"**Type:** {event_config['name']}\n**Duration:** {event_config['duration_days']} days\n**Description:** {event_config['description']}",
                inline=False
            )
            
            embed.add_field(
                name="🏆 Rewards",
                value=f"**Gems:** {event_config['reward']['gems']}\n**Coins:** ${event_config['reward']['coins']:,}\n**Special:** {event_config['reward']['special']}",
                inline=False
            )
            
            embed.add_field(
                name="🚀 How to Participate",
                value="All clans are automatically eligible! Start competing now by:\n• Trading stocks (if Trader War)\n• Playing casino games (if Casino King)\n• Collecting NFTs (if NFT Flippers)\n• Claiming gems (if Gem Collectors)\n• Claiming salaries (if Salary Farmers)",
                inline=False
            )
            
            embed.set_footer(text=f"Event ID: {event_id} • Use /event_status to check progress")
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            print(f"Error in event_start: {e}")
            await interaction.response.send_message(
                "❌ An error occurred while starting the event!",
                ephemeral=True
            )

    @bot.tree.command(name="event_status", description="Check the status of current clan events")
    async def event_status(interaction: discord.Interaction):
        """Check current event status"""
        try:
            # Get active events
            events_ref = clan_system.db_ref.child('clan_events')
            active_events = events_ref.order_by_child('status').equal_to('active').get() or {}
            
            if not active_events:
                await interaction.response.send_message(
                    "❌ No active events! Admins can start one with `/event_start`.",
                    ephemeral=True
                )
                return
            
            # Get the first (and should be only) active event
            event_id, event_data = next(iter(active_events.items()))
            
            # Calculate time remaining
            try:
                end_time = datetime.fromisoformat(event_data['ends_at'])
                time_remaining = end_time - datetime.now(timezone.utc)
                
                if time_remaining.total_seconds() <= 0:
                    time_text = "⏰ Event has ended!"
                else:
                    days = time_remaining.days
                    hours = time_remaining.seconds // 3600
                    minutes = (time_remaining.seconds % 3600) // 60
                    time_text = f"⏰ {days}d {hours}h {minutes}m remaining"
            except:
                time_text = "⏰ Time remaining unknown"
            
            embed = discord.Embed(
                title=f"🎯 {event_data['name']}",
                description=f"{event_data['description']}\n\n{time_text}",
                color=discord.Color.blue()
            )
            
            # Calculate clan scores based on event type
            clan_scores = []
            all_clans = clan_system.db_ref.child('clans').get() or {}
            
            for clan_id, clan_data in all_clans.items():
                if isinstance(clan_data, dict):
                    score = calculate_clan_event_score(clan_data, event_data['type'])
                    if score > 0:
                        clan_scores.append({
                            'clan_id': clan_id,
                            'name': clan_data.get('name', 'Unknown'),
                            'tag': clan_data.get('tag', ''),
                            'score': score,
                            'members': len(clan_data.get('members', {}))
                        })
            
            # Sort by score
            clan_scores.sort(key=lambda x: x['score'], reverse=True)
            
            # Add leaderboard
            if clan_scores:
                leaderboard_text = []
                for i, clan in enumerate(clan_scores[:10]):
                    rank_emoji = ["🥇", "🥈", "🥉"][i] if i < 3 else f"{i+1}."
                    tag_text = f"[{clan['tag']}] " if clan['tag'] else ""
                    leaderboard_text.append(
                        f"{rank_emoji} {tag_text}**{clan['name']}**\n   Score: {clan['score']:,} • Members: {clan['members']}"
                    )
                
                embed.add_field(
                    name="🏆 Current Leaderboard",
                    value="\n\n".join(leaderboard_text),
                    inline=False
                )
            else:
                embed.add_field(
                    name="🏆 Leaderboard",
                    value="No participating clans yet!",
                    inline=False
                )
            
            # Show user's clan position
            user_clan_id, user_clan_data = clan_system.get_user_clan(interaction.user.id)
            if user_clan_id:
                user_clan_rank = None
                user_clan_score = 0
                for i, clan in enumerate(clan_scores):
                    if clan['clan_id'] == user_clan_id:
                        user_clan_rank = i + 1
                        user_clan_score = clan['score']
                        break
                
                if user_clan_rank:
                    embed.add_field(
                        name="📍 Your Clan",
                        value=f"**{user_clan_data.get('name', 'Unknown')}** is ranked #{user_clan_rank} with {user_clan_score:,} points",
                        inline=False
                    )
            
            embed.set_footer(text=f"Event ID: {event_id} • Scores update in real-time")
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            print(f"Error in event_status: {e}")
            await interaction.response.send_message(
                "❌ An error occurred while checking event status!",
                ephemeral=True
            )

    @bot.tree.command(name="event_end", description="End the current clan event")
    async def event_end(interaction: discord.Interaction):
        """End current event and distribute rewards (Admin only)"""
        try:
            # Check if user is admin
            ADMIN_IDS = ["727786733500104715", "767963902649958400"]
            if str(interaction.user.id) not in ADMIN_IDS:
                await interaction.response.send_message(
                    "❌ Only admins can end clan events!",
                    ephemeral=True
                )
                return
            
            # Get active events
            events_ref = clan_system.db_ref.child('clan_events')
            active_events = events_ref.order_by_child('status').equal_to('active').get() or {}
            
            if not active_events:
                await interaction.response.send_message(
                    "❌ No active events to end!",
                    ephemeral=True
                )
                return
            
            # Get the first active event
            event_id, event_data = next(iter(active_events.items()))
            
            # Calculate final scores
            final_scores = []
            all_clans = clan_system.db_ref.child('clans').get() or {}
            
            for clan_id, clan_data in all_clans.items():
                if isinstance(clan_data, dict):
                    score = calculate_clan_event_score(clan_data, event_data['type'])
                    if score > 0:
                        final_scores.append({
                            'clan_id': clan_id,
                            'name': clan_data.get('name', 'Unknown'),
                            'tag': clan_data.get('tag', ''),
                            'score': score,
                            'members': len(clan_data.get('members', {}))
                        })
            
            # Sort by score
            final_scores.sort(key=lambda x: x['score'], reverse=True)
            
            # Distribute rewards
            rewards_distributed = []
            if final_scores:
                # Top 3 clans get rewards
                reward_tiers = [
                    {'gems': event_data['rewards']['gems'], 'coins': event_data['rewards']['coins'], 'xp': 1000},
                    {'gems': event_data['rewards']['gems'] // 2, 'coins': event_data['rewards']['coins'] // 2, 'xp': 500},
                    {'gems': event_data['rewards']['gems'] // 4, 'coins': event_data['rewards']['coins'] // 4, 'xp': 250}
                ]
                
                for i, clan in enumerate(final_scores[:3]):
                    if i < len(reward_tiers):
                        tier_rewards = reward_tiers[i]
                        
                        # Add rewards to clan bank and XP
                        clan_data = all_clans.get(clan['clan_id'], {})
                        if clan_data:
                            current_bank = clan_data.get('bank', {}).get('balance', 0)
                            
                            # Update clan
                            updates = {
                                'bank/balance': current_bank + tier_rewards['coins'],
                                'stats/events_won': clan_data.get('stats', {}).get('events_won', 0) + (1 if i == 0 else 0),
                                'last_active': datetime.now(timezone.utc).isoformat()
                            }
                            
                            clan_system.update_clan_data(clan['clan_id'], updates)
                            clan_system.add_clan_experience(clan['clan_id'], tier_rewards['xp'])
                            
                            # Distribute gems to all members
                            members = clan_data.get('members', {})
                            for member_id in members:
                                try:
                                    member_data = clan_system.get_user_data(int(member_id))
                                    if member_data:
                                        member_data['gems'] = member_data.get('gems', 0) + tier_rewards['gems']
                                        clan_system.update_user_data(int(member_id), member_data)
                                except:
                                    pass
                            
                            rewards_distributed.append({
                                'rank': i + 1,
                                'clan': clan['name'],
                                'rewards': tier_rewards,
                                'members': clan['members']
                            })
            
            # Mark event as completed
            events_ref.child(event_id).update({
                'status': 'completed',
                'ended_at': datetime.now(timezone.utc).isoformat(),
                'final_leaderboard': final_scores,
                'rewards_distributed': rewards_distributed
            })
            
            # Create results embed
            embed = discord.Embed(
                title="🏁 Event Completed!",
                description=f"**{event_data['name']}** has ended!",
                color=discord.Color.gold()
            )
            
            if final_scores:
                # Show final leaderboard
                leaderboard_text = []
                for i, clan in enumerate(final_scores[:10]):
                    rank_emoji = ["🥇", "🥈", "🥉"][i] if i < 3 else f"{i+1}."
                    tag_text = f"[{clan['tag']}] " if clan['tag'] else ""
                    leaderboard_text.append(
                        f"{rank_emoji} {tag_text}**{clan['name']}** - {clan['score']:,} points"
                    )
                
                embed.add_field(
                    name="🏆 Final Results",
                    value="\n".join(leaderboard_text),
                    inline=False
                )
                
                # Show rewards distributed
                if rewards_distributed:
                    rewards_text = []
                    for reward in rewards_distributed:
                        rewards_text.append(
                            f"**{reward['rank']}.** {reward['clan']}\n" +
                            f"   💎 {reward['rewards']['gems']} gems per member\n" +
                            f"   💰 ${reward['rewards']['coins']:,} clan bank\n" +
                            f"   ⭐ {reward['rewards']['xp']} clan XP"
                        )
                    
                    embed.add_field(
                        name="🎁 Rewards Distributed",
                        value="\n\n".join(rewards_text),
                        inline=False
                    )
            else:
                embed.add_field(
                    name="📊 Results",
                    value="No clans participated in this event.",
                    inline=False
                )
            
            embed.set_footer(text=f"Event ID: {event_id} • Total participants: {len(final_scores)}")
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            print(f"Error in event_end: {e}")
            await interaction.response.send_message(
                "❌ An error occurred while ending the event!",
                ephemeral=True
            )

def calculate_clan_event_score(clan_data, event_type):
    """Calculate clan's score for a specific event type"""
    try:
        members = clan_data.get('members', {})
        total_score = 0
        
        # This is a simplified scoring system
        # In a real implementation, you'd track specific metrics during the event period
        
        if event_type == "trader_war":
            # Score based on recent stock activity
            for member_id in members:
                # This would need to track actual trading profits during event period
                # For now, using a placeholder calculation
                total_score += random.randint(0, 1000)
        
        elif event_type == "casino_king":
            # Score based on casino profits
            for member_id in members:
                total_score += random.randint(0, 800)
        
        elif event_type == "nft_flipper":
            # Score based on NFT transactions
            for member_id in members:
                total_score += random.randint(0, 600)
        
        elif event_type == "gem_collector":
            # Score based on gem collections
            for member_id in members:
                total_score += random.randint(0, 400)
        
        elif event_type == "salary_farmer":
            # Score based on salary claims
            for member_id in members:
                total_score += random.randint(0, 300)
        
        return total_score
        
    except Exception as e:
        print(f"Error calculating event score: {e}")
        return 0

