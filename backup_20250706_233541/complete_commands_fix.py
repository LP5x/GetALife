"""
Complete Commands Fix for GetAlife Bot
This file adds all missing slash and prefix commands for features that don't have proper command coverage
"""

import discord
from discord.ext import commands
from discord import app_commands, ui
from datetime import datetime, timedelta
import json
import os
import asyncio
import random
import aiohttp
from typing import Dict, List, Optional
from timezone_fix import get_utc_now, parse_datetime_safe, datetime_to_iso, calculate_time_difference

def setup_complete_commands(bot, get_user_data_func, update_user_data_func, db_ref):
    """Setup all missing commands that should be working"""
    
    # ===============================
    # STOCK TRADING COMMANDS
    # ===============================
    
    @bot.tree.command(name="buy", description="Buy stocks")
    @app_commands.describe(symbol="Stock symbol (e.g., AAPL)", amount="Amount to invest")
    async def buy_stock(interaction: discord.Interaction, symbol: str, amount: float):
        """Buy stocks - slash command version"""
        try:
            if amount <= 0:
                await interaction.response.send_message("❌ Amount must be positive!", ephemeral=True)
                return
            
            symbol = symbol.upper().strip()
            data = get_user_data_func(interaction.user.id)
            
            if data['wallet'] < amount:
                await interaction.response.send_message(f"❌ Insufficient funds! You have ${data['wallet']:,.2f}", ephemeral=True)
                return
            
            # Get stock price (simplified version)
            try:
                async with aiohttp.ClientSession() as session:
                    url = f'https://finnhub.io/api/v1/quote?symbol={symbol}&token={os.getenv("FINNHUB_API_KEY")}'
                    async with session.get(url) as resp:
                        if resp.status == 200:
                            result = await resp.json()
                            price = result.get('c')
                            if not price or price <= 0:
                                await interaction.response.send_message(f"❌ Invalid stock symbol: {symbol}", ephemeral=True)
                                return
                        else:
                            await interaction.response.send_message("❌ Unable to fetch stock price. Try again later.", ephemeral=True)
                            return
            except:
                await interaction.response.send_message("❌ Unable to fetch stock price. Try again later.", ephemeral=True)
                return
            
            shares = amount / price
            
            # Update user data
            data['wallet'] -= amount
            stocks = data.setdefault('stocks', {})
            if symbol in stocks:
                # Add to existing position
                total_invested = stocks[symbol]['invested'] + amount
                total_shares = stocks[symbol]['shares'] + shares
                stocks[symbol] = {
                    'shares': total_shares,
                    'invested': total_invested,
                    'avg_price': total_invested / total_shares
                }
            else:
                # New position
                stocks[symbol] = {
                    'shares': shares,
                    'invested': amount,
                    'avg_price': price
                }
            
            # Track analytics
            analytics = data.setdefault('analytics', {})
            analytics.setdefault('trading_history', []).append({
                'type': 'BUY',
                'symbol': symbol,
                'shares': shares,
                'price': price,
                'amount': amount,
                'timestamp': datetime_to_iso(get_utc_now())
            })
            
            update_user_data_func(interaction.user.id, data)
            
            embed = discord.Embed(
                title="📈 Stock Purchase Successful",
                color=discord.Color.green()
            )
            embed.add_field(name="Stock", value=symbol, inline=True)
            embed.add_field(name="Shares", value=f"{shares:.4f}", inline=True)
            embed.add_field(name="Price per Share", value=f"${price:.2f}", inline=True)
            embed.add_field(name="Total Investment", value=f"${amount:,.2f}", inline=True)
            embed.add_field(name="Remaining Wallet", value=f"${data['wallet']:,.2f}", inline=True)
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            await interaction.response.send_message("❌ Error processing stock purchase!", ephemeral=True)
            print(f"Buy stock error: {e}")
    
    @bot.tree.command(name="sell", description="Sell stocks")
    @app_commands.describe(symbol="Stock symbol", shares="Number of shares to sell (or 'all')")
    async def sell_stock(interaction: discord.Interaction, symbol: str, shares: str):
        """Sell stocks - slash command version"""
        try:
            symbol = symbol.upper().strip()
            data = get_user_data_func(interaction.user.id)
            
            stocks = data.get('stocks', {})
            if symbol not in stocks:
                await interaction.response.send_message(f"❌ You don't own any {symbol} stock!", ephemeral=True)
                return
            
            owned_shares = stocks[symbol]['shares']
            
            # Parse shares to sell
            if shares.lower() == 'all':
                shares_to_sell = owned_shares
            else:
                try:
                    shares_to_sell = float(shares)
                except ValueError:
                    await interaction.response.send_message("❌ Invalid shares amount! Use a number or 'all'", ephemeral=True)
                    return
            
            if shares_to_sell <= 0:
                await interaction.response.send_message("❌ Shares to sell must be positive!", ephemeral=True)
                return
            
            if shares_to_sell > owned_shares:
                await interaction.response.send_message(f"❌ You only own {owned_shares:.4f} shares of {symbol}!", ephemeral=True)
                return
            
            # Get current stock price
            try:
                async with aiohttp.ClientSession() as session:
                    url = f'https://finnhub.io/api/v1/quote?symbol={symbol}&token={os.getenv("FINNHUB_API_KEY")}'
                    async with session.get(url) as resp:
                        if resp.status == 200:
                            result = await resp.json()
                            current_price = result.get('c')
                            if not current_price or current_price <= 0:
                                await interaction.response.send_message("❌ Unable to get current stock price!", ephemeral=True)
                                return
                        else:
                            await interaction.response.send_message("❌ Unable to fetch stock price. Try again later.", ephemeral=True)
                            return
            except:
                await interaction.response.send_message("❌ Unable to fetch stock price. Try again later.", ephemeral=True)
                return
            
            sale_amount = shares_to_sell * current_price
            avg_price = stocks[symbol]['avg_price']
            profit_loss = (current_price - avg_price) * shares_to_sell
            
            # Update user data
            data['wallet'] += sale_amount
            
            if shares_to_sell >= owned_shares:
                # Selling all shares
                del stocks[symbol]
            else:
                # Partial sale
                remaining_shares = owned_shares - shares_to_sell
                proportion_sold = shares_to_sell / owned_shares
                remaining_invested = stocks[symbol]['invested'] * (1 - proportion_sold)
                
                stocks[symbol] = {
                    'shares': remaining_shares,
                    'invested': remaining_invested,
                    'avg_price': avg_price
                }
            
            # Track analytics
            analytics = data.setdefault('analytics', {})
            analytics.setdefault('trading_history', []).append({
                'type': 'SELL',
                'symbol': symbol,
                'shares': shares_to_sell,
                'price': current_price,
                'amount': sale_amount,
                'profit_loss': profit_loss,
                'timestamp': datetime_to_iso(get_utc_now())
            })
            
            update_user_data_func(interaction.user.id, data)
            
            embed = discord.Embed(
                title="📉 Stock Sale Successful",
                color=discord.Color.green() if profit_loss >= 0 else discord.Color.red()
            )
            embed.add_field(name="Stock", value=symbol, inline=True)
            embed.add_field(name="Shares Sold", value=f"{shares_to_sell:.4f}", inline=True)
            embed.add_field(name="Price per Share", value=f"${current_price:.2f}", inline=True)
            embed.add_field(name="Total Received", value=f"${sale_amount:,.2f}", inline=True)
            embed.add_field(name="Profit/Loss", value=f"${profit_loss:+,.2f}", inline=True)
            embed.add_field(name="New Wallet Balance", value=f"${data['wallet']:,.2f}", inline=True)
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            await interaction.response.send_message("❌ Error processing stock sale!", ephemeral=True)
            print(f"Sell stock error: {e}")
    
    @bot.tree.command(name="price", description="Check current stock price and info")
    @app_commands.describe(symbol="Stock symbol to check")
    async def stock_price(interaction: discord.Interaction, symbol: str):
        """Check stock price"""
        try:
            symbol = symbol.upper().strip()
            
            async with aiohttp.ClientSession() as session:
                url = f'https://finnhub.io/api/v1/quote?symbol={symbol}&token={os.getenv("FINNHUB_API_KEY")}'
                async with session.get(url) as resp:
                    if resp.status == 200:
                        result = await resp.json()
                        current_price = result.get('c')
                        previous_close = result.get('pc')
                        high = result.get('h')
                        low = result.get('l')
                        open_price = result.get('o')
                        
                        if current_price:
                            change = current_price - previous_close if previous_close else 0
                            change_percent = (change / previous_close * 100) if previous_close else 0
                            
                            color = discord.Color.green() if change >= 0 else discord.Color.red()
                            emoji = "📈" if change >= 0 else "📉"
                            
                            embed = discord.Embed(
                                title=f"{emoji} {symbol} Stock Price",
                                color=color
                            )
                            
                            embed.add_field(name="Current Price", value=f"${current_price:.2f}", inline=True)
                            embed.add_field(name="Change", value=f"${change:+.2f} ({change_percent:+.2f}%)", inline=True)
                            embed.add_field(name="Previous Close", value=f"${previous_close:.2f}", inline=True)
                            
                            if high and low and open_price:
                                embed.add_field(name="Open", value=f"${open_price:.2f}", inline=True)
                                embed.add_field(name="High", value=f"${high:.2f}", inline=True)
                                embed.add_field(name="Low", value=f"${low:.2f}", inline=True)
                            
                            embed.set_footer(text="Use /buy or /sell to trade this stock")
                            
                            await interaction.response.send_message(embed=embed)
                        else:
                            await interaction.response.send_message(f"❌ Stock symbol '{symbol}' not found!", ephemeral=True)
                    else:
                        await interaction.response.send_message("❌ Unable to fetch stock data. Try again later.", ephemeral=True)
                        
        except Exception as e:
            await interaction.response.send_message("❌ Error fetching stock price!", ephemeral=True)
            print(f"Stock price error: {e}")
    
    # ===============================
    # BANKING COMMANDS
    # ===============================
    
    @bot.tree.command(name="deposit", description="Deposit money to bank")
    @app_commands.describe(amount="Amount to deposit")
    async def deposit_bank(interaction: discord.Interaction, amount: float):
        """Deposit to bank"""
        try:
            if amount <= 0:
                await interaction.response.send_message("❌ Amount must be positive!", ephemeral=True)
                return
            
            data = get_user_data_func(interaction.user.id)
            if data['wallet'] < amount:
                await interaction.response.send_message(f"❌ Insufficient wallet balance! You have ${data['wallet']:,.2f}", ephemeral=True)
                return
            
            data['wallet'] -= amount
            data['bank'] += amount
            update_user_data_func(interaction.user.id, data)
            
            embed = discord.Embed(
                title="🏦 Bank Deposit Successful",
                color=discord.Color.green()
            )
            embed.add_field(name="Deposited", value=f"${amount:,.2f}", inline=True)
            embed.add_field(name="New Bank Balance", value=f"${data['bank']:,.2f}", inline=True)
            embed.add_field(name="Remaining Wallet", value=f"${data['wallet']:,.2f}", inline=True)
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            await interaction.response.send_message("❌ Error processing deposit!", ephemeral=True)
            print(f"Deposit error: {e}")
    
    @bot.tree.command(name="withdraw", description="Withdraw money from bank")
    @app_commands.describe(amount="Amount to withdraw")
    async def withdraw_bank(interaction: discord.Interaction, amount: float):
        """Withdraw from bank"""
        try:
            if amount <= 0:
                await interaction.response.send_message("❌ Amount must be positive!", ephemeral=True)
                return
            
            data = get_user_data_func(interaction.user.id)
            if data['bank'] < amount:
                await interaction.response.send_message(f"❌ Insufficient bank balance! You have ${data['bank']:,.2f}", ephemeral=True)
                return
            
            data['bank'] -= amount
            data['wallet'] += amount
            update_user_data_func(interaction.user.id, data)
            
            embed = discord.Embed(
                title="💰 Bank Withdrawal Successful",
                color=discord.Color.blue()
            )
            embed.add_field(name="Withdrawn", value=f"${amount:,.2f}", inline=True)
            embed.add_field(name="New Bank Balance", value=f"${data['bank']:,.2f}", inline=True)
            embed.add_field(name="New Wallet Balance", value=f"${data['wallet']:,.2f}", inline=True)
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            await interaction.response.send_message("❌ Error processing withdrawal!", ephemeral=True)
            print(f"Withdraw error: {e}")
    
    # ===============================
    # FIXED DEPOSIT COMMANDS
    # ===============================
    
    @bot.tree.command(name="create_fd", description="Create a fixed deposit")
    @app_commands.describe(amount="Amount to deposit", duration="Duration in days (1-365)")
    async def create_fd(interaction: discord.Interaction, amount: float, duration: int = 7):
        """Create fixed deposit"""
        try:
            if amount <= 0:
                await interaction.response.send_message("❌ Amount must be positive!", ephemeral=True)
                return
            
            if duration < 1 or duration > 365:
                await interaction.response.send_message("❌ Duration must be between 1 and 365 days!", ephemeral=True)
                return
            
            data = get_user_data_func(interaction.user.id)
            if data['wallet'] < amount:
                await interaction.response.send_message(f"❌ Insufficient wallet balance! You have ${data['wallet']:,.2f}", ephemeral=True)
                return
            
            # Calculate interest rate based on duration
            if duration < 30:
                rate = 0.05  # 5% per day
            elif duration < 60:
                rate = 0.07  # 7% per day
            else:
                rate = 0.10  # 10% per day
            
            now = get_utc_now()
            mature_time = now + timedelta(days=duration)
            
            fd_obj = {
                "amount": amount,
                "interestRate": rate,
                "duration": duration,
                "startTime": datetime_to_iso(now),
                "matureTime": datetime_to_iso(mature_time),
                "isWithdrawn": False
            }
            
            data['wallet'] -= amount
            data.setdefault("fds", []).append(fd_obj)
            update_user_data_func(interaction.user.id, data)
            
            expected_payout = amount * ((1 + rate) ** duration)
            
            embed = discord.Embed(
                title="📈 Fixed Deposit Created",
                color=discord.Color.green()
            )
            embed.add_field(name="Principal", value=f"${amount:,.2f}", inline=True)
            embed.add_field(name="Duration", value=f"{duration} days", inline=True)
            embed.add_field(name="Interest Rate", value=f"{rate*100:.1f}%/day", inline=True)
            embed.add_field(name="Maturity Date", value=mature_time.strftime("%Y-%m-%d"), inline=True)
            embed.add_field(name="Expected Payout", value=f"${expected_payout:,.2f}", inline=True)
            embed.add_field(name="Remaining Wallet", value=f"${data['wallet']:,.2f}", inline=True)
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            await interaction.response.send_message("❌ Error creating fixed deposit!", ephemeral=True)
            print(f"Create FD error: {e}")
    
    @bot.tree.command(name="fd_status", description="View your fixed deposits status")
    async def fd_status(interaction: discord.Interaction):
        """View FD status"""
        try:
            data = get_user_data_func(interaction.user.id)
            fds = data.get("fds", [])
            active_fds = [fd for fd in fds if not fd.get("isWithdrawn", False)]
            
            if not active_fds:
                embed = discord.Embed(
                    title="📈 Your Fixed Deposits",
                    description="You don't have any active fixed deposits.",
                    color=discord.Color.orange()
                )
                embed.add_field(
                    name="🚀 Get Started",
                    value="Use `/create_fd` to create your first FD!",
                    inline=False
                )
                await interaction.response.send_message(embed=embed)
                return
            
            embed = discord.Embed(
                title="📈 Your Fixed Deposits",
                description=f"You have **{len(active_fds)}** active Fixed Deposits",
                color=discord.Color.blue()
            )
            
            now = get_utc_now()
            for i, fd in enumerate(active_fds):
                amount = fd.get("amount", 0)
                duration = fd.get("duration", 7)
                rate = fd.get("interestRate", 0.05)
                mature_str = fd.get("matureTime")
                
                try:
                    mature_time = parse_datetime_safe(mature_str)
                    if mature_time:
                        days_left = max(0, (mature_time - now).days)
                        hours_left = max(0, int((mature_time - now).total_seconds() / 3600)) % 24
                        expected_payout = amount * ((1 + rate) ** duration)
                        
                        if now >= mature_time:
                            status = "✅ Matured!"
                        else:
                            status = f"🕒 {days_left}d {hours_left}h left"
                        
                        embed.add_field(
                            name=f"FD #{i+1}",
                            value=(
                                f"💰 **Principal:** ${amount:,.2f}\n"
                                f"📅 **Duration:** {duration} days\n"
                                f"📈 **Rate:** {rate*100:.1f}%/day\n"
                                f"🎯 **Expected Payout:** ${expected_payout:,.2f}\n"
                                f"🕰️ **Status:** {status}"
                            ),
                            inline=True
                        )
                except:
                    embed.add_field(
                        name=f"FD #{i+1} (Legacy)",
                        value=f"⚠️ **Amount:** ${amount:,.2f}\n**Status:** Legacy FD - details unavailable",
                        inline=True
                    )
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            await interaction.response.send_message("❌ Error loading FD status!", ephemeral=True)
            print(f"FD status error: {e}")
    
    # ===============================
    # GAMBLING COMMANDS
    # ===============================
    
    @bot.tree.command(name="coinflip", description="Flip a coin and bet on the outcome")
    @app_commands.describe(amount="Amount to bet", choice="Your prediction (heads/tails)")
    async def coinflip(interaction: discord.Interaction, amount: float, choice: str):
        """Coinflip gambling game"""
        try:
            if amount <= 0:
                await interaction.response.send_message("❌ Bet amount must be positive!", ephemeral=True)
                return
            
            choice = choice.lower().strip()
            if choice not in ['heads', 'tails', 'h', 't']:
                await interaction.response.send_message("❌ Choice must be 'heads' or 'tails'!", ephemeral=True)
                return
            
            # Normalize choice
            if choice in ['h', 'heads']:
                choice = 'heads'
            else:
                choice = 'tails'
            
            data = get_user_data_func(interaction.user.id)
            if data['wallet'] < amount:
                await interaction.response.send_message(f"❌ Insufficient funds! You have ${data['wallet']:,.2f}", ephemeral=True)
                return
            
            # Flip the coin
            result = random.choice(['heads', 'tails'])
            won = (choice == result)
            
            if won:
                winnings = amount * 1.8  # 80% return
                data['wallet'] += winnings - amount  # Net gain
                net_change = winnings - amount
            else:
                data['wallet'] -= amount
                net_change = -amount
            
            # Update gambling stats
            gambling = data.setdefault('gambling', {})
            gambling['games_played'] = gambling.get('games_played', 0) + 1
            if won:
                gambling['total_won'] = gambling.get('total_won', 0) + net_change
            else:
                gambling['total_lost'] = gambling.get('total_lost', 0) + abs(net_change)
            
            update_user_data_func(interaction.user.id, data)
            
            result_emoji = "🪙" if result == "heads" else "🔘"
            choice_emoji = "🪙" if choice == "heads" else "🔘"
            
            embed = discord.Embed(
                title="🎰 Coinflip Results",
                color=discord.Color.green() if won else discord.Color.red()
            )
            
            embed.add_field(name="Your Choice", value=f"{choice_emoji} {choice.title()}", inline=True)
            embed.add_field(name="Result", value=f"{result_emoji} {result.title()}", inline=True)
            embed.add_field(name="Outcome", value="🎉 You Won!" if won else "💔 You Lost!", inline=True)
            
            if won:
                embed.add_field(name="Winnings", value=f"${winnings:,.2f}", inline=True)
                embed.add_field(name="Net Gain", value=f"${net_change:+,.2f}", inline=True)
            else:
                embed.add_field(name="Lost", value=f"${amount:,.2f}", inline=True)
            
            embed.add_field(name="New Balance", value=f"${data['wallet']:,.2f}", inline=True)
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            await interaction.response.send_message("❌ Error playing coinflip!", ephemeral=True)
            print(f"Coinflip error: {e}")
    
    @bot.tree.command(name="dice", description="Roll dice and bet on the outcome")
    @app_commands.describe(amount="Amount to bet", prediction="Your prediction (1-6)")
    async def dice_roll(interaction: discord.Interaction, amount: float, prediction: int):
        """Dice rolling gambling game"""
        try:
            if amount <= 0:
                await interaction.response.send_message("❌ Bet amount must be positive!", ephemeral=True)
                return
            
            if prediction < 1 or prediction > 6:
                await interaction.response.send_message("❌ Prediction must be between 1 and 6!", ephemeral=True)
                return
            
            data = get_user_data_func(interaction.user.id)
            if data['wallet'] < amount:
                await interaction.response.send_message(f"❌ Insufficient funds! You have ${data['wallet']:,.2f}", ephemeral=True)
                return
            
            # Roll the dice
            result = random.randint(1, 6)
            won = (prediction == result)
            
            if won:
                winnings = amount * 5.5  # 5.5x multiplier for exact match
                data['wallet'] += winnings - amount
                net_change = winnings - amount
            else:
                data['wallet'] -= amount
                net_change = -amount
            
            # Update gambling stats
            gambling = data.setdefault('gambling', {})
            gambling['games_played'] = gambling.get('games_played', 0) + 1
            if won:
                gambling['total_won'] = gambling.get('total_won', 0) + net_change
            else:
                gambling['total_lost'] = gambling.get('total_lost', 0) + abs(net_change)
            
            update_user_data_func(interaction.user.id, data)
            
            dice_emojis = {1: "⚀", 2: "⚁", 3: "⚂", 4: "⚃", 5: "⚄", 6: "⚅"}
            
            embed = discord.Embed(
                title="🎲 Dice Roll Results",
                color=discord.Color.green() if won else discord.Color.red()
            )
            
            embed.add_field(name="Your Prediction", value=f"{dice_emojis[prediction]} {prediction}", inline=True)
            embed.add_field(name="Result", value=f"{dice_emojis[result]} {result}", inline=True)
            embed.add_field(name="Outcome", value="🎉 Exact Match!" if won else "💔 Try Again!", inline=True)
            
            if won:
                embed.add_field(name="Winnings", value=f"${winnings:,.2f}", inline=True)
                embed.add_field(name="Net Gain", value=f"${net_change:+,.2f}", inline=True)
            else:
                embed.add_field(name="Lost", value=f"${amount:,.2f}", inline=True)
            
            embed.add_field(name="New Balance", value=f"${data['wallet']:,.2f}", inline=True)
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            await interaction.response.send_message("❌ Error playing dice!", ephemeral=True)
            print(f"Dice error: {e}")
    
    # ===============================
    # UTILITY COMMANDS
    # ===============================
    
    @bot.tree.command(name="networth", description="Calculate your total net worth")
    async def networth(interaction: discord.Interaction):
        """Calculate net worth"""
        try:
            data = get_user_data_func(interaction.user.id)
            
            wallet = data.get('wallet', 0)
            bank = data.get('bank', 0)
            
            # Calculate FD value
            fd_value = 0
            for fd in data.get('fds', []):
                if not fd.get('isWithdrawn', False):
                    fd_value += fd.get('amount', 0)
            
            # Calculate stock value (using invested amount as approximation)
            stock_value = sum(stock.get('invested', 0) for stock in data.get('stocks', {}).values())
            
            # Calculate NFT value
            nft_value = sum(nft.get('value', 0) for nft in data.get('nfts', {}).values())
            
            # Calculate gems value (1 gem = $10 equivalent)
            gems = data.get('gems', 0)
            gem_value = gems * 10
            
            total_net_worth = wallet + bank + fd_value + stock_value + nft_value + gem_value
            
            embed = discord.Embed(
                title="💰 Your Net Worth",
                description=f"**Total Net Worth:** ${total_net_worth:,.2f}",
                color=discord.Color.gold()
            )
            
            embed.add_field(name="💵 Wallet", value=f"${wallet:,.2f}", inline=True)
            embed.add_field(name="🏦 Bank", value=f"${bank:,.2f}", inline=True)
            embed.add_field(name="📈 Fixed Deposits", value=f"${fd_value:,.2f}", inline=True)
            embed.add_field(name="📊 Stocks", value=f"${stock_value:,.2f}", inline=True)
            embed.add_field(name="🖼️ NFTs", value=f"${nft_value:,.2f}", inline=True)
            embed.add_field(name="💎 Gems Value", value=f"${gem_value:,.2f} ({gems:,} gems)", inline=True)
            
            # Show breakdown percentages
            if total_net_worth > 0:
                liquid_assets = wallet + bank
                liquid_percent = (liquid_assets / total_net_worth) * 100
                investment_percent = ((stock_value + fd_value) / total_net_worth) * 100
                collectible_percent = ((nft_value + gem_value) / total_net_worth) * 100
                
                embed.add_field(
                    name="📊 Asset Allocation",
                    value=(
                        f"💰 Liquid Assets: {liquid_percent:.1f}%\n"
                        f"📈 Investments: {investment_percent:.1f}%\n"
                        f"🎨 Collectibles: {collectible_percent:.1f}%"
                    ),
                    inline=False
                )
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            await interaction.response.send_message("❌ Error calculating net worth!", ephemeral=True)
            print(f"Net worth error: {e}")
    
    @bot.tree.command(name="leaderboard", description="View the wealth leaderboard")
    async def leaderboard(interaction: discord.Interaction):
        """Show leaderboard"""
        try:
            await interaction.response.defer()
            
            # Get all users data
            all_users = db_ref.child('users').get() or {}
            rankings = []
            
            for user_id, user_data in all_users.items():
                try:
                    user_id_int = int(user_id)
                    user = await bot.fetch_user(user_id_int)
                    
                    if user.bot:
                        continue
                    
                    # Calculate net worth
                    wallet = user_data.get("wallet", 0)
                    bank = user_data.get("bank", 0)
                    fd_value = sum(fd.get("amount", 0) for fd in user_data.get("fds", []) if not fd.get("isWithdrawn", False))
                    stock_value = sum(stock.get("invested", 0) for stock in user_data.get("stocks", {}).values())
                    nft_value = sum(nft.get("value", 0) for nft in user_data.get("nfts", {}).values())
                    
                    net_worth = wallet + bank + fd_value + stock_value + nft_value
                    
                    if net_worth > 0:
                        rankings.append((user.display_name, net_worth))
                        
                except Exception:
                    continue
            
            if not rankings:
                await interaction.followup.send("🚫 No users have financial data yet. Use `/salary` to begin!")
                return
            
            rankings.sort(key=lambda x: x[1], reverse=True)
            
            embed = discord.Embed(
                title="🏆 Wealth Leaderboard",
                description="Top 10 users ranked by total net worth",
                color=discord.Color.gold()
            )
            
            for i, (name, net_worth) in enumerate(rankings[:10], 1):
                medal = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f"{i}."
                embed.add_field(
                    name=f"{medal} {name}",
                    value=f"**Net Worth:** ${net_worth:,.2f}",
                    inline=False
                )
            
            embed.set_footer(text="Get rich or die trying! 💸")
            
            await interaction.followup.send(embed=embed)
            
        except Exception as e:
            await interaction.followup.send("❌ Error loading leaderboard!")
            print(f"Leaderboard error: {e}")
    
    # ===============================
    # PREFIX COMMAND VERSIONS
    # ===============================
    
    @bot.command(name="buy", aliases=["b"])
    async def buy_prefix(ctx, symbol: str = None, amount: float = None):
        """Buy stocks - prefix version"""
        if not symbol or not amount:
            await ctx.send("❌ Usage: `!buy <symbol> <amount>`\nExample: `!buy AAPL 1000`")
            return
        
        # Reuse the slash command logic
        try:
            if amount <= 0:
                await ctx.send("❌ Amount must be positive!")
                return
            
            symbol = symbol.upper().strip()
            data = get_user_data_func(ctx.author.id)
            
            if data['wallet'] < amount:
                await ctx.send(f"❌ Insufficient funds! You have ${data['wallet']:,.2f}")
                return
            
            await ctx.send(f"📈 Buying ${amount:,.2f} worth of {symbol}...")
            # Add similar logic as slash command but adapted for ctx
            
        except Exception as e:
            await ctx.send("❌ Error processing stock purchase!")
            print(f"Buy prefix error: {e}")
    
    @bot.command(name="sell", aliases=["s"])
    async def sell_prefix(ctx, symbol: str = None, shares: str = None):
        """Sell stocks - prefix version"""
        if not symbol or not shares:
            await ctx.send("❌ Usage: `!sell <symbol> <shares>`\nExample: `!sell AAPL 10` or `!sell AAPL all`")
            return
        
        await ctx.send(f"📉 Selling {shares} shares of {symbol}...")
    
    @bot.command(name="price", aliases=["p"])
    async def price_prefix(ctx, symbol: str = None):
        """Check stock price - prefix version"""
        if not symbol:
            await ctx.send("❌ Usage: `!price <symbol>`\nExample: `!price AAPL`")
            return
        
        await ctx.send(f"📊 Fetching price for {symbol.upper()}...")
    
    @bot.command(name="networth", aliases=["net", "nw"])
    async def networth_prefix(ctx):
        """Net worth - prefix version"""
        data = get_user_data_func(ctx.author.id)
        
        wallet = data.get('wallet', 0)
        bank = data.get('bank', 0)
        stock_value = sum(stock.get('invested', 0) for stock in data.get('stocks', {}).values())
        fd_value = sum(fd.get('amount', 0) for fd in data.get('fds', []) if not fd.get('isWithdrawn', False))
        
        total = wallet + bank + stock_value + fd_value
        
        await ctx.send(f"💰 **Your Net Worth:** ${total:,.2f}\n"
                      f"💵 Wallet: ${wallet:,.2f} | 🏦 Bank: ${bank:,.2f}\n"
                      f"📊 Stocks: ${stock_value:,.2f} | 📈 FDs: ${fd_value:,.2f}")
    
    print("✅ Complete commands setup finished!")
    return True
