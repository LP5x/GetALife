"""
Trading and stock commands module for GetAlife Bot
Contains stock, invest, sell, portfolio, automated trading commands
"""

import discord
from discord.ext import commands
from discord import app_commands, ui
from datetime import datetime, timezone
import aiohttp
import asyncio
import os

# Import required functions and classes from main bot
from utils.database import get_db_manager

# Initialize database manager
db_manager = get_db_manager()

# Get API key from environment
FINNHUB_API_KEY = os.getenv("FINNHUB_API_KEY")

# Compatibility wrapper functions for existing code
def get_user_data(user_id):
    """Compatibility wrapper for get_user_data"""
    try:
        loop = asyncio.get_event_loop()
        return loop.run_until_complete(db_manager.get_user_data(user_id))
    except RuntimeError:
        return asyncio.run(db_manager.get_user_data(user_id))

def update_user_data(user_id, user_data):
    """Compatibility wrapper for update_user_data"""
    try:
        loop = asyncio.get_event_loop()
        return loop.run_until_complete(db_manager.update_user_data(user_id, user_data))
    except RuntimeError:
        return asyncio.run(db_manager.update_user_data(user_id, user_data))

# Utility function to parse amounts with k, m, b, t suffixes
def parse_amount(amount_str):
    """
    Parse amount string with k, m, b, t suffixes.
    Examples: "5k" -> 5000, "2.5m" -> 2500000, "1b" -> 1000000000
    """
    if isinstance(amount_str, (int, float)):
        return float(amount_str)
    
    amount_str = str(amount_str).lower().strip()
    
    # Handle empty string
    if not amount_str:
        raise ValueError("Amount cannot be empty")
    
    # Remove any commas
    amount_str = amount_str.replace(',', '')
    
    # Define multipliers
    multipliers = {
        'k': 1_000,
        'm': 1_000_000, 
        'b': 1_000_000_000,
        't': 1_000_000_000_000
    }
    
    # Check if string ends with a suffix
    if len(amount_str) > 1 and amount_str[-1] in multipliers:
        suffix = amount_str[-1]
        number_part = amount_str[:-1]
        
        # Check if number part is empty (e.g., just "k")
        if not number_part:
            raise ValueError(f"Invalid amount format: {amount_str}")
            
        try:
            base_amount = float(number_part)
            if base_amount < 0:
                raise ValueError("Amount cannot be negative")
            return base_amount * multipliers[suffix]
        except ValueError as e:
            if "negative" in str(e):
                raise e
            raise ValueError(f"Invalid amount format: {amount_str}")
    else:
        # No suffix, just parse as regular number
        try:
            result = float(amount_str)
            if result < 0:
                raise ValueError("Amount cannot be negative")
            return result
        except ValueError as e:
            if "negative" in str(e):
                raise e
            raise ValueError(f"Invalid amount format: {amount_str}")

# Stock Investment UI Components
class QuickInvestModal(ui.Modal, title='Quick Stock Investment'):
    symbol = ui.TextInput(label='Stock Symbol', placeholder='Enter symbol (e.g., AAPL, GOOGL)', max_length=10)
    amount = ui.TextInput(label='Investment Amount', placeholder='Enter amount (e.g., 1000, 5k, 2.5m)', max_length=20)

    async def on_submit(self, interaction: discord.Interaction):
        try:
            invest_symbol = self.symbol.value.upper().strip()
            invest_amount = parse_amount(self.amount.value)
            
            if invest_amount <= 0:
                await interaction.response.send_message("Investment amount must be positive!", ephemeral=True)
                return
            
            data = get_user_data(interaction.user.id)
            if data['wallet'] < invest_amount:
                await interaction.response.send_message(f"Insufficient wallet balance! You have ${data['wallet']:,.2f}", ephemeral=True)
                return
            
            url = f'https://finnhub.io/api/v1/quote?symbol={invest_symbol}&token={FINNHUB_API_KEY}'
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as resp:
                    if resp.status == 200:
                        result = await resp.json()
                        price = result.get('c')
                        if price:
                            shares = invest_amount / price
                            data['wallet'] -= invest_amount
                            if invest_symbol not in data['stocks']:
                                data['stocks'][invest_symbol] = {"invested": 0.0, "shares": 0.0}
                            data['stocks'][invest_symbol]['invested'] += invest_amount
                            data['stocks'][invest_symbol]['shares'] += shares
                            update_user_data(interaction.user.id, data)
                            
                            await interaction.response.send_message(
                                f"✅ **Investment Successful!**\n"
                                f"📊 Stock: {invest_symbol}\n"
                                f"💰 Invested: ${invest_amount:,.2f}\n"
                                f"📈 Price: ${price:.2f} per share\n"
                                f"💼 Shares: {shares:.4f}\n"
                                f"💵 Remaining Wallet: ${data['wallet']:,.2f}", 
                                ephemeral=True
                            )
                        else:
                            await interaction.response.send_message(f"Invalid stock symbol: {invest_symbol}", ephemeral=True)
                    else:
                        await interaction.response.send_message("Error fetching stock data. Please try again.", ephemeral=True)
        except ValueError:
            await interaction.response.send_message("Please enter valid values!", ephemeral=True)
        except Exception as e:
            await interaction.response.send_message("An error occurred. Please try again.", ephemeral=True)

