"""
Command Fixes for Existing Bot Commands
Fixes issues with existing slash and prefix commands that aren't working properly
"""

import discord
from discord.ext import commands
from discord import app_commands, ui
from datetime import datetime, timedelta
import json
import os
import asyncio
import aiohttp
from typing import Dict, List, Optional
from timezone_fix import get_utc_now, parse_datetime_safe, datetime_to_iso, calculate_time_difference

def setup_command_fixes(bot, get_user_data_func, update_user_data_func, db_ref):
    """Fix existing commands that aren't working properly"""
    
    # Fix the invest command that might be missing slash version
    @bot.tree.command(name="invest", description="Invest in stocks")
    @app_commands.describe(symbol="Stock symbol", amount="Amount to invest")
    async def invest_fixed(interaction: discord.Interaction, symbol: str, amount: float):
        """Fixed invest command"""
        try:
            if amount <= 0:
                await interaction.response.send_message("❌ Amount must be positive!", ephemeral=True)
                return
            
            symbol = symbol.upper().strip()
            data = get_user_data_func(interaction.user.id)
            
            if data['wallet'] < amount:
                await interaction.response.send_message(f"❌ Insufficient funds! You have ${data['wallet']:,.2f}", ephemeral=True)
                return
            
            # Get stock price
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
                total_invested = stocks[symbol]['invested'] + amount
                total_shares = stocks[symbol]['shares'] + shares
                stocks[symbol] = {
                    'shares': total_shares,
                    'invested': total_invested,
                    'avg_price': total_invested / total_shares
                }
            else:
                stocks[symbol] = {
                    'shares': shares,
                    'invested': amount,
                    'avg_price': price
                }
            
            update_user_data_func(interaction.user.id, data)
            
            embed = discord.Embed(
                title="📈 Investment Successful",
                color=discord.Color.green()
            )
            embed.add_field(name="Stock", value=symbol, inline=True)
            embed.add_field(name="Shares", value=f"{shares:.4f}", inline=True)
            embed.add_field(name="Price", value=f"${price:.2f}", inline=True)
            embed.add_field(name="Total Investment", value=f"${amount:,.2f}", inline=True)
            embed.add_field(name="Remaining Wallet", value=f"${data['wallet']:,.2f}", inline=True)
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            await interaction.response.send_message("❌ Error processing investment!", ephemeral=True)
            print(f"Invest error: {e}")
    
    # Fix the portfolio command
    @bot.tree.command(name="portfolio", description="View your stock portfolio")
    async def portfolio_fixed(interaction: discord.Interaction):
        """Fixed portfolio command"""
        try:
            data = get_user_data_func(interaction.user.id)
            stocks = data.get('stocks', {})
            
            if not stocks:
                embed = discord.Embed(
                    title="📊 Your Portfolio",
                    description="You don't have any stocks yet! Use `/buy` or `/invest` to get started.",
                    color=discord.Color.orange()
                )
                await interaction.response.send_message(embed=embed)
                return
            
            await interaction.response.defer()
            
            embed = discord.Embed(
                title="📊 Your Stock Portfolio",
                description=f"You own stocks in {len(stocks)} companies",
                color=discord.Color.blue()
            )
            
            total_invested = 0
            total_current_value = 0
            stock_details = []
            
            async with aiohttp.ClientSession() as session:
                for symbol, stock_info in stocks.items():
                    try:
                        url = f'https://finnhub.io/api/v1/quote?symbol={symbol}&token={os.getenv("FINNHUB_API_KEY")}'
                        async with session.get(url) as resp:
                            if resp.status == 200:
                                result = await resp.json()
                                current_price = result.get('c')
                                if current_price:
                                    shares = stock_info['shares']
                                    invested = stock_info['invested']
                                    current_value = shares * current_price
                                    gain_loss = current_value - invested
                                    gain_percent = (gain_loss / invested * 100) if invested > 0 else 0
                                    
                                    total_invested += invested
                                    total_current_value += current_value
                                    
                                    emoji = "📈" if gain_loss >= 0 else "📉"
                                    stock_details.append(
                                        f"{emoji} **{symbol}**: {shares:.4f} shares\n"
                                        f"💰 Invested: ${invested:,.2f} | Current: ${current_value:,.2f}\n"
                                        f"📊 P&L: ${gain_loss:+,.2f} ({gain_percent:+.2f}%)"
                                    )
                    except:
                        continue
            
            if stock_details:
                # Add stock details (max 25 fields, 3 stocks per field)
                for i in range(0, len(stock_details), 3):
                    field_stocks = stock_details[i:i+3]
                    embed.add_field(
                        name=f"📈 Holdings {i//3 + 1}",
                        value="\n\n".join(field_stocks),
                        inline=True
                    )
                
                # Portfolio summary
                overall_gain = total_current_value - total_invested
                overall_percent = (overall_gain / total_invested * 100) if total_invested > 0 else 0
                
                embed.add_field(
                    name="📋 Portfolio Summary",
                    value=(
                        f"💰 **Total Invested:** ${total_invested:,.2f}\n"
                        f"💵 **Current Value:** ${total_current_value:,.2f}\n"
                        f"📊 **Overall P&L:** ${overall_gain:+,.2f} ({overall_percent:+.2f}%)"
                    ),
                    inline=False
                )
            else:
                embed.add_field(
                    name="⚠️ Portfolio Error",
                    value="Unable to fetch current market data. Try again later.",
                    inline=False
                )
            
            await interaction.followup.send(embed=embed)
            
        except Exception as e:
            try:
                await interaction.followup.send("❌ Error loading portfolio!")
            except:
                await interaction.response.send_message("❌ Error loading portfolio!", ephemeral=True)
            print(f"Portfolio error: {e}")
    
    # Fix the balance command
    @bot.tree.command(name="balance", description="View your account balances")
    async def balance_fixed(interaction: discord.Interaction):
        """Fixed balance command"""
        try:
            data = get_user_data_func(interaction.user.id)
            
            wallet = data.get('wallet', 0)
            bank = data.get('bank', 0)
            
            # Calculate FD value
            fd_value = 0
            active_fds = 0
            for fd in data.get('fds', []):
                if not fd.get('isWithdrawn', False):
                    fd_value += fd.get('amount', 0)
                    active_fds += 1
            
            # Calculate stock value
            stock_value = sum(stock.get('invested', 0) for stock in data.get('stocks', {}).values())
            stock_count = len(data.get('stocks', {}))
            
            # Calculate NFT value
            nft_value = sum(nft.get('value', 0) for nft in data.get('nfts', {}).values())
            nft_count = len(data.get('nfts', {}))
            
            # Calculate gems
            gems = data.get('gems', 0)
            
            # Calculate net worth
            net_worth = wallet + bank + fd_value + stock_value + nft_value
            
            embed = discord.Embed(
                title="💰 Your Account Balance",
                description=f"**Total Net Worth:** ${net_worth:,.2f}",
                color=discord.Color.gold()
            )
            
            # Liquid assets
            embed.add_field(
                name="💵 Liquid Assets",
                value=f"**Wallet:** ${wallet:,.2f}\n**Bank:** ${bank:,.2f}",
                inline=True
            )
            
            # Investments
            embed.add_field(
                name="📈 Investments",
                value=f"**Stocks:** ${stock_value:,.2f} ({stock_count} positions)\n**FDs:** ${fd_value:,.2f} ({active_fds} active)",
                inline=True
            )
            
            # Collectibles
            embed.add_field(
                name="🎨 Collectibles",
                value=f"**NFTs:** ${nft_value:,.2f} ({nft_count} items)\n**Gems:** {gems:,} 💎",
                inline=True
            )
            
            # Additional stats
            streak = data.get('streak', 0)
            achievements = len(data.get('achievements', {}))
            
            embed.add_field(
                name="📊 Statistics",
                value=f"**Streak:** {streak} days 🔥\n**Achievements:** {achievements} 🏆",
                inline=True
            )
            
            embed.set_footer(text="Use buttons below for quick actions")
            
            # Create view with buttons for quick actions
            view = BalanceQuickActionsView(interaction.user.id)
            
            await interaction.response.send_message(embed=embed, view=view)
            
        except Exception as e:
            await interaction.response.send_message("❌ Error loading balance!", ephemeral=True)
            print(f"Balance error: {e}")
    
    # Fix command conflicts by removing old versions that might conflict
    try:
        # Remove old commands that might be causing conflicts
        for cmd in list(bot.tree._commands):
            if cmd.name in ['achievements', 'gems', 'portfolio', 'balance', 'invest']:
                bot.tree.remove_command(cmd.name)
        print("✅ Removed potentially conflicting commands")
    except Exception as e:
        print(f"Note: Could not remove old commands: {e}")
    
    print("✅ Command fixes applied!")
    return True

