"""
Additional Missing Commands for GetAlife Bot
Commands for NFT system, trading, lottery, and other features
"""

import discord
from discord.ext import commands
from discord import app_commands, ui
from datetime import datetime, timedelta
import json
import os
import asyncio
import random
from typing import Dict, List, Optional
from timezone_fix import get_utc_now, parse_datetime_safe, datetime_to_iso, calculate_time_difference

def setup_additional_commands(bot, get_user_data_func, update_user_data_func, db_ref):
    """Setup additional missing commands"""
    
    # NFT Commands
    @bot.tree.command(name="nft_info", description="View detailed information about a specific NFT")
    @app_commands.describe(nft_id="NFT ID to view")
    async def nft_info(interaction: discord.Interaction, nft_id: str):
        """View NFT details"""
        try:
            data = get_user_data_func(interaction.user.id)
            nfts = data.get('nfts', {})
            
            if nft_id not in nfts:
                await interaction.response.send_message("❌ NFT not found in your collection!", ephemeral=True)
                return
            
            nft = nfts[nft_id]
            
            rarity_colors = {
                'common': discord.Color.light_grey(),
                'uncommon': discord.Color.green(),
                'rare': discord.Color.blue(),
                'epic': discord.Color.purple(),
                'legendary': discord.Color.gold()
            }
            
            embed = discord.Embed(
                title=f"🖼️ {nft['name']}",
                description=nft.get('description', 'A unique digital collectible'),
                color=rarity_colors.get(nft['rarity'], discord.Color.default())
            )
            
            embed.add_field(
                name="📊 Details",
                value=f"**ID:** `{nft_id}`\n**Rarity:** {nft['rarity'].title()}\n**Value:** ${nft.get('value', 0):,}\n**Level:** {nft.get('level', 1)}\n**Type:** {nft.get('type', 'unknown').replace('_', ' ').title()}",
                inline=True
            )
            
            if 'owner_time' in nft:
                owned_since = parse_datetime_safe(nft['owner_time'])
                embed.add_field(
                    name="🕒 Owned Since",
                    value=owned_since.strftime("%B %d, %Y") if owned_since else "Unknown",
                    inline=True
                )
            
            if 'stats' in nft:
                stats_text = []
                for stat, value in nft['stats'].items():
                    stats_text.append(f"**{stat.title()}:** {value}")
                
                embed.add_field(
                    name="⚡ Stats",
                    value="\n".join(stats_text),
                    inline=False
                )
            
            embed.set_footer(text=f"Owned by {interaction.user.display_name}")
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            await interaction.response.send_message("❌ Error viewing NFT info!", ephemeral=True)
            print(f"NFT info error: {e}")
    
    @bot.tree.command(name="my_nfts", description="View your NFT collection")
    async def my_nfts(interaction: discord.Interaction):
        """Display user's NFT collection"""
        try:
            data = get_user_data_func(interaction.user.id)
            nfts = data.get('nfts', {})
            
            if not nfts:
                embed = discord.Embed(
                    title="🖼️ Your NFT Collection",
                    description="You don't have any NFTs yet! Try:\n• Opening loot boxes\n• Participating in events\n• Trading with other users",
                    color=discord.Color.light_grey()
                )
                await interaction.response.send_message(embed=embed)
                return
            
            embed = discord.Embed(
                title="🖼️ Your NFT Collection",
                description=f"You own {len(nfts)} NFTs",
                color=discord.Color.blue()
            )
            
            # Group by rarity
            rarity_counts = {}
            total_value = 0
            
            for nft in nfts.values():
                rarity = nft['rarity']
                rarity_counts[rarity] = rarity_counts.get(rarity, 0) + 1
                total_value += nft.get('value', 0)
            
            # Display rarity breakdown
            rarity_emojis = {
                'common': '⚪',
                'uncommon': '🟢',
                'rare': '🔵',
                'epic': '🟣',
                'legendary': '🟡'
            }
            
            rarity_text = []
            for rarity, count in rarity_counts.items():
                emoji = rarity_emojis.get(rarity, '⚫')
                rarity_text.append(f"{emoji} {rarity.title()}: {count}")
            
            embed.add_field(
                name="📊 Collection Breakdown",
                value="\n".join(rarity_text),
                inline=True
            )
            
            embed.add_field(
                name="💰 Total Value",
                value=f"${total_value:,}",
                inline=True
            )
            
            # Show recent NFTs
            recent_nfts = []
            for nft_id, nft in list(nfts.items())[:5]:
                recent_nfts.append(f"{rarity_emojis.get(nft['rarity'], '⚫')} {nft['name']}")
            
            embed.add_field(
                name="🆕 Recent NFTs",
                value="\n".join(recent_nfts) if recent_nfts else "None",
                inline=False
            )
            
            embed.set_footer(text="Use /nft_info [id] to view details of a specific NFT")
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            await interaction.response.send_message("❌ Error viewing NFT collection!", ephemeral=True)
            print(f"My NFTs error: {e}")
    
    # Lottery Commands
    @bot.tree.command(name="lottery", description="View current lottery information and buy tickets")
    @app_commands.describe(tickets="Number of tickets to buy (optional)")
    async def lottery(interaction: discord.Interaction, tickets: Optional[int] = None):
        """Lottery system"""
        try:
            # Get lottery data
            lottery_ref = db_ref.child('lottery')
            lottery_data = lottery_ref.get() or {
                'current_pool': 0,
                'ticket_price': 100,
                'participants': {},
                'next_draw': datetime_to_iso(get_utc_now() + timedelta(days=7)),
                'total_tickets': 0
            }
            
            if tickets is None:
                # Just show lottery info
                embed = discord.Embed(
                    title="🎫 Weekly Lottery",
                    description="Try your luck at the weekly lottery!",
                    color=discord.Color.gold()
                )
                
                embed.add_field(
                    name="💰 Current Prize Pool",
                    value=f"${lottery_data['current_pool']:,}",
                    inline=True
                )
                
                embed.add_field(
                    name="🎫 Ticket Price",
                    value=f"${lottery_data['ticket_price']:,}",
                    inline=True
                )
                
                embed.add_field(
                    name="🎟️ Total Tickets Sold",
                    value=f"{lottery_data['total_tickets']:,}",
                    inline=True
                )
                
                next_draw = parse_datetime_safe(lottery_data['next_draw'])
                embed.add_field(
                    name="⏰ Next Draw",
                    value=f"<t:{int(next_draw.timestamp())}:F>" if next_draw else "TBD",
                    inline=False
                )
                
                user_tickets = lottery_data['participants'].get(str(interaction.user.id), 0)
                if user_tickets > 0:
                    embed.add_field(
                        name="🎫 Your Tickets",
                        value=f"{user_tickets} tickets",
                        inline=True
                    )
                
                embed.set_footer(text="Use /lottery [number] to buy tickets!")
                
                await interaction.response.send_message(embed=embed)
                return
            
            # Buy tickets
            if tickets < 1 or tickets > 100:
                await interaction.response.send_message("❌ You can buy 1-100 tickets at a time!", ephemeral=True)
                return
            
            data = get_user_data_func(interaction.user.id)
            total_cost = tickets * lottery_data['ticket_price']
            
            if data['wallet'] < total_cost:
                await interaction.response.send_message(f"❌ You need ${total_cost:,} but only have ${data['wallet']:,}!", ephemeral=True)
                return
            
            # Process purchase
            data['wallet'] -= total_cost
            update_user_data_func(interaction.user.id, data)
            
            # Update lottery
            user_id = str(interaction.user.id)
            lottery_data['participants'][user_id] = lottery_data['participants'].get(user_id, 0) + tickets
            lottery_data['current_pool'] += total_cost * 0.8  # 80% goes to pool
            lottery_data['total_tickets'] += tickets
            
            lottery_ref.set(lottery_data)
            
            embed = discord.Embed(
                title="🎫 Lottery Tickets Purchased!",
                description=f"You bought {tickets} tickets for ${total_cost:,}",
                color=discord.Color.green()
            )
            
            embed.add_field(
                name="🎟️ Your Total Tickets",
                value=f"{lottery_data['participants'][user_id]} tickets",
                inline=True
            )
            
            embed.add_field(
                name="💰 New Prize Pool",
                value=f"${lottery_data['current_pool']:,}",
                inline=True
            )
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            await interaction.response.send_message("❌ Error with lottery!", ephemeral=True)
            print(f"Lottery error: {e}")
    
    # Trading Commands
    @bot.tree.command(name="portfolio_summary", description="View a comprehensive summary of your portfolio")
    async def portfolio_summary(interaction: discord.Interaction):
        """Comprehensive portfolio overview"""
        try:
            data = get_user_data_func(interaction.user.id)
            
            # Calculate values
            wallet = data.get('wallet', 0)
            bank = data.get('bank', 0)
            stocks = data.get('stocks', {})
            nfts = data.get('nfts', {})
            fds = data.get('fds', [])
            
            # Calculate stock value
            stock_invested = sum(stock.get('invested', 0) for stock in stocks.values())
            
            # Calculate FD value
            fd_value = sum(fd.get('amount', 0) for fd in fds if not fd.get('isWithdrawn', False))
            
            # Calculate NFT value
            nft_value = sum(nft.get('value', 0) for nft in nfts.values())
            
            total_net_worth = wallet + bank + stock_invested + fd_value + nft_value
            
            embed = discord.Embed(
                title="📊 Portfolio Summary",
                description=f"**Total Net Worth:** ${total_net_worth:,.2f}",
                color=discord.Color.blue()
            )
            
            # Breakdown
            embed.add_field(
                name="💰 Liquid Assets",
                value=f"Wallet: ${wallet:,.2f}\nBank: ${bank:,.2f}",
                inline=True
            )
            
            embed.add_field(
                name="📈 Investments",
                value=f"Stocks: ${stock_invested:,.2f}\nFixed Deposits: ${fd_value:,.2f}",
                inline=True
            )
            
            embed.add_field(
                name="🖼️ Collectibles",
                value=f"NFTs: ${nft_value:,.2f}\nCount: {len(nfts)}",
                inline=True
            )
            
            # Performance metrics
            analytics = data.get('analytics', {})
            total_earned = analytics.get('total_earned', 0)
            total_spent = analytics.get('total_spent', 0)
            
            if total_spent > 0:
                roi = ((total_earned - total_spent) / total_spent) * 100
                embed.add_field(
                    name="📊 Performance",
                    value=f"Total Earned: ${total_earned:,.2f}\nTotal Spent: ${total_spent:,.2f}\nROI: {roi:+.2f}%",
                    inline=False
                )
            
            # Achievements progress
            achievements = data.get('achievements', {})
            embed.add_field(
                name="🏆 Achievements",
                value=f"Unlocked: {len(achievements)} achievements",
                inline=True
            )
            
            # Current streak
            streak = data.get('streak', 0)
            embed.add_field(
                name="🔥 Current Streak",
                value=f"{streak} days",
                inline=True
            )
            
            # Gems
            gems = data.get('gems', 0)
            embed.add_field(
                name="💎 Gems",
                value=f"{gems:,} gems",
                inline=True
            )
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            await interaction.response.send_message("❌ Error loading portfolio summary!", ephemeral=True)
            print(f"Portfolio summary error: {e}")
    
    # Admin Commands
    @bot.tree.command(name="admin_give_nft", description="[Admin] Give an NFT to a user")
    @app_commands.describe(user="User to give NFT to", nft_name="Name of the NFT", rarity="Rarity level")
    async def admin_give_nft(interaction: discord.Interaction, user: discord.User, nft_name: str, rarity: str):
        """Admin command to give NFTs"""
        ADMIN_IDS = ["727786733500104715", "767963902649958400"]
        if str(interaction.user.id) not in ADMIN_IDS:
            await interaction.response.send_message("❌ You are not authorized to use this command.", ephemeral=True)
            return
        
        try:
            data = get_user_data_func(user.id)
            
            # Generate NFT
            import hashlib
            nft_id = hashlib.md5(f"{user.id}{nft_name}{datetime.utcnow().isoformat()}".encode()).hexdigest()
            
            rarity_values = {
                'common': 100,
                'uncommon': 500,
                'rare': 2000,
                'epic': 10000,
                'legendary': 50000
            }
            
            nft = {
                'id': nft_id,
                'name': nft_name,
                'rarity': rarity.lower(),
                'value': rarity_values.get(rarity.lower(), 100),
                'description': f"A {rarity.lower()} NFT given by admin",
                'level': 1,
                'type': 'admin_gift',
                'owner_time': datetime_to_iso(get_utc_now()),
                'stats': {
                    'power': random.randint(1, 100),
                    'luck': random.randint(1, 100)
                }
            }
            
            data.setdefault('nfts', {})[nft_id] = nft
            update_user_data_func(user.id, data)
            
            embed = discord.Embed(
                title="🎁 NFT Given Successfully!",
                description=f"Gave **{nft_name}** ({rarity.title()}) to {user.mention}",
                color=discord.Color.green()
            )
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            await interaction.response.send_message("❌ Error giving NFT!", ephemeral=True)
            print(f"Admin give NFT error: {e}")
    
    @bot.tree.command(name="admin_lottery_draw", description="[Admin] Conduct lottery draw")
    async def admin_lottery_draw(interaction: discord.Interaction):
        """Admin command to conduct lottery draw"""
        ADMIN_IDS = ["727786733500104715", "767963902649958400"]
        if str(interaction.user.id) not in ADMIN_IDS:
            await interaction.response.send_message("❌ You are not authorized to use this command.", ephemeral=True)
            return
        
        try:
            lottery_ref = db_ref.child('lottery')
            lottery_data = lottery_ref.get()
            
            if not lottery_data or lottery_data.get('total_tickets', 0) == 0:
                await interaction.response.send_message("❌ No lottery tickets sold!", ephemeral=True)
                return
            
            # Select winner
            participants = lottery_data['participants']
            tickets = []
            
            for user_id, ticket_count in participants.items():
                tickets.extend([user_id] * ticket_count)
            
            if not tickets:
                await interaction.response.send_message("❌ No valid tickets!", ephemeral=True)
                return
            
            winner_id = random.choice(tickets)
            prize = lottery_data['current_pool']
            
            # Award prize
            winner_data = get_user_data_func(int(winner_id))
            winner_data['wallet'] += prize
            update_user_data_func(int(winner_id), winner_data)
            
            # Reset lottery
            lottery_ref.set({
                'current_pool': 0,
                'ticket_price': 100,
                'participants': {},
                'next_draw': datetime_to_iso(get_utc_now() + timedelta(days=7)),
                'total_tickets': 0,
                'last_winner': winner_id,
                'last_prize': prize
            })
            
            winner_user = bot.get_user(int(winner_id))
            winner_name = winner_user.display_name if winner_user else f"User {winner_id}"
            
            embed = discord.Embed(
                title="🎊 Lottery Winner!",
                description=f"**{winner_name}** won ${prize:,}!",
                color=discord.Color.gold()
            )
            
            embed.add_field(
                name="🎫 Total Tickets",
                value=f"{lottery_data['total_tickets']:,} tickets sold",
                inline=True
            )
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            await interaction.response.send_message("❌ Error conducting lottery draw!", ephemeral=True)
            print(f"Lottery draw error: {e}")
    
    # Prefix command versions
    @bot.command(name="nfts")
    async def nfts_prefix(ctx):
        """Prefix version of NFT collection command"""
        try:
            data = get_user_data_func(ctx.author.id)
            nfts = data.get('nfts', {})
            
            embed = discord.Embed(
                title="🖼️ Your NFT Collection",
                description=f"You own {len(nfts)} NFTs\nUse `/my_nfts` for detailed view.",
                color=discord.Color.blue()
            )
            
            await ctx.send(embed=embed)
            
        except Exception as e:
            await ctx.send("❌ Error loading NFT collection!")
            print(f"NFTs prefix error: {e}")
    
    @bot.command(name="portfolio", aliases=["pf", "summary"])
    async def portfolio_prefix(ctx):
        """Prefix version of portfolio command"""
        try:
            data = get_user_data_func(ctx.author.id)
            
            wallet = data.get('wallet', 0)
            bank = data.get('bank', 0)
            stocks = data.get('stocks', {})
            stock_value = sum(stock.get('invested', 0) for stock in stocks.values())
            
            total = wallet + bank + stock_value
            
            embed = discord.Embed(
                title="📊 Portfolio Summary",
                description=f"**Net Worth:** ${total:,.2f}\nUse `/portfolio_summary` for detailed view.",
                color=discord.Color.blue()
            )
            
            await ctx.send(embed=embed)
            
        except Exception as e:
            await ctx.send("❌ Error loading portfolio!")
            print(f"Portfolio prefix error: {e}")
    
    print("✅ Additional commands setup complete!")
    return True