class QuickSellModal(ui.Modal, title='Quick Stock Sale'):
    symbol = ui.TextInput(label='Stock Symbol', placeholder='Enter symbol (e.g., AAPL)', max_length=10)
    amount = ui.TextInput(label='Amount to Sell', placeholder='Enter shares, $amount, or "all"', max_length=20)

    async def on_submit(self, interaction: discord.Interaction):
        try:
            sell_symbol = self.symbol.value.upper().strip()
            sell_amount = self.amount.value.strip()
            
            data = get_user_data(interaction.user.id)
            if sell_symbol not in data['stocks']:
                await interaction.response.send_message(f"You don't own any {sell_symbol} stocks!", ephemeral=True)
                return
            
            url = f'https://finnhub.io/api/v1/quote?symbol={sell_symbol}&token={FINNHUB_API_KEY}'
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as resp:
                    if resp.status != 200:
                        await interaction.response.send_message("Error fetching stock data.", ephemeral=True)
                        return
                    result = await resp.json()
                    price = result.get('c')
                    if not price:
                        await interaction.response.send_message("Invalid stock symbol.", ephemeral=True)
                        return

                    stock = data['stocks'][sell_symbol]
                    total_shares = stock['shares']
                    invested_total = stock['invested']
                    
                    # Determine if selling by shares or dollar amount
                    if sell_amount.lower() == 'all':
                        shares_to_sell = total_shares
                    elif sell_amount.startswith('$'):
                        # Selling by dollar amount
                        try:
                            dollar_amount = float(sell_amount[1:])
                            shares_to_sell = dollar_amount / price
                            if shares_to_sell > total_shares:
                                await interaction.response.send_message(f"You only have ${total_shares * price:.2f} worth of {sell_symbol} stocks!", ephemeral=True)
                                return
                        except ValueError:
                            await interaction.response.send_message("Invalid dollar amount format! Use $100 or similar.", ephemeral=True)
                            return
                    else:
                        # Selling by shares
                        try:
                            shares_to_sell = float(sell_amount)
                            if shares_to_sell > total_shares + 0.0001:  # Allow small rounding differences
                                await interaction.response.send_message(f"You don't own enough shares of {sell_symbol}. You have {total_shares:.4f} shares.", ephemeral=True)
                                return
                            # If trying to sell slightly more than owned due to precision, sell all
                            if shares_to_sell > total_shares:
                                shares_to_sell = total_shares
                        except ValueError:
                            await interaction.response.send_message("Invalid format! Use number of shares, $amount, or 'all'", ephemeral=True)
                            return

                    if shares_to_sell <= 0:
                        await interaction.response.send_message("Must sell a positive amount!", ephemeral=True)
                        return

                    proportion = shares_to_sell / total_shares
                    value_now = shares_to_sell * price
                    invested_part = invested_total * proportion
                    gain = value_now - invested_part
                    gain_percent = (gain / invested_part * 100) if invested_part else 0

                    # Track sale in history
                    data.setdefault('stock_sales_history', []).append({
                        'symbol': sell_symbol,
                        'shares_sold': shares_to_sell,
                        'sale_price': price,
                        'sale_value': value_now,
                        'invested_part': invested_part,
                        'gain_loss': gain,
                        'gain_percent': gain_percent,
                        'timestamp': datetime.now(timezone.utc).isoformat()
                    })

                    # Update user data
                    data['wallet'] += value_now
                    stock['shares'] -= shares_to_sell
                    stock['invested'] -= invested_part

                    # Always remove stocks with zero or near-zero shares
                    if stock['shares'] <= 0.0001:
                        del data['stocks'][sell_symbol]

                    update_user_data(interaction.user.id, data)

                    sale_type = "all shares" if sell_amount.lower() == 'all' else f"{shares_to_sell:.4f} shares"
                    if sell_amount.startswith('$'):
                        sale_type = f"${float(sell_amount[1:]):.2f} worth ({shares_to_sell:.4f} shares)"

                    await interaction.response.send_message(
                        f"✅ **Sale Completed!**\n"
                        f"📊 Stock: {sell_symbol}\n"
                        f"💼 Sold: {sale_type}\n"
                        f"💰 Price: ${price:.2f} per share\n"
                        f"💵 Total Value: ${value_now:,.2f}\n"
                        f"📈 Gain/Loss: ${gain:+,.2f} ({gain_percent:+.2f}%)\n"
                        f"💰 New Wallet: ${data['wallet']:,.2f}",
                        ephemeral=True
                    )
        except Exception as e:
            await interaction.response.send_message("An error occurred. Please try again.", ephemeral=True)