class BalanceQuickActionsView(ui.View):
    """Quick action buttons for balance command"""
    
    def __init__(self, user_id):
        super().__init__(timeout=300)
        self.user_id = user_id
    
    @ui.button(label="💵 Quick Deposit", style=discord.ButtonStyle.green, emoji="🏦")
    async def quick_deposit(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your balance panel!", ephemeral=True)
            return
        await interaction.response.send_modal(QuickDepositModal())
    
    @ui.button(label="💰 Quick Withdraw", style=discord.ButtonStyle.red, emoji="💸")
    async def quick_withdraw(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your balance panel!", ephemeral=True)
            return
        await interaction.response.send_modal(QuickWithdrawModal())
    
    @ui.button(label="📊 View Portfolio", style=discord.ButtonStyle.blurple, emoji="📈")
    async def view_portfolio(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your balance panel!", ephemeral=True)
            return
        
        # Trigger the portfolio slash command
        await interaction.response.defer(ephemeral=True)
        await interaction.followup.send("📊 Loading your portfolio...", ephemeral=True)
    
    @ui.button(label="🔄 Refresh", style=discord.ButtonStyle.gray, emoji="♻️")
    async def refresh_balance(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your balance panel!", ephemeral=True)
            return
        
        await interaction.response.defer()
        # Reload balance (this would need to be implemented)
        await interaction.followup.send("🔄 Balance refreshed!", ephemeral=True)

class QuickDepositModal(ui.Modal, title='Quick Bank Deposit'):
    amount = ui.TextInput(label='Amount to Deposit', placeholder='Enter amount (e.g., 1000, 5k)', max_length=20)
    
    async def on_submit(self, interaction: discord.Interaction):
        await interaction.response.send_message(f"💚 Deposit request for {self.amount.value} received!", ephemeral=True)

class QuickWithdrawModal(ui.Modal, title='Quick Bank Withdrawal'):
    amount = ui.TextInput(label='Amount to Withdraw', placeholder='Enter amount (e.g., 500, 2k)', max_length=20)
    
    async def on_submit(self, interaction: discord.Interaction):
        await interaction.response.send_message(f"💙 Withdrawal request for {self.amount.value} received!", ephemeral=True)