class StockInvestmentView(ui.View):
    def __init__(self, user_id):
        super().__init__(timeout=300)
        self.user_id = user_id

    @ui.button(label='🔄 Refresh Investments', style=discord.ButtonStyle.gray, emoji='♻️', row=0)
    async def refresh_investments(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your investment panel!", ephemeral=True)
            return
        await interaction.response.send_message("🔄 Investments refreshed!", ephemeral=True)

    @ui.button(label='💰 Quick Invest', style=discord.ButtonStyle.green, emoji='📈', row=0)
    async def quick_invest(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your investment panel!", ephemeral=True)
            return
        await interaction.response.send_modal(QuickInvestModal())

    @ui.button(label='💸 Quick Sell', style=discord.ButtonStyle.red, emoji='📊', row=0)
    async def quick_sell(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your investment panel!", ephemeral=True)
            return
        await interaction.response.send_modal(QuickSellModal())

class PortfolioView(ui.View):
    def __init__(self, user_id):
        super().__init__(timeout=300)
        self.user_id = user_id

    @ui.button(label='🔄 Refresh Portfolio', style=discord.ButtonStyle.gray, emoji='♻️')
    async def refresh_portfolio(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your portfolio!", ephemeral=True)
            return
        
        embed, view = await create_portfolio_embed_and_view(interaction.user.id)
        await interaction.response.edit_message(embed=embed, view=view)

    @ui.button(label='💸 Quick Sell', style=discord.ButtonStyle.red, emoji='📊')
    async def quick_sell_from_portfolio(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your portfolio!", ephemeral=True)
            return
        await interaction.response.send_modal(QuickSellModal())

    @ui.button(label='💰 Quick Invest', style=discord.ButtonStyle.green, emoji='📈')
    async def quick_invest_from_portfolio(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your portfolio!", ephemeral=True)
            return
        await interaction.response.send_modal(QuickInvestModal())

async def create_portfolio_embed_and_view(user_id):
    """Create portfolio embed and view for a user"""
    data = get_user_data(user_id)
    stocks = data.get('stocks', {})
    
    if not stocks:
        embed = discord.Embed(
            title="📊 Your Stock Portfolio",
            description="Your portfolio is empty! Use `!invest` to get started.",
            color=discord.Color.orange()
        )
        return embed, None
    
    embed = discord.Embed(
        title="📊 Your Stock Portfolio",
        description="Real-time portfolio with live market data",
        color=discord.Color.green()
    )
    
    total_invested = 0
    total_current_value = 0
    portfolio_items = []
    
    # Get current prices for all stocks
    for symbol, stock_info in stocks.items():
        shares = stock_info.get('shares', 0)
        invested = stock_info.get('invested', 0)
        
        if shares <= 0.0001:  # Skip near-zero holdings
            continue
            
        try:
            url = f'https://finnhub.io/api/v1/quote?symbol={symbol}&token={FINNHUB_API_KEY}'
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as resp:
                    if resp.status == 200:
                        result = await resp.json()
                        current_price = result.get('c', 0)
                        if current_price:
                            current_value = shares * current_price
                            gain_loss = current_value - invested
                            gain_percent = (gain_loss / invested * 100) if invested else 0
                            
                            portfolio_items.append({
                                'symbol': symbol,
                                'shares': shares,
                                'invested': invested,
                                'current_price': current_price,
                                'current_value': current_value,
                                'gain_loss': gain_loss,
                                'gain_percent': gain_percent
                            })
                            
                            total_invested += invested
                            total_current_value += current_value
        except:
            continue  # Skip stocks with API errors
    
    if not portfolio_items:
        embed.description = "No valid stocks found in portfolio."
        return embed, None
    
    # Sort by current value (highest first)
    portfolio_items.sort(key=lambda x: x['current_value'], reverse=True)
    
    # Add portfolio summary
    total_gain_loss = total_current_value - total_invested
    total_gain_percent = (total_gain_loss / total_invested * 100) if total_invested else 0
    
    embed.add_field(
        name="💼 Portfolio Summary",
        value=f"**Total Invested:** ${total_invested:,.2f}\n**Current Value:** ${total_current_value:,.2f}\n**Total Gain/Loss:** ${total_gain_loss:+,.2f} ({total_gain_percent:+.2f}%)",
        inline=False
    )
    
    # Add individual stock details (top 10)
    for item in portfolio_items[:10]:
        gain_emoji = "📈" if item['gain_loss'] >= 0 else "📉"
        embed.add_field(
            name=f"{gain_emoji} {item['symbol']}",
            value=f"**Shares:** {item['shares']:.4f}\n**Price:** ${item['current_price']:.2f}\n**Value:** ${item['current_value']:.2f}\n**P&L:** ${item['gain_loss']:+.2f} ({item['gain_percent']:+.2f}%)",
            inline=True
        )
    
    if len(portfolio_items) > 10:
        embed.set_footer(text=f"Showing top 10 of {len(portfolio_items)} stocks • Use buttons for actions")
    else:
        embed.set_footer(text="Use buttons below for quick actions")
    
    view = PortfolioView(user_id)
    return embed, view

def setup_trading_commands(bot):
    """Setup function to register all trading and stock commands"""
    
    @bot.command(aliases=['price', 'quote', 'ticker'])
    async def stock(ctx, symbol: str):
        """Get real-time stock price for any publicly traded company using live market data from financial APIs."""
        url = f'https://finnhub.io/api/v1/quote?symbol={symbol.upper()}&token={FINNHUB_API_KEY}'
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as resp:
                if resp.status == 200:
                    result = await resp.json()
                    if result.get('c'):
                        await ctx.send(f"Current price of {symbol.upper()}: ${result['c']}")
                    else:
                        await ctx.send("Invalid stock symbol.")
                else:
                    await ctx.send("Error fetching stock data.")

    @bot.command(aliases=['inv', 'buy', 'purchase', 'trade'])
    async def invest(ctx, symbol: str = None, amount: str = None):
        """Invest in real stocks with live market prices. Interactive panel with no parameters, or direct investment with symbol and amount (supports k/m/b/t suffixes)."""
        if symbol is None or amount is None:
            # Show interactive investment panel
            embed = discord.Embed(
                title="📊 Stock Investment Center",
                description="Invest in real stocks with live market data!",
                color=discord.Color.green()
            )
            
            data = get_user_data(ctx.author.id)
            wallet = data.get('wallet', 0)
            
            embed.add_field(
                name="💵 Available Funds",
                value=f"**Wallet Balance:** ${wallet:,.2f}",
                inline=True
            )
            
            if data.get('stocks'):
                portfolio_value = sum(info.get('invested', 0) for info in data['stocks'].values())
                embed.add_field(
                    name="💼 Current Portfolio",
                    value=f"**Stocks Owned:** {len(data['stocks'])}\n**Total Invested:** ${portfolio_value:,.2f}",
                    inline=True
                )
            
            embed.add_field(
                name="📈 Quick Actions",
                value="Use the buttons below for quick stock operations!",
                inline=False
            )
            
            embed.set_footer(text="All prices are real-time from financial markets")
            
            view = StockInvestmentView(ctx.author.id)
            await ctx.send(embed=embed, view=view)
            return
        
        # Legacy command support with amount parsing
        try:
            parsed_amount = parse_amount(amount)
            if parsed_amount <= 0:
                await ctx.send("Amount must be positive.")
                return
        except ValueError as e:
            await ctx.send(f"Invalid amount format. Use numbers or k/m/b/t suffixes (e.g., 5k, 2.5m, 1b)")
            return
        
        data = get_user_data(ctx.author.id)
        if data['wallet'] < parsed_amount:
            await ctx.send(f"Insufficient wallet balance. You have ${data['wallet']:,.2f}")
            return

        url = f'https://finnhub.io/api/v1/quote?symbol={symbol.upper()}&token={FINNHUB_API_KEY}'
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as resp:
                if resp.status == 200:
                    result = await resp.json()
                    price = result.get('c')
                    if price:
                        data['wallet'] -= parsed_amount
                        symbol = symbol.upper()
                        if symbol not in data['stocks']:
                            data['stocks'][symbol] = {"invested": 0.0, "shares": 0.0}
                        data['stocks'][symbol]['invested'] += parsed_amount
                        data['stocks'][symbol]['shares'] += parsed_amount / price
                        update_user_data(ctx.author.id, data)
                        
                        await ctx.send(f"Invested ${parsed_amount:,.2f} in {symbol} at ${price:.2f} per share.")
                    else:
                        await ctx.send("Invalid stock symbol.")
                else:
                    await ctx.send("Error fetching stock data.")

    # Add slash command versions for trading commands
    @bot.tree.command(name="stock", description="Get real-time stock price for any publicly traded company")
    @app_commands.describe(symbol="Stock symbol (e.g. AAPL, MSFT, GOOGL, TSLA)")
    async def stock_slash(interaction: discord.Interaction, symbol: str):
        """Get current stock price"""
        url = f'https://finnhub.io/api/v1/quote?symbol={symbol.upper()}&token={FINNHUB_API_KEY}'
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as resp:
                if resp.status == 200:
                    result = await resp.json()
                    if result.get('c'):
                        await interaction.response.send_message(f"Current price of {symbol.upper()}: ${result['c']}", ephemeral=True)
                    else:
                        await interaction.response.send_message("Invalid stock symbol.", ephemeral=True)
                else:
                    await interaction.response.send_message("Error fetching stock data.", ephemeral=True)

    @bot.tree.command(name="invest", description="Invest in real stocks with live market prices and interactive portfolio management")
    @app_commands.describe(symbol="Stock symbol (e.g. AAPL, MSFT, GOOGL)", amount="Amount to invest (supports k/m/b/t suffixes like 5k, 2.5m)")
    async def invest_slash(interaction: discord.Interaction, symbol: str = None, amount: str = None):
        """Invest in stocks"""
        if symbol is None or amount is None:
            # Show interactive investment panel
            embed = discord.Embed(
                title="📊 Stock Investment Center",
                description="Invest in real stocks with live market data!",
                color=discord.Color.green()
            )
            
            data = get_user_data(interaction.user.id)
            wallet = data.get('wallet', 0)
            
            embed.add_field(
                name="💵 Available Funds",
                value=f"**Wallet Balance:** ${wallet:,.2f}",
                inline=True
            )
            
            if data.get('stocks'):
                portfolio_value = sum(info.get('invested', 0) for info in data['stocks'].values())
                embed.add_field(
                    name="💼 Current Portfolio",
                    value=f"**Stocks Owned:** {len(data['stocks'])}\n**Total Invested:** ${portfolio_value:,.2f}",
                    inline=True
                )
            
            embed.add_field(
                name="📈 Quick Actions",
                value="Use the buttons below for quick stock operations!",
                inline=False
            )
            
            embed.set_footer(text="All prices are real-time from financial markets")
            
            view = StockInvestmentView(interaction.user.id)
            await interaction.response.send_message(embed=embed, view=view, ephemeral=True)
            return
        
        # Investment with parameters
        try:
            parsed_amount = parse_amount(amount)
            if parsed_amount <= 0:
                await interaction.response.send_message("Amount must be positive.", ephemeral=True)
                return
        except ValueError as e:
            await interaction.response.send_message(f"Invalid amount format. Use numbers or k/m/b/t suffixes (e.g., 5k, 2.5m, 1b)", ephemeral=True)
            return
        
        data = get_user_data(interaction.user.id)
        if data['wallet'] < parsed_amount:
            await interaction.response.send_message(f"Insufficient wallet balance. You have ${data['wallet']:,.2f}", ephemeral=True)
            return

        url = f'https://finnhub.io/api/v1/quote?symbol={symbol.upper()}&token={FINNHUB_API_KEY}'
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as resp:
                if resp.status == 200:
                    result = await resp.json()
                    price = result.get('c')
                    if price:
                        data['wallet'] -= parsed_amount
                        symbol = symbol.upper()
                        if symbol not in data['stocks']:
                            data['stocks'][symbol] = {"invested": 0.0, "shares": 0.0}
                        data['stocks'][symbol]['invested'] += parsed_amount
                        data['stocks'][symbol]['shares'] += parsed_amount / price
                        update_user_data(interaction.user.id, data)
                        
                        await interaction.response.send_message(f"Invested ${parsed_amount:,.2f} in {symbol} at ${price:.2f} per share.", ephemeral=True)
                    else:
                        await interaction.response.send_message("Invalid stock symbol.", ephemeral=True)
                else:
                    await interaction.response.send_message("Error fetching stock data.", ephemeral=True)

    @bot.tree.command(name="portfolio", description="View detailed stock portfolio with real-time values, gains/losses, and portfolio management tools")
    async def portfolio_slash(interaction: discord.Interaction):
        """Show user's stock portfolio"""
        embed, view = await create_portfolio_embed_and_view(interaction.user.id)
        if view:
            await interaction.response.send_message(embed=embed, view=view, ephemeral=True)
        else:
            await interaction.response.send_message(embed=embed, ephemeral=True)

    # Slash command versions for trading commands
    @bot.tree.command(name="sell", description="Sell stocks with flexible options: by shares, dollar amount, or sell all holdings")
    @app_commands.describe(symbol="Stock symbol to sell (e.g. AAPL)", amount="Amount to sell: number of shares, $amount (e.g. $1000), or 'all'")
    async def sell_slash(interaction: discord.Interaction, symbol: str, amount: str):
        """Sell stocks by shares or dollar amount via slash command"""
        symbol = symbol.upper()
        data = get_user_data(interaction.user.id)

        if symbol not in data['stocks']:
            await interaction.response.send_message(f"You don't own any {symbol} stocks!", ephemeral=True)
            return

        url = f'https://finnhub.io/api/v1/quote?symbol={symbol}&token={FINNHUB_API_KEY}'
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as resp:
                if resp.status != 200:
                    await interaction.response.send_message("Error fetching stock data.", ephemeral=True)
                    return
                result = await resp.json()
                price = result.get('c')
                if not price:
                    await interaction.response.send_message("Invalid stock symbol.", ephemeral=True)
                    return

                stock = data['stocks'][symbol]
                total_shares = stock['shares']
                invested_total = stock['invested']
                
                # Determine if selling by shares or dollar amount
                if amount.lower() == 'all':
                    shares_to_sell = total_shares
                elif amount.startswith('$'):
                    # Selling by dollar amount
                    try:
                        dollar_amount = float(amount[1:])
                        shares_to_sell = dollar_amount / price
                        if shares_to_sell > total_shares:
                            await interaction.response.send_message(f"You only have ${total_shares * price:.2f} worth of {symbol} stocks (${dollar_amount:.2f} requested)!", ephemeral=True)
                            return
                    except ValueError:
                        await interaction.response.send_message("Invalid dollar amount format! Use $100 or similar.", ephemeral=True)
                        return
                else:
                    # Selling by shares
                    try:
                        shares_to_sell = float(amount)
                        if shares_to_sell > total_shares + 0.0001:  # Allow small rounding differences
                            await interaction.response.send_message(f"You don't own enough shares of {symbol} to sell {shares_to_sell}. You have {total_shares:.4f} shares.", ephemeral=True)
                            return
                        # If trying to sell slightly more than owned due to precision, sell all
                        if shares_to_sell > total_shares:
                            shares_to_sell = total_shares
                    except ValueError:
                        await interaction.response.send_message("Invalid format! Use number of shares, $amount, or 'all'", ephemeral=True)
                        return

                if shares_to_sell <= 0:
                    await interaction.response.send_message("Must sell a positive amount!", ephemeral=True)
                    return

                proportion = shares_to_sell / total_shares
                value_now = shares_to_sell * price
                invested_part = invested_total * proportion
                gain = value_now - invested_part
                gain_percent = (gain / invested_part * 100) if invested_part else 0

                # Track sale in history
                data.setdefault('stock_sales_history', []).append({
                    'symbol': symbol,
                    'shares_sold': shares_to_sell,
                    'sale_price': price,
                    'sale_value': value_now,
                    'invested_part': invested_part,
                    'gain_loss': gain,
                    'gain_percent': gain_percent,
                    'timestamp': datetime.now(timezone.utc).isoformat()
                })

                # Update user data
                data['wallet'] += value_now
                stock['shares'] -= shares_to_sell
                stock['invested'] -= invested_part

                # Always remove stocks with zero or near-zero shares
                if stock['shares'] <= 0.0001:
                    del data['stocks'][symbol]

                update_user_data(interaction.user.id, data)

                sale_type = "all shares" if amount.lower() == 'all' else f"{shares_to_sell:.4f} shares"
                if amount.startswith('$'):
                    sale_type = f"${float(amount[1:]):.2f} worth ({shares_to_sell:.4f} shares)"

                embed = discord.Embed(
                    title="✅ Sale Completed!",
                    color=discord.Color.green()
                )
                embed.add_field(
                    name="📊 Sale Details",
                    value=(
                        f"**Stock:** {symbol}\n"
                        f"**Sold:** {sale_type}\n"
                        f"**Price:** ${price:.2f} per share\n"
                        f"**Total Value:** ${value_now:,.2f}"
                    ),
                    inline=True
                )
                embed.add_field(
                    name="📈 Performance",
                    value=f"**Gain/Loss:** ${gain:+,.2f} ({gain_percent:+.2f}%)\n**New Wallet:** ${data['wallet']:,.2f}",
                    inline=True
                )
                
                await interaction.response.send_message(embed=embed, ephemeral=True)
    
    @bot.tree.command(name="auto_trading", description="Access the automated trading system")
    async def auto_trading_slash(interaction: discord.Interaction):
        """Access the automated trading system"""
        data = get_user_data(interaction.user.id)
        auto_trading = data.get("auto_trading", {})
        
        embed = discord.Embed(
            title="🤖 Automated Trading System",
            description="Set up AI-powered trading strategies",
            color=discord.Color.blue()
        )
        
        status = "🟢 Active" if auto_trading.get("enabled", False) else "🔴 Inactive"
        strategies = auto_trading.get("strategies", [])
        
        embed.add_field(
            name="⚡ System Status",
            value=f"**Status:** {status}\n**Budget:** ${auto_trading.get('budget', 0):,.2f}\n**Strategies:** {len(strategies)}",
            inline=True
        )
        
        embed.add_field(
            name="📊 Risk Management",
            value=f"**Stop Loss:** {auto_trading.get('stop_loss', 0.1)*100:.1f}%\n**Take Profit:** {auto_trading.get('take_profit', 0.2)*100:.1f}%",
            inline=True
        )
        
        if strategies:
            strategy_list = []
            for i, strategy in enumerate(strategies[:5], 1):
                strategy_list.append(f"{i}. {strategy['symbol']} ({strategy['type']}) - ${strategy['budget']:,.2f}")
            
            embed.add_field(
                name="📊 Active Strategies",
                value="\n".join(strategy_list),
                inline=False
            )
        
        embed.add_field(
            name="🚀 Commands",
            value=(
                "`/add_strategy <symbol> <budget> <type>` - Add strategy\n"
                "`/toggle_trading` - Enable/disable trading\n"
                "`/set_risk <stop%> <profit%>` - Configure risk management\n"
                "**Types:** momentum, mean_reversion, breakout"
            ),
            inline=False
        )
        
        await interaction.response.send_message(embed=embed, ephemeral=True)
    
    @bot.tree.command(name="add_strategy", description="Add an automated trading strategy")
    @app_commands.describe(
        symbol="Stock symbol for the strategy",
        budget="Budget amount for the strategy (supports k/m/b/t suffixes)",
        strategy="Strategy type: momentum, mean_reversion, or breakout"
    )
    @app_commands.choices(strategy=[
        app_commands.Choice(name="Momentum", value="momentum"),
        app_commands.Choice(name="Mean Reversion", value="mean_reversion"),
        app_commands.Choice(name="Breakout", value="breakout")
    ])
    async def add_strategy_slash(interaction: discord.Interaction, symbol: str, budget: str, strategy: str):
        """Add an automated trading strategy"""
        try:
            symbol_val = symbol.upper()
            budget_val = parse_amount(budget)
            strategy_val = strategy.lower()
            
            if budget_val <= 0:
                await interaction.response.send_message("❌ Budget must be positive!", ephemeral=True)
                return
            
            data = get_user_data(interaction.user.id)
            if data["wallet"] < budget_val:
                await interaction.response.send_message(f"💸 Insufficient funds! You have ${data['wallet']:,.2f}", ephemeral=True)
                return
            
            auto_trading = data.setdefault("auto_trading", {})
            strategies = auto_trading.setdefault("strategies", [])
            
            strategy_obj = {
                "symbol": symbol_val,
                "budget": budget_val,
                "type": strategy_val,
                "created": datetime.now(timezone.utc).isoformat(),
                "active": True
            }
            
            strategies.append(strategy_obj)
            data["wallet"] -= budget_val
            auto_trading["budget"] = auto_trading.get("budget", 0) + budget_val
            
            update_user_data(interaction.user.id, data)
            
            embed = discord.Embed(
                title="✅ Strategy Added!",
                description=f"Added {strategy_val} strategy for {symbol_val}",
                color=discord.Color.green()
            )
            
            embed.add_field(
                name="📊 Strategy Details",
                value=f"**Symbol:** {symbol_val}\n**Budget:** ${budget_val:,.2f}\n**Type:** {strategy_val.title()}",
                inline=False
            )
            
            await interaction.response.send_message(embed=embed, ephemeral=True)
            
        except ValueError:
            await interaction.response.send_message("❌ Invalid budget amount! Use numbers or k/m/b/t suffixes (e.g., 5k, 2.5m)", ephemeral=True)
        except Exception as e:
            await interaction.response.send_message("❌ An error occurred while adding strategy!", ephemeral=True)
    
    @bot.tree.command(name="toggle_trading", description="Enable or disable automated trading")
    async def toggle_trading_slash(interaction: discord.Interaction):
        """Enable or disable automated trading"""
        data = get_user_data(interaction.user.id)
        auto_trading = data.setdefault("auto_trading", {})
        
        auto_trading["enabled"] = not auto_trading.get("enabled", False)
        update_user_data(interaction.user.id, data)
        
        status = "enabled" if auto_trading["enabled"] else "disabled"
        emoji = "🟢" if auto_trading["enabled"] else "🔴"
        await interaction.response.send_message(f"{emoji} Automated trading {status}!", ephemeral=True)
    
    @bot.tree.command(name="set_risk", description="Set risk management parameters for automated trading")
    @app_commands.describe(
        stop_loss="Stop loss percentage (0-100)",
        take_profit="Take profit percentage (0-1000)"
    )
    async def set_risk_slash(interaction: discord.Interaction, stop_loss: float, take_profit: float):
        """Set risk management parameters for automated trading"""
        try:
            if stop_loss <= 0 or stop_loss >= 100:
                await interaction.response.send_message("❌ Stop loss must be between 0% and 100%!", ephemeral=True)
                return
            
            if take_profit <= 0 or take_profit >= 1000:
                await interaction.response.send_message("❌ Take profit must be between 0% and 1000%!", ephemeral=True)
                return
            
            data = get_user_data(interaction.user.id)
            auto_trading = data.setdefault("auto_trading", {})
            auto_trading["stop_loss"] = stop_loss / 100  # Convert to fraction
            auto_trading["take_profit"] = take_profit / 100  # Convert to fraction
            
            update_user_data(interaction.user.id, data)
            
            embed = discord.Embed(
                title="✅ Risk Management Updated!",
                color=discord.Color.green()
            )
            embed.add_field(
                name="📊 New Settings",
                value=f"**Stop Loss:** {stop_loss}%\n**Take Profit:** {take_profit}%",
                inline=False
            )
            
            await interaction.response.send_message(embed=embed, ephemeral=True)
            
        except Exception as e:
            await interaction.response.send_message(f"❌ Error updating risk management: {str(e)}", ephemeral=True)
    
    @bot.tree.command(name="sales_history", description="View your stock sales history")
    async def sales_history_slash(interaction: discord.Interaction):
        """View your stock sales history"""
        data = get_user_data(interaction.user.id)
        sales_history = data.get('stock_sales_history', [])
        
        if not sales_history:
            await interaction.response.send_message("📊 No stock sales history found. Start trading to build your history!", ephemeral=True)
            return
        
        embed = discord.Embed(
            title="📊 Your Stock Sales History",
            description="Complete record of your stock transactions",
            color=discord.Color.blue()
        )
        
        # Show last 10 sales
        recent_sales = sales_history[-10:]
        total_gain_loss = sum(sale.get('gain_loss', 0) for sale in sales_history)
        
        embed.add_field(
            name="💰 Summary",
            value=f"**Total Sales:** {len(sales_history)}\n**Total P&L:** ${total_gain_loss:+,.2f}",
            inline=False
        )
        
        for i, sale in enumerate(reversed(recent_sales), 1):
            symbol = sale.get('symbol', 'N/A')
            shares_sold = sale.get('shares_sold', 0)
            sale_price = sale.get('sale_price', 0)
            gain_loss = sale.get('gain_loss', 0)
            gain_percent = sale.get('gain_percent', 0)
            
            gain_emoji = "📈" if gain_loss >= 0 else "📉"
            
            embed.add_field(
                name=f"{gain_emoji} {symbol}",
                value=f"**Shares:** {shares_sold:.4f}\n**Price:** ${sale_price:.2f}\n**P&L:** ${gain_loss:+.2f} ({gain_percent:+.2f}%)",
                inline=True
            )
        
        if len(sales_history) > 10:
            embed.set_footer(text=f"Showing last 10 of {len(sales_history)} sales")
        
        await interaction.response.send_message(embed=embed, ephemeral=True)
    
    print("✅ Trading commands module loaded successfully (part 2)")
    
    @bot.command()
    async def sell(ctx, symbol: str, amount_or_shares: str):
        """Sell stocks with flexible options: by shares, dollar amount ($100), or 'all' to sell everything. Tracks sales history."""
        symbol = symbol.upper()
        data = get_user_data(ctx.author.id)

        if symbol not in data['stocks']:
            await ctx.send(f"You don't own any {symbol} stocks!")
            return

        url = f'https://finnhub.io/api/v1/quote?symbol={symbol}&token={FINNHUB_API_KEY}'
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as resp:
                if resp.status != 200:
                    await ctx.send("Error fetching stock data.")
                    return
                result = await resp.json()
                price = result.get('c')
                if not price:
                    await ctx.send("Invalid stock symbol.")
                    return

                stock = data['stocks'][symbol]
                total_shares = stock['shares']
                invested_total = stock['invested']
                
                # Determine if selling by shares or dollar amount
                if amount_or_shares.lower() == 'all':
                    shares_to_sell = total_shares
                elif amount_or_shares.startswith('$'):
                    # Selling by dollar amount
                    try:
                        dollar_amount = float(amount_or_shares[1:])
                        shares_to_sell = dollar_amount / price
                        if shares_to_sell > total_shares:
                            await ctx.send(f"You only have ${total_shares * price:.2f} worth of {symbol} stocks (${dollar_amount:.2f} requested)!")
                            return
                    except ValueError:
                        await ctx.send("Invalid dollar amount format! Use $100 or similar.")
                        return
                else:
                    # Selling by shares
                    try:
                        shares_to_sell = float(amount_or_shares)
                        if shares_to_sell > total_shares + 0.0001:  # Allow small rounding differences
                            await ctx.send(f"You don't own enough shares of {symbol} to sell {shares_to_sell}. You have {total_shares:.4f} shares.")
                            return
                        # If trying to sell slightly more than owned due to precision, sell all
                        if shares_to_sell > total_shares:
                            shares_to_sell = total_shares
                    except ValueError:
                        await ctx.send("Invalid format! Use number of shares, $amount, or 'all'")
                        return

                if shares_to_sell <= 0:
                    await ctx.send("Must sell a positive amount!")
                    return

                proportion = shares_to_sell / total_shares
                value_now = shares_to_sell * price
                invested_part = invested_total * proportion
                gain = value_now - invested_part
                gain_percent = (gain / invested_part * 100) if invested_part else 0

                # Track sale in history
                data.setdefault('stock_sales_history', []).append({
                    'symbol': symbol,
                    'shares_sold': shares_to_sell,
                    'sale_price': price,
                    'sale_value': value_now,
                    'invested_part': invested_part,
                    'gain_loss': gain,
                    'gain_percent': gain_percent,
                    'timestamp': datetime.now(timezone.utc).isoformat()
                })

                # Update user data
                data['wallet'] += value_now
                stock['shares'] -= shares_to_sell
                stock['invested'] -= invested_part

                # Always remove stocks with zero or near-zero shares
                if stock['shares'] <= 0.0001:
                    del data['stocks'][symbol]

                update_user_data(ctx.author.id, data)

                sale_type = "all shares" if amount_or_shares.lower() == 'all' else f"{shares_to_sell:.4f} shares"
                if amount_or_shares.startswith('$'):
                    sale_type = f"${float(amount_or_shares[1:]):.2f} worth ({shares_to_sell:.4f} shares)"

                await ctx.send(
                    f"✅ **Sale Completed!**\n"
                    f"📊 Stock: {symbol}\n"
                    f"💼 Sold: {sale_type}\n"
                    f"💰 Price: ${price:.2f} per share\n"
                    f"💵 Total Value: ${value_now:,.2f}\n"
                    f"📈 Gain/Loss: ${gain:+,.2f} ({gain_percent:+.2f}%)\n"
                    f"💰 New Wallet: ${data['wallet']:,.2f}"
                )

    @bot.command(aliases=['pf'])
    async def portfolio(ctx):
        """View detailed stock portfolio with real-time prices, gains/losses, and interactive management tools."""
        embed, view = await create_portfolio_embed_and_view(ctx.author.id)
        if view:
            await ctx.send(embed=embed, view=view)
        else:
            await ctx.send(embed=embed)

    @bot.command(name="auto_trading", aliases=["autotrade"])
    async def auto_trading_command(ctx):
        """Access AI-powered automated trading system with strategies, risk management, and performance tracking."""
        data = get_user_data(ctx.author.id)
        auto_trading = data.get("auto_trading", {})
        
        embed = discord.Embed(
            title="🤖 Automated Trading System",
            description="Set up AI-powered trading strategies",
            color=discord.Color.blue()
        )
        
        status = "🟢 Active" if auto_trading.get("enabled", False) else "🔴 Inactive"
        strategies = auto_trading.get("strategies", [])
        
        embed.add_field(
            name="⚡ System Status",
            value=f"**Status:** {status}\n**Budget:** ${auto_trading.get('budget', 0):,.2f}\n**Strategies:** {len(strategies)}",
            inline=True
        )
        
        embed.add_field(
            name="📊 Risk Management",
            value=f"**Stop Loss:** {auto_trading.get('stop_loss', 0.1)*100:.1f}%\n**Take Profit:** {auto_trading.get('take_profit', 0.2)*100:.1f}%",
            inline=True
        )
        
        if strategies:
            strategy_list = []
            for i, strategy in enumerate(strategies[:5], 1):
                strategy_list.append(f"{i}. {strategy['symbol']} ({strategy['type']}) - ${strategy['budget']:,.2f}")
            
            embed.add_field(
                name="📊 Active Strategies",
                value="\n".join(strategy_list),
                inline=False
            )
        
        embed.add_field(
            name="🚀 Commands",
            value=(
                "`!add_strategy <symbol> <budget> <type>` - Add strategy\n"
                "`!toggle_trading` - Enable/disable trading\n"
                "`!set_risk <stop%> <profit%>` - Configure risk management\n"
                "**Types:** momentum, mean_reversion, breakout"
            ),
            inline=False
        )
        
        await ctx.send(embed=embed)

    @bot.command(name="add_strategy", aliases=["addstrat"])
    async def add_strategy_command(ctx, symbol: str = None, budget: str = None, strategy: str = None):
        """Add AI trading strategy (momentum, mean_reversion, breakout) with custom budget allocation. Supports k/m/b/t suffixes."""
        if not symbol or not budget or not strategy:
            await ctx.send("❌ Usage: `!add_strategy <symbol> <budget> <strategy>`\nExample: `!add_strategy AAPL 1000 momentum`\nStrategies: momentum, mean_reversion, breakout")
            return
        
        try:
            symbol_val = symbol.upper()
            budget_val = parse_amount(budget)
            strategy_val = strategy.lower()
            
            if strategy_val not in ["momentum", "mean_reversion", "breakout"]:
                await ctx.send("❌ Invalid strategy! Use: momentum, mean_reversion, or breakout")
                return
            
            if budget_val <= 0:
                await ctx.send("❌ Budget must be positive!")
                return
            
            data = get_user_data(ctx.author.id)
            if data["wallet"] < budget_val:
                await ctx.send(f"💸 Insufficient funds! You have ${data['wallet']:,.2f}")
                return
            
            auto_trading = data.setdefault("auto_trading", {})
            strategies = auto_trading.setdefault("strategies", [])
            
            strategy_obj = {
                "symbol": symbol_val,
                "budget": budget_val,
                "type": strategy_val,
                "created": datetime.now(timezone.utc).isoformat(),
                "active": True
            }
            
            strategies.append(strategy_obj)
            data["wallet"] -= budget_val
            auto_trading["budget"] = auto_trading.get("budget", 0) + budget_val
            
            update_user_data(ctx.author.id, data)
            
            embed = discord.Embed(
                title="✅ Strategy Added!",
                description=f"Added {strategy_val} strategy for {symbol_val}",
                color=discord.Color.green()
            )
            
            embed.add_field(
                name="📊 Strategy Details",
                value=f"**Symbol:** {symbol_val}\n**Budget:** ${budget_val:,.2f}\n**Type:** {strategy_val.title()}",
                inline=False
            )
            
            await ctx.send(embed=embed)
            
        except ValueError:
            await ctx.send("❌ Invalid budget amount! Use numbers or k/m/b/t suffixes (e.g., 5k, 2.5m)")
        except Exception as e:
            await ctx.send("❌ An error occurred while adding strategy!")

    @bot.command(name="toggle_trading", aliases=["toggletrade"])
    async def toggle_trading_command(ctx):
        """Enable or disable automated trading system for all strategies. Preserves strategy configurations."""
        data = get_user_data(ctx.author.id)
        auto_trading = data.setdefault("auto_trading", {})
        
        auto_trading["enabled"] = not auto_trading.get("enabled", False)
        update_user_data(ctx.author.id, data)
        
        status = "enabled" if auto_trading["enabled"] else "disabled"
        emoji = "🟢" if auto_trading["enabled"] else "🔴"
        await ctx.send(f"{emoji} Automated trading {status}!")

    @bot.command(name="set_risk", aliases=["setrisk"])
    async def set_risk_command(ctx, stop_loss: str = None, take_profit: str = None):
        """Configure risk management: set stop-loss and take-profit percentages for automated trading strategies."""
        if not stop_loss or not take_profit:
            await ctx.send("❌ Usage: `!set_risk <stop_loss%> <take_profit%>`\nExample: `!set_risk 5 15` (5% stop loss, 15% take profit)")
            return
        
        try:
            stop_loss_val = float(stop_loss)
            take_profit_val = float(take_profit)
            
            if stop_loss_val <= 0 or stop_loss_val >= 100:
                await ctx.send("❌ Stop loss must be between 0% and 100%!")
                return
            
            if take_profit_val <= 0 or take_profit_val >= 1000:
                await ctx.send("❌ Take profit must be between 0% and 1000%!")
                return
            
            data = get_user_data(ctx.author.id)
            auto_trading = data.setdefault("auto_trading", {})
            auto_trading["stop_loss"] = stop_loss_val / 100  # Convert to fraction
            auto_trading["take_profit"] = take_profit_val / 100  # Convert to fraction
            
            update_user_data(ctx.author.id, data)
            
            await ctx.send(f"✅ Risk management updated!\n**Stop Loss:** {stop_loss_val}%\n**Take Profit:** {take_profit_val}%")
            
        except ValueError:
            await ctx.send("❌ Invalid percentage values! Use numbers only.")
        except Exception as e:
            await ctx.send(f"❌ Error updating risk management: {str(e)}")

    @bot.command(name="sales_history", aliases=["sold", "sales"])
    async def sales_history_command(ctx):
        """View comprehensive stock sales history with profit/loss analysis, timestamps, and trading performance metrics."""
        data = get_user_data(ctx.author.id)
        sales_history = data.get('stock_sales_history', [])
        
        if not sales_history:
            await ctx.send("📊 No stock sales history found. Start trading to build your history!")
            return
        
        embed = discord.Embed(
            title="📊 Your Stock Sales History",
            description="Complete record of your stock transactions",
            color=discord.Color.blue()
        )
        
        # Show last 10 sales
        recent_sales = sales_history[-10:]
        total_gain_loss = sum(sale.get('gain_loss', 0) for sale in sales_history)
        
        embed.add_field(
            name="💰 Summary",
            value=f"**Total Sales:** {len(sales_history)}\n**Total P&L:** ${total_gain_loss:+,.2f}",
            inline=False
        )
        
        for i, sale in enumerate(reversed(recent_sales), 1):
            symbol = sale.get('symbol', 'N/A')
            shares_sold = sale.get('shares_sold', 0)
            sale_price = sale.get('sale_price', 0)
            gain_loss = sale.get('gain_loss', 0)
            gain_percent = sale.get('gain_percent', 0)
            
            gain_emoji = "📈" if gain_loss >= 0 else "📉"
            
            embed.add_field(
                name=f"{gain_emoji} {symbol}",
                value=f"**Shares:** {shares_sold:.4f}\n**Price:** ${sale_price:.2f}\n**P&L:** ${gain_loss:+.2f} ({gain_percent:+.2f}%)",
                inline=True
            )
        
        if len(sales_history) > 10:
            embed.set_footer(text=f"Showing last 10 of {len(sales_history)} sales")
        
        await ctx.send(embed=embed)

    # Slash command versions
    @bot.tree.command(name="stock", description="Get the current price of a stock symbol")
    @app_commands.describe(symbol="Stock symbol (e.g. AAPL)")
    async def stock_slash(interaction: discord.Interaction, symbol: str):
        url = f'https://finnhub.io/api/v1/quote?symbol={symbol.upper()}&token={FINNHUB_API_KEY}'
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as resp:
                if resp.status == 200:
                    result = await resp.json()
                    if result.get('c'):
                        await interaction.response.send_message(f"Current price of {symbol.upper()}: ${result['c']}")
                    else:
                        await interaction.response.send_message("Invalid stock symbol.")
                else:
                    await interaction.response.send_message("Error fetching stock data.")

    @bot.tree.command(name="invest", description="Invest money in a stock")
    @app_commands.describe(symbol="Stock symbol", amount="Amount to invest")
    async def invest_slash(interaction: discord.Interaction, symbol: str, amount: float):
        data = get_user_data(interaction.user.id)
        if data['wallet'] < amount:
            await interaction.response.send_message(f"Insufficient wallet balance. You have ${data['wallet']:,.2f}", ephemeral=True)
            return

        url = f'https://finnhub.io/api/v1/quote?symbol={symbol.upper()}&token={FINNHUB_API_KEY}'
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as resp:
                if resp.status == 200:
                    result = await resp.json()
                    price = result.get('c')
                    if price:
                        data['wallet'] -= amount
                        symbol = symbol.upper()
                        if symbol not in data['stocks']:
                            data['stocks'][symbol] = {"invested": 0.0, "shares": 0.0}
                        data['stocks'][symbol]['invested'] += amount
                        data['stocks'][symbol]['shares'] += amount / price
                        update_user_data(interaction.user.id, data)
                        await interaction.response.send_message(f"Invested ${amount:,.2f} in {symbol} at ${price:.2f} per share.")
                    else:
                        await interaction.response.send_message("Invalid stock symbol.", ephemeral=True)
                else:
                    await interaction.response.send_message("Error fetching stock data.", ephemeral=True)

    @bot.tree.command(name="sell", description="Sell stocks by shares, dollar amount, or all shares")
    @app_commands.describe(
        symbol="Stock symbol (e.g., AAPL, TSLA)",
        amount="Amount to sell: number of shares, $amount, or 'all'"
    )
    async def sell_slash(interaction: discord.Interaction, symbol: str, amount: str):
        """Slash version of sell command with enhanced selling options"""
        symbol = symbol.upper()
        data = get_user_data(interaction.user.id)

        if symbol not in data['stocks']:
            await interaction.response.send_message(f"❌ You don't own any {symbol} stocks!", ephemeral=True)
            return

        await interaction.response.defer()

        url = f'https://finnhub.io/api/v1/quote?symbol={symbol}&token={FINNHUB_API_KEY}'
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as resp:
                if resp.status != 200:
                    await interaction.followup.send("❌ Error fetching stock data.")
                    return
                result = await resp.json()
                price = result.get('c')
                if not price:
                    await interaction.followup.send("❌ Invalid stock symbol.")
                    return

                stock = data['stocks'][symbol]
                total_shares = stock['shares']
                invested_total = stock['invested']
                
                # Determine if selling by shares or dollar amount
                if amount.lower() == 'all':
                    shares_to_sell = total_shares
                elif amount.startswith('$'):
                    # Selling by dollar amount
                    try:
                        dollar_amount = float(amount[1:])
                        shares_to_sell = dollar_amount / price
                        if shares_to_sell > total_shares:
                            await interaction.followup.send(f"❌ You only have ${total_shares * price:.2f} worth of {symbol} stocks!")
                            return
                    except ValueError:
                        await interaction.followup.send("❌ Invalid dollar amount format! Use $100 or similar.")
                        return
                else:
                    # Selling by shares
                    try:
                        shares_to_sell = float(amount)
                        if shares_to_sell > total_shares + 0.0001:  # Allow small rounding differences
                            await interaction.followup.send(f"❌ You don't own enough shares of {symbol}. You have {total_shares:.4f} shares.")
                            return
                        # If trying to sell slightly more than owned due to precision, sell all
                        if shares_to_sell > total_shares:
                            shares_to_sell = total_shares
                    except ValueError:
                        await interaction.followup.send("❌ Invalid format! Use number of shares, $amount, or 'all'")
                        return

                if shares_to_sell <= 0:
                    await interaction.followup.send("❌ Must sell a positive amount!")
                    return

                proportion = shares_to_sell / total_shares
                value_now = shares_to_sell * price
                invested_part = invested_total * proportion
                gain = value_now - invested_part
                gain_percent = (gain / invested_part * 100) if invested_part else 0

                # Track sale in history
                data.setdefault('stock_sales_history', []).append({
                    'symbol': symbol,
                    'shares_sold': shares_to_sell,
                    'sale_price': price,
                    'sale_value': value_now,
                    'invested_part': invested_part,
                    'gain_loss': gain,
                    'gain_percent': gain_percent,
                    'timestamp': datetime.now(timezone.utc).isoformat()
                })

                # Update user data
                data['wallet'] += value_now
                stock['shares'] -= shares_to_sell
                stock['invested'] -= invested_part

                # Always remove stocks with zero or near-zero shares
                if stock['shares'] <= 0.0001:
                    del data['stocks'][symbol]

                update_user_data(interaction.user.id, data)

                sale_type = "all shares" if amount.lower() == 'all' else f"{shares_to_sell:.4f} shares"
                if amount.startswith('$'):
                    sale_type = f"${float(amount[1:]):.2f} worth ({shares_to_sell:.4f} shares)"

                await interaction.followup.send(
                    f"✅ **Sale Completed!**\n"
                    f"📊 Stock: {symbol}\n"
                    f"💼 Sold: {sale_type}\n"
                    f"💰 Price: ${price:.2f} per share\n"
                    f"💵 Total Value: ${value_now:,.2f}\n"
                    f"📈 Gain/Loss: ${gain:+,.2f} ({gain_percent:+.2f}%)\n"
                    f"💰 New Wallet: ${data['wallet']:,.2f}"
                )

    @bot.tree.command(name="portfolio", description="View your detailed stock portfolio with real-time data")
    async def portfolio_slash(interaction: discord.Interaction):
        """Slash version of portfolio command"""
        await interaction.response.defer()
        embed, view = await create_portfolio_embed_and_view(interaction.user.id)
        if view:
            await interaction.followup.send(embed=embed, view=view)
        else:
            await interaction.followup.send(embed=embed)

    print("✅ Trading commands module loaded successfully")