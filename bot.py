# --- ADMIN COMMANDS FOR Affan (Your friendly neighbourhood celestial) ---
ADMIN_ID = "727786733500104715"
ADMIN_IDS = ["727786733500104715", "767963902649958400"]

import discord
from discord.ext import commands, tasks
from discord import app_commands, ui
from datetime import datetime, timedelta, timezone
import json
import math
import os
import aiohttp
import random
import hashlib
import time
import asyncio
import uuid
from typing import Optional, Dict, List
from dotenv import load_dotenv
load_dotenv()
TOKEN = os.getenv("DISCORD_BOT_TOKEN")
FINNHUB_API_KEY = os.getenv("FINNHUB_API_KEY")
import firebase_admin
from firebase_admin import credentials, db

# Configuration constants (consolidated from config/constants.py)
FINNHUB_BASE_URL = "https://finnhub.io/api/v1"
FIREBASE_DATABASE_URL = "https://getalife-discord-default-rtdb.asia-southeast1.firebasedatabase.app"
MAX_TRANSACTION_HISTORY = 50
COLORS = {
    'SUCCESS': 0x00FF00,
    'ERROR': 0xFF0000,
    'WARNING': 0xFFFF00,
    'INFO': 0x0080FF,
}
RATE_LIMIT_COMMANDS = {'salary': 86400, 'daily_gems': 86400}
LOOTBOX_TIERS = {
    'starter': {'name': 'Starter Box', 'wallet_cost': 250, 'coin_min': 100, 'coin_max': 400},
    'bronze': {'name': 'Bronze Box', 'wallet_cost': 500, 'coin_min': 200, 'coin_max': 800},
    'silver': {'name': 'Silver Box', 'wallet_cost': 2000, 'coin_min': 800, 'coin_max': 2500},
    'gold': {'name': 'Gold Box', 'wallet_cost': 5000, 'coin_min': 2000, 'coin_max': 8000},
    'platinum': {'name': 'Platinum Box', 'wallet_cost': 12000, 'coin_min': 5000, 'coin_max': 15000},
    'diamond': {'name': 'Diamond Box', 'wallet_cost': 25000, 'coin_min': 10000, 'coin_max': 30000},
    'mythic': {'name': 'Mythic Box', 'wallet_cost': 50000, 'coin_min': 25000, 'coin_max': 75000}
}

# Initialize Firebase only if not already initialized
cred = credentials.Certificate("firebaseshit.json")
if not firebase_admin._apps:
    firebase_admin.initialize_app(cred, {
        "databaseURL": FIREBASE_DATABASE_URL
    })

# Database connection caching
from functools import lru_cache

@lru_cache(maxsize=1)
def get_db_reference():
    """Get cached database reference"""
    return db

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
bot = commands.Bot(command_prefix='!', intents=intents, help_command=None)

# Simple cache implementation (consolidated from utils/helpers.py)
class AsyncCache:
    def __init__(self, ttl: int = 300):
        self.cache = {}
        self.ttl = ttl

    async def get(self, key: str):
        if key in self.cache:
            value, timestamp = self.cache[key]
            if time.time() - timestamp < self.ttl:
                return value
            else:
                del self.cache[key]
        return None

    async def set(self, key: str, value):
        self.cache[key] = (value, time.time())

    async def delete(self, key: str):
        if key in self.cache:
            del self.cache[key]

    async def clear(self):
        self.cache.clear()

cache = AsyncCache()

# Simplified database functions (consolidated from services/database.py)
def get_user_data(user_id):
    """Get user data from Firebase"""
    try:
        user_ref = db.reference(f'users/{user_id}')
        data = user_ref.get()
        if data is None:
            # Initialize new user
            data = {
                'wallet': 0.0,
                'bank': 0.0,
                'stocks': {},
                'fds': [],
                'nfts': {},
                'achievements': {},
                'streak': 0,
                'gems': 0,
                'last_salary': None,
                'last_gem_claim': None,
                'transactions': []
            }
            user_ref.set(data)
        return data
    except Exception as e:
        print(f"Error getting user data: {e}")
        return {}

def update_user_data(user_id, data):
    """Update user data in Firebase"""
    try:
        user_ref = db.reference(f'users/{user_id}')
        user_ref.set(data)
        return True
    except Exception as e:
        print(f"Error updating user data: {e}")
        return False

# Core helper functions (consolidated from utils/helpers.py)
def format_currency(amount: float) -> str:
    """Format currency with proper comma separation"""
    return f"${amount:,.2f}"

def create_embed(title: str, description: str = "", color: int = None):
    """Create a standardized embed"""
    if color is None:
        color = COLORS['INFO']
    return discord.Embed(title=title, description=description, color=color)

def timing_decorator(func):
    """Simple timing decorator for functions"""
    import functools
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        print(f"{func.__name__} took {end_time - start_time:.4f} seconds")
        return result
    return wrapper

async def start_performance_monitoring():
    """Simple performance monitoring placeholder"""
    while True:
        try:
            await asyncio.sleep(60)  # Check every minute
        except Exception as e:
            print(f"Performance monitoring error: {e}")
            await asyncio.sleep(60)

# Import and setup clan system
try:
    from features.clan_system import setup_clan_system
    print("✅ Clan system imported successfully")
except ImportError as e:
    print(f"❌ Failed to import clan system: {e}")
    setup_clan_system = None

# Import additional features
try:
    from features.stock_news import setup_stock_news_commands
    print("✅ Stock news system imported successfully")
except ImportError as e:
    print(f"❌ Failed to import stock news system: {e}")
    setup_stock_news_commands = None

try:
    from features.enhanced_games import setup_enhanced_games
    print("✅ Enhanced games system imported successfully")
except ImportError as e:
    print(f"❌ Failed to import enhanced games: {e}")
    setup_enhanced_games = None

try:
    from features.premium_economy import setup_premium_economy
    print("✅ Premium economy system imported successfully")
except ImportError as e:
    print(f"❌ Failed to import premium economy: {e}")
    setup_premium_economy = None

try:
    from features.advanced_trading import setup_advanced_trading
    print("✅ Advanced trading system imported successfully")
except ImportError as e:
    print(f"❌ Failed to import advanced trading: {e}")
    setup_advanced_trading = None

try:
    from features.community_features import setup_community_features
    print("✅ Community features system imported successfully")
except ImportError as e:
    print(f"❌ Failed to import community features: {e}")
    setup_community_features = None

try:
    from features.nft_system import setup_nft_system
    print("✅ NFT system imported successfully")
except ImportError as e:
    print(f"❌ Failed to import NFT system: {e}")
    setup_nft_system = None

# Import individual clan features
try:
    from features.clan_achievements import setup_clan_achievements
    # from features.clan_battles import setup_clan_battles  # Still has syntax issues
    from features.clan_channels import setup_clan_channels
    from features.clan_events import setup_clan_events
    from features.clan_quests import setup_clan_quests
    from features.clan_rewards import setup_clan_rewards
    from features.clan_upgrades import setup_clan_upgrades
    print("✅ Individual clan features imported successfully (clan_battles still disabled)")
    setup_clan_battles = None  # Still disabled
except ImportError as e:
    print(f"❌ Failed to import individual clan features: {e}")
    setup_clan_achievements = None
    setup_clan_battles = None
    setup_clan_channels = None
    setup_clan_events = None
    setup_clan_quests = None
    setup_clan_rewards = None
    setup_clan_upgrades = None


# --- ADMIN SLASH COMMANDS ---
# Simple admin check function using only user IDs

def is_admin(interaction: discord.Interaction):
    return str(interaction.user.id) in ADMIN_IDS

# Use fallback if admin_required decorator is not available
if 'admin_required' not in globals():
    def admin_required(func):
        return func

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

@bot.tree.command(name="give_money", description="[Admin] Give money to any user (wallet)")
@app_commands.describe(user="User to give money to", amount="Amount to give")
async def give_money_slash(interaction: discord.Interaction, user: discord.User, amount: str):
    if not is_admin(interaction):
        await interaction.response.send_message("You are not authorized to use this command.", ephemeral=True)
        return
    
    try:
        parsed_amount = parse_amount(amount)
        if parsed_amount <= 0:
            await interaction.response.send_message("Amount must be positive.", ephemeral=True)
            return
    except ValueError as e:
        await interaction.response.send_message(f"Invalid amount format! Use numbers or k/m/b/t suffixes (e.g., 5k, 2.5m)", ephemeral=True)
        return
        
    # Try to get Member object for mention formatting, fallback to User
    member = None
    if interaction.guild:
        member = interaction.guild.get_member(user.id)
    if member is None:
        member = user
    data = get_user_data(user.id)
    data['wallet'] += parsed_amount
    update_user_data(user.id, data)
    await interaction.response.send_message(f"Gave ${parsed_amount:.2f} to {member.mention} (wallet).", ephemeral=True)
    

@bot.command(name="leaderboard", aliases=["ldb"])
async def leaderboard(ctx):
    """Classic prefix version of the global leaderboard"""
    await send_global_leaderboard(ctx=ctx, show_buttons=True)
    
@bot.tree.command(name="leaderboard", description="Show the global net worth leaderboard.")
async def leaderboard_slash(interaction: discord.Interaction):
    """Slash command version of the global leaderboard"""
    await interaction.response.defer()
    await send_global_leaderboard(interaction=interaction, show_buttons=True)

async def send_global_leaderboard(ctx=None, interaction=None, show_buttons=False):
    """
    Show the global leaderboard of top users by net worth.
    Can be called from both classic commands (ctx) and slash commands (interaction).
    """
    data = db.reference('users').get() or {}
    rankings = []

    for user_id, user_data in data.items():
        try:
            user_id_int = int(user_id)

            if ctx:
                user = ctx.guild.get_member(user_id_int) or await bot.fetch_user(user_id_int)
            else:
                user = interaction.guild.get_member(user_id_int) or await bot.fetch_user(user_id_int)

            if user.bot:
                continue

            wallet = user_data.get("wallet", 0)
            bank = user_data.get("bank", 0)
            fd_value = sum(fd.get("amount", 0) for fd in user_data.get("fds", []) if not fd.get("isWithdrawn", False))
            stock_value = sum(stock.get("invested", 0) for stock in user_data.get("stocks", {}).values())

            net_worth = wallet + bank + fd_value + stock_value
            if net_worth > 0:
                rankings.append((user.name, net_worth))
        except Exception:
            continue  # Skip any broken entries

    if not rankings:
        msg = "🚫 No users have financial data yet. Use `/salary` or `!salary` to begin!"
        if interaction:
            await interaction.followup.send(msg)
        else:
            await ctx.send(msg)
        return

    rankings.sort(key=lambda x: x[1], reverse=True)

    embed = discord.Embed(
        title="🌐 Global Leaderboard",
        description="Top 10 users ranked by total net worth (Wallet + Bank + FDs + Stocks)",
        color=discord.Color.gold()
    )

    for i, (name, net) in enumerate(rankings[:10], 1):
        embed.add_field(
            name=f"#{i} • {name}",
            value=f"**Net Worth:** `${net:,.2f}`",
            inline=False
        )

    embed.set_footer(text="Get rich or try again 💸 • Use buttons below to navigate")
    embed.timestamp = datetime.now(timezone.utc)

    view = LeaderboardView(is_global=True) if show_buttons else None
    
    if interaction:
        if view:
            await interaction.followup.send(embed=embed, view=view)
        else:
            await interaction.followup.send(embed=embed)
    else:
        if view:
            await ctx.send(embed=embed, view=view)
        else:
            await ctx.send(embed=embed)

@bot.command(name="serverleaderboard", aliases=["sldb"])
async def server_leaderboard(ctx):
    await send_server_filtered_leaderboard( 
        guild=ctx.guild,
        send=ctx.send,
        show_buttons=True
    )
@bot.tree.command(name="serverleaderboard", description="Show this server's leaderboard by net worth.")
async def server_leaderboard_slash(interaction: discord.Interaction):
    await interaction.response.defer()
    await send_server_filtered_leaderboard(
        guild=interaction.guild,
        send=interaction.followup.send,
        show_buttons=True
    )
async def send_server_filtered_leaderboard(guild, send, show_buttons=False):
    """
    Displays a per-server leaderboard by checking only the users who are in the current server,
    using the global 'users' Firebase structure.
    """
    data = db.reference("users").get() or {}
    rankings = []

    # Collect server member IDs
    member_ids = {str(member.id): member for member in guild.members if not member.bot}

    for user_id, user_data in data.items():
        if user_id not in member_ids:
            continue  # Skip if not in this server

        member = member_ids[user_id]

        wallet = user_data.get("wallet", 0)
        bank = user_data.get("bank", 0)
        fd_value = sum(fd.get("amount", 0) for fd in user_data.get("fds", []) if not fd.get("isWithdrawn", False))
        stock_value = sum(stock.get("invested", 0) for stock in user_data.get("stocks", {}).values())
        net = wallet + bank + fd_value + stock_value

        if net > 0:
            rankings.append((member.display_name, net))

    if not rankings:
        await send("🚫 No users in this server have financial data. Use `/salary` or `!salary` to begin.")
        return

    rankings.sort(key=lambda x: x[1], reverse=True)

    embed = discord.Embed(
        title=f"🏛️ Server Leaderboard: {guild.name}",
        description="Top 10 members in this server (Wallet + Bank + FDs + Stocks)",
        color=discord.Color.blurple()
    )

    for i, (name, net) in enumerate(rankings[:10], 1):
        embed.add_field(
            name=f"#{i} • {name}",
            value=f"**Net Worth:** `${net:,.2f}`",
            inline=False
        )

    embed.set_footer(text="Only includes users in this server • Use buttons below to navigate")
    embed.timestamp = datetime.now(timezone.utc)

    view = LeaderboardView(is_global=False, guild=guild) if show_buttons else None
    
    if view:
        await send(embed=embed, view=view)
    else:
        await send(embed=embed)

@bot.tree.command(name="give_stock", description="[Admin] Give stock investment to any user")
@app_commands.describe(user="User to give stock to", symbol="Stock symbol", amount="Amount to invest in the stock")
async def give_stock_slash(interaction: discord.Interaction, user: discord.User, symbol: str, amount: str):
    if not is_admin(interaction):
        await interaction.response.send_message("You are not authorized to use this command.", ephemeral=True)
        return
    
    try:
        parsed_amount = parse_amount(amount)
        if parsed_amount <= 0:
            await interaction.response.send_message("Amount must be positive.", ephemeral=True)
            return
    except ValueError as e:
        await interaction.response.send_message(f"Invalid amount format! Use numbers or k/m/b/t suffixes (e.g., 5k, 2.5m)", ephemeral=True)
        return
        
    symbol = symbol.upper()
    
    # Ensure symbol is valid stock symbol
    if not symbol.isalpha() or len(symbol) > 5:
        await interaction.response.send_message("❌ Invalid stock symbol format.", ephemeral=True)
        return
        
    # Try to get Member object for mention formatting, fallback to User
    member = None
    if interaction.guild:
        member = interaction.guild.get_member(user.id)
    if member is None:
        member = user
    
    # Get current stock price
    url = f'https://finnhub.io/api/v1/quote?symbol={symbol}&token={FINNHUB_API_KEY}'
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as resp:
            if resp.status == 200:
                result = await resp.json()
                price = result.get('c')
                if price:
                    data = get_user_data(user.id)
                    if symbol not in data['stocks']:
                        data['stocks'][symbol] = {"invested": 0.0, "shares": 0.0}
                    shares = parsed_amount / price
                    data['stocks'][symbol]['shares'] += shares
                    data['stocks'][symbol]['invested'] += parsed_amount
                    update_user_data(user.id, data)
                    await interaction.response.send_message(f"Gave ${parsed_amount:.2f} worth of {symbol} ({shares:.4f} shares at ${price:.2f}) to {member.mention}.", ephemeral=True)
                else:
                    await interaction.response.send_message("Invalid stock symbol.", ephemeral=True)
            else:
                await interaction.response.send_message("Error fetching stock data.", ephemeral=True)

# --- ADMIN CLASSIC COMMANDS ---
@bot.command()
async def give_money(ctx, user: discord.Member, amount: str):
    """Admin only: Give money to any user (wallet)."""
    if str(ctx.author.id) not in ADMIN_IDS:
        await ctx.send("You are not authorized to use this command.")
        return
    
    try:
        parsed_amount = parse_amount(amount)
        if parsed_amount <= 0:
            await ctx.send("Amount must be positive.")
            return
    except ValueError as e:
        await ctx.send(f"Invalid amount format! Use numbers or k/m/b/t suffixes (e.g., 5k, 2.5m)")
        return
        
    data = get_user_data(user.id)
    data['wallet'] += parsed_amount
    update_user_data(user.id, data)
    await ctx.send(f"Gave ${parsed_amount:.2f} to {user.mention} (wallet).")

@bot.command()
async def give_stock(ctx, user: discord.Member, symbol: str, amount: str):
    """Admin only: Give stock investment to any user."""
    if str(ctx.author.id) not in ADMIN_IDS:
        await ctx.send("You are not authorized to use this command.")
        return
    
    try:
        parsed_amount = parse_amount(amount)
        if parsed_amount <= 0:
            await ctx.send("Amount must be positive.")
            return
    except ValueError as e:
        await ctx.send(f"Invalid amount format! Use numbers or k/m/b/t suffixes (e.g., 5k, 2.5m)")
        return
        
    symbol = symbol.upper()
    
    # Get current stock price
    url = f'https://finnhub.io/api/v1/quote?symbol={symbol}&token={FINNHUB_API_KEY}'
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as resp:
            if resp.status == 200:
                result = await resp.json()
                price = result.get('c')
                if price:
                    data = get_user_data(user.id)
                    if symbol not in data['stocks']:
                        data['stocks'][symbol] = {"invested": 0.0, "shares": 0.0}
                    shares = parsed_amount / price
                    data['stocks'][symbol]['shares'] += shares
                    data['stocks'][symbol]['invested'] += parsed_amount
                    update_user_data(user.id, data)
                    await ctx.send(f"Gave ${parsed_amount:.2f} worth of {symbol} ({shares:.4f} shares at ${price:.2f}) to {user.mention}.")
                else:
                    await ctx.send("Invalid stock symbol.")
            else:
                await ctx.send("Error fetching stock data.")
# Help Command Pagination View
class HelpView(ui.View):
    def __init__(self, user_id, is_admin=False):
        super().__init__(timeout=300)
        self.user_id = user_id
        self.is_admin = is_admin
        self.current_page = 0
        # Calculate max pages dynamically
        base_pages = 6  # Basic command pages
        admin_pages = 1 if is_admin else 0
        self.max_pages = base_pages + admin_pages
    
    def get_all_embeds(self):
        """Get all embeds to determine total pages dynamically"""
        embeds = []
        
        # Pages 0-5: Basic command pages (same as before)
        embeds.extend([
            # Page 0: Basic Commands
            discord.Embed(
                title="💰 GetAlife Bot Help - Basic Commands",
                description="Essential commands to get started with the elite financial bot",
                color=discord.Color.blue()
            ),
            # Page 1: Banking Commands
            discord.Embed(
                title="💰 GetAlife Bot Help - Banking & Investments",
                description="Manage your money with advanced banking and investment features",
                color=discord.Color.green()
            ),
            # Page 2: Stock Trading & Automation
            discord.Embed(
                title="💰 GetAlife Bot Help - Stock Trading & Automation",
                description="Real-time stock trading with AI-powered automation",
                color=discord.Color.gold()
            ),
            # Page 3: NFTs & Marketplace
            discord.Embed(
                title="💰 GetAlife Bot Help - NFTs & Marketplace",
                description="Collect, trade, and auction unique digital assets",
                color=discord.Color.purple()
            ),
            # Page 4: Casino & Gambling
            discord.Embed(
                title="💰 GetAlife Bot Help - Casino & Gambling",
                description="Test your luck with various casino games",
                color=discord.Color.red()
            ),
            # Page 5: Social & Advanced Features
            discord.Embed(
                title="💰 GetAlife Bot Help - Social & Advanced Features",
                description="Competition, analytics, and cutting-edge features",
                color=discord.Color.blurple()
            ),
            # Page 6: Quick Reference
            discord.Embed(
                title="💰 GetAlife Bot Help - Quick Command Reference",
                description="Essential commands with all their aliases",
                color=discord.Color.dark_gray()
            )
        ])
        
        # Add admin page if user is admin
        if self.is_admin:
            embeds.append(
                discord.Embed(
                    title="💰 GetAlife Bot Help - Admin Commands",
                    description="Administrative commands for bot management",
                    color=discord.Color.red()
                )
            )
        
        return embeds
    
    def get_embed(self, page: int):
        embeds = [
            # Page 0: Basic Commands
            discord.Embed(
                title="💰 GetAlife Bot Help - Basic Commands",
                description="Essential commands to get started with the elite financial bot",
                color=discord.Color.blue()
            ).add_field(
                name="💵 Core Commands",
                value=(
                    "`!salary` / `!sal` - Claim your salary (12h cooldown, streak bonus)\n"
                    "`!balance` / `!bal` - Show your elite financial dashboard\n"
                    "`!analytics` / `!stats` / `!performance` - Advanced performance analytics\n"
                    "`!help` - Show this comprehensive help menu\n"
                    "`!leaderboard` / `!ldb` - Global net worth rankings\n"
                    "`!serverleaderboard` / `!sldb` - Server-specific rankings"
                ),
                inline=False
            ).add_field(
                name="🏆 User Tiers",
                value=(
                    "🌱 **Aspiring Entrepreneur** - $0+\n"
                    "🥉 **Bronze Saver** - $10K+\n"
                    "🥈 **Silver Trader** - $50K+\n"
                    "🥇 **Gold Investor** - $100K+\n"
                    "🏆 **Platinum Mogul** - $500K+\n"
                    "💎 **Diamond Elite** - $1M+"
                ),
                inline=False
            ),
            
            # Page 1: Banking Commands
            discord.Embed(
                title="💰 GetAlife Bot Help - Banking & Investments",
                description="Manage your money with advanced banking and investment features",
                color=discord.Color.green()
            ).add_field(
                name="🏦 Banking Commands",
                value=(
                    "`!deposit_bank` / `!dbk <amount>` - Deposit money to bank\n"
                    "`!withdraw_bank` / `!wbk <amount>` - Withdraw money from bank\n"
                    "`!analytics` / `!stats` / `!performance` - View performance analytics\n"
                    "💡 Use k/m/b/t suffixes: `!dbk 5k` = $5,000"
                ),
                inline=False
            ).add_field(
                name="📈 Fixed Deposit Commands",
                value=(
                    "`!deposit_fd` / `!dfd <amount> [duration]` - Create FD (7-365 days)\n"
                    "`!withdraw_fd` / `!wfd [fd_number]` - Withdraw specific FD\n"
                    "`!fd_status` / `!fds` - Check detailed FD status\n"
                    "💡 Interactive buttons for easy FD management"
                ),
                inline=False
            ).add_field(
                name="📊 Interest Rates & Returns",
                value=(
                    "• **< 30 days:** 5% per day (FD)\n"
                    "• **30-59 days:** 7% per day (FD)\n"
                    "• **60+ days:** 10% per day (FD)\n"
                    "• **Bank:** 1% per day\n"
                    "• **Stocks:** Real market performance"
                ),
                inline=False
            ),
            
            # Page 2: Stock Trading & Automation
            discord.Embed(
                title="💰 GetAlife Bot Help - Stock Trading & Automation",
                description="Real-time stock trading with AI-powered automation",
                color=discord.Color.gold()
            ).add_field(
                name="📊 Manual Trading Commands",
                value=(
                    "`!stock <symbol>` - Get current stock price\n"
                    "`!invest` / `!inv <symbol> <amount>` - Invest in stocks\n"
                    "`!sell <symbol> <shares/$amount/all>` - Enhanced selling (shares, $amount, or all)\n"
                    "`!portfolio` / `!pf` - View detailed portfolio (zero stocks auto-removed)\n"
                    "`!sales_history` / `!sold` / `!sales` - View complete stock sales history\n"
                    "`!track_stock <symbol>` - Track stock in channel"
                ),
                inline=False
            ).add_field(
                name="🤖 Automated Trading",
                value=(
                    "`!auto_trading` / `!autotrade` - Access automation system\n"
                    "`!add_strategy` / `!addstrat <symbol> <budget> <type>` - Add AI strategy\n"
                    "`!toggle_trading` / `!toggletrade` - Enable/disable automation\n"
                    "`!set_risk` / `!setrisk <stop%> <profit%>` - Configure risk\n"
                    "**Types:** momentum, mean_reversion, breakout"
                ),
                inline=False
            ).add_field(
                name="📈 Advanced Trading Features",
                value=(
                    "**Tech Stocks:** AAPL, GOOGL, MSFT, TSLA, NVDA\n"
                    "**Finance:** JPM, BAC, WFC, GS\n"
                    "• Real-time market data & AI-powered strategies\n"
                    "• Advanced technical indicators (RSI, MACD, Bollinger)\n"
                    "• Dynamic risk management & position sizing"
                ),
                inline=False
            ),
            
            # Page 3: NFTs & Marketplace
            discord.Embed(
                title="💰 GetAlife Bot Help - NFTs & Marketplace",
                description="Collect, trade, and auction unique digital assets",
                color=discord.Color.purple()
            ).add_field(
                name="🖼️ NFT Collection Commands",
                value=(
                    "`!nft_collection` / `!nfts` / `!collection` - View your collection\n"
                    "`!nft_mint` / `!mint` - Mint random NFT ($1,000)\n"
                    "`!nft_marketplace` / `!marketplace` / `!market` - Browse marketplace\n"
                    "`!nft_sell <id> <price>` - List NFT for sale"
                ),
                inline=False
            ).add_field(
                name="💎 NFT Rarity System",
                value=(
                    "🔸 **Common** - 55.6% chance (Base: $100)\n"
                    "🔹 **Uncommon** - 27.8% chance (Base: $500)\n"
                    "💙 **Rare** - 11.1% chance (Base: $2,000)\n"
                    "💜 **Epic** - 4.4% chance (Base: $10,000)\n"
                    "🧡 **Legendary** - 1.7% chance (Base: $50,000)\n"
                    "💖 **Mythic** - 0.6% chance (Base: $250,000)"
                ),
                inline=False
            ).add_field(
                name="🏪 Marketplace Features",
                value=(
                    "• **4 Collections:** CryptoAnimals, DigitalArt, GameItems, VirtualReal\n"
                    "• **Global Trading** - Buy/sell with all users\n"
                    "• **Auction System** - Coming soon with timed bidding"
                ),
                inline=False
            ),
            
            # Page 4: Casino & Gambling
            discord.Embed(
                title="💰 GetAlife Bot Help - Casino & Gambling",
                description="Test your luck with various casino games",
                color=discord.Color.red()
            ).add_field(
                name="🎰 Casino Game Commands",
                value=(
                    "`!casino` / `!gambling` / `!games` - Access casino lobby\n"
                    "`!slots` / `!slot <bet>` - Slot machine (min $10)\n"
                    "`!dice` / `!diceroll <bet> <high/low>` - Dice prediction (min $5)\n"
                    "`!roulette` / `!roul <bet> <type>` - Roulette wheel (min $10)\n"
                    "`!gambling_stats` / `!gamblestats` / `!casinostats` - View casino statistics"
                ),
                inline=False
            ).add_field(
                name="🎲 Game Details & Payouts",
                value=(
                    "🎰 **Slots:** 7 symbols, up to 100x multiplier\n"
                    "🎲 **Dice:** High (7-12) or Low (2-6), 2x payout\n"
                    "🎯 **Roulette:** Red/Black/Odd/Even (2x), Numbers (36x)\n"
                    "🃏 **Blackjack:** Coming soon with dealer AI"
                ),
                inline=False
            ).add_field(
                name="📊 Statistics & Responsibility",
                value=(
                    "• **Track Performance** - Win rate, profit/loss, games played\n"
                    "• **Set Limits** - Start small and gamble responsibly\n"
                    "• **House Edge** - Games favor the house, play for fun!"
                ),
                inline=False
            ),
            
            # Page 5: Social & Advanced Features
            discord.Embed(
                title="💰 GetAlife Bot Help - Social & Advanced Features",
                description="Competition, analytics, and cutting-edge features",
                color=discord.Color.blurple()
            ).add_field(
                name="🏆 Social & Competition Commands",
                value=(
                    "`!achievements` / `!achieve` / `!badges` - View your achievements\n"
                    "`!my_achievements` / `!myach` / `!mybadges` - Detailed achievement progress\n"
                    "`!achievement_info <name>` / `!achinfo` - Get info about specific achievement\n"
                    "`!serverbank` / `!sb` / `!sbank` - View server bank balance & contributors\n"
                    "`!serverbank_deposit <amount>` / `!sbd` / `!sbdeposit` - Contribute to server bank"
                ),
                inline=False
            ).add_field(
                name="💎 Gems & Lootbox Shop",
                value=(
                    "`!gems` - Check your gem balance & history\n"
                    "`!daily_gems` / `!dgems` / `!claim_gems` - Claim daily gem bonus\n"
                    "`!shop` / `!store` / `!lootshop` - Browse interactive lootbox shop\n"
                    "`!open_box` / `!openbox` / `!box <type> [currency]` - Open lootboxes\n"
                    "`!claim_free_box` / `!freebox` / `!claimbox` - Claim free milestone boxes\n"
                    "`!check_lootboxes` / `!lootboxes` - View your lootbox stats\n"
                    "`!lootbox_info` / `!boxinfo` - View lootbox guide & rewards"
                ),
                inline=False
            ).add_field(
                name="🛒 Shop Features",
                value=(
                    "• **Interactive UI** - Navigate with buttons & modals\n"
                    "• **Bulk Purchasing** - Buy up to 50 boxes at once\n"
                    "• **Payment Options** - Use wallet money or gems\n"
                    "• **Statistics Tracking** - Monitor your purchase history\n"
                    "• **ROI Calculator** - See value propositions\n"
                    "• **Quick Actions** - Fast purchases & free box claims"
                ),
                inline=False
            ).add_field(
                name="🔄 Advanced Trading",
                value=(
                    "`!copy_trade <user>` - Copy another user's trading strategies\n"
                    "`!auto_trading` / `!autotrade` - Access automation system\n"
                    "`!set_risk <stop%> <profit%>` - Configure risk management"
                ),
                inline=False
            ).add_field(
                name="⚡ Advanced Features",
                value=(
                    "🔒 **Security System** - Anti-cheat & fraud detection\n"
                    "📱 **Slash Commands** - All commands as `/command`\n"
                    "🔄 **Interactive UI** - Buttons, modals, and live updates\n"
                    "🏆 **Achievement System** - Unlock achievements and earn rewards\n"
                    "🏦 **Server Banking** - Community funds with admin controls\n"
                    "⚡ **Performance Monitoring** - Real-time bot performance tracking\n"
                    "🗄️ **Smart Caching** - Faster responses with intelligent caching\n"
                    "🛡️ **Rate Limiting** - Advanced spam protection\n"
                    "📊 **Analytics** - Command usage and error tracking"
                ),
                inline=False
            )
        ]

        # Added Career System Help
        embeds.append(
            discord.Embed(
                title="💼 GetAlife Bot Help - Careers",
                description="Choose careers for special bonuses",
                color=discord.Color.blue()
            ).add_field(
                name="🔄 Career Commands",
                value=(
                    "`!choose_career <career>` / `!career` - Choose a career path\n"
                    "`!career_info` - View your current career benefits"
                ),
                inline=False
            ).add_field(
                name="👔 Career Options",
                value=(
                    "• **Trader:** Extra profit on stock sales\n"
                    "• **NFT Artist:** Improved NFT rarity\n"
                    "• **Banker:** Enhanced deposit interest rates\n"
                    "• **Gambler:** Higher casino limits"
                ),
                inline=False
            )
        )
        
        # Added Clan System Help
        embeds.append(
            discord.Embed(
                title="🛡️ GetAlife Bot Help - Clan System",
                description="Join forces with other players in powerful clans",
                color=discord.Color.dark_blue()
            ).add_field(
                name="🏰 Basic Clan Commands",
                value=(
                    "`!clan_create <name> [tag]` - Create a new clan\n"
                    "`!clan_info` - View your clan information\n"
                    "`!clan_invite <user>` - Invite someone to your clan\n"
                    "`!clan_leave` - Leave your current clan\n"
                    "`!clan_members` - View all clan members\n"
                    "`!clan_level` - View clan level and perks"
                ),
                inline=False
            ).add_field(
                name="💰 Clan Banking",
                value=(
                    "`!clan_deposit <amount>` - Deposit money to clan bank\n"
                    "`!clan_withdraw <amount>` - Withdraw from clan bank (officers+)\n"
                    "`!clan_log` - View clan audit log\n"
                    "• Track all deposits, withdrawals, and member changes"
                ),
                inline=False
            ).add_field(
                name="👥 Clan Management",
                value=(
                    "`!clan_kick <user>` - Kick a member (officers+)\n"
                    "`!clan_promote <user>` - Promote to officer (leader only)\n"
                    "`!clan_demote <user>` - Demote to member (leader only)\n"
                    "`!clan_toggle_public` - Toggle public visibility (leader only)"
                ),
                inline=False
            ).add_field(
                name="🌐 Public Features",
                value=(
                    "`!clan_list` - Browse all public clans\n"
                    "`!clan_leaderboard` - View clan rankings\n"
                    "• Contact clan leaders to request joining\n"
                    "• Clans ranked by total net worth"
                ),
                inline=False
            ).add_field(
                name="🎫 Clan Quests",
                value=(
                    "`!clan_quests` - View active daily/weekly quests\n"
                    "• Auto-generated missions for clan cooperation\n"
                    "• Earn clan XP, gems, and bank rewards\n"
                    "• Progress tracked automatically"
                ),
                inline=False
            ).add_field(
                name="🎁 Clan Rewards",
                value=(
                    "`!clan_rewards` - View active clan bonuses\n"
                    "• **1.2x Salary Bonus** - Extra salary for all members\n"
                    "• **+10% Gem Chance** - Better gem drop rates\n"
                    "• **Daily Lootbox** - Free good-tier boxes daily\n"
                    "• Earned through events and battles"
                ),
                inline=False
            ).add_field(
                name="💬 Clan Channels",
                value=(
                    "• **Private Chat** - Auto-created Discord channel\n"
                    "• **Event Notifications** - Quest/battle updates\n"
                    "• **Member Announcements** - Join/leave notifications\n"
                    "• **Level Up Celebrations** - Clan progression alerts"
                ),
                inline=False
            ).add_field(
                name="🏆 Clan Benefits",
                value=(
                    "• **Shared Bank** - Pool resources together\n"
                    "• **Group Quests** - Cooperative challenges\n"
                    "• **Level Perks** - Unlock bonuses as clan grows\n"
                    "• **Battle Rewards** - Compete against other clans\n"
                    "• **Private Communication** - Dedicated Discord channel"
                ),
                inline=False
            )
        )
        
        # Add command summary page for all users
        embeds.append(
            discord.Embed(
                title="💰 GetAlife Bot Help - Quick Command Reference",
                description="Essential commands with all their aliases",
                color=discord.Color.dark_gray()
            ).add_field(
                name="🚀 Most Used Commands",
                value=(
                    "`!balance` / `!bal` - Financial dashboard\n"
                    "`!salary` / `!sal` - Claim salary\n"
                    "`!invest` / `!inv AAPL 1000` - Invest in stocks\n"
                    "`!sell AAPL 50` / `!sell AAPL $500` / `!sell AAPL all` - Enhanced selling\n"
                    "`!sales_history` / `!sold` / `!sales` - View stock sales history\n"
                    "`!shop` / `!store` - Interactive lootbox shop\n"
                    "`!open_box bronze` - Open lootboxes\n"
                    "`!claim_free_box` - Claim free milestone boxes\n"
                    "`!check_lootboxes` - View your lootbox statistics\n"
                    "`!slots` / `!slot 100` - Play slot machine\n"
                    "`!nft_mint` / `!mint` - Mint random NFT\n"
                    "`!leaderboard` / `!ldb` - Global rankings\n"
                    "`!clan_create MyLegends LGND` - Create a clan\n"
                    "`!clan_info` - View your clan\n"
                    "`!clan_quests` - View clan missions\n"
                    "`!clan_list` - Browse public clans"
                ),
                inline=True
            ).add_field(
                name="💵 Money Formats",
                value=(
                    "`1000` = $1,000\n"
                    "`5k` = $5,000\n"
                    "`2.5m` = $2,500,000\n"
                    "`1b` = $1,000,000,000\n"
                    "`1t` = $1,000,000,000,000"
                ),
                inline=True
            ).add_field(
                name="⚡ Slash Commands",
                value=(
                    "✅ **All commands available as `/command`**\n"
                    "Examples: `/sell AAPL $500`, `/portfolio`, `/sales_history`\n"
                    "💡 Benefits: Auto-completion, better UI, ephemeral responses"
                ),
                inline=False
            ).add_field(
                name="🎆 Pro Tips",
                value=(
                    "• **Diversify Investments** - Stocks, FDs, NFTs\n"
                    "• **Maintain Streaks** - Claim salary within 24h\n"
                    "• **Use Automation** - Set up AI trading strategies\n"
                    "• **Gamble Responsibly** - Set limits and have fun\n"
                    "• **Collect Achievements** - Earn rewards for progress"
                ),
                inline=False
            )
        )
        
        # Admin Commands Page (only if admin)
        if self.is_admin:
            embeds.append(
                discord.Embed(
                    title="💰 GetAlife Bot Help - Admin Commands",
                    description="Administrative commands for bot management",
                    color=discord.Color.red()
                ).add_field(
                    name="🔧 User Management",
                    value=(
                        "`!give_money <user> <amount>` - Give money to user (wallet)\n"
                        "`!give_stock <user> <symbol> <amount>` - Give stock investment to user\n"
                        "`/give_money` - Slash version of give money\n"
                        "`/give_stock` - Slash version of give stock\n"
                        "`/stock_split <symbol> <ratio>` - Trigger a stock split\n"
                        "`/bot_performance` - View bot performance metrics\n"
                        "`/clear_cache` - Clear bot cache for optimization"
                    ),
                    inline=False
                ).add_field(
                    name="🏦 Server Bank Management",
                    value=(
                        "`!serverbank_withdraw <amount>` / `!sbw` / `!sbwithdraw` - Withdraw from server bank\n"
                        "`!serverbank_pay <user> <amount>` / `!sbp` / `!sbpay` - Pay user from server bank\n"
                        "`/serverbank_withdraw` - Slash version of server bank withdrawal\n"
                        "`/serverbank_pay` - Slash version of server bank payment"
                    ),
                    inline=False
                ).add_field(
                    name="⚠️ Admin Notes",
                    value=(
                        "• Admin commands are restricted to authorized users only\n"
                        "• Use with caution as they directly modify user data\n"
                        "• Both prefix and slash versions available\n"
                        "• Server bank withdrawals are ephemeral for privacy\n"
                        "• Stock splits affect all users holding that stock"
                    ),
                    inline=False
                )
            )
        
        embed = embeds[page]
        embed.set_footer(text=f"Page {page + 1}/{len(embeds)} • Use arrows to navigate")
        embed.timestamp = datetime.now(timezone.utc)
        return embed
    
    @ui.button(emoji='⬅️', style=discord.ButtonStyle.secondary, row=0)
    async def previous_page(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your help menu!", ephemeral=True)
            return
        
        if self.current_page > 0:
            self.current_page -= 1
            embed = self.get_embed(self.current_page)
            await interaction.response.edit_message(embed=embed, view=self)
        else:
            await interaction.response.send_message("You're already on the first page!", ephemeral=True)
    
    @ui.button(emoji='🏠', style=discord.ButtonStyle.primary, row=0)
    async def home_page(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your help menu!", ephemeral=True)
            return
        
        self.current_page = 0
        embed = self.get_embed(self.current_page)
        await interaction.response.edit_message(embed=embed, view=self)
    
    @ui.button(emoji='➡️', style=discord.ButtonStyle.secondary, row=0)
    async def next_page(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your help menu!", ephemeral=True)
            return
        
        if self.current_page < len(self.get_all_embeds()) - 1:
            self.current_page += 1
            embed = self.get_embed(self.current_page)
            await interaction.response.edit_message(embed=embed, view=self)
        else:
            await interaction.response.send_message("You're already on the last page!", ephemeral=True)
    
    @ui.button(label='Close', emoji='❌', style=discord.ButtonStyle.danger, row=1)
    async def close_help(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your help menu!", ephemeral=True)
            return
        
        embed = discord.Embed(
            title="Help Menu Closed",
            description="Thank you for using GetAlife Bot! Use `!help` anytime to reopen this menu.",
            color=discord.Color.gray()
        )
        await interaction.response.edit_message(embed=embed, view=None)

# Custom help command with pagination
@bot.command(name="help")
async def help_command(ctx):
    is_admin = str(ctx.author.id) in ADMIN_IDS
    view = HelpView(ctx.author.id, is_admin)
    embed = view.get_embed(0)
    await ctx.send(embed=embed, view=view)

TRACKED_STOCKS_FILE = os.path.join('data', 'tracked_stocks.json')

def load_tracked_stocks():
    if not os.path.exists(TRACKED_STOCKS_FILE):
        with open(TRACKED_STOCKS_FILE, 'w') as f:
            json.dump({}, f)
    with open(TRACKED_STOCKS_FILE, 'r') as f:
        return json.load(f)

def save_tracked_stocks(data):
    with open(TRACKED_STOCKS_FILE, 'w') as f:
        json.dump(data, f, indent=4)

@bot.tree.command(name="trackstock", description="Track or untrack stocks in this channel")
@app_commands.describe(
    action="Choose 'on' to track or 'off' to untrack",
    symbol="Stock symbol (e.g., AAPL, TSLA)"
)
async def trackstock_slash(interaction: discord.Interaction, action: str, symbol: str):
    """Enhanced stock tracking with on/off functionality"""
    symbol = symbol.upper()
    action = action.lower()
    
    if action not in ['on', 'off']:
        await interaction.response.send_message("❌ Action must be 'on' or 'off'", ephemeral=True)
        return
    
    tracked = load_tracked_stocks()
    channel_id = str(interaction.channel.id)
    
    if channel_id not in tracked:
        tracked[channel_id] = {
            'stocks': {},
            'message_id': None
        }
    
    if action == 'on':
        # Add stock to tracking
        if symbol in tracked[channel_id]['stocks']:
            await interaction.response.send_message(f"❌ Already tracking {symbol} in this channel.", ephemeral=True)
            return
        
        # Validate stock symbol
        url = f'https://finnhub.io/api/v1/quote?symbol={symbol}&token={FINNHUB_API_KEY}'
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as resp:
                if resp.status == 200:
                    result = await resp.json()
                    price = result.get('c')
                    if price:
                        tracked[channel_id]['stocks'][symbol] = {
                            'last_price': price,
                            'initial_price': price
                        }
                        save_tracked_stocks(tracked)
                        await interaction.response.send_message(f"✅ Started tracking {symbol} at ${price:.2f}", ephemeral=True)
                    else:
                        await interaction.response.send_message("❌ Invalid stock symbol.", ephemeral=True)
                else:
                    await interaction.response.send_message("❌ Error fetching stock data.", ephemeral=True)
    
    elif action == 'off':
        # Remove stock from tracking
        if symbol not in tracked[channel_id]['stocks']:
            await interaction.response.send_message(f"❌ Not tracking {symbol} in this channel.", ephemeral=True)
            return
        
        del tracked[channel_id]['stocks'][symbol]
        save_tracked_stocks(tracked)
        await interaction.response.send_message(f"✅ Stopped tracking {symbol}", ephemeral=True)

@tasks.loop(minutes=5)
async def stock_tracking_loop():
    """Update stock tracking message every 5 minutes"""
    tracked = load_tracked_stocks()
    
    for channel_id, channel_data in tracked.items():
        try:
            channel = bot.get_channel(int(channel_id))
            if not channel or not channel_data['stocks']:
                continue
            
            # Fetch current prices for all tracked stocks
            stock_updates = []
            async with aiohttp.ClientSession() as session:
                for symbol, stock_info in channel_data['stocks'].items():
                    url = f'https://finnhub.io/api/v1/quote?symbol={symbol}&token={FINNHUB_API_KEY}'
                    try:
                        async with session.get(url) as resp:
                            if resp.status == 200:
                                result = await resp.json()
                                current_price = result.get('c')
                                if current_price is not None:
                                    last_price = stock_info['last_price']
                                    initial_price = stock_info['initial_price']
                                    
                                    # Calculate changes
                                    price_change = current_price - last_price
                                    price_change_pct = (price_change / last_price) * 100 if last_price else 0
                                    
                                    # Overall change from initial tracking
                                    overall_change = current_price - initial_price
                                    overall_change_pct = (overall_change / initial_price) * 100 if initial_price else 0
                                    
                                    # Determine emoji based on change
                                    if price_change > 0:
                                        emoji = "📈"
                                    elif price_change < 0:
                                        emoji = "📉"
                                    else:
                                        emoji = "➡️"
                                    
                                    stock_updates.append({
                                        'symbol': symbol,
                                        'current_price': current_price,
                                        'price_change': price_change,
                                        'price_change_pct': price_change_pct,
                                        'overall_change': overall_change,
                                        'overall_change_pct': overall_change_pct,
                                        'emoji': emoji
                                    })
                                    
                                    # Update last price
                                    channel_data['stocks'][symbol]['last_price'] = current_price
                    except Exception as e:
                        continue
            
            if stock_updates:
                # Create or update the tracking message
                embed = discord.Embed(
                    title="📊 Real-Time Stock Tracking",
                    description=f"Updated every 5 minutes • Tracking {len(stock_updates)} stocks",
                    color=discord.Color.blue(),
                    timestamp=datetime.now(timezone.utc)
                )
                
                # Sort by symbol for consistent ordering
                stock_updates.sort(key=lambda x: x['symbol'])
                
                for stock in stock_updates:
                    embed.add_field(
                        name=f"{stock['emoji']} {stock['symbol']}",
                        value=(
                            f"**${stock['current_price']:.2f}**\n"
                            f"Last Update: {stock['price_change']:+.2f} ({stock['price_change_pct']:+.2f}%)\n"
                            f"Overall: {stock['overall_change']:+.2f} ({stock['overall_change_pct']:+.2f}%)"
                        ),
                        inline=True
                    )
                
                embed.set_footer(text="Use /trackstock on <symbol> to add stocks • /trackstock off <symbol> to remove")
                
                try:
                    # Try to edit existing message
                    message_id = channel_data.get('message_id')
                    if message_id:
                        try:
                            message = await channel.fetch_message(message_id)
                            await message.edit(embed=embed)
                        except (discord.NotFound, discord.HTTPException):
                            # Message not found, create new one
                            message = await channel.send(embed=embed)
                            channel_data['message_id'] = message.id
                    else:
                        # No message exists, create new one
                        message = await channel.send(embed=embed)
                        channel_data['message_id'] = message.id
                except Exception as e:
                    continue
            
        except Exception as e:
            continue
    
    save_tracked_stocks(tracked)

# ============ AUTOMATED TRADING SYSTEM ============

# Store price history for technical analysis
PRICE_HISTORY = {}  # {symbol: [prices...]} - last 50 prices for analysis

# Store strategy performance data
STRATEGY_PERFORMANCE = {}  # {user_id: {symbol: {strategy_type: performance_data}}}

# Store backtesting results
BACKTEST_RESULTS = {}  # {user_id: {strategy_id: backtest_data}}

# Advanced Technical Indicators
def calculate_rsi(prices, period=14):
    """Calculate RSI (Relative Strength Index)"""
    if len(prices) < period + 1:
        return None
    
    deltas = [prices[i] - prices[i-1] for i in range(1, len(prices))]
    gains = [d if d > 0 else 0 for d in deltas]
    losses = [-d if d < 0 else 0 for d in deltas]
    
    avg_gain = sum(gains[-period:]) / period
    avg_loss = sum(losses[-period:]) / period
    
    if avg_loss == 0:
        return 100
    
    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    return rsi

def calculate_macd(prices, fast_period=12, slow_period=26, signal_period=9):
    """Calculate MACD (Moving Average Convergence Divergence)"""
    if len(prices) < slow_period:
        return None, None, None
    
    # Calculate EMAs
    def ema(data, period):
        alpha = 2 / (period + 1)
        ema_values = [data[0]]
        for i in range(1, len(data)):
            ema_values.append(alpha * data[i] + (1 - alpha) * ema_values[-1])
        return ema_values
    
    fast_ema = ema(prices, fast_period)
    slow_ema = ema(prices, slow_period)
    
    # Calculate MACD line
    macd_line = [fast_ema[i] - slow_ema[i] for i in range(len(fast_ema))]
    
    # Calculate signal line
    signal_line = ema(macd_line, signal_period)
    
    # Calculate histogram
    histogram = [macd_line[i] - signal_line[i] for i in range(len(signal_line))]
    
    return macd_line[-1], signal_line[-1], histogram[-1]

def calculate_bollinger_bands(prices, period=20, std_dev=2):
    """Calculate Bollinger Bands"""
    if len(prices) < period:
        return None, None, None
    
    # Calculate moving average
    sma = sum(prices[-period:]) / period
    
    # Calculate standard deviation
    variance = sum([(price - sma) ** 2 for price in prices[-period:]]) / period
    std = variance ** 0.5
    
    upper_band = sma + (std_dev * std)
    lower_band = sma - (std_dev * std)
    
    return upper_band, sma, lower_band

def calculate_volatility(prices, period=20):
    """Calculate price volatility (standard deviation of returns)"""
    if len(prices) < period + 1:
        return None
    
    # Calculate returns
    returns = [(prices[i] - prices[i-1]) / prices[i-1] for i in range(1, len(prices))]
    
    # Calculate volatility
    recent_returns = returns[-period:]
    mean_return = sum(recent_returns) / len(recent_returns)
    variance = sum([(r - mean_return) ** 2 for r in recent_returns]) / len(recent_returns)
    volatility = variance ** 0.5
    
    return volatility

def calculate_position_size(account_balance, risk_per_trade=0.02, volatility=0.02, price=100):
    """Calculate optimal position size based on risk management"""
    # Risk amount = account balance * risk percentage
    risk_amount = account_balance * risk_per_trade
    
    # Position size = risk amount / (volatility * price)
    # This ensures we don't risk more than the specified percentage
    if volatility > 0:
        position_size = risk_amount / (volatility * price)
    else:
        position_size = risk_amount / (0.02 * price)  # Default 2% volatility
    
    # Ensure position size doesn't exceed available balance
    max_position_value = account_balance * 0.2  # Max 20% of account in single position
    max_shares = max_position_value / price
    
    return min(position_size, max_shares)

@tasks.loop(seconds=120)  # Run every 2 minutes for automated trading
async def automated_trading_loop():
    """Main automated trading execution loop"""
    try:
        # Get all users with enabled automated trading
        all_users = db.reference('users').get() or {}
        active_traders = {}
        
        for user_id, user_data in all_users.items():
            auto_trading = user_data.get('auto_trading', {})
            if auto_trading.get('enabled', False) and auto_trading.get('strategies', []):
                active_traders[user_id] = user_data
        
        if not active_traders:
            return  # No active automated traders
        
        # Process each active trader
        for user_id, user_data in active_traders.items():
            await process_user_auto_trading(user_id, user_data)
    
    except Exception as e:
        print(f"Error in automated trading loop: {e}")

async def process_user_auto_trading(user_id: str, user_data: dict):
    """Process automated trading for a single user"""
    try:
        auto_trading = user_data.get('auto_trading', {})
        strategies = auto_trading.get('strategies', [])
        
        if not strategies:
            return
        
        # Process each strategy
        for strategy in strategies:
            await execute_trading_strategy(user_id, user_data, strategy)
    
    except Exception as e:
        print(f"Error processing auto trading for user {user_id}: {e}")

async def execute_trading_strategy(user_id: str, user_data: dict, strategy: dict):
    """Execute a specific trading strategy"""
    try:
        symbol = strategy.get('symbol', '').upper()
        strategy_type = strategy.get('strategy', '')
        budget = strategy.get('budget', 0)
        
        if not symbol or not strategy_type or budget <= 0:
            return
        
        # Get current market data
        market_data = await fetch_market_data(symbol)
        if not market_data:
            return
        
        current_price = market_data.get('c')
        if not current_price:
            return
        
        # Update price history
        update_price_history(symbol, current_price)
        
        # Get user's current position in this stock
        current_position = user_data.get('stocks', {}).get(symbol, {'shares': 0, 'invested': 0})
        
        # Execute strategy-specific logic
        if strategy_type == 'momentum':
            action = await momentum_strategy(symbol, current_price, market_data)
        elif strategy_type == 'mean_reversion':
            action = await mean_reversion_strategy(symbol, current_price, market_data)
        elif strategy_type == 'breakout':
            action = await breakout_strategy(symbol, current_price, market_data)
        else:
            return
        
        # Execute the recommended action
        if action:
            await execute_trade_action(user_id, user_data, strategy, action, current_price, current_position)
    
    except Exception as e:
        print(f"Error executing strategy for {symbol}: {e}")

async def fetch_market_data(symbol: str) -> dict:
    """Fetch current market data for a symbol"""
    try:
        url = f'https://finnhub.io/api/v1/quote?symbol={symbol}&token={FINNHUB_API_KEY}'
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as resp:
                if resp.status == 200:
                    return await resp.json()
    except Exception as e:
        print(f"Error fetching market data for {symbol}: {e}")
    return {}

def update_price_history(symbol, price):
    """Update price history for technical analysis"""
    if symbol not in PRICE_HISTORY:
        PRICE_HISTORY[symbol] = []
    
    PRICE_HISTORY[symbol].append(price)
    
    # Keep only last 50 prices for analysis
    if len(PRICE_HISTORY[symbol]) > 50:
        PRICE_HISTORY[symbol] = PRICE_HISTORY[symbol][-50:]

def calculate_simple_moving_average(symbol: str, periods: int = 5) -> float:
    """Calculate simple moving average"""
    history = PRICE_HISTORY.get(symbol, [])
    if len(history) < periods:
        return 0
    return sum(history[-periods:]) / periods

def calculate_price_momentum(symbol: str, periods: int = 3) -> float:
    """Calculate price momentum (percentage change over periods)"""
    history = PRICE_HISTORY.get(symbol, [])
    if len(history) < periods + 1:
        return 0
    
    current_price = history[-1]
    past_price = history[-(periods + 1)]
    
    return ((current_price - past_price) / past_price) * 100 if past_price > 0 else 0

def calculate_rsi(symbol: str, periods: int = 14) -> float:
    """Calculate Relative Strength Index (RSI)"""
    history = PRICE_HISTORY.get(symbol, [])
    if len(history) < periods + 1:
        return 50.0  # Neutral RSI if not enough data
    
    # Calculate price changes
    changes = []
    for i in range(1, len(history)):
        changes.append(history[i] - history[i-1])
    
    # Separate gains and losses
    gains = [change if change > 0 else 0 for change in changes[-periods:]]
    losses = [-change if change < 0 else 0 for change in changes[-periods:]]
    
    # Calculate average gain and loss
    avg_gain = sum(gains) / periods if gains else 0
    avg_loss = sum(losses) / periods if losses else 0
    
    if avg_loss == 0:
        return 100.0  # Prevent division by zero
    
    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    
    return rsi

def calculate_macd(symbol: str, fast_period: int = 12, slow_period: int = 26, signal_period: int = 9) -> dict:
    """Calculate MACD (Moving Average Convergence Divergence)"""
    history = PRICE_HISTORY.get(symbol, [])
    if len(history) < slow_period:
        return {'macd': 0, 'signal': 0, 'histogram': 0}
    
    # Calculate EMAs
    def calculate_ema(prices, period):
        if len(prices) < period:
            return []
        
        multiplier = 2 / (period + 1)
        ema = [sum(prices[:period]) / period]  # First EMA is SMA
        
        for i in range(period, len(prices)):
            ema.append((prices[i] * multiplier) + (ema[-1] * (1 - multiplier)))
        
        return ema
    
    fast_ema = calculate_ema(history, fast_period)
    slow_ema = calculate_ema(history, slow_period)
    
    if not fast_ema or not slow_ema:
        return {'macd': 0, 'signal': 0, 'histogram': 0}
    
    # Calculate MACD line
    macd_line = []
    min_length = min(len(fast_ema), len(slow_ema))
    
    for i in range(min_length):
        macd_line.append(fast_ema[-(min_length-i)] - slow_ema[-(min_length-i)])
    
    # Calculate signal line (EMA of MACD)
    signal_line = calculate_ema(macd_line, signal_period)
    
    if not signal_line:
        return {'macd': macd_line[-1] if macd_line else 0, 'signal': 0, 'histogram': 0}
    
    # Calculate histogram
    histogram = macd_line[-1] - signal_line[-1]
    
    return {
        'macd': macd_line[-1] if macd_line else 0,
        'signal': signal_line[-1] if signal_line else 0,
        'histogram': histogram
    }

def calculate_bollinger_bands(symbol: str, periods: int = 20, std_dev: float = 2) -> dict:
    """Calculate Bollinger Bands"""
    history = PRICE_HISTORY.get(symbol, [])
    if len(history) < periods:
        return {'upper': 0, 'middle': 0, 'lower': 0, 'bandwidth': 0}
    
    # Calculate moving average (middle band)
    recent_prices = history[-periods:]
    middle_band = sum(recent_prices) / periods
    
    # Calculate standard deviation
    variance = sum((price - middle_band) ** 2 for price in recent_prices) / periods
    std_deviation = variance ** 0.5
    
    # Calculate upper and lower bands
    upper_band = middle_band + (std_deviation * std_dev)
    lower_band = middle_band - (std_deviation * std_dev)
    
    # Calculate bandwidth (normalized)
    bandwidth = (upper_band - lower_band) / middle_band if middle_band > 0 else 0
    
    return {
        'upper': upper_band,
        'middle': middle_band,
        'lower': lower_band,
        'bandwidth': bandwidth
    }

def calculate_volatility(symbol: str, periods: int = 20) -> float:
    """Calculate price volatility (standard deviation of returns)"""
    history = PRICE_HISTORY.get(symbol, [])
    if len(history) < periods + 1:
        return 0.0
    
    # Calculate returns
    returns = []
    for i in range(1, len(history[-periods:])):
        returns.append((history[i] - history[i-1]) / history[i-1])
    
    if not returns:
        return 0.0
    
    # Calculate standard deviation of returns
    mean_return = sum(returns) / len(returns)
    variance = sum((r - mean_return) ** 2 for r in returns) / len(returns)
    
    return variance ** 0.5

def detect_breakout(symbol: str, current_price: float) -> str:
    """Detect if price is breaking out of recent range"""
    history = PRICE_HISTORY.get(symbol, [])
    if len(history) < 10:
        return 'hold'
    
    # Calculate recent high and low (last 10 prices excluding current)
    recent_prices = history[-10:-1]
    recent_high = max(recent_prices)
    recent_low = min(recent_prices)
    
    # Calculate breakout threshold (2% above high or below low)
    breakout_threshold = 0.02
    
    if current_price > recent_high * (1 + breakout_threshold):
        return 'buy'  # Upward breakout
    elif current_price < recent_low * (1 - breakout_threshold):
        return 'sell'  # Downward breakout
    
    return 'hold'

async def momentum_strategy(symbol: str, current_price: float, market_data: dict) -> dict:
    """Enhanced momentum trading strategy using multiple technical indicators"""
    # Calculate basic momentum
    momentum = calculate_price_momentum(symbol, 3)
    
    # Get advanced technical indicators
    rsi = calculate_rsi(symbol)
    macd = calculate_macd(symbol)
    bollinger = calculate_bollinger_bands(symbol)
    volatility = calculate_volatility(symbol)
    sma_short = calculate_simple_moving_average(symbol, 10)
    sma_long = calculate_simple_moving_average(symbol, 20)
    
    # Initialize scoring system
    buy_signals = 0
    sell_signals = 0
    signal_strength = 0
    reasons = []
    
    # Momentum analysis
    if momentum > 2.0:
        buy_signals += 2
        signal_strength += momentum / 5.0
        reasons.append(f'Strong upward momentum: {momentum:.2f}%')
    elif momentum < -2.0:
        sell_signals += 2
        signal_strength += abs(momentum) / 5.0
        reasons.append(f'Strong downward momentum: {momentum:.2f}%')
    
    # RSI analysis
    if rsi > 0:
        if rsi < 30:  # Oversold
            buy_signals += 1
            signal_strength += 0.3
            reasons.append(f'RSI oversold: {rsi:.1f}')
        elif rsi > 70:  # Overbought
            sell_signals += 1
            signal_strength += 0.3
            reasons.append(f'RSI overbought: {rsi:.1f}')
    
    # MACD analysis
    if macd['histogram'] > 0.5:
        buy_signals += 1
        signal_strength += 0.2
        reasons.append('MACD bullish histogram')
    elif macd['histogram'] < -0.5:
        sell_signals += 1
        signal_strength += 0.2
        reasons.append('MACD bearish histogram')
    
    # Moving average crossover
    if sma_short > 0 and sma_long > 0:
        if sma_short > sma_long * 1.01:  # 1% above long MA
            buy_signals += 1
            signal_strength += 0.2
            reasons.append('Short MA above long MA')
        elif sma_short < sma_long * 0.99:  # 1% below long MA
            sell_signals += 1
            signal_strength += 0.2
            reasons.append('Short MA below long MA')
    
    # Bollinger Bands analysis
    if bollinger['lower'] > 0 and bollinger['upper'] > 0:
        if current_price < bollinger['lower']:
            buy_signals += 1
            signal_strength += 0.3
            reasons.append('Price below lower Bollinger Band')
        elif current_price > bollinger['upper']:
            sell_signals += 1
            signal_strength += 0.3
            reasons.append('Price above upper Bollinger Band')
    
    # Volatility filter - reduce signals in high volatility
    if volatility > 0.05:  # 5% volatility threshold
        signal_strength *= 0.7  # Reduce confidence in high volatility
        reasons.append(f'High volatility: {volatility:.3f}')
    
    # Decision making
    confidence = min(signal_strength, 1.0)
    
    if buy_signals > sell_signals and buy_signals >= 2:
        return {
            'action': 'buy',
            'reason': '; '.join(reasons),
            'confidence': confidence
        }
    elif sell_signals > buy_signals and sell_signals >= 2:
        return {
            'action': 'sell',
            'reason': '; '.join(reasons),
            'confidence': confidence
        }
    else:
        return {
            'action': 'hold',
            'reason': 'Mixed signals or insufficient confirmation',
            'confidence': confidence
        }

async def mean_reversion_strategy(symbol: str, current_price: float, market_data: dict) -> dict:
    """Enhanced mean reversion strategy using multiple technical indicators"""
    # Calculate multiple moving averages
    sma_10 = calculate_simple_moving_average(symbol, 10)
    sma_20 = calculate_simple_moving_average(symbol, 20)
    
    if sma_10 == 0 or sma_20 == 0:  # Not enough data
        return {'action': 'hold', 'reason': 'Insufficient data for SMA'}
    
    # Get advanced technical indicators
    rsi = calculate_rsi(symbol)
    bollinger = calculate_bollinger_bands(symbol)
    volatility = calculate_volatility(symbol)
    
    # Calculate deviations from moving averages
    deviation_10 = ((current_price - sma_10) / sma_10) * 100
    deviation_20 = ((current_price - sma_20) / sma_20) * 100
    
    # Initialize scoring system
    buy_signals = 0
    sell_signals = 0
    signal_strength = 0
    reasons = []
    
    # SMA deviation analysis
    if deviation_10 < -5:  # 5% below 10-day SMA
        buy_signals += 1
        signal_strength += abs(deviation_10) / 10.0
        reasons.append(f'Price {deviation_10:.2f}% below 10-day SMA')
    elif deviation_10 > 5:  # 5% above 10-day SMA
        sell_signals += 1
        signal_strength += abs(deviation_10) / 10.0
        reasons.append(f'Price {deviation_10:.2f}% above 10-day SMA')
    
    # Longer-term SMA deviation
    if deviation_20 < -7:  # 7% below 20-day SMA
        buy_signals += 1
        signal_strength += abs(deviation_20) / 15.0
        reasons.append(f'Price {deviation_20:.2f}% below 20-day SMA')
    elif deviation_20 > 7:  # 7% above 20-day SMA
        sell_signals += 1
        signal_strength += abs(deviation_20) / 15.0
        reasons.append(f'Price {deviation_20:.2f}% above 20-day SMA')
    
    # RSI mean reversion signals
    if rsi > 0:
        if rsi < 30:  # Oversold - good for mean reversion buy
            buy_signals += 2
            signal_strength += 0.4
            reasons.append(f'RSI oversold: {rsi:.1f}')
        elif rsi > 70:  # Overbought - good for mean reversion sell
            sell_signals += 2
            signal_strength += 0.4
            reasons.append(f'RSI overbought: {rsi:.1f}')
    
    # Bollinger Bands mean reversion
    if bollinger['lower'] > 0 and bollinger['upper'] > 0:
        bb_middle = (bollinger['upper'] + bollinger['lower']) / 2
        if current_price < bollinger['lower']:
            buy_signals += 2
            signal_strength += 0.3
            reasons.append('Price below lower Bollinger Band')
        elif current_price > bollinger['upper']:
            sell_signals += 2
            signal_strength += 0.3
            reasons.append('Price above upper Bollinger Band')
        elif abs(current_price - bb_middle) / bb_middle < 0.01:  # Near middle
            reasons.append('Price near Bollinger Band middle')
    
    # Volatility consideration - mean reversion works better in stable markets
    if volatility > 0.04:  # High volatility reduces mean reversion effectiveness
        signal_strength *= 0.6
        reasons.append(f'High volatility may reduce mean reversion: {volatility:.3f}')
    elif volatility < 0.02:  # Low volatility enhances mean reversion
        signal_strength *= 1.2
        reasons.append(f'Low volatility enhances mean reversion: {volatility:.3f}')
    
    # Decision making
    confidence = min(signal_strength, 1.0)
    
    if buy_signals > sell_signals and buy_signals >= 2:
        return {
            'action': 'buy',
            'reason': '; '.join(reasons),
            'confidence': confidence
        }
    elif sell_signals > buy_signals and sell_signals >= 2:
        return {
            'action': 'sell',
            'reason': '; '.join(reasons),
            'confidence': confidence
        }
    else:
        return {
            'action': 'hold',
            'reason': 'Insufficient mean reversion signals or price near average',
            'confidence': confidence
        }

async def breakout_strategy(symbol: str, current_price: float, market_data: dict) -> dict:
    """Enhanced breakout strategy using multiple technical indicators"""
    # Get basic breakout signal
    breakout_signal = detect_breakout(symbol, current_price)
    
    # Calculate advanced technical indicators
    rsi = calculate_rsi(symbol)
    bollinger = calculate_bollinger_bands(symbol)
    volatility = calculate_volatility(symbol)
    sma_10 = calculate_simple_moving_average(symbol, 10)
    sma_20 = calculate_simple_moving_average(symbol, 20)
    
    # Initialize scoring system
    buy_signals = 0
    sell_signals = 0
    signal_strength = 0
    reasons = []
    
    # Basic breakout analysis
    if breakout_signal == 'buy':
        buy_signals += 2
        signal_strength += 0.5
        reasons.append('Upward breakout detected')
    elif breakout_signal == 'sell':
        sell_signals += 2
        signal_strength += 0.5
        reasons.append('Downward breakout detected')
    
    # Bollinger Bands breakout confirmation
    if bollinger['lower'] > 0 and bollinger['upper'] > 0:
        if current_price > bollinger['upper']:
            buy_signals += 2
            signal_strength += 0.4
            reasons.append('Price broke above upper Bollinger Band')
        elif current_price < bollinger['lower']:
            sell_signals += 2
            signal_strength += 0.4
            reasons.append('Price broke below lower Bollinger Band')
    
    # Moving average breakout confirmation
    if sma_10 > 0 and sma_20 > 0:
        if current_price > sma_10 and sma_10 > sma_20:
            buy_signals += 1
            signal_strength += 0.2
            reasons.append('Price above 10-day SMA, upward trend')
        elif current_price < sma_10 and sma_10 < sma_20:
            sell_signals += 1
            signal_strength += 0.2
            reasons.append('Price below 10-day SMA, downward trend')
    
    # RSI momentum confirmation
    if rsi > 0:
        if rsi > 50 and breakout_signal == 'buy':  # RSI supports upward breakout
            buy_signals += 1
            signal_strength += 0.2
            reasons.append(f'RSI supports upward momentum: {rsi:.1f}')
        elif rsi < 50 and breakout_signal == 'sell':  # RSI supports downward breakout
            sell_signals += 1
            signal_strength += 0.2
            reasons.append(f'RSI supports downward momentum: {rsi:.1f}')
        elif rsi > 75:  # Extreme overbought might signal reversal
            if breakout_signal == 'buy':
                signal_strength *= 0.7
                reasons.append(f'RSI extremely overbought may limit upside: {rsi:.1f}')
        elif rsi < 25:  # Extreme oversold might signal reversal
            if breakout_signal == 'sell':
                signal_strength *= 0.7
                reasons.append(f'RSI extremely oversold may limit downside: {rsi:.1f}')
    
    # Volatility consideration - breakouts work better with increasing volatility
    if volatility > 0.03:  # High volatility enhances breakout effectiveness
        signal_strength *= 1.3
        reasons.append(f'High volatility supports breakout: {volatility:.3f}')
    elif volatility < 0.015:  # Low volatility reduces breakout effectiveness
        signal_strength *= 0.7
        reasons.append(f'Low volatility may limit breakout: {volatility:.3f}')
    
    # Volume consideration (if available in market_data)
    if market_data and 'volume' in market_data:
        try:
            volume = float(market_data['volume'])
            # Assuming normal volume is around 1M, adjust based on your data
            if volume > 1500000:  # High volume supports breakout
                signal_strength *= 1.2
                reasons.append(f'High volume supports breakout: {volume:,.0f}')
            elif volume < 500000:  # Low volume weakens breakout
                signal_strength *= 0.8
                reasons.append(f'Low volume may weaken breakout: {volume:,.0f}')
        except (ValueError, TypeError):
            pass
    
    # Decision making
    confidence = min(signal_strength, 1.0)
    
    if buy_signals > sell_signals and buy_signals >= 2:
        return {
            'action': 'buy',
            'reason': '; '.join(reasons),
            'confidence': confidence
        }
    elif sell_signals > buy_signals and sell_signals >= 2:
        return {
            'action': 'sell',
            'reason': '; '.join(reasons),
            'confidence': confidence
        }
    else:
        return {
            'action': 'hold',
            'reason': 'Insufficient breakout signals or conflicting indicators',
            'confidence': confidence
        }

async def execute_trade_action(user_id: str, user_data: dict, strategy: dict, action: dict, current_price: float, current_position: dict):
    """Execute the recommended trade action"""
    try:
        action_type = action.get('action')
        if action_type == 'hold':
            return
        
        symbol = strategy['symbol']
        strategy_budget = strategy['budget']
        confidence = action.get('confidence', 0.5)
        
        # Risk management checks
        auto_trading = user_data.get('auto_trading', {})
        stop_loss = auto_trading.get('stop_loss', 0.1)  # 10% default
        take_profit = auto_trading.get('take_profit', 0.2)  # 20% default
        
        # Check if we should exit existing position due to stop loss or take profit
        if current_position['shares'] > 0:
            avg_cost = current_position['invested'] / current_position['shares'] if current_position['shares'] > 0 else 0
            current_value = current_position['shares'] * current_price
            gain_loss_percent = ((current_value - current_position['invested']) / current_position['invested']) * 100 if current_position['invested'] > 0 else 0
            
            # Stop loss triggered
            if gain_loss_percent <= -stop_loss * 100:
                await execute_sell_order(user_id, user_data, symbol, current_position['shares'], current_price, 'Stop Loss')
                return
            
            # Take profit triggered
            if gain_loss_percent >= take_profit * 100:
                await execute_sell_order(user_id, user_data, symbol, current_position['shares'], current_price, 'Take Profit')
                return
        
        # Execute new trade based on strategy signal
        if action_type == 'buy':
            # Calculate position size based on confidence and available budget
            available_budget = min(strategy_budget, user_data.get('wallet', 0))
            position_size = available_budget * confidence * 0.5  # Use up to 50% of budget per trade
            
            if position_size >= 100:  # Minimum trade size
                await execute_buy_order(user_id, user_data, symbol, position_size, current_price, action.get('reason', ''))
        
        elif action_type == 'sell' and current_position['shares'] > 0:
            # Sell portion based on confidence
            sell_ratio = confidence * 0.5  # Sell up to 50% based on confidence
            shares_to_sell = current_position['shares'] * sell_ratio
            
            if shares_to_sell > 0:
                await execute_sell_order(user_id, user_data, symbol, shares_to_sell, current_price, action.get('reason', ''))
    
    except Exception as e:
        print(f"Error executing trade action: {e}")

async def execute_buy_order(user_id: str, user_data: dict, symbol: str, amount: float, price: float, reason: str):
    """Execute a buy order"""
    try:
        if user_data['wallet'] < amount:
            return  # Insufficient funds
        
        shares = amount / price
        
        # Update user data
        user_data['wallet'] -= amount
        
        if symbol not in user_data['stocks']:
            user_data['stocks'][symbol] = {'invested': 0.0, 'shares': 0.0}
        
        user_data['stocks'][symbol]['invested'] += amount
        user_data['stocks'][symbol]['shares'] += shares
        
        # Update analytics
        if 'analytics' not in user_data:
            user_data['analytics'] = {'total_spent': 0, 'trading_history': []}
        
        user_data['analytics']['total_spent'] += amount
        user_data['analytics']['trading_history'].append({
            'type': 'AUTO_BUY',
            'symbol': symbol,
            'amount': amount,
            'price': price,
            'shares': shares,
            'reason': reason,
            'timestamp': datetime.utcnow().isoformat()
        })
        
        # Keep only last 50 trades
        if len(user_data['analytics']['trading_history']) > 50:
            user_data['analytics']['trading_history'] = user_data['analytics']['trading_history'][-50:]
        
        # Save to database
        update_user_data(user_id, user_data)
        
        print(f"AUTO_BUY executed for user {user_id}: {shares:.4f} shares of {symbol} at ${price:.2f} (${amount:.2f}) - {reason}")
    
    except Exception as e:
        print(f"Error executing buy order: {e}")

async def execute_sell_order(user_id: str, user_data: dict, symbol: str, shares: float, price: float, reason: str):
    """Execute a sell order"""
    try:
        if symbol not in user_data['stocks'] or user_data['stocks'][symbol]['shares'] < shares:
            return  # Insufficient shares
        
        sale_value = shares * price
        stock_info = user_data['stocks'][symbol]
        
        # Calculate proportional investment to remove
        total_shares = stock_info['shares']
        proportion = shares / total_shares
        invested_part = stock_info['invested'] * proportion
        
        # Update user data
        user_data['wallet'] += sale_value
        stock_info['shares'] -= shares
        stock_info['invested'] -= invested_part
        
        # Remove stock if no shares left
        if stock_info['shares'] <= 0.0001:
            del user_data['stocks'][symbol]
        
        # Update analytics
        if 'analytics' not in user_data:
            user_data['analytics'] = {'total_earned': 0, 'trading_history': []}
        
        user_data['analytics']['total_earned'] += sale_value
        user_data['analytics']['trading_history'].append({
            'type': 'AUTO_SELL',
            'symbol': symbol,
            'amount': sale_value,
            'price': price,
            'shares': shares,
            'gain_loss': sale_value - invested_part,
            'reason': reason,
            'timestamp': datetime.utcnow().isoformat()
        })
        
        # Keep only last 50 trades
        if len(user_data['analytics']['trading_history']) > 50:
            user_data['analytics']['trading_history'] = user_data['analytics']['trading_history'][-50:]
        
        # Save to database
        update_user_data(user_id, user_data)
        
        gain_loss = sale_value - invested_part
        print(f"AUTO_SELL executed for user {user_id}: {shares:.4f} shares of {symbol} at ${price:.2f} (${sale_value:.2f}, P&L: ${gain_loss:+.2f}) - {reason}")
    
    except Exception as e:
        print(f"Error executing sell order: {e}")



@bot.tree.command(name="hello", description="Say hello with a slash command!")
async def hello(interaction: discord.Interaction):
    await interaction.response.send_message(f"Hello, {interaction.user.mention}!")

DATA_DIR = 'data'
DATA_FILE = os.path.join(DATA_DIR, 'users_data.json')
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)
if not os.path.exists(DATA_FILE):
    with open(DATA_FILE, 'w') as f:
        json.dump({}, f)

def get_user_data(user_id):
    user_ref = db.reference(f'users/{user_id}')
    user_data = user_ref.get()

    # Enhanced user data structure with new features
    default_data = {
        "wallet": 0,
        "bank": 0,
        "fds": [],  # List of FD dicts: {amount, start, duration, rate, matured}
        "last_salary_time": None,
        "stocks": {},
        "bank_interest_timestamp": None,
        "streak": 0,
        # New features
        "nfts": {},  # {nft_id: {name, rarity, value, description, owner_time}}
        "gems": 0,  # Gem currency for special purchases and rewards
        "achievements": {},  # User achievements and progress
        "last_gem_claim": None,  # Timestamp for daily gem claims
        "auto_trading": {
            "enabled": False,
            "strategies": [],
            "budget": 0,
            "stop_loss": 0.1,
            "take_profit": 0.2
        },
        "gambling": {
            "total_won": 0,
            "total_lost": 0,
            "games_played": 0,
            "last_daily_spin": None,
            "vip_status": False,
            "biggest_win": 0
        },
        "security": {
            "ip_hash": None,
            "suspicious_activity": 0,
            "last_login": None,
            "failed_attempts": 0
        },
        "analytics": {
            "total_earned": 0,
            "total_spent": 0,
            "best_investment": 0,
            "worst_investment": 0,
            "trading_history": []
        },
        "social": {
            "guild_contributions": 0,
            "serverbank_contributions": 0,
            "copy_trades": []
        }
    }

    if not user_data:
        user_data = default_data
    else:
        # Migrate old FD fields if present
        if "fd" in user_data and user_data["fd"] > 0:
            fd_obj = {
                "amount": user_data["fd"],
                "start": user_data.get("fd_timestamp", datetime.utcnow().isoformat()),
                "duration": 7,  # default 7 days
                "rate": 0.05,   # default 5% per day
                "matured": False
            }
            user_data.setdefault("fds", []).append(fd_obj)
            user_data["fd"] = 0
            user_data["fd_timestamp"] = None
        for key, value in default_data.items():
            if key not in user_data:
                user_data[key] = value

    user_ref.set(user_data)
    return user_data

def update_user_data(user_id, user_data):
    ref = db.reference(f'users/{user_id}')
    ref.set(user_data)

def load_data():
    return db.reference('users').get() or {}

def save_data(data):
    db.reference('users').set(data)

# ==================== CLAN SYSTEM INITIALIZATION ====================

# Initialize clan system
clan_system = None
if setup_clan_system:
    try:
        clan_system = setup_clan_system(bot, get_user_data, update_user_data, db)
        print("✅ Clan system initialized successfully")
    except Exception as e:
        print(f"❌ Failed to initialize clan system: {e}")
        clan_system = None
else:
    print("❌ Clan system not available - skipping initialization")

# Initialize stock news system
if setup_stock_news_commands:
    try:
        setup_stock_news_commands(bot)
        print("✅ Stock news system initialized successfully")
    except Exception as e:
        print(f"❌ Failed to initialize stock news system: {e}")

# Initialize enhanced games system
if setup_enhanced_games:
    try:
        setup_enhanced_games(bot, get_user_data, update_user_data)
        print("✅ Enhanced games system initialized successfully")
    except Exception as e:
        print(f"❌ Failed to initialize enhanced games system: {e}")

# Initialize premium economy
if setup_premium_economy:
    try:
        # Make sure os is available for premium economy
        import os
        setup_premium_economy(bot, get_user_data, update_user_data, db)
        print("✅ Premium economy system initialized successfully")
    except Exception as e:
        print(f"❌ Failed to initialize premium economy system: {e}")

# Initialize advanced trading
if setup_advanced_trading:
    try:
        setup_advanced_trading(bot, get_user_data, update_user_data, db, FINNHUB_API_KEY)
        print("✅ Advanced trading system initialized successfully")
    except Exception as e:
        print(f"❌ Failed to initialize advanced trading system: {e}")

# Initialize community features
if setup_community_features:
    try:
        # Create a simple stock price function
        async def get_stock_price(symbol):
            try:
                url = f'https://finnhub.io/api/v1/quote?symbol={symbol}&token={FINNHUB_API_KEY}'
                async with aiohttp.ClientSession() as session:
                    async with session.get(url) as resp:
                        if resp.status == 200:
                            result = await resp.json()
                            return result.get('c', 0)
                return 0
            except:
                return 0
        
        setup_community_features(bot, get_user_data, update_user_data, db, get_stock_price)
        print("✅ Community features system initialized successfully")
    except Exception as e:
        print(f"❌ Failed to initialize community features system: {e}")

# Initialize NFT system
if setup_nft_system:
    try:
        setup_nft_system(bot, get_user_data, update_user_data, db)
        print("✅ NFT system initialized successfully")
    except Exception as e:
        print(f"❌ Failed to initialize NFT system: {e}")

# Initialize individual clan features
if setup_clan_achievements:
    try:
        setup_clan_achievements(bot, get_user_data, update_user_data, db)
        print("✅ Clan achievements initialized successfully")
    except Exception as e:
        print(f"❌ Failed to initialize clan achievements: {e}")

if setup_clan_channels:
    try:
        setup_clan_channels(bot, get_user_data, update_user_data, db)
        print("✅ Clan channels initialized successfully")
    except Exception as e:
        print(f"❌ Failed to initialize clan channels: {e}")

if setup_clan_events:
    try:
        setup_clan_events(bot, get_user_data, update_user_data, db)
        print("✅ Clan events initialized successfully")
    except Exception as e:
        print(f"❌ Failed to initialize clan events: {e}")

if setup_clan_quests:
    try:
        setup_clan_quests(bot, get_user_data, update_user_data, db)
        print("✅ Clan quests initialized successfully")
    except Exception as e:
        print(f"❌ Failed to initialize clan quests: {e}")

if setup_clan_rewards:
    try:
        setup_clan_rewards(bot, get_user_data, update_user_data, db)
        print("✅ Clan rewards initialized successfully")
    except Exception as e:
        print(f"❌ Failed to initialize clan rewards: {e}")

if setup_clan_upgrades:
    try:
        setup_clan_upgrades(bot, get_user_data, update_user_data, db)
        print("✅ Clan upgrades initialized successfully")
    except Exception as e:
        print(f"❌ Failed to initialize clan upgrades: {e}")

# ==================== JOBS/CAREERS SYSTEM ====================

CAREERS_DATA = {
    "trader": {
        "name": "📈 Stock Trader",
        "description": "Master of the financial markets",
        "emoji": "📈",
        "benefits": {
            "stock_profit_multiplier": 1.15,  # 15% bonus on stock profits
            "trading_fee_reduction": 0.5,    # 50% reduced trading fees
            "daily_bonus": 100               # Extra $100 daily salary
        },
        "requirements": {
            "min_net_worth": 10000,
            "min_trades": 5
        },
        "color": discord.Color.green()
    },
    "nft_artist": {
        "name": "🎨 NFT Artist",
        "description": "Creator of digital masterpieces",
        "emoji": "🎨",
        "benefits": {
            "nft_rarity_boost": 0.2,          # 20% better rarity chances
            "mint_cost_reduction": 0.3,       # 30% cheaper minting
            "daily_bonus": 75                 # Extra $75 daily salary
        },
        "requirements": {
            "min_nfts_owned": 3,
            "min_gems": 100
        },
        "color": discord.Color.purple()
    },
    "banker": {
        "name": "🏦 Banker",
        "description": "Financial services expert",
        "emoji": "🏦",
        "benefits": {
            "bank_interest_multiplier": 1.5,  # 50% better bank interest
            "fd_interest_boost": 0.02,        # +2% FD interest
            "daily_bonus": 150                # Extra $150 daily salary
        },
        "requirements": {
            "min_bank_balance": 5000,
            "min_fds": 2
        },
        "color": discord.Color.blue()
    },
    "gambler": {
        "name": "🎲 Professional Gambler",
        "description": "High-stakes risk taker",
        "emoji": "🎲",
        "benefits": {
            "casino_limit_multiplier": 2.0,   # 2x betting limits
            "lucky_bonus_chance": 0.1,        # 10% chance for lucky streaks
            "daily_bonus": 50                 # Extra $50 daily salary
        },
        "requirements": {
            "min_games_played": 20,
            "min_gambling_profit": 1000
        },
        "color": discord.Color.red()
    }
}

def check_career_requirements(user_data, career):
    """Check if user meets requirements for a career"""
    if career not in CAREERS_DATA:
        return False, "Invalid career"
    
    requirements = CAREERS_DATA[career]["requirements"]
    
    # Calculate user stats
    wallet = user_data.get('wallet', 0)
    bank = user_data.get('bank', 0)
    fd_value = sum(fd.get('amount', 0) for fd in user_data.get('fds', []) if not fd.get('isWithdrawn', False))
    stock_value = sum(stock.get('invested', 0) for stock in user_data.get('stocks', {}).values())
    nft_value = sum(nft.get('value', 0) for nft in user_data.get('nfts', {}).values())
    net_worth = wallet + bank + fd_value + stock_value + nft_value
    
    nfts_owned = len(user_data.get('nfts', {}))
    gems = user_data.get('gems', 0)
    trades_count = len(user_data.get('analytics', {}).get('trading_history', []))
    fds_count = len([fd for fd in user_data.get('fds', []) if not fd.get('isWithdrawn', False)])
    gambling_stats = user_data.get('gambling', {})
    games_played = gambling_stats.get('games_played', 0)
    gambling_profit = gambling_stats.get('total_won', 0) - gambling_stats.get('total_lost', 0)
    
    # Check each requirement
    for req, value in requirements.items():
        if req == "min_net_worth" and net_worth < value:
            return False, f"Need ${value:,} net worth (you have ${net_worth:,.2f})"
        elif req == "min_trades" and trades_count < value:
            return False, f"Need {value} completed trades (you have {trades_count})"
        elif req == "min_nfts_owned" and nfts_owned < value:
            return False, f"Need {value} NFTs owned (you have {nfts_owned})"
        elif req == "min_gems" and gems < value:
            return False, f"Need {value} gems (you have {gems})"
        elif req == "min_bank_balance" and bank < value:
            return False, f"Need ${value:,} in bank (you have ${bank:,.2f})"
        elif req == "min_fds" and fds_count < value:
            return False, f"Need {value} active FDs (you have {fds_count})"
        elif req == "min_games_played" and games_played < value:
            return False, f"Need {value} casino games played (you have {games_played})"
        elif req == "min_gambling_profit" and gambling_profit < value:
            return False, f"Need ${value:,} gambling profit (you have ${gambling_profit:,.2f})"
    
    return True, "Requirements met"

def apply_career_benefits(user_data, action_type, base_value):
    """Apply career benefits to various actions"""
    career = user_data.get('career')
    if not career or career not in CAREERS_DATA:
        return base_value
    
    benefits = CAREERS_DATA[career]["benefits"]
    
    if action_type == "stock_profit" and "stock_profit_multiplier" in benefits:
        return base_value * benefits["stock_profit_multiplier"]
    elif action_type == "bank_interest" and "bank_interest_multiplier" in benefits:
        return base_value * benefits["bank_interest_multiplier"]
    elif action_type == "casino_limit" and "casino_limit_multiplier" in benefits:
        return base_value * benefits["casino_limit_multiplier"]
    elif action_type == "daily_salary" and "daily_bonus" in benefits:
        return base_value + benefits["daily_bonus"]
    
    return base_value

@bot.tree.command(name="choose_career", description="Choose a career path for special bonuses")
@app_commands.describe(career="Choose from: trader, nft_artist, banker, gambler")
@app_commands.choices(career=[
    app_commands.Choice(name="📈 Stock Trader", value="trader"),
    app_commands.Choice(name="🎨 NFT Artist", value="nft_artist"),
    app_commands.Choice(name="🏦 Banker", value="banker"),
    app_commands.Choice(name="🎲 Professional Gambler", value="gambler")
])
async def choose_career_slash(interaction: discord.Interaction, career: str):
    """Choose a career path for bonuses"""
    try:
        user_data = get_user_data(interaction.user.id)
        
        # Check if user already has this career
        current_career = user_data.get('career')
        if current_career == career:
            await interaction.response.send_message(f"You already have the {CAREERS_DATA[career]['name']} career!", ephemeral=True)
            return
        
        # Check requirements
        meets_req, message = check_career_requirements(user_data, career)
        if not meets_req:
            await interaction.response.send_message(f"❌ Cannot choose {CAREERS_DATA[career]['name']}:\n{message}", ephemeral=True)
            return
        
        # Career change cost (if switching)
        change_cost = 5000 if current_career else 0
        if change_cost > 0:
            if user_data['wallet'] < change_cost:
                await interaction.response.send_message(f"❌ Career change costs ${change_cost:,}! You have ${user_data['wallet']:,.2f}", ephemeral=True)
                return
            user_data['wallet'] -= change_cost
        
        # Set new career
        user_data['career'] = career
        user_data['career_start_date'] = datetime.utcnow().isoformat()
        update_user_data(interaction.user.id, user_data)
        
        career_info = CAREERS_DATA[career]
        embed = discord.Embed(
            title=f"🎉 Career Selected: {career_info['name']}",
            description=career_info['description'],
            color=career_info['color']
        )
        
        benefits_text = []
        for benefit, value in career_info['benefits'].items():
            if 'multiplier' in benefit:
                benefits_text.append(f"• {benefit.replace('_', ' ').title()}: {value:.0%}")
            elif 'bonus' in benefit:
                benefits_text.append(f"• Daily Bonus: +${value}")
            elif 'reduction' in benefit:
                benefits_text.append(f"• {benefit.replace('_', ' ').title()}: {value:.0%} off")
            elif 'boost' in benefit:
                benefits_text.append(f"• {benefit.replace('_', ' ').title()}: +{value:.1%}")
            elif 'chance' in benefit:
                benefits_text.append(f"• {benefit.replace('_', ' ').title()}: {value:.0%}")
        
        embed.add_field(
            name="🎁 Career Benefits",
            value="\n".join(benefits_text),
            inline=False
        )
        
        if change_cost > 0:
            embed.add_field(
                name="💸 Career Change",
                value=f"Paid ${change_cost:,} career change fee",
                inline=False
            )
        
        embed.set_footer(text="Use /career_info to view your career details anytime")
        
        await interaction.response.send_message(embed=embed)
        
    except Exception as e:
        await interaction.response.send_message("❌ Error selecting career!", ephemeral=True)
        print(f"Career selection error: {e}")

@bot.command(aliases=['career', 'setcareer'])
async def choose_career(ctx, career: str = None):
    """Prefix command to choose a career"""
    if not career:
        await ctx.send("❌ Please specify a career: trader, nft_artist, banker, gambler")
        return
    
    career = career.lower()
    if career not in CAREERS_DATA:
        await ctx.send(f"❌ Invalid career! Choose from: {', '.join(CAREERS_DATA.keys())}")
        return
    
    try:
        user_data = get_user_data(ctx.author.id)
        
        # Check if user already has this career
        current_career = user_data.get('career')
        if current_career == career:
            await ctx.send(f"You already have the {CAREERS_DATA[career]['name']} career!")
            return
        
        # Check requirements
        meets_req, message = check_career_requirements(user_data, career)
        if not meets_req:
            await ctx.send(f"❌ Cannot choose {CAREERS_DATA[career]['name']}:\n{message}")
            return
        
        # Career change cost (if switching)
        change_cost = 5000 if current_career else 0
        if change_cost > 0:
            if user_data['wallet'] < change_cost:
                await ctx.send(f"❌ Career change costs ${change_cost:,}! You have ${user_data['wallet']:,.2f}")
                return
            user_data['wallet'] -= change_cost
        
        # Set new career
        user_data['career'] = career
        user_data['career_start_date'] = datetime.utcnow().isoformat()
        update_user_data(ctx.author.id, user_data)
        
        career_info = CAREERS_DATA[career]
        embed = discord.Embed(
            title=f"🎉 Career Selected: {career_info['name']}",
            description=career_info['description'],
            color=career_info['color']
        )
        
        benefits_text = []
        for benefit, value in career_info['benefits'].items():
            if 'multiplier' in benefit:
                benefits_text.append(f"• {benefit.replace('_', ' ').title()}: {value:.0%}")
            elif 'bonus' in benefit:
                benefits_text.append(f"• Daily Bonus: +${value}")
            elif 'reduction' in benefit:
                benefits_text.append(f"• {benefit.replace('_', ' ').title()}: {value:.0%} off")
            elif 'boost' in benefit:
                benefits_text.append(f"• {benefit.replace('_', ' ').title()}: +{value:.1%}")
            elif 'chance' in benefit:
                benefits_text.append(f"• {benefit.replace('_', ' ').title()}: {value:.0%}")
        
        embed.add_field(
            name="🎁 Career Benefits",
            value="\n".join(benefits_text),
            inline=False
        )
        
        if change_cost > 0:
            embed.add_field(
                name="💸 Career Change",
                value=f"Paid ${change_cost:,} career change fee",
                inline=False
            )
        
        embed.set_footer(text="Use !career_info to view your career details anytime")
        
        await ctx.send(embed=embed)
        
    except Exception as e:
        await ctx.send("❌ Error selecting career!")
        print(f"Career selection error: {e}")

@bot.tree.command(name="career_info", description="View your current career and its benefits")
async def career_info_slash(interaction: discord.Interaction):
    """View current career information"""
    try:
        user_data = get_user_data(interaction.user.id)
        career = user_data.get('career')
        
        if not career:
            embed = discord.Embed(
                title="💼 No Career Selected",
                description="You haven't chosen a career yet! Use `/choose_career` to select one.",
                color=discord.Color.gray()
            )
            
            # Show available careers
            career_list = []
            for career_key, career_data in CAREERS_DATA.items():
                meets_req, _ = check_career_requirements(user_data, career_key)
                status = "✅" if meets_req else "❌"
                career_list.append(f"{status} {career_data['emoji']} {career_data['name']}")
            
            embed.add_field(
                name="🏢 Available Careers",
                value="\n".join(career_list),
                inline=False
            )
            
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return
        
        career_info = CAREERS_DATA[career]
        start_date = user_data.get('career_start_date')
        
        embed = discord.Embed(
            title=f"{career_info['emoji']} Your Career: {career_info['name']}",
            description=career_info['description'],
            color=career_info['color']
        )
        
        # Career benefits
        benefits_text = []
        for benefit, value in career_info['benefits'].items():
            if 'multiplier' in benefit:
                benefits_text.append(f"• {benefit.replace('_', ' ').title()}: {value:.0%}")
            elif 'bonus' in benefit:
                benefits_text.append(f"• Daily Bonus: +${value}")
            elif 'reduction' in benefit:
                benefits_text.append(f"• {benefit.replace('_', ' ').title()}: {value:.0%} off")
            elif 'boost' in benefit:
                benefits_text.append(f"• {benefit.replace('_', ' ').title()}: +{value:.1%}")
            elif 'chance' in benefit:
                benefits_text.append(f"• {benefit.replace('_', ' ').title()}: {value:.0%}")
        
        embed.add_field(
            name="🎁 Active Benefits",
            value="\n".join(benefits_text),
            inline=False
        )
        
        if start_date:
            try:
                start_dt = datetime.fromisoformat(start_date)
                days_active = (datetime.utcnow() - start_dt).days
                embed.add_field(
                    name="📅 Career Stats",
                    value=f"Days Active: {days_active}\nCareer Change Fee: $5,000",
                    inline=True
                )
            except:
                pass
        
        embed.set_footer(text="Use /choose_career to switch careers (costs $5,000)")
        
        await interaction.response.send_message(embed=embed, ephemeral=True)
        
    except Exception as e:
        await interaction.response.send_message("❌ Error loading career info!", ephemeral=True)
        print(f"Career info error: {e}")

@bot.command(aliases=['careerinfo', 'mycareer'])
async def career_info(ctx):
    """Prefix command to view career information"""
    try:
        user_data = get_user_data(ctx.author.id)
        career = user_data.get('career')
        
        if not career:
            embed = discord.Embed(
                title="💼 No Career Selected",
                description="You haven't chosen a career yet! Use `!choose_career` to select one.",
                color=discord.Color.gray()
            )
            
            # Show available careers
            career_list = []
            for career_key, career_data in CAREERS_DATA.items():
                meets_req, _ = check_career_requirements(user_data, career_key)
                status = "✅" if meets_req else "❌"
                career_list.append(f"{status} {career_data['emoji']} {career_data['name']}")
            
            embed.add_field(
                name="🏢 Available Careers",
                value="\n".join(career_list),
                inline=False
            )
            
            await ctx.send(embed=embed)
            return
        
        career_info = CAREERS_DATA[career]
        start_date = user_data.get('career_start_date')
        
        embed = discord.Embed(
            title=f"{career_info['emoji']} Your Career: {career_info['name']}",
            description=career_info['description'],
            color=career_info['color']
        )
        
        # Career benefits
        benefits_text = []
        for benefit, value in career_info['benefits'].items():
            if 'multiplier' in benefit:
                benefits_text.append(f"• {benefit.replace('_', ' ').title()}: {value:.0%}")
            elif 'bonus' in benefit:
                benefits_text.append(f"• Daily Bonus: +${value}")
            elif 'reduction' in benefit:
                benefits_text.append(f"• {benefit.replace('_', ' ').title()}: {value:.0%} off")
            elif 'boost' in benefit:
                benefits_text.append(f"• {benefit.replace('_', ' ').title()}: +{value:.1%}")
            elif 'chance' in benefit:
                benefits_text.append(f"• {benefit.replace('_', ' ').title()}: {value:.0%}")
        
        embed.add_field(
            name="🎁 Active Benefits",
            value="\n".join(benefits_text),
            inline=False
        )
        
        if start_date:
            try:
                start_dt = datetime.fromisoformat(start_date)
                days_active = (datetime.utcnow() - start_dt).days
                embed.add_field(
                    name="📅 Career Stats",
                    value=f"Days Active: {days_active}\nCareer Change Fee: $5,000",
                    inline=True
                )
            except:
                pass
        
        embed.set_footer(text="Use !choose_career to switch careers (costs $5,000)")
        
        await ctx.send(embed=embed)
        
    except Exception as e:
        await ctx.send("❌ Error loading career info!")
        print(f"Career info error: {e}")

@bot.command(aliases=['sal'])
async def salary(ctx):
    user_id = ctx.author.id
    data = get_user_data(user_id)
    now = datetime.utcnow()

    if data['last_salary_time']:
        try:
            last_time = datetime.fromisoformat(data['last_salary_time'])
            # Ensure both datetimes are timezone-naive
            if last_time.tzinfo is not None:
                last_time = last_time.astimezone(timezone.utc).replace(tzinfo=None)
            if now - last_time < timedelta(hours=12):
                remaining = timedelta(hours=12) - (now - last_time)
                await ctx.send(f"You already claimed your salary. Try again in {remaining}.")
                return
            if now - last_time <= timedelta(hours=24):
                data['streak'] += 1
            else:
                data['streak'] = 0  # Reset to 0 (broken streak)
        except (ValueError, TypeError):
            # If parsing fails, reset streak
            data['streak'] = 0
    else:
        data['streak'] = 0  # First time claiming starts at 0

    base_salary = 1000
    bonus = data['streak'] * 50
    total = base_salary + bonus
    data['wallet'] += total
    data['last_salary_time'] = now.isoformat()
    update_user_data(user_id, data)
    await ctx.send(f"You received ${total} (${base_salary} + ${bonus} streak bonus). Streak: {data['streak']} streak(s).")


# Discord v2 UI Components
class BalanceView(ui.View):
    def __init__(self, user_id):
        super().__init__(timeout=300)  # 5 minute timeout
        self.user_id = user_id

    # First row - Banking actions
    @ui.button(label='💵 Quick Deposit', style=discord.ButtonStyle.green, emoji='🏦', row=0)
    async def quick_deposit(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your balance panel!", ephemeral=True)
            return
        await interaction.response.send_modal(QuickDepositModal())

    @ui.button(label='💸 Quick Withdraw', style=discord.ButtonStyle.red, emoji='💰', row=0)
    async def quick_withdraw(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your balance panel!", ephemeral=True)
            return
        await interaction.response.send_modal(QuickWithdrawModal())

    # Second row - Investment and FD actions
    @ui.button(label='📊 Portfolio', style=discord.ButtonStyle.blurple, emoji='📈', row=1)
    async def view_portfolio(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your balance panel!", ephemeral=True)
            return
        
        data = get_user_data(interaction.user.id)
        if not data["stocks"]:
            await interaction.response.send_message("You don't own any stocks yet! Use `/invest` to get started.", ephemeral=True)
            return
        
        # Create and show portfolio embed
        embed, view = await create_portfolio_embed_and_view(interaction.user.id)
        await interaction.response.send_message(embed=embed, view=view, ephemeral=True)

    @ui.button(label='📈 View FDs', style=discord.ButtonStyle.secondary, emoji='💰', row=1)
    async def view_fds(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your balance panel!", ephemeral=True)
            return
        # Show detailed FD status (same as !fds command)
        embed = await create_fd_status_embed(interaction.user.id)
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @ui.button(label='🔄 Refresh Balance', style=discord.ButtonStyle.gray, emoji='♻️', row=1)
    async def refresh_balance(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your balance panel!", ephemeral=True)
            return
        embed, view = create_balance_embed_and_view(interaction.user.id)
        await interaction.response.edit_message(embed=embed, view=view)

# Leaderboard Navigation View
class LeaderboardView(ui.View):
    def __init__(self, is_global=True, guild=None):
        super().__init__(timeout=300)
        self.is_global = is_global
        self.guild = guild

    @ui.button(label='🌐 Global Leaderboard', style=discord.ButtonStyle.blurple, emoji='🌍', row=0)
    async def switch_to_global(self, interaction: discord.Interaction, button: ui.Button):
        if self.is_global:
            await interaction.response.send_message("You're already viewing the global leaderboard!", ephemeral=True)
            return
        await interaction.response.defer()
        await send_global_leaderboard(interaction=interaction, show_buttons=True)

    @ui.button(label='🏛️ Server Leaderboard', style=discord.ButtonStyle.green, emoji='🏠', row=0)
    async def switch_to_server(self, interaction: discord.Interaction, button: ui.Button):
        if not self.is_global:
            await interaction.response.send_message("You're already viewing the server leaderboard!", ephemeral=True)
            return
        await interaction.response.defer()
        await send_server_filtered_leaderboard(
            guild=interaction.guild,
            send=interaction.followup.send,
            show_buttons=True
        )

    @ui.button(label='🔄 Refresh', style=discord.ButtonStyle.gray, emoji='♻️', row=0)
    async def refresh_leaderboard(self, interaction: discord.Interaction, button: ui.Button):
        await interaction.response.defer()
        if self.is_global:
            await send_global_leaderboard(interaction=interaction, show_buttons=True)
        else:
            await send_server_filtered_leaderboard(
                guild=interaction.guild,
                send=interaction.followup.send,
                show_buttons=True
            )

# --- Helper for FD status embed (fixes missing function) ---
async def create_fd_status_embed(user_id):
    data = get_user_data(user_id)
    fds = data.get("fds", [])
    active_fds = [fd for fd in fds if not fd.get("isWithdrawn", False)]
    embed = discord.Embed(
        title="📈 Your Fixed Deposits",
        description=f"You have **{len(active_fds)}** active Fixed Deposits",
        color=discord.Color.blue() if active_fds else discord.Color.orange()
    )
    if not active_fds:
        embed.add_field(
            name="🚀 Get Started",
            value="Use `!deposit_fd <amount> [duration]` or `!dfd <amount> [duration]` to create your first FD!",
            inline=False
        )
        return embed
    now = datetime.utcnow()
    for i, fd in enumerate(active_fds):
        amount = fd.get("amount", 0)
        duration = fd.get("duration", 7)
        rate = fd.get("interestRate", 0.05)
        mature_str = fd.get("matureTime")
        try:
            mature_time = datetime.fromisoformat(mature_str)
            # Ensure both datetimes are timezone-naive
            if mature_time.tzinfo is not None:
                mature_time = mature_time.astimezone(timezone.utc).replace(tzinfo=None)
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
        except Exception:
            embed.add_field(
                name=f"FD #{i+1} (Legacy)",
                value=f"⚠️ **Amount:** ${amount:,.2f}\n**Status:** Legacy FD - details unavailable",
                inline=True
            )
        return embed

class StockInvestmentView(ui.View):
    def __init__(self, user_id):
        super().__init__(timeout=300)
        self.user_id = user_id

    @ui.button(label='🔄 Refresh Investments', style=discord.ButtonStyle.gray, emoji='♻️', row=0)
    async def refresh_investments(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your investment panel!", ephemeral=True)
            return
        embed, view = await create_portfolio_embed_and_view(interaction.user.id)
        await interaction.response.edit_message(embed=embed, view=view)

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
        data = get_user_data(interaction.user.id)
        if not data.get('stocks'):
            await interaction.response.send_message("You don't own any stocks to sell!", ephemeral=True)
            return
        await interaction.response.send_modal(QuickSellModal())

    @ui.button(label='🔍 Stock Lookup', style=discord.ButtonStyle.blurple, emoji='📉', row=0)
    async def stock_lookup(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your investment panel!", ephemeral=True)
            return
        await interaction.response.send_modal(StockLookupModal())

class QuickDepositModal(ui.Modal, title='Quick Bank Deposit'):
    amount = ui.TextInput(label='Amount to Deposit', placeholder='Enter amount (e.g., 1000, 5k, 2.5m)', max_length=20)

    async def on_submit(self, interaction: discord.Interaction):
        try:
            deposit_amount = parse_amount(self.amount.value)
            if deposit_amount <= 0:
                await interaction.response.send_message("Amount must be positive!", ephemeral=True)
                return
            
            data = get_user_data(interaction.user.id)
            if data['wallet'] < deposit_amount:
                await interaction.response.send_message(f"Insufficient wallet balance! You have ${data['wallet']:,.2f}", ephemeral=True)
                return
            
            data['wallet'] -= deposit_amount
            data['bank'] += deposit_amount
            update_user_data(interaction.user.id, data)
            
            await interaction.response.send_message(
                f"✅ Successfully deposited ${deposit_amount:,.2f} to your bank!\n"
                f"💵 Wallet: ${data['wallet']:,.2f} | 🏦 Bank: ${data['bank']:,.2f}", 
                ephemeral=True
            )
        except ValueError:
            await interaction.response.send_message("Please enter a valid amount! Use numbers or k/m/b/t suffixes (e.g., 5k, 2.5m)", ephemeral=True)

class QuickWithdrawModal(ui.Modal, title='Quick Bank Withdrawal'):
    amount = ui.TextInput(label='Amount to Withdraw', placeholder='Enter amount (e.g., 500, 2k, 1.5m)', max_length=20)

    async def on_submit(self, interaction: discord.Interaction):
        try:
            withdraw_amount = parse_amount(self.amount.value)
            if withdraw_amount <= 0:
                await interaction.response.send_message("Amount must be positive!", ephemeral=True)
                return
            
            data = get_user_data(interaction.user.id)
            if data['bank'] < withdraw_amount:
                await interaction.response.send_message(f"Insufficient bank balance! You have ${data['bank']:,.2f}", ephemeral=True)
                return
            
            data['bank'] -= withdraw_amount
            data['wallet'] += withdraw_amount
            update_user_data(interaction.user.id, data)
            
            await interaction.response.send_message(
                f"✅ Successfully withdrew ${withdraw_amount:,.2f} from your bank!\n"
                f"💵 Wallet: ${data['wallet']:,.2f} | 🏦 Bank: ${data['bank']:,.2f}", 
                ephemeral=True
            )
        except ValueError:
            await interaction.response.send_message("Please enter a valid amount! Use numbers or k/m/b/t suffixes (e.g., 5k, 2.5m)", ephemeral=True)

def create_balance_embed_and_view(user_id):
    data = get_user_data(user_id)
    wallet = data.get("wallet", 0.0)
    bank = data.get("bank", 0.0)
    fds = data.get("fds", [])
    nfts = data.get("nfts", {})
    analytics = data.get("analytics", {})
    gambling = data.get("gambling", {})

    # Calculate total FD value
    total_fd_value = 0
    active_fds = 0
    matured_fds = 0
    now = datetime.utcnow()
    
    for fd in fds:
        if not fd.get("isWithdrawn", False):
            active_fds += 1
            amount = fd.get("amount", 0)
            total_fd_value += amount
            
            mature_str = fd.get("matureTime")
            if mature_str:
                try:
                    mature_time = datetime.fromisoformat(mature_str)
                    # Ensure both datetimes are timezone-naive
                    if mature_time.tzinfo is not None:
                        mature_time = mature_time.astimezone(timezone.utc).replace(tzinfo=None)
                    if now >= mature_time:
                        matured_fds += 1
                except:
                    pass

    # Calculate total stock investment
    total_stock_investment = 0
    stock_count = 0
    if data.get('stocks'):
        for symbol, info in data['stocks'].items():
            total_stock_investment += info.get('invested', 0)
            stock_count += 1

    # Calculate NFT value
    total_nft_value = sum(nft.get('value', 0) for nft in nfts.values())
    nft_count = len(nfts)
    
    # Calculate gems
    gems = data.get('gems', 0)

    # Calculate net worth
    net_worth = wallet + bank + total_fd_value + total_stock_investment + total_nft_value

    # Determine user tier based on net worth
    if net_worth >= 1000000:
        tier = "💎 Diamond Elite"
        tier_color = 0x00ffff
    elif net_worth >= 500000:
        tier = "🏆 Platinum Mogul"
        tier_color = 0xe5e4e2
    elif net_worth >= 100000:
        tier = "🥇 Gold Investor"
        tier_color = 0xffd700
    elif net_worth >= 50000:
        tier = "🥈 Silver Trader"
        tier_color = 0xc0c0c0
    elif net_worth >= 10000:
        tier = "🥉 Bronze Saver"
        tier_color = 0xcd7f32
    else:
        tier = "🌱 Aspiring Entrepreneur"
        tier_color = 0x90ee90

    embed = discord.Embed(
        title="🏦 Elite Financial Dashboard",
        description=f"**{tier}** • Net Worth: **${net_worth:,.2f}**",
        color=tier_color
    )
    
    # Add progress bar for next tier
    progress = get_progress_bar(net_worth)
    embed.add_field(
        name="📊 Progress to Next Tier",
        value=progress,
        inline=False
    )
    
    embed.add_field(
        name="💵 Liquid Assets",
        value=f"```fix\n💰 Wallet: ${wallet:,.2f}\n🏦 Bank:   ${bank:,.2f}```",
        inline=True
    )
    
    embed.add_field(
        name="📈 Investments",
        value=f"```yaml\n📊 Stocks: {stock_count} (${total_stock_investment:,.2f})\n💎 FDs:    {active_fds} (${total_fd_value:,.2f})```",
        inline=True
    )
    
    embed.add_field(
        name="🎨 Collectibles \u0026 Gaming",
        value=f"```css\n🖼️ NFTs:     {nft_count} (${total_nft_value:,.2f})\n💎 Gems:     {gems:,}\n🎰 Won:      ${gambling.get('total_won', 0):,.2f}\n🎯 Played:   {gambling.get('games_played', 0)} games```",
        inline=True
    )
    
    # Performance metrics
    total_earned = analytics.get('total_earned', 0)
    total_spent = analytics.get('total_spent', 0)
    profit_loss = total_earned - total_spent
    
    embed.add_field(
        name="📈 Performance Analytics",
        value=f"```diff\n{'+ ' if profit_loss >= 0 else '- '}Total P&L: ${abs(profit_loss):,.2f}\n+ Earned:   ${total_earned:,.2f}\n- Spent:    ${total_spent:,.2f}```",
        inline=False
    )
    
    embed.set_footer(
        text=f"🔄 Last updated: {datetime.utcnow().strftime('%H:%M UTC')} • Use buttons for quick actions",
        icon_url="https://cdn.discordapp.com/emojis/741690906059415654.png"
    )
    embed.timestamp = datetime.utcnow()
    
    view = EnhancedBalanceView(user_id)
    return embed, view

def get_progress_bar(net_worth):
    """Generate progress bar for tier advancement"""
    tiers = [0, 10000, 50000, 100000, 500000, 1000000]
    current_tier = 0
    
    for i, threshold in enumerate(tiers):
        if net_worth >= threshold:
            current_tier = i
    
    if current_tier >= len(tiers) - 1:
        return "🏆 **MAX TIER ACHIEVED!** 🏆"
    
    current_threshold = tiers[current_tier]
    next_threshold = tiers[current_tier + 1]
    progress = (net_worth - current_threshold) / (next_threshold - current_threshold)
    
    filled = int(progress * 20)
    bar = "█" * filled + "░" * (20 - filled)
    percentage = progress * 100
    
    return f"{bar} {percentage:.1f}% (${net_worth - current_threshold:,.0f}/${next_threshold - current_threshold:,.0f})"

# Enhanced Balance View with new features
class EnhancedBalanceView(ui.View):
    def __init__(self, user_id):
        super().__init__(timeout=300)
        self.user_id = user_id

    @ui.button(label='💵 Quick Deposit', style=discord.ButtonStyle.green, emoji='🏦', row=0)
    async def quick_deposit(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("🚫 This is not your balance panel!", ephemeral=True)
            return
        await interaction.response.send_modal(QuickDepositModal())

    @ui.button(label='💸 Quick Withdraw', style=discord.ButtonStyle.red, emoji='💰', row=0)
    async def quick_withdraw(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("🚫 This is not your balance panel!", ephemeral=True)
            return
        await interaction.response.send_modal(QuickWithdrawModal())

    @ui.button(label='📊 Portfolio', style=discord.ButtonStyle.blurple, emoji='📈', row=0)
    async def view_portfolio(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("🚫 This is not your balance panel!", ephemeral=True)
            return
        
        data = get_user_data(interaction.user.id)
        if not data["stocks"]:
            await interaction.response.send_message("📈 You don't own any stocks yet! Use `/invest` to get started.", ephemeral=True)
            return
        
        embed, view = await create_portfolio_embed_and_view(interaction.user.id)
        await interaction.response.send_message(embed=embed, view=view, ephemeral=True)

    @ui.button(label='🎨 NFTs', style=discord.ButtonStyle.secondary, emoji='🖼️', row=1)
    async def view_nfts(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("🚫 This is not your balance panel!", ephemeral=True)
            return
        await show_nft_collection(interaction, self.user_id)

    @ui.button(label='🎰 Casino', style=discord.ButtonStyle.danger, emoji='🎲', row=1)
    async def casino_games(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("🚫 This is not your balance panel!", ephemeral=True)
            return
        await show_casino_menu(interaction, self.user_id)

    @ui.button(label='🤖 Auto Trade', style=discord.ButtonStyle.secondary, emoji='⚡', row=1)
    async def auto_trading(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("🚫 This is not your balance panel!", ephemeral=True)
            return
        await show_auto_trading_menu(interaction, self.user_id)

    @ui.button(label='🔄 Refresh', style=discord.ButtonStyle.gray, emoji='♻️', row=2)
    async def refresh_balance(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("🚫 This is not your balance panel!", ephemeral=True)
            return
        embed, view = create_balance_embed_and_view(interaction.user.id)
        await interaction.response.edit_message(embed=embed, view=view)

# ============ NFT SYSTEM ============

NFT_RARITIES = {
    "Common": {"color": 0x808080, "emoji": "🔸", "base_value": 100},
    "Uncommon": {"color": 0x00ff00, "emoji": "🔹", "base_value": 500},
    "Rare": {"color": 0x0080ff, "emoji": "💙", "base_value": 2000},
    "Epic": {"color": 0x8000ff, "emoji": "💜", "base_value": 10000},
    "Legendary": {"color": 0xffa500, "emoji": "🧡", "base_value": 50000},
    "Mythic": {"color": 0xff0080, "emoji": "💖", "base_value": 250000}
}

NFT_COLLECTIONS = {
    "CryptoAnimals": ["Lion", "Tiger", "Dragon", "Phoenix", "Unicorn"],
    "DigitalArt": ["Abstract", "Portrait", "Landscape", "Sculpture", "Mosaic"],
    "GameItems": ["Sword", "Shield", "Armor", "Potion", "Gem"],
    "VirtualReal": ["House", "Car", "Yacht", "Island", "Castle"]
}

async def generate_nft():
    """Generate a random NFT with rarity-based probability"""
    rarities = list(NFT_RARITIES.keys())
    weights = [100, 50, 20, 8, 3, 1]  # Rarity weights
    rarity = random.choices(rarities, weights=weights)[0]
    
    collection = random.choice(list(NFT_COLLECTIONS.keys()))
    name = random.choice(NFT_COLLECTIONS[collection])
    
    base_value = NFT_RARITIES[rarity]["base_value"]
    value = base_value + random.randint(-base_value//4, base_value//2)
    
    nft_id = hashlib.md5(f"{collection}{name}{rarity}{time.time()}".encode()).hexdigest()[:12]
    
    return {
        "id": nft_id,
        "name": f"{collection} {name}",
        "rarity": rarity,
        "value": value,
        "collection": collection,
        "minted_time": datetime.now(timezone.utc).isoformat(),
        "description": f"A {rarity.lower()} {name.lower()} from the {collection} collection"
    }

async def show_nft_collection(interaction, user_id):
    """Display user's NFT collection"""
    data = get_user_data(user_id)
    nfts = data.get("nfts", {})
    
    if not nfts:
        embed = discord.Embed(
            title="🖼️ Your NFT Collection",
            description="Your collection is empty! Use the buttons below to get started.",
            color=discord.Color.orange()
        )
        view = NFTCollectionView(user_id, [])
        await interaction.response.send_message(embed=embed, view=view, ephemeral=True)
        return
    
    nft_list = list(nfts.values())
    total_value = sum(nft["value"] for nft in nft_list)
    
    embed = discord.Embed(
        title="🖼️ Your Elite NFT Collection",
        description=f"**{len(nft_list)} NFTs** • Total Value: **${total_value:,.2f}**",
        color=discord.Color.gold()
    )
    
    # Group NFTs by rarity
    rarity_counts = {}
    for nft in nft_list:
        rarity = nft["rarity"]
        rarity_counts[rarity] = rarity_counts.get(rarity, 0) + 1
    
    rarity_display = []
    for rarity, count in sorted(rarity_counts.items(), key=lambda x: list(NFT_RARITIES.keys()).index(x[0])):
        emoji = NFT_RARITIES[rarity]["emoji"]
        rarity_display.append(f"{emoji} {rarity}: {count}")
    
    embed.add_field(
        name="📊 Collection Breakdown",
        value="\n".join(rarity_display),
        inline=True
    )
    
    # Show top 3 most valuable NFTs
    top_nfts = sorted(nft_list, key=lambda x: x["value"], reverse=True)[:3]
    top_display = []
    for i, nft in enumerate(top_nfts, 1):
        emoji = NFT_RARITIES[nft["rarity"]]["emoji"]
        top_display.append(f"{i}. {emoji} {nft['name']} - ${nft['value']:,.2f}")
    
    embed.add_field(
        name="🏆 Top Valued NFTs",
        value="\n".join(top_display),
        inline=True
    )
    
    view = NFTCollectionView(user_id, nft_list)
    await interaction.response.send_message(embed=embed, view=view, ephemeral=True)

class NFTCollectionView(ui.View):
    def __init__(self, user_id, nfts):
        super().__init__(timeout=300)
        self.user_id = user_id
        self.nfts = nfts
    
    @ui.button(label='🎲 Mint Random NFT', style=discord.ButtonStyle.green, emoji='✨')
    async def mint_nft(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("🚫 This is not your collection!", ephemeral=True)
            return
        
        cost = 1000  # Cost to mint an NFT
        data = get_user_data(self.user_id)
        
        if data["wallet"] < cost:
            await interaction.response.send_message(f"💸 You need ${cost:,.2f} to mint an NFT!", ephemeral=True)
            return
        
        # Generate NFT
        nft = await generate_nft()
        
        # Deduct cost and add NFT
        data["wallet"] -= cost
        data["nfts"][nft["id"]] = nft
        update_user_data(self.user_id, data)
        
        rarity_info = NFT_RARITIES[nft["rarity"]]
        
        embed = discord.Embed(
            title="✨ NFT Minted Successfully!",
            description=f"You minted a **{nft['rarity']}** NFT!",
            color=rarity_info["color"]
        )
        
        embed.add_field(
            name=f"{rarity_info['emoji']} {nft['name']}",
            value=f"**Rarity:** {nft['rarity']}\n**Value:** ${nft['value']:,.2f}\n**Collection:** {nft['collection']}",
            inline=False
        )
        
        embed.set_footer(text=f"NFT ID: {nft['id']} • Remaining balance: ${data['wallet']:,.2f}")
        
        await interaction.response.send_message(embed=embed, ephemeral=True)
    
    @ui.button(label='🏪 NFT Marketplace', style=discord.ButtonStyle.blurple, emoji='🛒')
    async def marketplace(self, interaction: discord.Interaction, button: ui.Button):
        await show_nft_marketplace(interaction, self.user_id)

# ============ CASINO/GAMBLING SYSTEM ============

async def show_casino_menu(interaction, user_id):
    """Display casino menu with various games"""
    data = get_user_data(user_id)
    gambling_stats = data.get("gambling", {})
    
    embed = discord.Embed(
        title="🎰 Elite Casino & Gaming Lounge",
        description="Test your luck and win big! 🍀",
        color=discord.Color.red()
    )
    
    embed.add_field(
        name="🎯 Your Stats",
        value=f"```yaml\nGames Played: {gambling_stats.get('games_played', 0)}\nTotal Won: ${gambling_stats.get('total_won', 0):,.2f}\nTotal Lost: ${gambling_stats.get('total_lost', 0):,.2f}\nNet P&L: ${gambling_stats.get('total_won', 0) - gambling_stats.get('total_lost', 0):,.2f}```",
        inline=False
    )
    
    embed.add_field(
        name="🎲 Available Games",
        value="🎰 **Slot Machine** - Classic 3-reel slots\n🃏 **Blackjack** - Beat the dealer to 21\n🎯 **Roulette** - Bet on numbers or colors\n🎲 **Dice Roll** - Double or nothing\n🐎 **Horse Racing** - Bet on virtual races",
        inline=False
    )
    
    view = CasinoView(user_id)
    await interaction.response.send_message(embed=embed, view=view, ephemeral=True)

class CasinoView(ui.View):
    def __init__(self, user_id):
        super().__init__(timeout=300)
        self.user_id = user_id
    
    @ui.button(label='🎰 Slots', style=discord.ButtonStyle.danger, emoji='🎰')
    async def slot_machine(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("🚫 This is not your casino!", ephemeral=True)
            return
        await interaction.response.send_modal(SlotMachineModal())
    
    @ui.button(label='🃏 Blackjack', style=discord.ButtonStyle.secondary, emoji='♠️')
    async def blackjack(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("🚫 This is not your casino!", ephemeral=True)
            return
        await start_blackjack_game(interaction, self.user_id)
    
    @ui.button(label='🎯 Roulette', style=discord.ButtonStyle.primary, emoji='🔴')
    async def roulette(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("🚫 This is not your casino!", ephemeral=True)
            return
        await interaction.response.send_modal(RouletteModal())
    
    @ui.button(label='🎲 Dice Roll', style=discord.ButtonStyle.success, emoji='⚡')
    async def dice_roll(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("🚫 This is not your casino!", ephemeral=True)
            return
        await interaction.response.send_modal(DiceRollModal())

class SlotMachineModal(ui.Modal, title='🎰 Slot Machine'):
    bet_amount = ui.TextInput(label='Bet Amount', placeholder='Enter bet (min: $10)', max_length=20)
    
    async def on_submit(self, interaction: discord.Interaction):
        try:
            bet = parse_amount(self.bet_amount.value)
            if bet < 10:
                await interaction.response.send_message("🎰 Minimum bet is $10!", ephemeral=True)
                return
            
            data = get_user_data(interaction.user.id)
            if data["wallet"] < bet:
                await interaction.response.send_message(f"💸 Insufficient funds! You have ${data['wallet']:,.2f}", ephemeral=True)
                return
            
            # Slot machine logic
            symbols = ["🍒", "🍋", "🍊", "🍇", "🔔", "💎", "7️⃣"]
            weights = [30, 25, 20, 15, 7, 2, 1]  # Rarity weights
            
            reel1 = random.choices(symbols, weights=weights)[0]
            reel2 = random.choices(symbols, weights=weights)[0]
            reel3 = random.choices(symbols, weights=weights)[0]
            
            # Calculate winnings
            if reel1 == reel2 == reel3:
                if reel1 == "💎":
                    multiplier = 100  # Jackpot!
                elif reel1 == "7️⃣":
                    multiplier = 50
                elif reel1 == "🔔":
                    multiplier = 20
                else:
                    multiplier = 10
            elif reel1 == reel2 or reel2 == reel3 or reel1 == reel3:
                multiplier = 2  # Two matching
            else:
                multiplier = 0  # No match
            
            winnings = bet * multiplier
            profit = winnings - bet
            
            # Update data
            data["wallet"] -= bet
            data["wallet"] += winnings
            
            gambling_stats = data.setdefault("gambling", {})
            gambling_stats["games_played"] = gambling_stats.get("games_played", 0) + 1
            
            if profit > 0:
                gambling_stats["total_won"] = gambling_stats.get("total_won", 0) + profit
            else:
                gambling_stats["total_lost"] = gambling_stats.get("total_lost", 0) + bet
            
            update_user_data(interaction.user.id, data)
            
            # Create result embed
            if multiplier > 0:
                color = discord.Color.green() if multiplier >= 10 else discord.Color.gold()
                title = "🎉 WINNER!" if multiplier >= 10 else "✨ You Win!"
            else:
                color = discord.Color.red()
                title = "💸 Better Luck Next Time!"
            
            embed = discord.Embed(title=title, color=color)
            embed.add_field(
                name="🎰 Slot Result",
                value=f"```\n{reel1} | {reel2} | {reel3}\n```",
                inline=False
            )
            
            if multiplier > 0:
                embed.add_field(
                    name="💰 Winnings",
                    value=f"**Bet:** ${bet:,.2f}\n**Multiplier:** {multiplier}x\n**Won:** ${winnings:,.2f}\n**Profit:** +${profit:,.2f}",
                    inline=True
                )
            else:
                embed.add_field(
                    name="💸 Lost",
                    value=f"**Bet:** ${bet:,.2f}\n**Lost:** ${bet:,.2f}",
                    inline=True
                )
            
            embed.set_footer(text=f"New balance: ${data['wallet']:,.2f}")
            
            await interaction.response.send_message(embed=embed, ephemeral=True)
            
        except ValueError:
            await interaction.response.send_message("❌ Please enter a valid bet amount!", ephemeral=True)

# ============ AUTOMATED TRADING SYSTEM ============

async def show_auto_trading_menu(interaction, user_id):
    """Display automated trading menu"""
    data = get_user_data(user_id)
    auto_trading = data.get("auto_trading", {})
    
    embed = discord.Embed(
        title="🤖 Automated Trading System",
        description="Set up AI-powered trading strategies",
        color=discord.Color.blue()
    )
    
    status = "🟢 Active" if auto_trading.get("enabled", False) else "🔴 Inactive"
    
    embed.add_field(
        name="⚡ System Status",
        value=f"**Status:** {status}\n**Budget:** ${auto_trading.get('budget', 0):,.2f}\n**Strategies:** {len(auto_trading.get('strategies', []))}",
        inline=True
    )
    
    embed.add_field(
        name="📊 Risk Management",
        value=f"**Stop Loss:** {auto_trading.get('stop_loss', 0.1)*100:.1f}%\n**Take Profit:** {auto_trading.get('take_profit', 0.2)*100:.1f}%",
        inline=True
    )
    
    view = AutoTradingView(user_id)
    await interaction.response.send_message(embed=embed, view=view, ephemeral=True)

class AutoTradingView(ui.View):
    def __init__(self, user_id):
        super().__init__(timeout=300)
        self.user_id = user_id
    
    @ui.button(label='⚡ Toggle Trading', style=discord.ButtonStyle.primary)
    async def toggle_trading(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("🚫 This is not your trading panel!", ephemeral=True)
            return
        
        data = get_user_data(self.user_id)
        auto_trading = data.setdefault("auto_trading", {})
        
        auto_trading["enabled"] = not auto_trading.get("enabled", False)
        update_user_data(self.user_id, data)
        
        status = "enabled" if auto_trading["enabled"] else "disabled"
        await interaction.response.send_message(f"🤖 Automated trading {status}!", ephemeral=True)
    
    @ui.button(label='📊 Add Strategy', style=discord.ButtonStyle.green)
    async def add_strategy(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("🚫 This is not your trading panel!", ephemeral=True)
            return
        await interaction.response.send_modal(AddStrategyModal())
    
    @ui.button(label='⚙️ Risk Management', style=discord.ButtonStyle.secondary)
    async def risk_management(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("🚫 This is not your trading panel!", ephemeral=True)
            return
        await interaction.response.send_modal(RiskManagementModal())

class RiskManagementModal(ui.Modal, title='⚙️ Risk Management Settings'):
    stop_loss = ui.TextInput(label='Stop Loss (%)', placeholder='e.g., 5 for 5%', max_length=10)
    take_profit = ui.TextInput(label='Take Profit (%)', placeholder='e.g., 10 for 10%', max_length=10)
    
    async def on_submit(self, interaction: discord.Interaction):
        try:
            stop_loss_val = float(self.stop_loss.value)
            take_profit_val = float(self.take_profit.value)
            
            # Validate ranges
            if not (0 < stop_loss_val <= 100):
                await interaction.response.send_message("❌ Stop loss must be between 0% and 100%!", ephemeral=True)
                return
            if not (0 < take_profit_val <= 100):
                await interaction.response.send_message("❌ Take profit must be between 0% and 100%!", ephemeral=True)
                return
            
            # Update user data
            data = get_user_data(interaction.user.id)
            auto_trading = data.setdefault("auto_trading", {})
            auto_trading["stop_loss"] = stop_loss_val / 100  # Convert to fraction
            auto_trading["take_profit"] = take_profit_val / 100  # Convert to fraction
            update_user_data(interaction.user.id, data)
            
            await interaction.response.send_message(
                f"✅ Risk management updated:\n" +
                f"📉 Stop Loss: {stop_loss_val}%\n" +
                f"📈 Take Profit: {take_profit_val}%", 
                ephemeral=True
            )
            
        except ValueError:
            await interaction.response.send_message("❌ Please enter valid numbers for stop loss and take profit!", ephemeral=True)
        except Exception as e:
            await interaction.response.send_message(f"❌ Error updating risk management: {str(e)}", ephemeral=True)

class AddStrategyModal(ui.Modal, title='📊 Add Trading Strategy'):
    symbol = ui.TextInput(label='Stock Symbol', placeholder='e.g., AAPL, GOOGL', max_length=10)
    budget = ui.TextInput(label='Budget', placeholder='Amount to allocate', max_length=20)
    strategy_type = ui.TextInput(label='Strategy', placeholder='momentum, mean_reversion, breakout', max_length=20)
    
    async def on_submit(self, interaction: discord.Interaction):
        try:
            symbol_val = self.symbol.value.upper()
            budget_val = parse_amount(self.budget.value)
            strategy_val = self.strategy_type.value.lower()
            
            if strategy_val not in ["momentum", "mean_reversion", "breakout"]:
                await interaction.response.send_message("❌ Invalid strategy! Use: momentum, mean_reversion, or breakout", ephemeral=True)
                return
            
            data = get_user_data(interaction.user.id)
            if data["wallet"] < budget_val:
                await interaction.response.send_message(f"💸 Insufficient funds! You have ${data['wallet']:,.2f}", ephemeral=True)
                return
            
            auto_trading = data.setdefault("auto_trading", {})
            strategies = auto_trading.setdefault("strategies", [])
            
            strategy = {
                "symbol": symbol_val,
                "budget": budget_val,
                "type": strategy_val,
                "created": datetime.utcnow().isoformat(),
                "active": True
            }
            
            strategies.append(strategy)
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
            await interaction.response.send_message("❌ Please enter valid values!", ephemeral=True)

# ============ NFT MARKETPLACE & AUCTIONS ============

async def show_nft_marketplace(interaction, user_id):
    """Display NFT marketplace and auction house"""
    embed = discord.Embed(
        title="🏪 NFT Marketplace & Auction House",
        description="Buy, sell, and auction rare NFTs!",
        color=discord.Color.purple()
    )
    
    # Get global marketplace data
    marketplace_ref = db.reference('marketplace')
    marketplace_data = marketplace_ref.get() or {}
    
    active_auctions = len([item for item in marketplace_data.values() if item.get('type') == 'auction' and item.get('status') == 'active'])
    fixed_sales = len([item for item in marketplace_data.values() if item.get('type') == 'sale' and item.get('status') == 'active'])
    
    embed.add_field(
        name="📊 Marketplace Stats",
        value=f"```yaml\nActive Auctions: {active_auctions}\nFixed Price Sales: {fixed_sales}\nTotal Listings: {active_auctions + fixed_sales}```",
        inline=False
    )
    
    view = MarketplaceView(user_id)
    await interaction.response.send_message(embed=embed, view=view, ephemeral=True)

class MarketplaceView(ui.View):
    def __init__(self, user_id):
        super().__init__(timeout=300)
        self.user_id = user_id
    
    @ui.button(label='📋 Browse Listings', style=discord.ButtonStyle.primary, emoji='🔍')
    async def browse_listings(self, interaction: discord.Interaction, button: ui.Button):
        await browse_marketplace_listings(interaction, self.user_id)
    
    @ui.button(label='💰 Sell NFT', style=discord.ButtonStyle.green, emoji='💵')
    async def sell_nft(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("🚫 This is not your marketplace!", ephemeral=True)
            return
        await interaction.response.send_modal(SellNFTModal())
    
    @ui.button(label='🎨 Create Auction', style=discord.ButtonStyle.danger, emoji='⚖️')
    async def create_auction(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("🚫 This is not your marketplace!", ephemeral=True)
            return
        await interaction.response.send_modal(CreateAuctionModal())

class SellNFTModal(ui.Modal, title='💰 Sell NFT'):
    nft_id = ui.TextInput(label='NFT ID', placeholder='Enter NFT ID to sell', max_length=20)
    price = ui.TextInput(label='Sale Price', placeholder='Enter price in $', max_length=20)
    
    async def on_submit(self, interaction: discord.Interaction):
        try:
            nft_id_val = self.nft_id.value
            price_val = parse_amount(self.price.value)
            
            data = get_user_data(interaction.user.id)
            nfts = data.get("nfts", {})
            
            if nft_id_val not in nfts:
                await interaction.response.send_message("❌ NFT not found in your collection!", ephemeral=True)
                return
            
            nft = nfts[nft_id_val]
            
            # Create marketplace listing
            marketplace_ref = db.reference('marketplace')
            listing_id = hashlib.md5(f"{nft_id_val}{interaction.user.id}{time.time()}".encode()).hexdigest()[:10]
            
            listing = {
                "id": listing_id,
                "nft_id": nft_id_val,
                "nft": nft,
                "seller_id": str(interaction.user.id),
                "seller_name": interaction.user.display_name,
                "price": price_val,
                "type": "sale",
                "status": "active",
                "created": datetime.utcnow().isoformat()
            }
            
            marketplace_ref.child(listing_id).set(listing)
            
            # Remove NFT from user's collection
            del data["nfts"][nft_id_val]
            update_user_data(interaction.user.id, data)
            
            embed = discord.Embed(
                title="✅ NFT Listed for Sale!",
                description=f"Your NFT is now available in the marketplace!",
                color=discord.Color.green()
            )
            
            embed.add_field(
                name=f"{NFT_RARITIES[nft['rarity']]['emoji']} {nft['name']}",
                value=f"**Price:** ${price_val:,.2f}\n**Listing ID:** {listing_id}",
                inline=False
            )
            
            await interaction.response.send_message(embed=embed, ephemeral=True)
            
        except ValueError:
            await interaction.response.send_message("❌ Please enter valid values!", ephemeral=True)

# ============ ADDITIONAL CASINO GAMES ============

# NFT Info Command removed - handled by NFT system feature

# Fixed Stock Split Admin Command
@bot.tree.command(name="stock_split", description="[Admin] Trigger a stock split")
@app_commands.describe(symbol="Stock symbol", ratio="Split ratio (e.g., 2 for 2:1 split)")
async def stock_split(interaction: discord.Interaction, symbol: str, ratio: float):
    if not is_admin(interaction):
        await interaction.response.send_message("❌ Not authorized.", ephemeral=True)
        return
    if ratio <= 1:
        await interaction.response.send_message("❌ Ratio must be > 1", ephemeral=True)
        return
    try:
        symbol = symbol.upper()
        affected_users = 0
        all_users = db.reference('users').get() or {}
        for user_id, data in all_users.items():
            stocks = data.get('stocks', {})
            if symbol in stocks:
                stocks[symbol]['shares'] *= ratio
                affected_users += 1
                update_user_data(user_id, data)
        
        embed = discord.Embed(
            title="📊 Stock Split Executed",
            description=f"{ratio}:1 split for {symbol}",
            color=discord.Color.green()
        )
        embed.add_field(
            name="Details",
            value=f"Symbol: {symbol}\nRatio: {ratio}:1\nUsers affected: {affected_users}"
        )
        await interaction.response.send_message(embed=embed)
    except Exception as e:
        await interaction.response.send_message("❌ Error in stock split!", ephemeral=True)
        print(f"Stock split error: {e}")

# AI Portfolio Advisor
@bot.tree.command(name="advisor", description="AI portfolio advisor")
async def advisor(interaction: discord.Interaction):
    await interaction.response.defer()
    try:
        data = get_user_data(interaction.user.id)
        stocks = data.get('stocks', {})
        if not stocks:
            embed = discord.Embed(
                title="🤖 Portfolio Advisor",
                description="No stocks yet! Start investing to get personalized advice.",
                color=discord.Color.orange()
            )
            await interaction.followup.send(embed=embed)
            return
        
        total_invested = sum(s.get('invested', 0) for s in stocks.values())
        portfolio_size = len(stocks)
        current_values = {}
        total_current = 0
        advice = []
        
        # Get current values
        async with aiohttp.ClientSession() as session:
            for symbol, info in stocks.items():
                try:
                    url = f'https://finnhub.io/api/v1/quote?symbol={symbol}&token={FINNHUB_API_KEY}'
                    async with session.get(url) as resp:
                        if resp.status == 200:
                            result = await resp.json()
                            price = result.get('c')
                            if price:
                                shares = info.get('shares', 0)
                                current_value = shares * price
                                current_values[symbol] = {
                                    "current_value": current_value,
                                    "invested": info.get('invested', 0),
                                    "gain_loss": current_value - info.get('invested', 0)
                                }
                                total_current += current_value
                except:
                    continue
        
        # Generate advice
        if portfolio_size < 5:
            advice.append("🎯 Diversify: Aim for 5-10 stocks.")
        
        if current_values:
            max_value = max(x['current_value'] for x in current_values.values())
            if total_current > 0 and (max_value / total_current) > 0.3:
                advice.append("⚠️ Concentration: >30% in one stock.")
        
        if total_current > 0:
            gain = total_current - total_invested
            performance = (gain / total_invested) * 100 if total_invested > 0 else 0
            if performance > 20:
                advice.append(f"🎉 Performance: Up {performance:.1f}%!")
            elif performance < -10:
                advice.append(f"📉 Down {performance:.1f}%. Consider risk management.")
        
        if total_invested < 1000:
            advice.append("💰 Consider increasing your portfolio size as you grow.")
        
        embed = discord.Embed(
            title="🤖 AI Portfolio Advisor",
            description="Personalized investment advice",
            color=discord.Color.blue()
        )
        
        embed.add_field(
            name="📊 Portfolio Overview",
            value=f"Stocks: {portfolio_size}\nInvested: ${total_invested:,.2f}\nCurrent: ${total_current:,.2f}",
            inline=True
        )
        
        if current_values:
            best = max(current_values.items(), key=lambda x: x[1]['gain_loss'])
            worst = min(current_values.items(), key=lambda x: x[1]['gain_loss'])
            embed.add_field(
                name="📈 Performance",
                value=f"Best: {best[0]} (${best[1]['gain_loss']:+.2f})\nWorst: {worst[0]} (${worst[1]['gain_loss']:+.2f})",
                inline=True
            )
        
        embed.add_field(
            name="💡 AI Advice",
            value="\n".join(advice) if advice else "✅ Well-balanced portfolio!",
            inline=False
        )
        
        embed.set_footer(text="Automated advice only. Always do your own research.")
        await interaction.followup.send(embed=embed)
        
    except Exception as e:
        await interaction.followup.send("❌ Error generating advice!")
        print(f"Advisor error: {e}")

class DiceRollModal(ui.Modal, title='🎲 Dice Roll'):
    bet_amount = ui.TextInput(label='Bet Amount', placeholder='Enter bet (min: $5)', max_length=20)
    prediction = ui.TextInput(label='Prediction', placeholder='high (7-12) or low (2-6)', max_length=10)
    
    async def on_submit(self, interaction: discord.Interaction):
        try:
            bet = parse_amount(self.bet_amount.value)
            pred = self.prediction.value.lower()
            
            if bet < 5:
                await interaction.response.send_message("🎲 Minimum bet is $5!", ephemeral=True)
                return
            
            if pred not in ['high', 'low']:
                await interaction.response.send_message("❌ Prediction must be 'high' or 'low'!", ephemeral=True)
                return
            
            data = get_user_data(interaction.user.id)
            if data["wallet"] < bet:
                await interaction.response.send_message(f"💸 Insufficient funds! You have ${data['wallet']:,.2f}", ephemeral=True)
                return
            
            # Roll two dice
            dice1 = random.randint(1, 6)
            dice2 = random.randint(1, 6)
            total = dice1 + dice2
            
            # Determine win/loss
            if (pred == 'high' and total >= 7) or (pred == 'low' and total <= 6):
                winnings = bet * 2
                profit = bet
                won = True
            else:
                winnings = 0
                profit = -bet
                won = False
            
            # Update data
            data["wallet"] -= bet
            data["wallet"] += winnings
            
            gambling_stats = data.setdefault("gambling", {})
            gambling_stats["games_played"] = gambling_stats.get("games_played", 0) + 1
            
            if won:
                gambling_stats["total_won"] = gambling_stats.get("total_won", 0) + profit
            else:
                gambling_stats["total_lost"] = gambling_stats.get("total_lost", 0) + bet
            
            update_user_data(interaction.user.id, data)
            
            # Create result embed
            color = discord.Color.green() if won else discord.Color.red()
            title = "🎉 You Win!" if won else "💸 You Lose!"
            
            embed = discord.Embed(title=title, color=color)
            embed.add_field(
                name="🎲 Dice Result",
                value=f"```\nDice 1: {dice1}\nDice 2: {dice2}\nTotal: {total}\n\nYour prediction: {pred.title()}\nActual: {'High' if total >= 7 else 'Low'}```",
                inline=False
            )
            
            if won:
                embed.add_field(
                    name="💰 Winnings",
                    value=f"**Bet:** ${bet:,.2f}\n**Won:** ${winnings:,.2f}\n**Profit:** +${profit:,.2f}",
                    inline=True
                )
            else:
                embed.add_field(
                    name="💸 Lost",
                    value=f"**Bet:** ${bet:,.2f}\n**Lost:** ${bet:,.2f}",
                    inline=True
                )
            
            embed.set_footer(text=f"New balance: ${data['wallet']:,.2f}")
            
            await interaction.response.send_message(embed=embed, ephemeral=True)
            
        except ValueError:
            await interaction.response.send_message("❌ Please enter valid values!", ephemeral=True)

class RouletteModal(ui.Modal, title='🎯 Roulette'):
    bet_amount = ui.TextInput(label='Bet Amount', placeholder='Enter bet (min: $10)', max_length=20)
    bet_type = ui.TextInput(label='Bet Type', placeholder='red, black, odd, even, or number (0-36)', max_length=10)
    
    async def on_submit(self, interaction: discord.Interaction):
        try:
            bet = parse_amount(self.bet_amount.value)
            bet_type_val = self.bet_type.value.lower()
            
            if bet < 10:
                await interaction.response.send_message("🎯 Minimum bet is $10!", ephemeral=True)
                return
            
            data = get_user_data(interaction.user.id)
            if data["wallet"] < bet:
                await interaction.response.send_message(f"💸 Insufficient funds! You have ${data['wallet']:,.2f}", ephemeral=True)
                return
            
            # Spin the wheel
            number = random.randint(0, 36)
            is_red = number in [1,3,5,7,9,12,14,16,18,19,21,23,25,27,30,32,34,36]
            is_black = number != 0 and not is_red
            is_odd = number % 2 == 1 if number != 0 else False
            is_even = number % 2 == 0 if number != 0 else False
            
            # Calculate winnings
            won = False
            multiplier = 0
            
            if bet_type_val.isdigit() and 0 <= int(bet_type_val) <= 36:
                if number == int(bet_type_val):
                    won = True
                    multiplier = 35  # Single number bet
            elif bet_type_val == 'red' and is_red:
                won = True
                multiplier = 1
            elif bet_type_val == 'black' and is_black:
                won = True
                multiplier = 1
            elif bet_type_val == 'odd' and is_odd:
                won = True
                multiplier = 1
            elif bet_type_val == 'even' and is_even:
                won = True
                multiplier = 1
            
            winnings = bet * (multiplier + 1) if won else 0
            profit = winnings - bet if won else -bet
            
            # Update data
            data["wallet"] -= bet
            data["wallet"] += winnings
            
            gambling_stats = data.setdefault("gambling", {})
            gambling_stats["games_played"] = gambling_stats.get("games_played", 0) + 1
            
            if won:
                gambling_stats["total_won"] = gambling_stats.get("total_won", 0) + profit
            else:
                gambling_stats["total_lost"] = gambling_stats.get("total_lost", 0) + bet
            
            update_user_data(interaction.user.id, data)
            
            # Create result embed
            color = discord.Color.green() if won else discord.Color.red()
            title = "🎉 Winner!" if won else "💸 House Wins!"
            
            ball_color = "🔴" if is_red else "⚫" if is_black else "🟢"
            
            embed = discord.Embed(title=title, color=color)
            embed.add_field(
                name="🎯 Roulette Result",
                value=f"```\nNumber: {number} {ball_color}\nColor: {'Red' if is_red else 'Black' if is_black else 'Green'}\nParity: {'Odd' if is_odd else 'Even' if is_even else 'Zero'}\n\nYour bet: {bet_type_val.title()}```",
                inline=False
            )
            
            if won:
                embed.add_field(
                    name="💰 Winnings",
                    value=f"**Bet:** ${bet:,.2f}\n**Multiplier:** {multiplier + 1}x\n**Won:** ${winnings:,.2f}\n**Profit:** +${profit:,.2f}",
                    inline=True
                )
            else:
                embed.add_field(
                    name="💸 Lost",
                    value=f"**Bet:** ${bet:,.2f}\n**Lost:** ${bet:,.2f}",
                    inline=True
                )
            
            embed.set_footer(text=f"New balance: ${data['wallet']:,.2f}")
            
            await interaction.response.send_message(embed=embed, ephemeral=True)
            
        except ValueError:
            await interaction.response.send_message("❌ Please enter valid values!", ephemeral=True)

# ============ SECURITY SYSTEM ============

def hash_ip(ip_address):
    """Hash IP address for security tracking"""
    return hashlib.sha256(ip_address.encode()).hexdigest()[:16]

def check_suspicious_activity(user_data, action):
    """Check for suspicious activity patterns"""
    security = user_data.setdefault("security", {})
    
    # Simple rate limiting and pattern detection
    now = datetime.utcnow()
    last_login = security.get("last_login")
    
    if last_login:
        last_time = datetime.fromisoformat(last_login)
        if (now - last_time).total_seconds() < 1:  # Too frequent actions
            security["suspicious_activity"] = security.get("suspicious_activity", 0) + 1
            return True
    
    security["last_login"] = now.isoformat()
    return False

# ============ ENHANCED COMMANDS ============

# ============ PREFIX COMMANDS FOR ALL NEW FEATURES ============

@bot.command(name="analytics", aliases=["stats", "performance"])
async def analytics_command(ctx):
    """Show detailed analytics and performance metrics"""
    data = get_user_data(ctx.author.id)
    analytics = data.get("analytics", {})
    
    embed = discord.Embed(
        title="📈 Advanced Analytics Dashboard",
        description="Comprehensive financial performance analysis",
        color=discord.Color.blue()
    )
    
    # Calculate various metrics
    total_earned = analytics.get("total_earned", 0)
    total_spent = analytics.get("total_spent", 0)
    trading_history = analytics.get("trading_history", [])
    
    net_profit = total_earned - total_spent
    profit_margin = (net_profit / total_earned * 100) if total_earned > 0 else 0
    
    embed.add_field(
        name="📊 Financial Overview",
        value=f"```diff\n{'+ ' if net_profit >= 0 else '- '}Net Profit: ${abs(net_profit):,.2f}\n+ Total Earned: ${total_earned:,.2f}\n- Total Spent: ${total_spent:,.2f}\nProfit Margin: {profit_margin:.2f}%```",
        inline=False
    )
    
    # Recent trading activity
    if trading_history:
        recent_trades = trading_history[-5:]  # Last 5 trades
        trade_summary = "\n".join([f"{trade.get('type', 'Unknown')}: {trade.get('symbol', 'N/A')} ${trade.get('amount', 0):,.2f}" for trade in recent_trades])
    else:
        trade_summary = "No trading history available"
    
    embed.add_field(
        name="📊 Recent Activity",
        value=f"```\n{trade_summary}```",
        inline=False
    )
    
    view = AnalyticsView(ctx.author.id)
    await ctx.send(embed=embed, view=view)

@bot.command(name="nft_collection", aliases=["nfts", "collection"])
async def nft_collection_command(ctx):
    """View and manage your NFT collection"""
    await show_nft_collection_from_message(ctx)

async def show_nft_collection_from_message(ctx):
    """Display user's NFT collection from message context"""
    data = get_user_data(ctx.author.id)
    nfts = data.get("nfts", {})
    
    if not nfts:
        embed = discord.Embed(
            title="🖼️ Your NFT Collection",
            description="Your collection is empty! Use `!nft_mint` to get started.",
            color=discord.Color.orange()
        )
        await ctx.send(embed=embed)
        return
    
    nft_list = list(nfts.values())
    total_value = sum(nft["value"] for nft in nft_list)
    
    embed = discord.Embed(
        title="🖼️ Your Elite NFT Collection",
        description=f"**{len(nft_list)} NFTs** • Total Value: **${total_value:,.2f}**",
        color=discord.Color.gold()
    )
    
    # Group NFTs by rarity
    rarity_counts = {}
    for nft in nft_list:
        rarity = nft["rarity"]
        rarity_counts[rarity] = rarity_counts.get(rarity, 0) + 1
    
    rarity_display = []
    for rarity, count in sorted(rarity_counts.items(), key=lambda x: list(NFT_RARITIES.keys()).index(x[0])):
        emoji = NFT_RARITIES[rarity]["emoji"]
        rarity_display.append(f"{emoji} {rarity}: {count}")
    
    embed.add_field(
        name="📊 Collection Breakdown",
        value="\n".join(rarity_display),
        inline=True
    )
    
    # Show top 3 most valuable NFTs
    top_nfts = sorted(nft_list, key=lambda x: x["value"], reverse=True)[:3]
    top_display = []
    for i, nft in enumerate(top_nfts, 1):
        emoji = NFT_RARITIES[nft["rarity"]]["emoji"]
        top_display.append(f"{i}. {emoji} {nft['name']} - ${nft['value']:,.2f}")
    
    embed.add_field(
        name="🏆 Top Valued NFTs",
        value="\n".join(top_display),
        inline=True
    )
    
    await ctx.send(embed=embed)

@bot.command(name="nft_mint", aliases=["mint"])
async def nft_mint_command(ctx):
    """Mint a random NFT for $1,000"""
    cost = 1000
    data = get_user_data(ctx.author.id)
    
    if data["wallet"] < cost:
        await ctx.send(f"💸 You need ${cost:,.2f} to mint an NFT!")
        return
    
    # Generate NFT
    nft = await generate_nft()
    
    # Deduct cost and add NFT
    data["wallet"] -= cost
    data["nfts"][nft["id"]] = nft
    update_user_data(ctx.author.id, data)
    
    rarity_info = NFT_RARITIES[nft["rarity"]]
    
    embed = discord.Embed(
        title="✨ NFT Minted Successfully!",
        description=f"You minted a **{nft['rarity']}** NFT!",
        color=rarity_info["color"]
    )
    
    embed.add_field(
        name=f"{rarity_info['emoji']} {nft['name']}",
        value=f"**Rarity:** {nft['rarity']}\n**Value:** ${nft['value']:,.2f}\n**Collection:** {nft['collection']}\n**ID:** {nft['id']}",
        inline=False
    )
    
    embed.set_footer(text=f"Remaining balance: ${data['wallet']:,.2f}")
    
    await ctx.send(embed=embed)

@bot.command(name="nft_marketplace", aliases=["marketplace", "market"])
async def nft_marketplace_command(ctx):
    """Browse the NFT marketplace"""
    embed = discord.Embed(
        title="🏪 NFT Marketplace & Auction House",
        description="Buy, sell, and auction rare NFTs!",
        color=discord.Color.purple()
    )
    
    # Get global marketplace data
    marketplace_ref = db.reference('marketplace')
    marketplace_data = marketplace_ref.get() or {}
    
    active_auctions = len([item for item in marketplace_data.values() if item.get('type') == 'auction' and item.get('status') == 'active'])
    fixed_sales = len([item for item in marketplace_data.values() if item.get('type') == 'sale' and item.get('status') == 'active'])
    
    embed.add_field(
        name="📊 Marketplace Stats",
        value=f"```yaml\nActive Auctions: {active_auctions}\nFixed Price Sales: {fixed_sales}\nTotal Listings: {active_auctions + fixed_sales}```",
        inline=False
    )
    
    # Show recent listings
    if marketplace_data:
        recent_listings = sorted(marketplace_data.values(), key=lambda x: x.get('created', ''), reverse=True)[:5]
        if recent_listings:
            listing_text = []
            for listing in recent_listings:
                nft = listing.get('nft', {})
                rarity_emoji = NFT_RARITIES.get(nft.get('rarity', 'Common'), NFT_RARITIES['Common'])['emoji']
                listing_text.append(f"{rarity_emoji} {nft.get('name', 'Unknown')} - ${listing.get('price', 0):,.2f}")
            
            embed.add_field(
                name="🔥 Recent Listings",
                value="\n".join(listing_text),
                inline=False
            )
    
    embed.set_footer(text="Use !nft_sell <id> <price> to list your NFT")
    await ctx.send(embed=embed)

@bot.command(name="nft_sell")
async def nft_sell_command(ctx, nft_id: str = None, price: str = None):
    """Sell an NFT on the marketplace"""
    if not nft_id or not price:
        await ctx.send("❌ Usage: `!nft_sell <nft_id> <price>`\nExample: `!nft_sell abc123 500`")
        return
    
    try:
        price_val = parse_amount(price)
        data = get_user_data(ctx.author.id)
        nfts = data.get("nfts", {})
        
        if nft_id not in nfts:
            await ctx.send("❌ NFT not found in your collection!")
            return
        
        if price_val <= 0:
            await ctx.send("❌ Price must be positive!")
            return
        
        nft = nfts[nft_id]
        
        # Create marketplace listing
        marketplace_ref = db.reference('marketplace')
        listing_id = hashlib.md5(f"{nft_id}{ctx.author.id}{time.time()}".encode()).hexdigest()[:10]
        
        listing = {
            "id": listing_id,
            "nft_id": nft_id,
            "nft": nft,
            "seller_id": str(ctx.author.id),
            "seller_name": ctx.author.display_name,
            "price": price_val,
            "type": "sale",
            "status": "active",
            "created": datetime.utcnow().isoformat()
        }
        
        marketplace_ref.child(listing_id).set(listing)
        
        # Remove NFT from user's collection
        del data["nfts"][nft_id]
        update_user_data(ctx.author.id, data)
        
        embed = discord.Embed(
            title="✅ NFT Listed for Sale!",
            description=f"Your NFT is now available in the marketplace!",
            color=discord.Color.green()
        )
        
        embed.add_field(
            name=f"{NFT_RARITIES[nft['rarity']]['emoji']} {nft['name']}",
            value=f"**Price:** ${price_val:,.2f}\n**Listing ID:** {listing_id}",
            inline=False
        )
        
        await ctx.send(embed=embed)
        
    except ValueError:
        await ctx.send("❌ Invalid price! Use numbers or k/m/b/t suffixes (e.g., 5k, 2.5m)")
    except Exception as e:
        await ctx.send("❌ An error occurred while listing your NFT!")

@bot.command(name="casino", aliases=["gambling", "games"])
async def casino_command(ctx):
    """Access the elite casino and gaming lounge"""
    data = get_user_data(ctx.author.id)
    gambling_stats = data.get("gambling", {})
    
    embed = discord.Embed(
        title="🎰 Elite Casino & Gaming Lounge",
        description="Test your luck and win big! 🍀",
        color=discord.Color.red()
    )
    
    embed.add_field(
        name="🎯 Your Stats",
        value=f"```yaml\nGames Played: {gambling_stats.get('games_played', 0)}\nTotal Won: ${gambling_stats.get('total_won', 0):,.2f}\nTotal Lost: ${gambling_stats.get('total_lost', 0):,.2f}\nNet P&L: ${gambling_stats.get('total_won', 0) - gambling_stats.get('total_lost', 0):,.2f}```",
        inline=False
    )
    
    embed.add_field(
        name="🎲 Available Games",
        value=(
            "🎰 `!slots <bet>` - Classic slot machine\n"
            "🎲 `!dice <bet> <high/low>` - Dice prediction game\n"
            "🎯 `!roulette <bet> <type>` - Roulette wheel\n"
            "🃏 `!blackjack <bet>` - Coming soon!\n"
            "🐎 `!horserace <bet>` - Coming soon!"
        ),
        inline=False
    )
    
    embed.set_footer(text="Gamble responsibly! Set limits and know when to stop.")
    await ctx.send(embed=embed)

@bot.command(name="slots", aliases=["slot"])
async def slots_command(ctx, bet: str = None):
    """Play the slot machine"""
    if not bet:
        await ctx.send("❌ Usage: `!slots <bet>`\nExample: `!slots 100` or `!slots 5k`")
        return
    
    try:
        bet_amount = parse_amount(bet)
        if bet_amount < 10:
            await ctx.send("🎰 Minimum bet is $10!")
            return
        
        data = get_user_data(ctx.author.id)
        if data["wallet"] < bet_amount:
            await ctx.send(f"💸 Insufficient funds! You have ${data['wallet']:,.2f}")
            return
        
        # Slot machine logic
        symbols = ["🍒", "🍋", "🍊", "🍇", "🔔", "💎", "7️⃣"]
        weights = [30, 25, 20, 15, 7, 2, 1]  # Rarity weights
        
        reel1 = random.choices(symbols, weights=weights)[0]
        reel2 = random.choices(symbols, weights=weights)[0]
        reel3 = random.choices(symbols, weights=weights)[0]
        
        # Calculate winnings
        if reel1 == reel2 == reel3:
            if reel1 == "💎":
                multiplier = 100  # Jackpot!
            elif reel1 == "7️⃣":
                multiplier = 50
            elif reel1 == "🔔":
                multiplier = 20
            else:
                multiplier = 10
        elif reel1 == reel2 or reel2 == reel3 or reel1 == reel3:
            multiplier = 2  # Two matching
        else:
            multiplier = 0  # No match
        
        winnings = bet_amount * multiplier
        profit = winnings - bet_amount
        
        # Update data
        data["wallet"] -= bet_amount
        data["wallet"] += winnings
        
        gambling_stats = data.setdefault("gambling", {})
        gambling_stats["games_played"] = gambling_stats.get("games_played", 0) + 1
        
        if profit > 0:
            gambling_stats["total_won"] = gambling_stats.get("total_won", 0) + profit
        else:
            gambling_stats["total_lost"] = gambling_stats.get("total_lost", 0) + bet_amount
        
        update_user_data(ctx.author.id, data)
        
        # Create result embed
        if multiplier > 0:
            color = discord.Color.green() if multiplier >= 10 else discord.Color.gold()
            title = "🎉 WINNER!" if multiplier >= 10 else "✨ You Win!"
        else:
            color = discord.Color.red()
            title = "💸 Better Luck Next Time!"
        
        embed = discord.Embed(title=title, color=color)
        embed.add_field(
            name="🎰 Slot Result",
            value=f"```\n{reel1} | {reel2} | {reel3}\n```",
            inline=False
        )
        
        if multiplier > 0:
            embed.add_field(
                name="💰 Winnings",
                value=f"**Bet:** ${bet_amount:,.2f}\n**Multiplier:** {multiplier}x\n**Won:** ${winnings:,.2f}\n**Profit:** +${profit:,.2f}",
                inline=True
            )
        else:
            embed.add_field(
                name="💸 Lost",
                value=f"**Bet:** ${bet_amount:,.2f}\n**Lost:** ${bet_amount:,.2f}",
                inline=True
            )
        
        embed.set_footer(text=f"New balance: ${data['wallet']:,.2f}")
        
        await ctx.send(embed=embed)
        
    except ValueError:
        await ctx.send("❌ Invalid bet amount! Use numbers or k/m/b/t suffixes (e.g., 5k, 2.5m)")
    except Exception as e:
        await ctx.send("❌ An error occurred while playing slots!")

@bot.command(name="dice", aliases=["diceroll"])
async def dice_command(ctx, bet: str = None, prediction: str = None):
    """Play the dice roll game"""
    if not bet or not prediction:
        await ctx.send("❌ Usage: `!dice <bet> <high/low>`\nExample: `!dice 50 high` or `!dice 2k low`")
        return
    
    try:
        bet_amount = parse_amount(bet)
        pred = prediction.lower()
        
        if bet_amount < 5:
            await ctx.send("🎲 Minimum bet is $5!")
            return
        
        if pred not in ['high', 'low']:
            await ctx.send("❌ Prediction must be 'high' or 'low'!")
            return
        
        data = get_user_data(ctx.author.id)
        if data["wallet"] < bet_amount:
            await ctx.send(f"💸 Insufficient funds! You have ${data['wallet']:,.2f}")
            return
        
        # Roll two dice
        dice1 = random.randint(1, 6)
        dice2 = random.randint(1, 6)
        total = dice1 + dice2
        
        # Determine win/loss
        if (pred == 'high' and total >= 7) or (pred == 'low' and total <= 6):
            winnings = bet_amount * 2
            profit = bet_amount
            won = True
        else:
            winnings = 0
            profit = -bet_amount
            won = False
        
        # Update data
        data["wallet"] -= bet_amount
        data["wallet"] += winnings
        
        gambling_stats = data.setdefault("gambling", {})
        gambling_stats["games_played"] = gambling_stats.get("games_played", 0) + 1
        
        if won:
            gambling_stats["total_won"] = gambling_stats.get("total_won", 0) + profit
        else:
            gambling_stats["total_lost"] = gambling_stats.get("total_lost", 0) + bet_amount
        
        update_user_data(ctx.author.id, data)
        
        # Create result embed
        color = discord.Color.green() if won else discord.Color.red()
        title = "🎉 You Win!" if won else "💸 You Lose!"
        
        embed = discord.Embed(title=title, color=color)
        embed.add_field(
            name="🎲 Dice Result",
            value=f"```\nDice 1: {dice1}\nDice 2: {dice2}\nTotal: {total}\n\nYour prediction: {pred.title()}\nActual: {'High' if total >= 7 else 'Low'}```",
            inline=False
        )
        
        if won:
            embed.add_field(
                name="💰 Winnings",
                value=f"**Bet:** ${bet_amount:,.2f}\n**Won:** ${winnings:,.2f}\n**Profit:** +${profit:,.2f}",
                inline=True
            )
        else:
            embed.add_field(
                name="💸 Lost",
                value=f"**Bet:** ${bet_amount:,.2f}\n**Lost:** ${bet_amount:,.2f}",
                inline=True
            )
        
        embed.set_footer(text=f"New balance: ${data['wallet']:,.2f}")
        
        await ctx.send(embed=embed)
        
    except ValueError:
        await ctx.send("❌ Invalid values! Use proper bet amount and high/low prediction.")
    except Exception as e:
        await ctx.send("❌ An error occurred while playing dice!")

@bot.command(name="roulette", aliases=["roul"])
async def roulette_command(ctx, bet: str = None, bet_type: str = None):
    """Play roulette"""
    if not bet or not bet_type:
        await ctx.send("❌ Usage: `!roulette <bet> <type>`\nTypes: red, black, odd, even, or number (0-36)\nExample: `!roulette 100 red` or `!roulette 50 17`")
        return
    
    try:
        bet_amount = parse_amount(bet)
        bet_type_val = bet_type.lower()
        
        if bet_amount < 10:
            await ctx.send("🎯 Minimum bet is $10!")
            return
        
        data = get_user_data(ctx.author.id)
        if data["wallet"] < bet_amount:
            await ctx.send(f"💸 Insufficient funds! You have ${data['wallet']:,.2f}")
            return
        
        # Spin the wheel
        number = random.randint(0, 36)
        is_red = number in [1,3,5,7,9,12,14,16,18,19,21,23,25,27,30,32,34,36]
        is_black = number != 0 and not is_red
        is_odd = number % 2 == 1 if number != 0 else False
        is_even = number % 2 == 0 if number != 0 else False
        
        # Calculate winnings
        won = False
        multiplier = 0
        
        if bet_type_val.isdigit() and 0 <= int(bet_type_val) <= 36:
            if number == int(bet_type_val):
                won = True
                multiplier = 35  # Single number bet
        elif bet_type_val == 'red' and is_red:
            won = True
            multiplier = 1
        elif bet_type_val == 'black' and is_black:
            won = True
            multiplier = 1
        elif bet_type_val == 'odd' and is_odd:
            won = True
            multiplier = 1
        elif bet_type_val == 'even' and is_even:
            won = True
            multiplier = 1
        
        winnings = bet_amount * (multiplier + 1) if won else 0
        profit = winnings - bet_amount if won else -bet_amount
        
        # Update data
        data["wallet"] -= bet_amount
        data["wallet"] += winnings
        
        gambling_stats = data.setdefault("gambling", {})
        gambling_stats["games_played"] = gambling_stats.get("games_played", 0) + 1
        
        if won:
            gambling_stats["total_won"] = gambling_stats.get("total_won", 0) + profit
        else:
            gambling_stats["total_lost"] = gambling_stats.get("total_lost", 0) + bet_amount
        
        update_user_data(ctx.author.id, data)
        
        # Create result embed
        color = discord.Color.green() if won else discord.Color.red()
        title = "🎉 Winner!" if won else "💸 House Wins!"
        
        ball_color = "🔴" if is_red else "⚫" if is_black else "🟢"
        
        embed = discord.Embed(title=title, color=color)
        embed.add_field(
            name="🎯 Roulette Result",
            value=f"```\nNumber: {number} {ball_color}\nColor: {'Red' if is_red else 'Black' if is_black else 'Green'}\nParity: {'Odd' if is_odd else 'Even' if is_even else 'Zero'}\n\nYour bet: {bet_type_val.title()}```",
            inline=False
        )
        
        if won:
            embed.add_field(
                name="💰 Winnings",
                value=f"**Bet:** ${bet_amount:,.2f}\n**Multiplier:** {multiplier + 1}x\n**Won:** ${winnings:,.2f}\n**Profit:** +${profit:,.2f}",
                inline=True
            )
        else:
            embed.add_field(
                name="💸 Lost",
                value=f"**Bet:** ${bet_amount:,.2f}\n**Lost:** ${bet_amount:,.2f}",
                inline=True
            )
        
        embed.set_footer(text=f"New balance: ${data['wallet']:,.2f}")
        
        await ctx.send(embed=embed)
        
    except ValueError:
        await ctx.send("❌ Invalid values! Use proper bet amount and bet type.")
    except Exception as e:
        await ctx.send("❌ An error occurred while playing roulette!")

@bot.command(name="auto_trading", aliases=["autotrade"])
async def auto_trading_command(ctx):
    """Access the automated trading system"""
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
    """Add an automated trading strategy"""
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
            "created": datetime.utcnow().isoformat(),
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
    """Enable or disable automated trading"""
    data = get_user_data(ctx.author.id)
    auto_trading = data.setdefault("auto_trading", {})
    
    auto_trading["enabled"] = not auto_trading.get("enabled", False)
    update_user_data(ctx.author.id, data)
    
    status = "enabled" if auto_trading["enabled"] else "disabled"
    emoji = "🟢" if auto_trading["enabled"] else "🔴"
    await ctx.send(f"{emoji} Automated trading {status}!")

@bot.command(name="set_risk", aliases=["setrisk"])
async def set_risk_command(ctx, stop_loss: str = None, take_profit: str = None):
    """Set risk management parameters for automated trading"""
    if not stop_loss or not take_profit:
        await ctx.send("❌ Usage: `!set_risk <stop_loss%> <take_profit%>`\nExample: `!set_risk 5 15` (5% stop loss, 15% take profit)")
        return
    
    try:
        stop_loss_val = float(stop_loss)
        take_profit_val = float(take_profit)
        
        # Validate ranges
        if not (0 < stop_loss_val <= 100):
            await ctx.send("❌ Stop loss must be between 0% and 100%!")
            return
        if not (0 < take_profit_val <= 100):
            await ctx.send("❌ Take profit must be between 0% and 100%!")
            return
        
        # Update user data
        data = get_user_data(ctx.author.id)
        auto_trading = data.setdefault("auto_trading", {})
        auto_trading["stop_loss"] = stop_loss_val / 100  # Convert to fraction
        auto_trading["take_profit"] = take_profit_val / 100  # Convert to fraction
        update_user_data(ctx.author.id, data)
        
        embed = discord.Embed(
            title="✅ Risk Management Updated",
            description="Your automated trading risk parameters have been configured",
            color=discord.Color.green()
        )
        
        embed.add_field(
            name="📊 New Settings",
            value=f"📉 **Stop Loss:** {stop_loss_val}%\n📈 **Take Profit:** {take_profit_val}%",
            inline=False
        )
        
        embed.add_field(
            name="💡 Info",
            value="These settings apply to all your automated trading strategies",
            inline=False
        )
        
        await ctx.send(embed=embed)
        
    except ValueError:
        await ctx.send("❌ Please enter valid numbers for stop loss and take profit percentages!")
    except Exception as e:
        await ctx.send(f"❌ Error updating risk management: {str(e)}")

@bot.command(name="gambling_stats", aliases=["gamblestats", "casinostats"])
async def gambling_stats_command(ctx):
    """View your gambling statistics"""
    data = get_user_data(ctx.author.id)
    gambling_stats = data.get("gambling", {})
    
    embed = discord.Embed(
        title="🎰 Your Gambling Statistics",
        description="Complete overview of your casino performance",
        color=discord.Color.gold()
    )
    
    games_played = gambling_stats.get('games_played', 0)
    total_won = gambling_stats.get('total_won', 0)
    total_lost = gambling_stats.get('total_lost', 0)
    net_profit = total_won - total_lost
    
    embed.add_field(
        name="🎯 Performance Overview",
        value=f"```diff\n{'+ ' if net_profit >= 0 else '- '}Net P&L: ${abs(net_profit):,.2f}\n+ Total Won: ${total_won:,.2f}\n- Total Lost: ${total_lost:,.2f}\nGames Played: {games_played}```",
        inline=False
    )
    
    if games_played > 0:
        win_rate = (total_won / (total_won + total_lost) * 100) if (total_won + total_lost) > 0 else 0
        avg_bet = (total_won + total_lost) / games_played if games_played > 0 else 0
        
        embed.add_field(
            name="📊 Statistics",
            value=f"**Win Rate:** {win_rate:.1f}%\n**Average Bet:** ${avg_bet:,.2f}\n**Biggest Win:** ${gambling_stats.get('biggest_win', 0):,.2f}",
            inline=True
        )
    
    embed.set_footer(text="Remember to gamble responsibly!")
    await ctx.send(embed=embed)

class AnalyticsView(ui.View):
    def __init__(self, user_id):
        super().__init__(timeout=300)
        self.user_id = user_id
    
    @ui.button(label='🔄 Refresh Data', style=discord.ButtonStyle.gray, emoji='♻️')
    async def refresh_analytics(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("🚫 This is not your analytics panel!", ephemeral=True)
            return
        # Refresh analytics data
        await interaction.response.send_message("🔄 Analytics refreshed!", ephemeral=True)

# ============ ENHANCED ACHIEVEMENT COMMANDS ============

@bot.tree.command(name="my_achievements", description="View your detailed achievement progress and unlocked badges")
async def my_achievements_detailed(interaction: discord.Interaction):
    """Enhanced achievement viewing with detailed progress"""
    try:
        data = get_user_data(interaction.user.id)
        user_achievements = data.get('achievements', {})
        
        # Calculate current stats for progress tracking
        net_worth = data.get('wallet', 0) + data.get('bank', 0)
        # Add FD value
        for fd in data.get('fds', []):
            if not fd.get('isWithdrawn', False):
                net_worth += fd.get('amount', 0)
        # Add stock value
        for stock in data.get('stocks', {}).values():
            net_worth += stock.get('invested', 0)
        # Add NFT value
        for nft in data.get('nfts', {}).values():
            net_worth += nft.get('value', 0)
        
        streak = data.get('streak', 0)
        total_trades = len(data.get('analytics', {}).get('trading_history', []))
        gambling_stats = data.get('gambling', {})
        nft_count = len(data.get('nfts', {}))
        stock_count = len(data.get('stocks', {}))
        
        embed = discord.Embed(
            title="🏆 Your Achievement Gallery",
            description=f"**{interaction.user.display_name}'s Accomplishments**",
            color=discord.Color.gold()
        )
        
        # Current stats overview
        embed.add_field(
            name="📊 Current Stats",
            value=(
                f"💰 Net Worth: ${net_worth:,.2f}\n"
                f"🔥 Salary Streak: {streak} days\n"
                f"📈 Total Trades: {total_trades}\n"
                f"🖼️ NFTs Owned: {nft_count}\n"
                f"📊 Stocks Owned: {stock_count}"
            ),
            inline=True
        )
        
        # Achievement progress
        progress_text = []
        
        # Net worth achievements
        if net_worth < 10000:
            progress = (net_worth / 10000) * 100
            progress_text.append(f"⭐ Rising Star: {progress:.1f}% (${net_worth:,.0f}/$10K)")
        elif net_worth < 100000:
            progress = (net_worth / 100000) * 100
            progress_text.append(f"💎 Wealthy Investor: {progress:.1f}% (${net_worth:,.0f}/$100K)")
        elif net_worth < 1000000:
            progress = (net_worth / 1000000) * 100
            progress_text.append(f"👑 Millionaire: {progress:.1f}% (${net_worth:,.0f}/$1M)")
        
        # Streak achievement
        if streak < 30:
            progress = (streak / 30) * 100
            progress_text.append(f"🔥 Dedicated Worker: {progress:.1f}% ({streak}/30 days)")
        
        # Trading achievement
        if total_trades < 50:
            progress = (total_trades / 50) * 100
            progress_text.append(f"📈 Active Trader: {progress:.1f}% ({total_trades}/50 trades)")
        
        # Portfolio diversification
        if stock_count < 10:
            progress = (stock_count / 10) * 100
            progress_text.append(f"🎯 Diversification Master: {progress:.1f}% ({stock_count}/10 stocks)")
        
        # NFT collection
        if nft_count < 25:
            progress = (nft_count / 25) * 100
            progress_text.append(f"🖼️ NFT Collector: {progress:.1f}% ({nft_count}/25 NFTs)")
        
        if progress_text:
            embed.add_field(
                name="🎯 Next Achievements",
                value="\n".join(progress_text[:5]),
                inline=True
            )
        
        # Unlocked achievements
        if user_achievements:
            unlocked_text = []
            achievement_emojis = {
                'first_investment': '🌱',
                'net_worth_10k': '⭐',
                'net_worth_100k': '💎',
                'net_worth_1m': '👑',
                'trades_50': '📈',
                'streak_30': '🔥',
                'diversified_portfolio': '🎯',
                'casino_high_roller': '🎰',
                'nft_collector': '🖼️'
            }
            
            # Sort by earned date
            sorted_achievements = sorted(
                user_achievements.items(),
                key=lambda x: x[1].get('earned_at', ''),
                reverse=True
            )
            
            for achievement_id, achievement_data in sorted_achievements[:8]:
                emoji = achievement_emojis.get(achievement_id, '🏆')
                name = achievement_data.get('name', achievement_id.replace('_', ' ').title())
                earned_date = achievement_data.get('earned_at', '')
                if earned_date:
                    try:
                        date_obj = datetime.fromisoformat(earned_date)
                        date_str = date_obj.strftime('%m/%d/%y')
                    except:
                        date_str = 'Recently'
                else:
                    date_str = 'Recently'
                
                unlocked_text.append(f"{emoji} **{name}** ({date_str})")
            
            embed.add_field(
                name=f"🏅 Unlocked Achievements ({len(user_achievements)})",
                value="\n".join(unlocked_text) if unlocked_text else "No achievements yet",
                inline=False
            )
        else:
            embed.add_field(
                name="🚀 Get Started!",
                value="Complete your first investment, claim salary, or play casino games to start earning achievements!",
                inline=False
            )
        
        # Achievement tips
        embed.add_field(
            name="💡 Achievement Tips",
            value=(
                "• Claim salary daily to build streaks\n"
                "• Diversify your portfolio with different stocks\n"
                "• Try casino games and NFT collecting\n"
                "• Invest regularly to grow your net worth"
            ),
            inline=False
        )
        
        embed.set_footer(text="Use /achievements for interactive achievement browser")
        
        await interaction.response.send_message(embed=embed, ephemeral=True)
        
    except Exception as e:
        await interaction.response.send_message("❌ Error loading your achievements!", ephemeral=True)

@bot.command(name="my_achievements", aliases=["myach", "mybadges"])
async def my_achievements_prefix(ctx):
    """Prefix version of detailed achievements command"""
    try:
        data = get_user_data(ctx.author.id)
        user_achievements = data.get('achievements', {})
        
        # Calculate stats
        net_worth = data.get('wallet', 0) + data.get('bank', 0)
        for fd in data.get('fds', []):
            if not fd.get('isWithdrawn', False):
                net_worth += fd.get('amount', 0)
        for stock in data.get('stocks', {}).values():
            net_worth += stock.get('invested', 0)
        for nft in data.get('nfts', {}).values():
            net_worth += nft.get('value', 0)
        
        embed = discord.Embed(
            title="🏆 Your Achievements",
            description=f"**{ctx.author.display_name}'s Progress**",
            color=discord.Color.gold()
        )
        
        if user_achievements:
            achievement_list = []
            for achievement_id, achievement_data in user_achievements.items():
                name = achievement_data.get('name', achievement_id.replace('_', ' ').title())
                achievement_list.append(f"🏆 {name}")
            
            embed.add_field(
                name=f"Unlocked ({len(user_achievements)})",
                value="\n".join(achievement_list[:10]) + ("\n...and more!" if len(achievement_list) > 10 else ""),
                inline=False
            )
        else:
            embed.add_field(
                name="🚀 No Achievements Yet",
                value="Start investing, claim salary, or try casino games to earn your first achievements!",
                inline=False
            )
        
        embed.add_field(
            name="📊 Current Stats",
            value=f"💰 Net Worth: ${net_worth:,.2f}\n🔥 Streak: {data.get('streak', 0)} days",
            inline=True
        )
        
        await ctx.send(embed=embed)
        
    except Exception as e:
        await ctx.send("❌ Error loading achievements!")

# Achievement System Functions
def calculate_net_worth_for_achievements(user_data):
    """Calculate user's total net worth for achievements"""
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
        data = get_user_data(user_id)
        user_achievements = data.get('achievements', {})
        newly_earned = []
        
        # Calculate current stats
        net_worth = calculate_net_worth_for_achievements(data)
        stocks = data.get('stocks', {})
        streak = data.get('streak', 0)
        trading_history = data.get('analytics', {}).get('trading_history', [])
        gambling_stats = data.get('gambling', {})
        nfts = data.get('nfts', {})
        
        # Achievement definitions
        achievements_db = {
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
        
        # Check achievements
        achievements_to_check = [
            ('first_investment', len(stocks) > 0),
            ('net_worth_10k', net_worth >= 10000),
            ('net_worth_100k', net_worth >= 100000),
            ('net_worth_1m', net_worth >= 1000000),
            ('trades_50', len(trading_history) >= 50),
            ('streak_30', streak >= 30),
            ('diversified_portfolio', len(stocks) >= 10),
            ('casino_high_roller', gambling_stats.get('highest_bet', 0) >= 10000),
            ('nft_collector', len(nfts) >= 25)
        ]
        
        for achievement_id, condition in achievements_to_check:
            if achievement_id not in user_achievements and condition:
                # Award achievement
                achievement = achievements_db[achievement_id]
                user_achievements[achievement_id] = {
                    'earned_at': datetime.now(timezone.utc).isoformat(),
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
            update_user_data(user_id, data)
        
        return newly_earned
        
    except Exception as e:
        print(f"Error checking achievements for user {user_id}: {e}")
        return []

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
            description="Complete these challenges to earn rewards!",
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
        
        await interaction.response.send_message(embed=embed, ephemeral=True)
        
    except Exception as e:
        await interaction.response.send_message("❌ Error loading achievements!", ephemeral=True)
        print(f"Achievement list error: {e}")

@bot.tree.command(name="achievement_info", description="Get detailed information about a specific achievement")
@app_commands.describe(achievement="Name or ID of the achievement to view")
async def achievement_info(interaction: discord.Interaction, achievement: str):
    """Get detailed info about a specific achievement"""
    try:
        # Define achievement database
        achievements_db = {
            "first_investment": {
                "name": "First Steps",
                "description": "Make your first stock investment",
                "emoji": "🌱",
                "reward_coins": 1000,
                "reward_gems": 10,
                "category": "trading",
                "rarity": "common",
                "tip": "Use !invest or /invest to buy your first stock!"
            },
            "net_worth_10k": {
                "name": "Rising Star",
                "description": "Reach $10,000 net worth",
                "emoji": "⭐",
                "reward_coins": 2500,
                "reward_gems": 25,
                "category": "wealth",
                "rarity": "uncommon",
                "tip": "Combine wallet, bank, FDs, stocks, and NFTs to reach $10K total value"
            },
            "net_worth_100k": {
                "name": "Wealthy Investor",
                "description": "Reach $100,000 net worth",
                "emoji": "💎",
                "reward_coins": 10000,
                "reward_gems": 100,
                "category": "wealth",
                "rarity": "rare",
                "tip": "Focus on high-value investments and smart trading strategies"
            },
            "net_worth_1m": {
                "name": "Millionaire",
                "description": "Reach $1,000,000 net worth",
                "emoji": "👑",
                "reward_coins": 50000,
                "reward_gems": 500,
                "category": "wealth",
                "rarity": "legendary",
                "tip": "Master all aspects of the economy: stocks, FDs, NFTs, and automation"
            },
            "trades_50": {
                "name": "Active Trader",
                "description": "Complete 50 stock trades",
                "emoji": "📈",
                "reward_coins": 5000,
                "reward_gems": 50,
                "category": "trading",
                "rarity": "uncommon",
                "tip": "Buy and sell stocks frequently to rack up trade count"
            },
            "streak_30": {
                "name": "Dedicated Worker",
                "description": "Maintain 30-day salary streak",
                "emoji": "🔥",
                "reward_coins": 7500,
                "reward_gems": 75,
                "category": "consistency",
                "rarity": "rare",
                "tip": "Claim salary every day within 24 hours of your last claim"
            },
            "diversified_portfolio": {
                "name": "Diversification Master",
                "description": "Own stocks in 10 different companies",
                "emoji": "🎯",
                "reward_coins": 8000,
                "reward_gems": 80,
                "category": "strategy",
                "rarity": "rare",
                "tip": "Invest in AAPL, MSFT, GOOGL, TSLA, NVDA, AMZN, and more!"
            },
            "casino_high_roller": {
                "name": "High Roller",
                "description": "Bet $10,000+ in a single casino game",
                "emoji": "🎰",
                "reward_coins": 5000,
                "reward_gems": 50,
                "category": "gambling",
                "rarity": "uncommon",
                "tip": "Try slots, roulette, or blackjack with a big bet!"
            },
            "nft_collector": {
                "name": "NFT Collector",
                "description": "Own 25 NFTs",
                "emoji": "🖼️",
                "reward_coins": 12000,
                "reward_gems": 120,
                "category": "collecting",
                "rarity": "epic",
                "tip": "Use !nft_mint or open loot boxes to collect NFTs"
            }
        }
        
        # Find achievement by name or ID
        found_achievement = None
        found_id = None
        
        # Direct ID match
        if achievement.lower() in achievements_db:
            found_achievement = achievements_db[achievement.lower()]
            found_id = achievement.lower()
        else:
            # Search by name
            for ach_id, ach_data in achievements_db.items():
                if achievement.lower() in ach_data['name'].lower():
                    found_achievement = ach_data
                    found_id = ach_id
                    break
        
        if not found_achievement:
            # Show available achievements
            available = "\n".join([f"• {data['name']} ({ach_id})" for ach_id, data in achievements_db.items()])
            await interaction.response.send_message(
                f"❌ Achievement '{achievement}' not found!\n\n**Available achievements:**\n{available}",
                ephemeral=True
            )
            return
        
        # Check if user has this achievement
        user_data = get_user_data(interaction.user.id)
        user_achievements = user_data.get('achievements', {})
        has_achievement = found_id in user_achievements
        
        # Create detailed embed
        rarity_colors = {
            'common': discord.Color.light_grey(),
            'uncommon': discord.Color.green(),
            'rare': discord.Color.blue(),
            'epic': discord.Color.purple(),
            'legendary': discord.Color.gold()
        }
        
        embed = discord.Embed(
            title=f"{found_achievement['emoji']} {found_achievement['name']}",
            description=found_achievement['description'],
            color=rarity_colors.get(found_achievement['rarity'], discord.Color.gold())
        )
        
        embed.add_field(
            name="🏷️ Details",
            value=(
                f"**Category:** {found_achievement['category'].title()}\n"
                f"**Rarity:** {found_achievement['rarity'].title()}\n"
                f"**Status:** {'✅ Unlocked' if has_achievement else '🔒 Locked'}"
            ),
            inline=True
        )
        
        embed.add_field(
            name="🎁 Rewards",
            value=(
                f"💰 ${found_achievement['reward_coins']:,}\n"
                f"💎 {found_achievement['reward_gems']} gems"
            ),
            inline=True
        )
        
        embed.add_field(
            name="💡 How to Unlock",
            value=found_achievement['tip'],
            inline=False
        )
        
        if has_achievement:
            earned_data = user_achievements[found_id]
            earned_date = earned_data.get('earned_at', '')
            if earned_date:
                try:
                    date_obj = datetime.fromisoformat(earned_date)
                    date_str = date_obj.strftime('%B %d, %Y at %H:%M UTC')
                    embed.add_field(
                        name="🗓️ Earned On",
                        value=date_str,
                        inline=False
                    )
                except:
                    pass
        
        await interaction.response.send_message(embed=embed, ephemeral=True)
        
    except Exception as e:
        await interaction.response.send_message("❌ Error loading achievement information!", ephemeral=True)

@bot.command(name="achievement_info", aliases=["achinfo"])
async def achievement_info_prefix(ctx, *, achievement_name=None):
    """Prefix version - Get info about a specific achievement"""
    if not achievement_name:
        await ctx.send("❌ Usage: `!achievement_info <achievement_name>`\nExample: `!achievement_info first steps`")
        return
    
    # Use the slash command logic (simplified)
    try:
        achievements_list = [
            "first_investment (First Steps)",
            "net_worth_10k (Rising Star)", 
            "net_worth_100k (Wealthy Investor)",
            "net_worth_1m (Millionaire)",
            "trades_50 (Active Trader)",
            "streak_30 (Dedicated Worker)",
            "diversified_portfolio (Diversification Master)",
            "casino_high_roller (High Roller)",
            "nft_collector (NFT Collector)"
        ]
        
        embed = discord.Embed(
            title="🏆 Achievement Information",
            description=f"Looking for: '{achievement_name}'\n\nUse `/achievement_info` for detailed info!",
            color=discord.Color.gold()
        )
        
        embed.add_field(
            name="📋 Available Achievements",
            value="\n".join([f"• {ach}" for ach in achievements_list]),
            inline=False
        )
        
        await ctx.send(embed=embed)
        
    except Exception as e:
        await ctx.send("❌ Error loading achievement list!")

# ============ MISSING FUNCTIONS ============

async def browse_marketplace_listings(interaction, user_id):
    """Browse available NFT listings in the marketplace"""
    marketplace_ref = db.reference('marketplace')
    marketplace_data = marketplace_ref.get() or {}
    
    active_listings = [item for item in marketplace_data.values() if item.get('status') == 'active']
    
    if not active_listings:
        embed = discord.Embed(
            title="🏪 Empty Marketplace",
            description="No NFTs are currently listed for sale.",
            color=discord.Color.orange()
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)
        return
    
    # Sort by price
    active_listings.sort(key=lambda x: x.get('price', 0))
    
    embed = discord.Embed(
        title="🏪 NFT Marketplace Listings",
        description=f"**{len(active_listings)}** NFTs available for purchase",
        color=discord.Color.blue()
    )
    
    # Show first 5 listings
    for i, listing in enumerate(active_listings[:5]):
        nft = listing.get('nft', {})
        rarity_info = NFT_RARITIES.get(nft.get('rarity', 'Common'), NFT_RARITIES['Common'])
        
        embed.add_field(
            name=f"{rarity_info['emoji']} {nft.get('name', 'Unknown NFT')}",
            value=(
                f"**Price:** ${listing.get('price', 0):,.2f}\n"
                f"**Seller:** {listing.get('seller_name', 'Unknown')}\n"
                f"**Rarity:** {nft.get('rarity', 'Common')}"
            ),
            inline=True
        )
    
    await interaction.response.send_message(embed=embed, ephemeral=True)

class CreateAuctionModal(ui.Modal, title='🎨 Create NFT Auction'):
    nft_id = ui.TextInput(label='NFT ID', placeholder='Enter NFT ID to auction', max_length=20)
    starting_bid = ui.TextInput(label='Starting Bid', placeholder='Enter starting bid in $', max_length=20)
    duration = ui.TextInput(label='Duration (hours)', placeholder='1-24 hours', max_length=3)
    
    async def on_submit(self, interaction: discord.Interaction):
        await interaction.response.send_message("🚧 Auction system coming soon!", ephemeral=True)

async def start_blackjack_game(interaction, user_id):
    """Start a blackjack game"""
    embed = discord.Embed(
        title="🃏 Blackjack Game",
        description="Coming soon! A full blackjack implementation with dealer AI.",
        color=discord.Color.dark_gray()
    )
    
    embed.add_field(
        name="💡 How it will work",
        value=(
            "• Place your bet\n"
            "• Receive 2 cards, dealer gets 1 face up, 1 face down\n"
            "• Hit, stand, double down, or split\n"
            "• Beat the dealer without going over 21"
        ),
        inline=False
    )
    
    await interaction.response.send_message(embed=embed, ephemeral=True)

@bot.command(aliases=['bal'])
async def balance(ctx):
    embed, view = create_balance_embed_and_view(ctx.author.id)
    if view:
        await ctx.send(embed=embed, view=view)
    else:
        await ctx.send(embed=embed)


@bot.command(aliases=['dbk'])
async def deposit_bank(ctx, amount):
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
    data['wallet'] -= parsed_amount
    data['bank'] += parsed_amount
    update_user_data(ctx.author.id, data)
    await ctx.send(f"Deposited ${parsed_amount:,.2f} into bank.")

@bot.command(aliases=['wbk'])
async def withdraw_bank(ctx, amount):
    try:
        parsed_amount = parse_amount(amount)
        if parsed_amount <= 0:
            await ctx.send("Amount must be positive.")
            return
    except ValueError as e:
        await ctx.send(f"Invalid amount format. Use numbers or k/m/b/t suffixes (e.g., 5k, 2.5m, 1b)")
        return
    
    data = get_user_data(ctx.author.id)
    if data['bank'] < parsed_amount:
        await ctx.send(f"Insufficient bank balance. You have ${data['bank']:,.2f}")
        return
    data['bank'] -= parsed_amount
    data['wallet'] += parsed_amount
    update_user_data(ctx.author.id, data)
    await ctx.send(f"Withdrew ${parsed_amount:,.2f} from bank to wallet.")


@bot.command(aliases=['dfd'])
async def deposit_fd(ctx, amount, duration: int = 7):
    """
    Deposit money into a Fixed Deposit. Optionally specify duration in days (default 7).
    Usage: !deposit_fd <amount> [duration]
    """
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
    if duration < 1 or duration > 365:
        await ctx.send("Duration must be between 1 and 365 days.")
        return
    # Interest rate by duration
    if duration < 30:
        rate = 0.05
    elif duration < 60:
        rate = 0.07
    else:
        rate = 0.10
    now = datetime.utcnow()
    mature_time = now + timedelta(days=duration)
    fd_obj = {
        "amount": parsed_amount,
        "interestRate": rate,
        "duration": duration,
        "startTime": now.isoformat(),
        "matureTime": mature_time.isoformat(),
        "isWithdrawn": False
    }
    data['wallet'] -= parsed_amount
    data.setdefault("fds", []).append(fd_obj)
    update_user_data(ctx.author.id, data)
    await ctx.send(f"FD created: ${parsed_amount:,.2f} for {duration}d at {rate*100:.2f}%/day. Matures on {mature_time.date()}.")


# --- FD WITHDRAWAL LOGIC FOR SINGLE FD WITH EARLY PENALTY ---
def withdraw_single_fd(user_data, fd_index, penalty_rate=0.20):
    """
    Withdraw a specific FD by index for a user, applying early withdrawal penalty if not matured.
    Returns a tuple: (success, message, fd_result or None)
    fd_result: dict with fd info, payout, penalty_applied (bool), penalty_amount
    """
    now = datetime.utcnow()
    fds = user_data.get("fds", [])
    if fd_index < 0 or fd_index >= len(fds):
        return False, "Invalid FD number.", None
    fd = fds[fd_index]
    if fd.get("isWithdrawn", False):
        return False, "This FD is already withdrawn.", None
    amount = fd.get("amount", 0)
    interest_rate = fd.get("interestRate", fd.get("rate", 0.05))
    duration = fd.get("duration", 7)
    mature_time = fd.get("matureTime")
    if isinstance(mature_time, str):
        try:
            mature_time = datetime.fromisoformat(mature_time)
        except Exception:
            mature_time = None
    # Attempt to reconstruct mature_time if missing/invalid
    if not mature_time:
        # Try to reconstruct from startTime/start and duration
        start_str = fd.get("startTime") or fd.get("start") or fd.get("fd_timestamp")
        try:
            start = datetime.fromisoformat(start_str) if start_str else None
        except Exception:
            start = None
        if start and duration:
            mature_time = start + timedelta(days=duration)
            fd["matureTime"] = mature_time.isoformat()
        else:
            # Mark as withdrawn and skip
            fd["isWithdrawn"] = True
            return False, "This FD is legacy/corrupted and has been skipped. It cannot be withdrawn.", None
    # Check maturity
    if now >= mature_time:
        payout = amount * ((1 + interest_rate) ** duration)
        penalty_applied = False
        penalty_amount = 0
    else:
        penalty_amount = amount * penalty_rate
        payout = amount - penalty_amount
        penalty_applied = True
    fd["isWithdrawn"] = True
    user_data["wallet"] += payout
    fd_result = {
        "fd": fd,
        "payout": payout,
        "penalty_applied": penalty_applied,
        "penalty_amount": penalty_amount
    }
    return True, None, fd_result

# --- FD WITHDRAWAL LOGIC WITH EARLY PENALTY ---
def withdraw_fd(user_data, penalty_rate=0.20):
    """
    Withdraw all non-withdrawn FDs for a user, applying early withdrawal penalty if not matured.
    Returns a tuple: (total_payout, list_of_fd_results)
    Each fd_result: dict with fd info, payout, penalty_applied (bool), penalty_amount
    """
    now = datetime.utcnow()
    total_payout = 0
    fd_results = []
    for fd in user_data.get("fds", []):
        if fd.get("isWithdrawn", False):
            continue
        amount = fd.get("amount", 0)
        interest_rate = fd.get("interestRate", fd.get("rate", 0.05))
        duration = fd.get("duration", 7)
        mature_time = fd.get("matureTime")
        if isinstance(mature_time, str):
            mature_time = datetime.fromisoformat(mature_time)
        # Check maturity
        if now >= mature_time:
            payout = amount * ((1 + interest_rate) ** duration)
            penalty_applied = False
            penalty_amount = 0
        else:
            penalty_amount = amount * penalty_rate
            payout = amount - penalty_amount
            penalty_applied = True
        fd["isWithdrawn"] = True
        total_payout += payout
        fd_results.append({
            "fd": fd,
            "payout": payout,
            "penalty_applied": penalty_applied,
            "penalty_amount": penalty_amount
        })
    user_data["wallet"] += total_payout
    return total_payout, fd_results


# Withdraw a specific FD by number (classic command)
# FD Management UI Components
class FDManagementView(ui.View):
    def __init__(self, user_id):
        super().__init__(timeout=300)
        self.user_id = user_id

    @ui.button(label='💰 Create New FD', style=discord.ButtonStyle.green, emoji='🏦')
    async def create_fd(self, interaction: discord.Interaction, _: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your FD panel!", ephemeral=True)
            return
        await interaction.response.send_modal(CreateFDModal())

    @ui.button(label='🔄 Refresh FDs', style=discord.ButtonStyle.gray, emoji='♻️', row=2)
    async def refresh_fds(self, interaction: discord.Interaction, _: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your FD panel!", ephemeral=True)
            return
        embed, view = create_fd_embed_and_view(interaction.user.id)
        await interaction.response.edit_message(embed=embed, view=view)

    @ui.select(placeholder="Select an FD to withdraw...", min_values=1, max_values=1)
    async def select_fd_to_withdraw(self, interaction: discord.Interaction, select: ui.Select):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your FD panel!", ephemeral=True)
            return
        
        fd_index = int(select.values[0])
        data = get_user_data(interaction.user.id)
        success, error_msg, fd_result = withdraw_single_fd(data, fd_index)
        
        if not success:
            await interaction.response.send_message(error_msg, ephemeral=True)
            return
            
        update_user_data(interaction.user.id, data)
        fd = fd_result["fd"]
        
        if fd_result["penalty_applied"]:
            msg = (
                f"⚠️ **Early Withdrawal Completed**\n"
                f"FD#{fd_index+1}: ${fd['amount']:.2f} → ${fd_result['payout']:.2f}\n"
                f"Penalty Applied: -${fd_result['penalty_amount']:.2f} (20%)\n"
                f"💵 Amount added to wallet: ${fd_result['payout']:.2f}"
            )
        else:
            msg = (
                f"✅ **FD Withdrawal Completed**\n"
                f"FD#{fd_index+1}: ${fd['amount']:.2f} → ${fd_result['payout']:.2f}\n"
                f"Duration: {fd['duration']}d @ {fd['interestRate']*100:.2f}%/day\n"
                f"💵 Amount added to wallet: ${fd_result['payout']:.2f}"
            )
        
        await interaction.response.send_message(msg, ephemeral=True)
        
        # Refresh the FD view
        embed, view = create_fd_embed_and_view(interaction.user.id)
        await interaction.edit_original_response(embed=embed, view=view)

class CreateFDModal(ui.Modal, title='Create Fixed Deposit'):
    amount = ui.TextInput(label='Amount to Deposit', placeholder='Enter amount (e.g., 1000, 10k, 5m)', max_length=20)
    duration = ui.TextInput(label='Duration (days)', placeholder='Enter days (7-365, default: 7)', max_length=3, required=False)

    async def on_submit(self, interaction: discord.Interaction):
        try:
            fd_amount = parse_amount(self.amount.value)
            fd_duration = int(self.duration.value) if self.duration.value else 7
            
            if fd_amount <= 0:
                await interaction.response.send_message("Amount must be positive!", ephemeral=True)
                return
            if fd_duration < 1 or fd_duration > 365:
                await interaction.response.send_message("Duration must be between 1 and 365 days!", ephemeral=True)
                return
            
            data = get_user_data(interaction.user.id)
            if data['wallet'] < fd_amount:
                await interaction.response.send_message(f"Insufficient wallet balance! You have ${data['wallet']:,.2f}", ephemeral=True)
                return
            
            # Interest rate by duration
            if fd_duration < 30:
                rate = 0.05
            elif fd_duration < 60:
                rate = 0.07
            else:
                rate = 0.10
            
            now = datetime.utcnow()
            mature_time = now + timedelta(days=fd_duration)
            fd_obj = {
                "amount": fd_amount,
                "interestRate": rate,
                "duration": fd_duration,
                "startTime": now.isoformat(),
                "matureTime": mature_time.isoformat(),
                "isWithdrawn": False
            }
            
            data['wallet'] -= fd_amount
            data.setdefault("fds", []).append(fd_obj)
            update_user_data(interaction.user.id, data)
            
            payout = fd_amount * ((1 + rate) ** fd_duration)
            await interaction.response.send_message(
                f"✅ **FD Created Successfully!**\n"
                f"💰 Amount: ${fd_amount:,.2f}\n"
                f"📅 Duration: {fd_duration} days\n"
                f"📈 Rate: {rate*100:.1f}% per day\n"
                f"🎯 Expected Payout: ${payout:,.2f}\n"
                f"🗓️ Matures: {mature_time.strftime('%Y-%m-%d %H:%M UTC')}", 
                ephemeral=True
            )
        except ValueError:
            await interaction.response.send_message("Please enter valid numbers!", ephemeral=True)

def create_fd_embed_and_view(user_id):
    data = get_user_data(user_id)
    fds = data.get("fds", [])
    active_fds = [fd for fd in fds if not fd.get("isWithdrawn", False)]
    
    embed = discord.Embed(
        title="📈 Fixed Deposit Management",
        description=f"You have **{len(active_fds)}** active Fixed Deposits",
        color=discord.Color.blue()
    )
    
    if not active_fds:
        embed.add_field(
            name="🚨 No Active FDs",
            value="You don't have any active Fixed Deposits.\nUse the button below to create your first FD!",
            inline=False
        )
        view = FDManagementView(user_id)
        return embed, view
    
    now = datetime.utcnow()
    total_invested = 0
    total_matured_value = 0
    matured_count = 0
    
    fd_details = []
    select_options = []
    
    for i, fd in enumerate(active_fds):
        amount = fd.get("amount", 0)
        duration = fd.get("duration", 7)
        rate = fd.get("interestRate", 0.05)
        mature_str = fd.get("matureTime")
        
        total_invested += amount
        
        try:
            mature_time = datetime.fromisoformat(mature_str)
            days_left = max(0, (mature_time - now).days)
            hours_left = max(0, int((mature_time - now).total_seconds() / 3600)) % 24
            
            if now >= mature_time:
                status = "✅ **MATURED**"
                matured_count += 1
                payout = amount * ((1 + rate) ** duration)
                total_matured_value += payout
            else:
                status = f"🕒 {days_left}d {hours_left}h left"
                payout = amount * ((1 + rate) ** duration)
            
            fd_details.append(
                f"**FD #{i+1}** - ${amount:,.2f}\n"
                f"📅 {duration}d @ {rate*100:.1f}%/d\n"
                f"{status}\n"
                f"🎯 Payout: ${payout:,.2f}"
            )
            
            # Add to select menu (max 25 options)
            if len(select_options) < 25:
                fd_index = next(j for j, original_fd in enumerate(fds) if original_fd is fd)
                select_options.append(
                    discord.SelectOption(
                        label=f"FD #{i+1} - ${amount:,.0f}",
                        description=f"{duration}d @ {rate*100:.1f}%/d | {status.replace('**', '').replace('✅ ', '').replace('🕒 ', '')}",
                        value=str(fd_index),
                        emoji="✅" if now >= mature_time else "🕒"
                    )
                )
                
        except Exception:
            fd_details.append(f"**FD #{i+1}** - ${amount:,.2f} (Legacy FD)")
    
    # Add FD details to embed (split into multiple fields if needed)
    for i in range(0, len(fd_details), 3):
        field_value = "\n\n".join(fd_details[i:i+3])
        embed.add_field(
            name=f"💼 Fixed Deposits {i+1}-{min(i+3, len(fd_details))}",
            value=field_value,
            inline=True
        )
    
    embed.add_field(
        name="📊 Summary",
        value=(
            f"**Total Invested:** ${total_invested:,.2f}\n"
            f"**Matured FDs:** {matured_count}\n"
            f"**Matured Value:** ${total_matured_value:,.2f}"
        ),
        inline=False
    )
    
    embed.set_footer(text="Create new FDs or withdraw matured ones using the buttons below")
    
    view = FDManagementView(user_id)
    if select_options:
        view.select_fd_to_withdraw.options = select_options
    
    return embed, view

@bot.command(aliases=['wfd'])
async def withdraw_fd(ctx, fd_number: int = None):
    if fd_number is None:
        # Show interactive FD management panel
        embed, view = create_fd_embed_and_view(ctx.author.id)
        await ctx.send(embed=embed, view=view)
        return
    
    # Legacy support for direct FD number withdrawal
    data = get_user_data(ctx.author.id)
    fds = data.get("fds", [])
    active_fds = [fd for fd in fds if not fd.get("isWithdrawn", False)]
    if not active_fds:
        await ctx.send("You have no active FDs.")
        return
        
    fd_index = fd_number - 1
    success, error_msg, fd_result = withdraw_single_fd(data, fd_index)
    if not success:
        await ctx.send(error_msg)
        return
    update_user_data(ctx.author.id, data)
    fd = fd_result["fd"]
    if fd_result["penalty_applied"]:
        msg = (f"FD#{fd_number}: ${fd['amount']:.2f} → ${fd_result['payout']:.2f} (Early withdrawal, 20% penalty: -${fd_result['penalty_amount']:.2f})")
    else:
        msg = (f"FD#{fd_number}: ${fd['amount']:.2f} → ${fd_result['payout']:.2f} ({fd['duration']}d @ {fd['interestRate']*100:.2f}%/d)")
    await ctx.send(msg)
@bot.command(aliases=['fds'])
async def fd_status(ctx):
    """Show detailed status of all your Fixed Deposits"""
    data = get_user_data(ctx.author.id)
    fds = data.get("fds", [])
    active_fds = [fd for fd in fds if not fd.get("isWithdrawn", False)]
    
    if not active_fds:
        embed = discord.Embed(
            title="📈 Your Fixed Deposits",
            description="You don't have any active Fixed Deposits.",
            color=discord.Color.orange()
        )
        embed.add_field(
            name="🚀 Get Started",
            value="Use `!deposit_fd <amount> [duration]` or `!dfd <amount> [duration]` to create your first FD!",
            inline=False
        )
        view = FDManagementView(ctx.author.id)
        await ctx.send(embed=embed, view=view)
        return
    
    embed = discord.Embed(
        title="📈 Your Fixed Deposits - Detailed Status",
        description=f"You have **{len(active_fds)}** active Fixed Deposits",
        color=discord.Color.blue()
    )
    
    now = datetime.utcnow()
    total_invested = 0
    total_matured_value = 0
    matured_count = 0
    
    for i, fd in enumerate(active_fds):
        amount = fd.get("amount", 0)
        duration = fd.get("duration", 7)
        rate = fd.get("interestRate", 0.05)
        mature_str = fd.get("matureTime")
        start_str = fd.get("startTime")
        
        total_invested += amount
        
        try:
            mature_time = datetime.fromisoformat(mature_str)
            start_time = datetime.fromisoformat(start_str) if start_str else None
            
            days_left = max(0, (mature_time - now).days)
            hours_left = max(0, int((mature_time - now).total_seconds() / 3600)) % 24
            
            expected_payout = amount * ((1 + rate) ** duration)
            
            if now >= mature_time:
                status_emoji = "✅"
                status_text = "**MATURED - Ready to withdraw!**"
                matured_count += 1
                total_matured_value += expected_payout
            else:
                status_emoji = "🕒"
                if days_left > 0:
                    status_text = f"**{days_left} days, {hours_left} hours remaining**"
                else:
                    status_text = f"**{hours_left} hours remaining**"
            
            # Calculate progress
            if start_time:
                total_duration = (mature_time - start_time).total_seconds()
                elapsed = (now - start_time).total_seconds()
                progress = min(100, max(0, (elapsed / total_duration) * 100))
                progress_bar = create_progress_bar(progress)
            else:
                progress_bar = "Progress unavailable"
            
            # Find original FD index for withdrawal reference
            original_index = next(j for j, original_fd in enumerate(fds) if original_fd is fd)
            
            fd_info = (
                f"{status_emoji} **FD #{original_index + 1}**\n"
                f"💰 **Principal:** ${amount:,.2f}\n"
                f"📅 **Duration:** {duration} days\n"
                f"📈 **Rate:** {rate*100:.1f}% per day\n"
                f"🎯 **Expected Payout:** ${expected_payout:,.2f}\n"
                f"📊 **Progress:** {progress_bar}\n"
                f"🕰️ **Status:** {status_text}\n"
                f"📝 **Withdraw Command:** `!wfd {original_index + 1}`"
            )
            
            embed.add_field(
                name=f"Fixed Deposit #{original_index + 1}",
                value=fd_info,
                inline=True
            )
            
        except Exception as e:
            # Handle legacy or corrupted FDs
            original_index = next(j for j, original_fd in enumerate(fds) if original_fd is fd)
            embed.add_field(
                name=f"FD #{original_index + 1} (Legacy)",
                value=f"⚠️ **Amount:** ${amount:,.2f}\n**Status:** Legacy FD - details unavailable",
                inline=True
            )
    
    # Add summary
    embed.add_field(
        name="📋 Summary",
        value=(
            f"💰 **Total Invested:** ${total_invested:,.2f}\n"
            f"✅ **Matured FDs:** {matured_count}\n"
            f"💵 **Matured Value:** ${total_matured_value:,.2f}\n"
            f"🕒 **Active FDs:** {len(active_fds) - matured_count}"
        ),
        inline=False
    )
    
    embed.set_footer(text="Use !wfd <number> to withdraw a specific FD • Use !dfd <amount> [days] to create new FDs")
    await ctx.send(embed=embed)

def create_progress_bar(percentage, length=10):
    """Create a visual progress bar"""
    filled = int(length * percentage / 100)
    bar = '█' * filled + '░' * (length - filled)
    return f"{bar} {percentage:.1f}%"

@bot.command()
async def stock(ctx, symbol: str):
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

# Stock Investment UI Components
class StockInvestmentView(ui.View):
    def __init__(self, user_id):
        super().__init__(timeout=300)
        self.user_id = user_id

    @ui.button(label='💰 Quick Invest', style=discord.ButtonStyle.green, emoji='📈')
    async def quick_invest(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your investment panel!", ephemeral=True)
            return
        await interaction.response.send_modal(QuickInvestModal())

    @ui.button(label='💸 Quick Sell', style=discord.ButtonStyle.red, emoji='📊')
    async def quick_sell(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your investment panel!", ephemeral=True)
            return
        data = get_user_data(interaction.user.id)
        if not data.get('stocks'):
            await interaction.response.send_message("You don't own any stocks to sell!", ephemeral=True)
            return
        await interaction.response.send_modal(QuickSellModal())

    @ui.button(label='🔍 Stock Lookup', style=discord.ButtonStyle.blurple, emoji='📉')
    async def stock_lookup(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your investment panel!", ephemeral=True)
            return
        await interaction.response.send_modal(StockLookupModal())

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
    shares = ui.TextInput(label='Shares to Sell', placeholder='Enter number of shares or "all"', max_length=20)

    async def on_submit(self, interaction: discord.Interaction):
        try:
            sell_symbol = self.symbol.value.upper().strip()
            data = get_user_data(interaction.user.id)
            
            if sell_symbol not in data.get('stocks', {}):
                await interaction.response.send_message(f"You don't own any {sell_symbol} stocks!", ephemeral=True)
                return
            
            stock_info = data['stocks'][sell_symbol]
            total_shares = stock_info['shares']
            
            if self.shares.value.lower().strip() == "all":
                sell_shares = total_shares
            else:
                sell_shares = float(self.shares.value)
            
            if sell_shares <= 0 or sell_shares > total_shares:
                await interaction.response.send_message(f"Invalid share amount! You own {total_shares:.4f} shares of {sell_symbol}", ephemeral=True)
                return
            
            url = f'https://finnhub.io/api/v1/quote?symbol={sell_symbol}&token={FINNHUB_API_KEY}'
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as resp:
                    if resp.status == 200:
                        result = await resp.json()
                        price = result.get('c')
                        if price:
                            proportion = sell_shares / total_shares
                            sale_value = sell_shares * price
                            invested_part = stock_info['invested'] * proportion
                            gain_loss = sale_value - invested_part
                            gain_percent = (gain_loss / invested_part * 100) if invested_part else 0
                            
                            # Track sale in history
                            data.setdefault('stock_sales_history', []).append({
                                'symbol': sell_symbol,
                                'shares_sold': sell_shares,
                                'sale_price': price,
                                'sale_value': sale_value,
                                'invested_part': invested_part,
                                'gain_loss': gain_loss,
                                'gain_percent': gain_percent,
                                'timestamp': datetime.utcnow().isoformat()
                            })
                            
                            data['wallet'] += sale_value
                            stock_info['shares'] -= sell_shares
                            stock_info['invested'] -= invested_part
                            
                            # Always remove stocks with zero or near-zero shares
                            if stock_info['shares'] <= 0.0001:  # Essentially zero
                                del data['stocks'][sell_symbol]
                            
                            update_user_data(interaction.user.id, data)
                            
                            gain_emoji = "📈" if gain_loss >= 0 else "📉"
                            await interaction.response.send_message(
                                f"✅ **Sale Completed!**\n"
                                f"📊 Stock: {sell_symbol}\n"
                                f"💼 Shares Sold: {sell_shares:.4f}\n"
                                f"💰 Sale Price: ${price:.2f} per share\n"
                                f"💵 Sale Value: ${sale_value:,.2f}\n"
                                f"{gain_emoji} Gain/Loss: ${gain_loss:+,.2f} ({gain_percent:+.2f}%)\n"
                                f"💰 New Wallet Balance: ${data['wallet']:,.2f}", 
                                ephemeral=True
                            )
                        else:
                            await interaction.response.send_message(f"Error getting price for {sell_symbol}", ephemeral=True)
                    else:
                        await interaction.response.send_message("Error fetching stock data. Please try again.", ephemeral=True)
        except ValueError:
            await interaction.response.send_message("Please enter valid values!", ephemeral=True)
        except Exception as e:
            await interaction.response.send_message("An error occurred. Please try again.", ephemeral=True)

class StockLookupModal(ui.Modal, title='Stock Price Lookup'):
    symbol = ui.TextInput(label='Stock Symbol', placeholder='Enter symbol (e.g., AAPL, TSLA)', max_length=10)

    async def on_submit(self, interaction: discord.Interaction):
        try:
            lookup_symbol = self.symbol.value.upper().strip()
            
            url = f'https://finnhub.io/api/v1/quote?symbol={lookup_symbol}&token={FINNHUB_API_KEY}'
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as resp:
                    if resp.status == 200:
                        result = await resp.json()
                        current_price = result.get('c')
                        high_price = result.get('h')
                        low_price = result.get('l')
                        open_price = result.get('o')
                        prev_close = result.get('pc')
                        
                        if current_price:
                            change = current_price - prev_close if prev_close else 0
                            change_percent = (change / prev_close * 100) if prev_close else 0
                            change_emoji = "📈" if change >= 0 else "📉"
                            
                            await interaction.response.send_message(
                                f"📉 **{lookup_symbol} Stock Information**\n"
                                f"💰 **Current Price:** ${current_price:.2f}\n"
                                f"{change_emoji} **Change:** ${change:+.2f} ({change_percent:+.2f}%)\n"
                                f"🔄 **Open:** ${open_price:.2f}\n"
                                f"📈 **High:** ${high_price:.2f}\n"
                                f"📉 **Low:** ${low_price:.2f}\n"
                                f"🔙 **Previous Close:** ${prev_close:.2f}", 
                                ephemeral=True
                            )
                        else:
                            await interaction.response.send_message(f"Invalid stock symbol: {lookup_symbol}", ephemeral=True)
                    else:
                        await interaction.response.send_message("Error fetching stock data. Please try again.", ephemeral=True)
        except Exception as e:
            await interaction.response.send_message("An error occurred. Please try again.", ephemeral=True)

@bot.command(aliases=['inv'])
async def invest(ctx, symbol: str = None, amount: float = None):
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
                    
                    # Check for achievements
                    newly_earned = check_and_award_achievements(ctx.author.id)
                    
                    await ctx.send(f"Invested ${parsed_amount:,.2f} in {symbol} at ${price:.2f} per share.")
                    
                    # Notify about new achievements
                    if newly_earned:
                        achievement_names = []
                        for ach_id in newly_earned:
                            if ach_id == 'first_investment':
                                achievement_names.append('🌱 First Steps')
                        if achievement_names:
                            await ctx.send(f"🎉 Achievement unlocked: {', '.join(achievement_names)}!")
                else:
                    await ctx.send("Invalid stock symbol.")
            else:
                await ctx.send("Error fetching stock data.")


@bot.command()
async def sell(ctx, symbol: str, amount_or_shares: str):
    """Sell stocks by shares or dollar amount. Use 'all' to sell all shares."""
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
                'timestamp': datetime.utcnow().isoformat()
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

    try:
        url = f'https://finnhub.io/api/v1/quote?symbol={symbol}&token={FINNHUB_API_KEY}'
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as resp:
                if resp.status != 200:
                    await interaction.response.send_message("❌ Error fetching stock data.", ephemeral=True)
                    return
                result = await resp.json()
                price = result.get('c')
                if not price:
                    await interaction.response.send_message("❌ Invalid stock symbol.", ephemeral=True)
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
                            max_value = total_shares * price
                            await interaction.response.send_message(f"❌ You only have ${max_value:.2f} worth of {symbol} stocks (${dollar_amount:.2f} requested)!", ephemeral=True)
                            return
                    except ValueError:
                        await interaction.response.send_message("❌ Invalid dollar amount format! Use $100 or similar.", ephemeral=True)
                        return
                else:
                    # Selling by shares
                    try:
                        shares_to_sell = float(amount)
                        if shares_to_sell > total_shares + 0.0001:  # Allow small rounding differences
                            await interaction.response.send_message(f"❌ You don't own enough shares of {symbol} to sell {shares_to_sell}. You have {total_shares:.4f} shares.", ephemeral=True)
                            return
                        # If trying to sell slightly more than owned due to precision, sell all
                        if shares_to_sell > total_shares:
                            shares_to_sell = total_shares
                    except ValueError:
                        await interaction.response.send_message("❌ Invalid format! Use number of shares, $amount, or 'all'", ephemeral=True)
                        return

                if shares_to_sell <= 0:
                    await interaction.response.send_message("❌ Must sell a positive amount!", ephemeral=True)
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
                    'timestamp': datetime.utcnow().isoformat()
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
                    description=f"Successfully sold {symbol} stocks",
                    color=discord.Color.green()
                )
                embed.add_field(
                    name="📊 Transaction Details",
                    value=(
                        f"**Stock:** {symbol}\n"
                        f"**Sold:** {sale_type}\n"
                        f"**Price:** ${price:.2f} per share\n"
                        f"**Total Value:** ${value_now:,.2f}"
                    ),
                    inline=True
                )
                embed.add_field(
                    name="💰 Profit/Loss",
                    value=(
                        f"**Gain/Loss:** ${gain:+,.2f}\n"
                        f"**Percentage:** {gain_percent:+.2f}%\n"
                        f"**New Wallet:** ${data['wallet']:,.2f}"
                    ),
                    inline=True
                )
                
                await interaction.response.send_message(embed=embed)
                
    except Exception as e:
        await interaction.response.send_message("❌ An error occurred while processing the sale!", ephemeral=True)
        print(f"Sell slash command error: {e}")


    
# Portfolio UI Components
class PortfolioView(ui.View):
    def __init__(self, user_id, stock_data):
        super().__init__(timeout=300)
        self.user_id = user_id
        self.stock_data = stock_data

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

    @ui.select(placeholder="Select a stock to view details...", min_values=1, max_values=1)
    async def select_stock_details(self, interaction: discord.Interaction, select: ui.Select):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your portfolio!", ephemeral=True)
            return
        
        selected_symbol = select.values[0]
        stock_info = self.stock_data.get(selected_symbol)
        
        if not stock_info:
            await interaction.response.send_message("Stock data not found!", ephemeral=True)
            return
        
        # Fetch current price for detailed view
        try:
            url = f'https://finnhub.io/api/v1/quote?symbol={selected_symbol}&token={FINNHUB_API_KEY}'
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as resp:
                    if resp.status == 200:
                        result = await resp.json()
                        current_price = result.get('c')
                        high_price = result.get('h')
                        low_price = result.get('l')
                        open_price = result.get('o')
                        prev_close = result.get('pc')
                        
                        if current_price:
                            shares = stock_info['shares']
                            invested = stock_info['invested']
                            current_value = shares * current_price
                            gain_loss = current_value - invested
                            gain_percent = (gain_loss / invested * 100) if invested else 0
                            avg_cost = invested / shares if shares else 0
                            
                            change = current_price - prev_close if prev_close else 0
                            change_percent = (change / prev_close * 100) if prev_close else 0
                            change_emoji = "📈" if change >= 0 else "📉"
                            gain_emoji = "📈" if gain_loss >= 0 else "📉"
                            
                            detail_msg = (
                                f"📊 **{selected_symbol} - Detailed View**\n\n"
                                f"💼 **Your Position:**\n"
                                f"• Shares Owned: {shares:.4f}\n"
                                f"• Total Invested: ${invested:,.2f}\n"
                                f"• Average Cost: ${avg_cost:.2f} per share\n"
                                f"• Current Value: ${current_value:,.2f}\n"
                                f"{gain_emoji} **Your P&L:** ${gain_loss:+,.2f} ({gain_percent:+.2f}%)\n\n"
                                f"📉 **Market Data:**\n"
                                f"• Current Price: ${current_price:.2f}\n"
                                f"{change_emoji} Daily Change: ${change:+.2f} ({change_percent:+.2f}%)\n"
                                f"• Day High: ${high_price:.2f}\n"
                                f"• Day Low: ${low_price:.2f}\n"
                                f"• Open: ${open_price:.2f}\n"
                                f"• Previous Close: ${prev_close:.2f}"
                            )
                            
                            await interaction.response.send_message(detail_msg, ephemeral=True)
                        else:
                            await interaction.response.send_message(f"Unable to fetch current data for {selected_symbol}", ephemeral=True)
                    else:
                        await interaction.response.send_message("Error fetching market data", ephemeral=True)
        except Exception as e:
            await interaction.response.send_message("Error processing stock details", ephemeral=True)

async def create_portfolio_embed_and_view(user_id):
    data = get_user_data(user_id)
    
    if not data.get("stocks"):
        embed = discord.Embed(
            title="📊 Your Portfolio",
            description="You don't own any stocks yet!",
            color=discord.Color.orange()
        )
        embed.add_field(
            name="🚀 Get Started",
            value="Use `!invest` or `/invest` to start building your portfolio!",
            inline=False
        )
        view = PortfolioView(user_id, {})
        return embed, view
    
    embed = discord.Embed(
        title="📊 Your Stock Portfolio",
        description="Real-time portfolio performance",
        color=discord.Color.blue()
    )
    
    total_current_value = 0
    total_invested = 0
    stock_details = []
    select_options = []
    successful_stocks = {}
    
    async with aiohttp.ClientSession() as session:
        for symbol, info in data["stocks"].items():
            shares = info.get('shares', 0)
            invested = info.get('invested', 0)
            
            # Skip stocks with zero or near-zero shares
            if shares <= 0.0001:
                continue
            
            try:
                url = f'https://finnhub.io/api/v1/quote?symbol={symbol.upper()}&token={FINNHUB_API_KEY}'
                async with session.get(url) as resp:
                    if resp.status == 200:
                        result = await resp.json()
                        price = result.get('c')
                        prev_close = result.get('pc')
                        
                        if price:
                            current_value = shares * price
                            gain_loss = current_value - invested
                            gain_loss_percent = (gain_loss / invested) * 100 if invested else 0
                            
                            daily_change = price - prev_close if prev_close else 0
                            daily_change_percent = (daily_change / prev_close * 100) if prev_close else 0
                            
                            total_current_value += current_value
                            total_invested += invested
                            
                            gain_emoji = "📈" if gain_loss >= 0 else "📉"
                            daily_emoji = "📈" if daily_change >= 0 else "📉"
                            
                            stock_details.append(
                                f"**{symbol.upper()}** - ${price:.2f} {daily_emoji}\n"
                                f"💼 {shares:.4f} shares\n"
                                f"💰 Value: ${current_value:,.2f}\n"
                                f"{gain_emoji} P&L: ${gain_loss:+,.2f} ({gain_loss_percent:+.2f}%)"
                            )
                            
                            # Add to select menu
                            if len(select_options) < 25:
                                select_options.append(
                                    discord.SelectOption(
                                        label=f"{symbol.upper()} - ${price:.2f}",
                                        description=f"{shares:.2f} shares | P&L: {gain_loss_percent:+.1f}%",
                                        value=symbol,
                                        emoji=gain_emoji
                                    )
                                )
                            
                            successful_stocks[symbol] = {
                                'shares': shares,
                                'invested': invested,
                                'current_price': price,
                                'current_value': current_value,
                                'gain_loss': gain_loss,
                                'gain_percent': gain_loss_percent
                            }
                            
            except Exception:
                # Skip stocks that couldn't be processed
                continue
    
    if not stock_details:
        embed.add_field(
            name="⚠️ Portfolio Error",
            value="Unable to fetch current market data. Please try again later.",
            inline=False
        )
        view = PortfolioView(user_id, {})
        return embed, view
    
    # Add stock details to embed (max 3 per field)
    for i in range(0, len(stock_details), 3):
        field_value = "\n\n".join(stock_details[i:i+3])
        embed.add_field(
            name=f"💼 Holdings {i//3 + 1}",
            value=field_value,
            inline=True
        )
    
    # Portfolio summary
    overall_gain = total_current_value - total_invested
    overall_percent = (overall_gain / total_invested) * 100 if total_invested else 0
    summary_emoji = "📈" if overall_gain >= 0 else "📉"
    
    embed.add_field(
        name="📋 Portfolio Summary",
        value=(
            f"💰 **Total Invested:** ${total_invested:,.2f}\n"
            f"💵 **Current Value:** ${total_current_value:,.2f}\n"
            f"{summary_emoji} **Overall P&L:** ${overall_gain:+,.2f} ({overall_percent:+.2f}%)\n"
            f"📉 **Stocks Owned:** {len(successful_stocks)}"
        ),
        inline=False
    )
    
    embed.set_footer(text="Select a stock from the menu below for detailed analysis")
    embed.timestamp = datetime.utcnow()
    
    # Create view with buttons and select menu
    view = PortfolioView(user_id, successful_stocks)
    if select_options:
        view.select_stock_details.options = select_options
    else:
        view.remove_item(view.select_stock_details)
    
    return embed, view

@bot.command(aliases=['pf'])
async def portfolio(ctx):
    embed, view = await create_portfolio_embed_and_view(ctx.author.id)
    if view:
        await ctx.send(embed=embed, view=view)
    else:
        await ctx.send(embed=embed)

@bot.tree.command(name="portfolio", description="View your detailed stock portfolio with real-time data")
async def portfolio_slash(interaction: discord.Interaction):
    """Slash version of portfolio command"""
    embed, view = await create_portfolio_embed_and_view(interaction.user.id)
    if view:
        await interaction.response.send_message(embed=embed, view=view, ephemeral=True)
    else:
        await interaction.response.send_message(embed=embed, ephemeral=True)

@bot.command(aliases=['sold', 'sales'])
async def sales_history(ctx):
    """View your stock sales history"""
    data = get_user_data(ctx.author.id)
    sales = data.get('stock_sales_history', [])
    
    if not sales:
        embed = discord.Embed(
            title="📊 Stock Sales History",
            description="You haven't sold any stocks yet!",
            color=discord.Color.orange()
        )
        embed.add_field(
            name="🚀 Get Started",
            value="Start investing and selling stocks to see your transaction history here!",
            inline=False
        )
        await ctx.send(embed=embed)
        return
    
    # Sort by timestamp (most recent first)
    sales.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
    
    embed = discord.Embed(
        title="📊 Your Stock Sales History",
        description=f"**{len(sales)}** total stock sales",
        color=discord.Color.blue()
    )
    
    # Show recent sales (last 10)
    recent_sales = sales[:10]
    total_profit = sum(sale.get('gain_loss', 0) for sale in sales)
    total_sales_value = sum(sale.get('sale_value', 0) for sale in sales)
    
    # Add summary
    embed.add_field(
        name="📈 Summary",
        value=(
            f"**Total Sales:** {len(sales)}\n"
            f"**Total Value:** ${total_sales_value:,.2f}\n"
            f"**Total P&L:** ${total_profit:+,.2f}"
        ),
        inline=True
    )
    
    # Add recent transactions
    for i, sale in enumerate(recent_sales[:5]):
        try:
            timestamp = datetime.fromisoformat(sale['timestamp'])
            date_str = timestamp.strftime('%m/%d/%Y')
        except:
            date_str = 'Unknown'
        
        gain_emoji = "📈" if sale.get('gain_loss', 0) >= 0 else "📉"
        
        embed.add_field(
            name=f"{gain_emoji} {sale['symbol']} - {date_str}",
            value=(
                f"**Shares:** {sale['shares_sold']:.2f}\n"
                f"**Price:** ${sale['sale_price']:.2f}\n"
                f"**Value:** ${sale['sale_value']:,.2f}\n"
                f"**P&L:** ${sale['gain_loss']:+,.2f} ({sale['gain_percent']:+.1f}%)"
            ),
            inline=True
        )
    
    if len(sales) > 5:
        embed.set_footer(text=f"Showing 5 of {len(sales)} sales. Use slash commands for more detailed views.")
    
    await ctx.send(embed=embed)

@bot.tree.command(name="sales_history", description="View your stock sales history with detailed analytics")
async def sales_history_slash(interaction: discord.Interaction):
    """Slash version of sales_history command"""
    data = get_user_data(interaction.user.id)
    sales = data.get('stock_sales_history', [])
    
    if not sales:
        embed = discord.Embed(
            title="📊 Stock Sales History",
            description="You haven't sold any stocks yet!",
            color=discord.Color.orange()
        )
        embed.add_field(
            name="🚀 Get Started",
            value="Start investing and selling stocks to see your transaction history here!",
            inline=False
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)
        return
    
    # Sort by timestamp (most recent first)
    sales.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
    
    embed = discord.Embed(
        title="📊 Your Stock Sales History",
        description=f"**{len(sales)}** total stock sales",
        color=discord.Color.blue()
    )
    
    # Show recent sales (last 10)
    recent_sales = sales[:10]
    total_profit = sum(sale.get('gain_loss', 0) for sale in sales)
    total_sales_value = sum(sale.get('sale_value', 0) for sale in sales)
    
    # Add summary
    embed.add_field(
        name="📈 Summary",
        value=(
            f"**Total Sales:** {len(sales)}\n"
            f"**Total Value:** ${total_sales_value:,.2f}\n"
            f"**Total P&L:** ${total_profit:+,.2f}"
        ),
        inline=True
    )
    
    # Add recent transactions
    for i, sale in enumerate(recent_sales[:5]):
        try:
            timestamp = datetime.fromisoformat(sale['timestamp'])
            date_str = timestamp.strftime('%m/%d/%Y')
        except:
            date_str = 'Unknown'
        
        gain_emoji = "📈" if sale.get('gain_loss', 0) >= 0 else "📉"
        
        embed.add_field(
            name=f"{gain_emoji} {sale['symbol']} - {date_str}",
            value=(
                f"**Shares:** {sale['shares_sold']:.2f}\n"
                f"**Price:** ${sale['sale_price']:.2f}\n"
                f"**Value:** ${sale['sale_value']:,.2f}\n"
                f"**P&L:** ${sale['gain_loss']:+,.2f} ({sale['gain_percent']:+.1f}%)"
            ),
            inline=True
        )
    
    if len(sales) > 5:
        embed.set_footer(text=f"Showing 5 of {len(sales)} sales. Use this command regularly to track performance.")
    
    await interaction.response.send_message(embed=embed, ephemeral=True)

    
@tasks.loop(hours=24)
async def apply_fd_interest():
    all_data = load_data()
    now = datetime.utcnow()  # Use timezone-naive UTC
    for user_id, data in all_data.items():
        # FD interest: nothing to do, FDs are handled at creation/withdrawal now
        # This block is kept for compatibility and future logic if needed
        # Bank interest
        if data['bank'] > 0:
            last_bank_ts = data.get('bank_interest_timestamp')
            if last_bank_ts:
                try:
                    last_bank_ts = datetime.fromisoformat(last_bank_ts)
                    # Ensure both datetimes are timezone-naive
                    if last_bank_ts.tzinfo is not None:
                        last_bank_ts = last_bank_ts.astimezone(timezone.utc).replace(tzinfo=None)
                    days = (now - last_bank_ts).days
                except (ValueError, TypeError):
                    # If parsing fails, default to 1 day
                    days = 1
            else:
                days = 1
            if days > 0:
                data['bank'] *= (1.01) ** days
                data['bank_interest_timestamp'] = now.isoformat()
    save_data(all_data)

# --- SLASH COMMANDS START ---
@bot.tree.command(name="salary", description="Claim your salary (12h cooldown, streak bonus)")
async def salary_slash(interaction: discord.Interaction):
    try:
        user_id = interaction.user.id
        data = get_user_data(user_id)
        now = datetime.utcnow()
        if data['last_salary_time']:
            try:
                last_time = datetime.fromisoformat(data['last_salary_time'])
                # Ensure both datetimes are timezone-naive
                if last_time.tzinfo is not None:
                    last_time = last_time.astimezone(timezone.utc).replace(tzinfo=None)
                if now - last_time < timedelta(hours=12):
                    remaining = timedelta(hours=12) - (now - last_time)
                    await interaction.response.send_message(f"You already claimed your salary. Try again in {remaining}.", ephemeral=True)
                    return
                if now - last_time <= timedelta(hours=24):
                    data['streak'] += 1
                else:
                    data['streak'] = 0  # Reset to 0 (broken streak)
            except (ValueError, TypeError):
                # If parsing fails, reset streak
                data['streak'] = 0
        else:
            data['streak'] = 0  # First time claiming starts at 0
        base_salary = 1000
        bonus = data['streak'] * 50
        total = base_salary + bonus
        data['wallet'] += total
        data['last_salary_time'] = now.isoformat()
        update_user_data(user_id, data)
        
        # Update clan quest progress for salary claims
        try:
            clan_id, clan_data = clan_system.get_user_clan(user_id)
            if clan_id and hasattr(clan_system, 'quests_system'):
                clan_system.quests_system.update_quest_progress(clan_id, "salaries", 1)
        except:
            pass
        
        await interaction.response.send_message(f"You received ${total} (${base_salary} + ${bonus} streak bonus). Streak: {data['streak']} streak(s).", ephemeral=True)
    except Exception as e:
        print(f"Error in /salary: {e}")
        try:
            await interaction.response.send_message("An error occurred while processing your request.", ephemeral=True)
        except:
            pass

@bot.tree.command(name="balance", description="Show your wallet, bank, FD, and stocks balance")
async def balance_slash(interaction: discord.Interaction):
    try:
        embed, view = create_balance_embed_and_view(interaction.user.id)
        await interaction.response.send_message(embed=embed, view=view, ephemeral=True)
    except Exception as e:
        print(f"Error in /balance: {e}")
        try:
            await interaction.response.send_message("An error occurred while processing your request.", ephemeral=True)
        except:
            pass

@bot.tree.command(name="deposit_bank", description="Deposit money from wallet to bank")
@app_commands.describe(amount="Amount to deposit")
async def deposit_bank_slash(interaction: discord.Interaction, amount: float):
    data = get_user_data(interaction.user.id)
    if data['wallet'] < amount:
        await interaction.response.send_message("Insufficient wallet balance.", ephemeral=True)
        return
    data['wallet'] -= amount
    data['bank'] += amount
    update_user_data(interaction.user.id, data)
    await interaction.response.send_message(f"Deposited ${amount} into bank.", ephemeral=True)

@bot.tree.command(name="withdraw_bank", description="Withdraw money from bank to wallet")
@app_commands.describe(amount="Amount to withdraw")
async def withdraw_bank_slash(interaction: discord.Interaction, amount: float):
    data = get_user_data(interaction.user.id)
    if data['bank'] < amount:
        await interaction.response.send_message("Insufficient bank balance.", ephemeral=True)
        return
    data['bank'] -= amount
    data['wallet'] += amount
    update_user_data(interaction.user.id, data)
    await interaction.response.send_message(f"Withdrew ${amount} from bank to wallet.", ephemeral=True)

@bot.tree.command(name="deposit_fd", description="Deposit money from wallet to fixed deposit")
@app_commands.describe(amount="Amount to deposit in FD", duration="Duration in days (1-365)")
async def deposit_fd_slash(interaction: discord.Interaction, amount: float, duration: int = 7):
    """
    Deposit money into a Fixed Deposit. Optionally specify duration in days (default 7).
    """
    data = get_user_data(interaction.user.id)
    if data['wallet'] < amount:
        await interaction.response.send_message("Insufficient wallet balance.", ephemeral=True)
        return
    if duration < 1 or duration > 365:
        await interaction.response.send_message("Duration must be between 1 and 365 days.", ephemeral=True)
        return
    # Interest rate by duration
    if duration < 30:
        rate = 0.05
    elif duration < 60:
        rate = 0.07
    else:
        rate = 0.10
    now = datetime.utcnow()
    mature_time = now + timedelta(days=duration)
    fd_obj = {
        "amount": amount,
        "interestRate": rate,
        "duration": duration,
        "startTime": now.isoformat(),
        "matureTime": mature_time.isoformat(),
        "isWithdrawn": False
    }
    data['wallet'] -= amount
    data.setdefault("fds", []).append(fd_obj)
    update_user_data(interaction.user.id, data)
    await interaction.response.send_message(f"FD created: ${amount} for {duration}d at {rate*100:.2f}%/day. Matures on {mature_time.date()}.", ephemeral=True)


# Withdraw a specific FD by number (slash command)
from discord import SelectOption
from discord.ui import View, Select

@bot.tree.command(name="withdraw_fd", description="Withdraw a specific FD by number")
@app_commands.describe(fd_number="FD number to withdraw (see /fd_status)")
async def withdraw_fd_slash(interaction: discord.Interaction, fd_number: int = None):
    data = get_user_data(interaction.user.id)
    fds = data.get("fds", [])
    active_fds = [fd for fd in fds if not fd.get("isWithdrawn", False)]
    if not active_fds:
        await interaction.response.send_message("You have no active FDs.", ephemeral=True)
        return
    if fd_number is None:
        # Show list of active FDs
        msg = "Your active FDs:\n"
        for i, fd in enumerate(fds):
            if fd.get("isWithdrawn", False):
                continue
            amount = fd.get("amount", 0)
            duration = fd.get("duration", 7)
            rate = fd.get("interestRate", fd.get("rate", 0.05))
            mature_time = fd.get("matureTime")
            if isinstance(mature_time, str):
                mature_time = datetime.fromisoformat(mature_time)
            now = datetime.utcnow()
            days_left = max(0, (mature_time - now).days)
            status = "Matured" if now >= mature_time else f"{days_left}d left"
            msg += f"FD#{i+1}: ${amount:.2f} | {duration}d @ {rate*100:.2f}%/d | {status}\n"
        msg += "\nTo withdraw, use: /withdraw_fd fd_number:<number> (e.g. /withdraw_fd fd_number:2)"
        await interaction.response.send_message(msg, ephemeral=True)
        return
    fd_index = fd_number - 1
    success, error_msg, fd_result = withdraw_single_fd(data, fd_index)
    if not success:
        await interaction.response.send_message(error_msg, ephemeral=True)
        return
    update_user_data(interaction.user.id, data)
    fd = fd_result["fd"]
    if fd_result["penalty_applied"]:
        msg = (f"FD#{fd_number}: ${fd['amount']:.2f} → ${fd_result['payout']:.2f} (Early withdrawal, 20% penalty: -${fd_result['penalty_amount']:.2f})")
    else:
        msg = (f"FD#{fd_number}: ${fd['amount']:.2f} → ${fd_result['payout']:.2f} ({fd['duration']}d @ {fd['interestRate']*100:.2f}%/d)")
    await interaction.response.send_message(msg, ephemeral=True)
@bot.tree.command(name="fd_status", description="Show all active (non-withdrawn) FDs and time remaining until maturity.")
async def fd_status_slash(interaction: discord.Interaction):
    data = get_user_data(interaction.user.id)
    fds = data.get("fds", [])
    active_fds = [fd for fd in fds if not fd.get("isWithdrawn", False)]
    
    if not active_fds:
        embed = discord.Embed(
            title="📈 Your Fixed Deposits",
            description="You don't have any active Fixed Deposits.",
            color=discord.Color.orange()
        )
        embed.add_field(
            name="🚀 Get Started",
            value="Use `/deposit_fd <amount> [duration]` to create your first FD!",
            inline=False
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)
        return
    
    embed = discord.Embed(
        title="📈 Your Fixed Deposits - Status",
        description=f"You have **{len(active_fds)}** active Fixed Deposits",
        color=discord.Color.blue()
    )
    
    now = datetime.utcnow()
    total_invested = 0
    total_matured_value = 0
    matured_count = 0
    fd_details = []
    
    for i, fd in enumerate(active_fds):
        amount = fd.get("amount", 0)
        duration = fd.get("duration", 7)
        rate = fd.get("interestRate", fd.get("rate", 0.05))
        mature_str = fd.get("matureTime")
        
        total_invested += amount
        
        try:
            mature_time = datetime.fromisoformat(mature_str)
            # Ensure both datetimes are timezone-naive
            if mature_time.tzinfo is not None:
                mature_time = mature_time.astimezone(timezone.utc).replace(tzinfo=None)
            
            days_left = max(0, (mature_time - now).days)
            hours_left = max(0, int((mature_time - now).total_seconds() / 3600)) % 24
            expected_payout = amount * ((1 + rate) ** duration)
            
            if now >= mature_time:
                status = "✅ Matured!"
                matured_count += 1
                total_matured_value += expected_payout
            else:
                status = f"🕒 {days_left}d {hours_left}h left"
            
            # Find original FD index for withdrawal reference
            original_index = next(j for j, original_fd in enumerate(fds) if original_fd is fd)
            
            fd_details.append(
                f"**FD #{original_index + 1}** - ${amount:,.2f}\n"
                f"📅 {duration}d @ {rate*100:.1f}%/day\n"
                f"{status}\n"
                f"🎯 Payout: ${expected_payout:,.2f}"
            )
            
        except Exception as e:
            # Handle legacy or corrupted FDs
            original_index = next(j for j, original_fd in enumerate(fds) if original_fd is fd)
            fd_details.append(f"**FD #{original_index + 1}** - ${amount:,.2f} (Legacy FD)")
    
    # Add FD details to embed (split into multiple fields if needed)
    for i in range(0, len(fd_details), 3):
        field_value = "\n\n".join(fd_details[i:i+3])
        embed.add_field(
            name=f"💼 Fixed Deposits {i+1}-{min(i+3, len(fd_details))}",
            value=field_value,
            inline=True
        )
    
    # Add summary
    embed.add_field(
        name="📋 Summary",
        value=(
            f"💰 **Total Invested:** ${total_invested:,.2f}\n"
            f"✅ **Matured FDs:** {matured_count}\n"
            f"💵 **Matured Value:** ${total_matured_value:,.2f}\n"
            f"🕒 **Active FDs:** {len(active_fds) - matured_count}"
        ),
        inline=False
    )
    
    embed.set_footer(text="Use /withdraw_fd <number> to withdraw a specific FD • Use /deposit_fd to create new FDs")
    await interaction.response.send_message(embed=embed, ephemeral=True)

@bot.tree.command(name="stock", description="Get the current price of a stock symbol")
@app_commands.describe(symbol="Stock symbol (e.g. AAPL)")
async def stock_slash(interaction: discord.Interaction, symbol: str):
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

@bot.tree.command(name="invest", description="Invest money in a stock")
@app_commands.describe(symbol="Stock symbol", amount="Amount to invest")
async def invest_slash(interaction: discord.Interaction, symbol: str, amount: float):
    data = get_user_data(interaction.user.id)
    if data['wallet'] < amount:
        await interaction.response.send_message("Insufficient wallet balance.", ephemeral=True)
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
                    await interaction.response.send_message(f"Invested ${amount:.2f} in {symbol} at ${price:.2f} per share.", ephemeral=True)
                else:
                    await interaction.response.send_message("Invalid stock symbol.", ephemeral=True)
            else:
                await interaction.response.send_message("Error fetching stock data.", ephemeral=True)




# ============ NEW SLASH COMMANDS FOR ADVANCED FEATURES ============

@bot.tree.command(name="analytics", description="Show detailed analytics and performance metrics")
async def analytics_slash(interaction: discord.Interaction):
    """Slash command version of analytics"""
    data = get_user_data(interaction.user.id)
    analytics = data.get("analytics", {})
    
    embed = discord.Embed(
        title="📈 Advanced Analytics Dashboard",
        description="Comprehensive financial performance analysis",
        color=discord.Color.blue()
    )
    
    # Calculate various metrics
    total_earned = analytics.get("total_earned", 0)
    total_spent = analytics.get("total_spent", 0)
    trading_history = analytics.get("trading_history", [])
    
    net_profit = total_earned - total_spent
    profit_margin = (net_profit / total_earned * 100) if total_earned > 0 else 0
    
    embed.add_field(
        name="📊 Financial Overview",
        value=f"```diff\n{'+ ' if net_profit >= 0 else '- '}Net Profit: ${abs(net_profit):,.2f}\n+ Total Earned: ${total_earned:,.2f}\n- Total Spent: ${total_spent:,.2f}\nProfit Margin: {profit_margin:.2f}%```",
        inline=False
    )
    
    # Recent trading activity
    if trading_history:
        recent_trades = trading_history[-5:]  # Last 5 trades
        trade_summary = "\n".join([f"{trade.get('type', 'Unknown')}: {trade.get('symbol', 'N/A')} ${trade.get('amount', 0):,.2f}" for trade in recent_trades])
    else:
        trade_summary = "No trading history available"
    
    embed.add_field(
        name="📊 Recent Activity",
        value=f"```\n{trade_summary}```",
        inline=False
    )
    
    view = AnalyticsView(interaction.user.id)
    await interaction.response.send_message(embed=embed, view=view, ephemeral=True)

@bot.tree.command(name="nft_collection", description="View and manage your NFT collection")
async def nft_collection_slash(interaction: discord.Interaction):
    """Slash command to view NFT collection"""
    await show_nft_collection(interaction, interaction.user.id)

@bot.tree.command(name="nft_mint", description="Mint a random NFT for $1,000")
async def nft_mint_slash(interaction: discord.Interaction):
    """Slash command to mint an NFT"""
    cost = 1000
    data = get_user_data(interaction.user.id)
    
    if data["wallet"] < cost:
        await interaction.response.send_message(f"💸 You need ${cost:,.2f} to mint an NFT!", ephemeral=True)
        return
    
    # Generate NFT
    nft = await generate_nft()
    
    # Deduct cost and add NFT
    data["wallet"] -= cost
    data["nfts"][nft["id"]] = nft
    update_user_data(interaction.user.id, data)
    
    rarity_info = NFT_RARITIES[nft["rarity"]]
    
    embed = discord.Embed(
        title="✨ NFT Minted Successfully!",
        description=f"You minted a **{nft['rarity']}** NFT!",
        color=rarity_info["color"]
    )
    
    embed.add_field(
        name=f"{rarity_info['emoji']} {nft['name']}",
        value=f"**Rarity:** {nft['rarity']}\n**Value:** ${nft['value']:,.2f}\n**Collection:** {nft['collection']}",
        inline=False
    )
    
    embed.set_footer(text=f"NFT ID: {nft['id']} • Remaining balance: ${data['wallet']:,.2f}")
    
    await interaction.response.send_message(embed=embed, ephemeral=True)

@bot.tree.command(name="nft_marketplace", description="Browse the NFT marketplace")
async def nft_marketplace_slash(interaction: discord.Interaction):
    """Slash command for NFT marketplace"""
    await show_nft_marketplace(interaction, interaction.user.id)

@bot.tree.command(name="nft_sell", description="Sell an NFT on the marketplace")
@app_commands.describe(nft_id="ID of the NFT to sell", price="Sale price in dollars")
async def nft_sell_slash(interaction: discord.Interaction, nft_id: str, price: float):
    """Slash command to sell an NFT"""
    try:
        data = get_user_data(interaction.user.id)
        nfts = data.get("nfts", {})
        
        if nft_id not in nfts:
            await interaction.response.send_message("❌ NFT not found in your collection!", ephemeral=True)
            return
        
        if price <= 0:
            await interaction.response.send_message("❌ Price must be positive!", ephemeral=True)
            return
        
        nft = nfts[nft_id]
        
        # Create marketplace listing
        marketplace_ref = db.reference('marketplace')
        listing_id = hashlib.md5(f"{nft_id}{interaction.user.id}{time.time()}".encode()).hexdigest()[:10]
        
        listing = {
            "id": listing_id,
            "nft_id": nft_id,
            "nft": nft,
            "seller_id": str(interaction.user.id),
            "seller_name": interaction.user.display_name,
            "price": price,
            "type": "sale",
            "status": "active",
            "created": datetime.utcnow().isoformat()
        }
        
        marketplace_ref.child(listing_id).set(listing)
        
        # Remove NFT from user's collection
        del data["nfts"][nft_id]
        update_user_data(interaction.user.id, data)
        
        embed = discord.Embed(
            title="✅ NFT Listed for Sale!",
            description=f"Your NFT is now available in the marketplace!",
            color=discord.Color.green()
        )
        
        embed.add_field(
            name=f"{NFT_RARITIES[nft['rarity']]['emoji']} {nft['name']}",
            value=f"**Price:** ${price:,.2f}\n**Listing ID:** {listing_id}",
            inline=False
        )
        
        await interaction.response.send_message(embed=embed, ephemeral=True)
        
    except Exception as e:
        await interaction.response.send_message("❌ An error occurred while listing your NFT!", ephemeral=True)

@bot.tree.command(name="casino", description="Access the elite casino and gaming lounge")
async def casino_slash(interaction: discord.Interaction):
    """Slash command for casino access"""
    await show_casino_menu(interaction, interaction.user.id)

@bot.tree.command(name="slots", description="Play the slot machine")
@app_commands.describe(bet="Amount to bet (minimum $10)")
async def slots_slash(interaction: discord.Interaction, bet: float):
    """Slash command for slot machine"""
    try:
        if bet < 10:
            await interaction.response.send_message("🎰 Minimum bet is $10!", ephemeral=True)
            return
        
        data = get_user_data(interaction.user.id)
        if data["wallet"] < bet:
            await interaction.response.send_message(f"💸 Insufficient funds! You have ${data['wallet']:,.2f}", ephemeral=True)
            return
        
        # Slot machine logic
        symbols = ["🍒", "🍋", "🍊", "🍇", "🔔", "💎", "7️⃣"]
        weights = [30, 25, 20, 15, 7, 2, 1]  # Rarity weights
        
        reel1 = random.choices(symbols, weights=weights)[0]
        reel2 = random.choices(symbols, weights=weights)[0]
        reel3 = random.choices(symbols, weights=weights)[0]
        
        # Calculate winnings
        if reel1 == reel2 == reel3:
            if reel1 == "💎":
                multiplier = 100  # Jackpot!
            elif reel1 == "7️⃣":
                multiplier = 50
            elif reel1 == "🔔":
                multiplier = 20
            else:
                multiplier = 10
        elif reel1 == reel2 or reel2 == reel3 or reel1 == reel3:
            multiplier = 2  # Two matching
        else:
            multiplier = 0  # No match
        
        winnings = bet * multiplier
        profit = winnings - bet
        
        # Update data
        data["wallet"] -= bet
        data["wallet"] += winnings
        
        gambling_stats = data.setdefault("gambling", {})
        gambling_stats["games_played"] = gambling_stats.get("games_played", 0) + 1
        
        if profit > 0:
            gambling_stats["total_won"] = gambling_stats.get("total_won", 0) + profit
        else:
            gambling_stats["total_lost"] = gambling_stats.get("total_lost", 0) + bet
        
        update_user_data(interaction.user.id, data)
        
        # Create result embed
        if multiplier > 0:
            color = discord.Color.green() if multiplier >= 10 else discord.Color.gold()
            title = "🎉 WINNER!" if multiplier >= 10 else "✨ You Win!"
        else:
            color = discord.Color.red()
            title = "💸 Better Luck Next Time!"
        
        embed = discord.Embed(title=title, color=color)
        embed.add_field(
            name="🎰 Slot Result",
            value=f"```\n{reel1} | {reel2} | {reel3}\n```",
            inline=False
        )
        
        if multiplier > 0:
            embed.add_field(
                name="💰 Winnings",
                value=f"**Bet:** ${bet:,.2f}\n**Multiplier:** {multiplier}x\n**Won:** ${winnings:,.2f}\n**Profit:** +${profit:,.2f}",
                inline=True
            )
        else:
            embed.add_field(
                name="💸 Lost",
                value=f"**Bet:** ${bet:,.2f}\n**Lost:** ${bet:,.2f}",
                inline=True
            )
        
        embed.set_footer(text=f"New balance: ${data['wallet']:,.2f}")
        
        await interaction.response.send_message(embed=embed, ephemeral=True)
        
    except Exception as e:
        await interaction.response.send_message("❌ An error occurred while playing slots!", ephemeral=True)

@bot.tree.command(name="dice", description="Play the dice roll game")
@app_commands.describe(bet="Amount to bet (minimum $5)", prediction="Predict 'high' (7-12) or 'low' (2-6)")
async def dice_slash(interaction: discord.Interaction, bet: float, prediction: str):
    """Slash command for dice roll game"""
    try:
        pred = prediction.lower()
        
        if bet < 5:
            await interaction.response.send_message("🎲 Minimum bet is $5!", ephemeral=True)
            return
        
        if pred not in ['high', 'low']:
            await interaction.response.send_message("❌ Prediction must be 'high' or 'low'!", ephemeral=True)
            return
        
        data = get_user_data(interaction.user.id)
        if data["wallet"] < bet:
            await interaction.response.send_message(f"💸 Insufficient funds! You have ${data['wallet']:,.2f}", ephemeral=True)
            return
        
        # Roll two dice
        dice1 = random.randint(1, 6)
        dice2 = random.randint(1, 6)
        total = dice1 + dice2
        
        # Determine win/loss
        if (pred == 'high' and total >= 7) or (pred == 'low' and total <= 6):
            winnings = bet * 2
            profit = bet
            won = True
        else:
            winnings = 0
            profit = -bet
            won = False
        
        # Update data
        data["wallet"] -= bet
        data["wallet"] += winnings
        
        gambling_stats = data.setdefault("gambling", {})
        gambling_stats["games_played"] = gambling_stats.get("games_played", 0) + 1
        
        if won:
            gambling_stats["total_won"] = gambling_stats.get("total_won", 0) + profit
        else:
            gambling_stats["total_lost"] = gambling_stats.get("total_lost", 0) + bet
        
        update_user_data(interaction.user.id, data)
        
        # Create result embed
        color = discord.Color.green() if won else discord.Color.red()
        title = "🎉 You Win!" if won else "💸 You Lose!"
        
        embed = discord.Embed(title=title, color=color)
        embed.add_field(
            name="🎲 Dice Result",
            value=f"```\nDice 1: {dice1}\nDice 2: {dice2}\nTotal: {total}\n\nYour prediction: {pred.title()}\nActual: {'High' if total >= 7 else 'Low'}```",
            inline=False
        )
        
        if won:
            embed.add_field(
                name="💰 Winnings",
                value=f"**Bet:** ${bet:,.2f}\n**Won:** ${winnings:,.2f}\n**Profit:** +${profit:,.2f}",
                inline=True
            )
        else:
            embed.add_field(
                name="💸 Lost",
                value=f"**Bet:** ${bet:,.2f}\n**Lost:** ${bet:,.2f}",
                inline=True
            )
        
        embed.set_footer(text=f"New balance: ${data['wallet']:,.2f}")
        
        await interaction.response.send_message(embed=embed, ephemeral=True)
        
    except Exception as e:
        await interaction.response.send_message("❌ An error occurred while playing dice!", ephemeral=True)

@bot.tree.command(name="roulette", description="Play roulette")
@app_commands.describe(bet="Amount to bet (minimum $10)", bet_type="Bet type: red, black, odd, even, or number (0-36)")
async def roulette_slash(interaction: discord.Interaction, bet: float, bet_type: str):
    """Slash command for roulette game"""
    try:
        bet_type_val = bet_type.lower()
        
        if bet < 10:
            await interaction.response.send_message("🎯 Minimum bet is $10!", ephemeral=True)
            return
        
        data = get_user_data(interaction.user.id)
        if data["wallet"] < bet:
            await interaction.response.send_message(f"💸 Insufficient funds! You have ${data['wallet']:,.2f}", ephemeral=True)
            return
        
        # Spin the wheel
        number = random.randint(0, 36)
        is_red = number in [1,3,5,7,9,12,14,16,18,19,21,23,25,27,30,32,34,36]
        is_black = number != 0 and not is_red
        is_odd = number % 2 == 1 if number != 0 else False
        is_even = number % 2 == 0 if number != 0 else False
        
        # Calculate winnings
        won = False
        multiplier = 0
        
        if bet_type_val.isdigit() and 0 <= int(bet_type_val) <= 36:
            if number == int(bet_type_val):
                won = True
                multiplier = 35  # Single number bet
        elif bet_type_val == 'red' and is_red:
            won = True
            multiplier = 1
        elif bet_type_val == 'black' and is_black:
            won = True
            multiplier = 1
        elif bet_type_val == 'odd' and is_odd:
            won = True
            multiplier = 1
        elif bet_type_val == 'even' and is_even:
            won = True
            multiplier = 1
        
        winnings = bet * (multiplier + 1) if won else 0
        profit = winnings - bet if won else -bet
        
        # Update data
        data["wallet"] -= bet
        data["wallet"] += winnings
        
        gambling_stats = data.setdefault("gambling", {})
        gambling_stats["games_played"] = gambling_stats.get("games_played", 0) + 1
        
        if won:
            gambling_stats["total_won"] = gambling_stats.get("total_won", 0) + profit
        else:
            gambling_stats["total_lost"] = gambling_stats.get("total_lost", 0) + bet
        
        update_user_data(interaction.user.id, data)
        
        # Create result embed
        color = discord.Color.green() if won else discord.Color.red()
        title = "🎉 Winner!" if won else "💸 House Wins!"
        
        ball_color = "🔴" if is_red else "⚫" if is_black else "🟢"
        
        embed = discord.Embed(title=title, color=color)
        embed.add_field(
            name="🎯 Roulette Result",
            value=f"```\nNumber: {number} {ball_color}\nColor: {'Red' if is_red else 'Black' if is_black else 'Green'}\nParity: {'Odd' if is_odd else 'Even' if is_even else 'Zero'}\n\nYour bet: {bet_type_val.title()}```",
            inline=False
        )
        
        if won:
            embed.add_field(
                name="💰 Winnings",
                value=f"**Bet:** ${bet:,.2f}\n**Multiplier:** {multiplier + 1}x\n**Won:** ${winnings:,.2f}\n**Profit:** +${profit:,.2f}",
                inline=True
            )
        else:
            embed.add_field(
                name="💸 Lost",
                value=f"**Bet:** ${bet:,.2f}\n**Lost:** ${bet:,.2f}",
                inline=True
            )
        
        embed.set_footer(text=f"New balance: ${data['wallet']:,.2f}")
        
        await interaction.response.send_message(embed=embed, ephemeral=True)
        
    except Exception as e:
        await interaction.response.send_message("❌ An error occurred while playing roulette!", ephemeral=True)

@bot.tree.command(name="auto_trading", description="Access the automated trading system")
async def auto_trading_slash(interaction: discord.Interaction):
    """Slash command for automated trading"""
    await show_auto_trading_menu(interaction, interaction.user.id)

@bot.tree.command(name="add_strategy", description="Add an automated trading strategy")
@app_commands.describe(symbol="Stock symbol (e.g., AAPL)", budget="Budget to allocate", strategy="Strategy type: momentum, mean_reversion, or breakout")
async def add_strategy_slash(interaction: discord.Interaction, symbol: str, budget: float, strategy: str):
    """Slash command to add trading strategy"""
    try:
        symbol_val = symbol.upper()
        strategy_val = strategy.lower()
        
        if strategy_val not in ["momentum", "mean_reversion", "breakout"]:
            await interaction.response.send_message("❌ Invalid strategy! Use: momentum, mean_reversion, or breakout", ephemeral=True)
            return
        
        if budget <= 0:
            await interaction.response.send_message("❌ Budget must be positive!", ephemeral=True)
            return
        
        data = get_user_data(interaction.user.id)
        if data["wallet"] < budget:
            await interaction.response.send_message(f"💸 Insufficient funds! You have ${data['wallet']:,.2f}", ephemeral=True)
            return
        
        auto_trading = data.setdefault("auto_trading", {})
        strategies = auto_trading.setdefault("strategies", [])
        
        strategy_obj = {
            "symbol": symbol_val,
            "budget": budget,
            "type": strategy_val,
            "created": datetime.utcnow().isoformat(),
            "active": True
        }
        
        strategies.append(strategy_obj)
        data["wallet"] -= budget
        auto_trading["budget"] = auto_trading.get("budget", 0) + budget
        
        update_user_data(interaction.user.id, data)
        
        embed = discord.Embed(
            title="✅ Strategy Added!",
            description=f"Added {strategy_val} strategy for {symbol_val}",
            color=discord.Color.green()
        )
        
        embed.add_field(
            name="📊 Strategy Details",
            value=f"**Symbol:** {symbol_val}\n**Budget:** ${budget:,.2f}\n**Type:** {strategy_val.title()}",
            inline=False
        )
        
        await interaction.response.send_message(embed=embed, ephemeral=True)
        
    except Exception as e:
        await interaction.response.send_message("❌ An error occurred while adding strategy!", ephemeral=True)

# ============ ADDITIONAL COMMANDS FROM MISSING_COMMANDS_FIX ============

@bot.tree.command(name="check_achievements", description="Check if you've earned any new achievements")
async def check_achievements(interaction: discord.Interaction):
    """Check and award new achievements"""
    try:
        newly_earned = check_and_award_achievements(interaction.user.id)
        
        if newly_earned:
            data = get_user_data(interaction.user.id)
            user_achievements = data.get('achievements', {})
            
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
                value="Check your balance for your rewards!",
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
        data = get_user_data(interaction.user.id)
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
                try:
                    timestamp = datetime.fromisoformat(transaction['timestamp'])
                    time_str = timestamp.strftime("%m/%d %H:%M")
                except:
                    time_str = "Unknown"
                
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
        
        await interaction.response.send_message(embed=embed, ephemeral=True)
        
    except Exception as e:
        await interaction.response.send_message("❌ Error loading gem information!", ephemeral=True)
        print(f"Gem balance error: {e}")

@bot.tree.command(name="claim_daily_gems", description="Claim your daily gem bonus")
async def claim_daily_gems(interaction: discord.Interaction):
    """Claim daily gem bonus"""
    try:
        data = get_user_data(interaction.user.id)
        
        # Check last claim time
        last_claim = data.get('last_gem_claim')
        now = datetime.utcnow()
        
        if last_claim:
            try:
                last_claim_time = datetime.fromisoformat(last_claim)
                time_diff = now - last_claim_time
                
                if time_diff.total_seconds() < 86400:  # 24 hours
                    remaining = timedelta(seconds=86400) - time_diff
                    hours = int(remaining.total_seconds() // 3600)
                    minutes = int((remaining.total_seconds() % 3600) // 60)
                    
                    await interaction.response.send_message(
                        f"💎 You already claimed your daily gems! Come back in {hours}h {minutes}m",
                        ephemeral=True
                    )
                    return
            except:
                pass  # If parsing fails, allow claim
        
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
            'timestamp': now.isoformat(),
            'balance_after': data['gems']
        })
        
        if len(gem_history) > 50:
            data['gem_history'] = gem_history[-50:]
        
        data['last_gem_claim'] = now.isoformat()
        
        # Update clan quest progress for gem collection
        try:
            clan_id, clan_data = clan_system.get_user_clan(interaction.user.id)
            if clan_id and hasattr(clan_system, 'quests_system'):
                clan_system.quests_system.update_quest_progress(clan_id, "gems", total_gems)
        except:
            pass
        
        update_user_data(interaction.user.id, data)
        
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
        data = get_user_data(ctx.author.id)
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
        data = get_user_data(ctx.author.id)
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
        data = get_user_data(ctx.author.id)
        
        # Check last claim
        last_claim = data.get('last_gem_claim')
        now = datetime.utcnow()
        
        if last_claim:
            try:
                last_claim_time = datetime.fromisoformat(last_claim)
                time_diff = now - last_claim_time
                if time_diff.total_seconds() < 86400:
                    await ctx.send("💎 You already claimed your daily gems! Come back tomorrow.")
                    return
            except:
                pass
        
        # Award gems
        base_gems = 5
        streak_bonus = min(data.get('streak', 0) // 5, 10)
        total_gems = base_gems + streak_bonus
        
        data.setdefault('gems', 0)
        data['gems'] += total_gems
        data['last_gem_claim'] = now.isoformat()
        update_user_data(ctx.author.id, data)
        
        await ctx.send(f"💎 You received **{total_gems}** gems! New balance: {data['gems']:,}")
        
    except Exception as e:
        await ctx.send("❌ Error claiming daily gems!")
        print(f"Daily gems prefix error: {e}")

# ============ ADDITIONAL FEATURES FROM ENHANCED_BOT.PY ============

@bot.tree.command(name="guild_deposit", description="Contribute to the server's shared fund")
@app_commands.describe(amount="Amount to contribute")
async def guild_deposit(interaction: discord.Interaction, amount: float):
    """Contribute to guild shared fund"""
    try:
        if amount <= 0:
            await interaction.response.send_message("❌ Amount must be positive!", ephemeral=True)
            return
        
        data = get_user_data(interaction.user.id)
        if data['wallet'] < amount:
            await interaction.response.send_message("❌ Insufficient funds!", ephemeral=True)
            return
        
        data['wallet'] -= amount
        data.setdefault('social', {}).setdefault('guild_contributions', 0)
        data['social']['guild_contributions'] += amount
        update_user_data(interaction.user.id, data)
        
        # Update guild fund
        guild_ref = db.reference(f'guilds/{interaction.guild.id}')
        guild_data = guild_ref.get() or {'shared_fund': 0, 'contributors': {}}
        guild_data['shared_fund'] += amount
        guild_data['contributors'][str(interaction.user.id)] = guild_data['contributors'].get(str(interaction.user.id), 0) + amount
        guild_ref.set(guild_data)
        
        embed = discord.Embed(
            title="🏦 Guild Contribution Successful",
            description=f"You contributed ${amount:,.2f}!",
            color=discord.Color.green()
        )
        embed.add_field(name='Guild Fund', value=f"${guild_data['shared_fund']:,.2f}")
        embed.add_field(name='Your Total', value=f"${data['social']['guild_contributions']:,.2f}")
        
        await interaction.response.send_message(embed=embed)
        
    except Exception as e:
        await interaction.response.send_message("❌ Error processing!", ephemeral=True)
        print(f"Guild deposit error: {e}")

# ============ SERVER BANK SYSTEM ============

@bot.tree.command(name="serverbank", description="View the server's bank balance")
async def serverbank_slash(interaction: discord.Interaction):
    """View server bank balance"""
    try:
        guild_ref = db.reference(f'guilds/{interaction.guild.id}')
        guild_data = guild_ref.get() or {'serverbank': 0, 'contributors': {}}
        
        serverbank_balance = guild_data.get('serverbank', 0)
        contributors = guild_data.get('contributors', {})
        
        embed = discord.Embed(
            title="🏛️ Server Bank",
            description=f"**Current Balance:** ${serverbank_balance:,.2f}",
            color=discord.Color.blue()
        )
        
        if contributors:
            top_contributors = sorted(contributors.items(), key=lambda x: x[1], reverse=True)[:5]
            contributor_list = []
            
            for user_id, amount in top_contributors:
                try:
                    user = interaction.guild.get_member(int(user_id))
                    if user:
                        contributor_list.append(f"• {user.display_name}: ${amount:,.2f}")
                    else:
                        contributor_list.append(f"• Unknown User: ${amount:,.2f}")
                except:
                    contributor_list.append(f"• Unknown User: ${amount:,.2f}")
            
            if contributor_list:
                embed.add_field(
                    name="🏆 Top Contributors",
                    value="\n".join(contributor_list),
                    inline=False
                )
        
        total_contributors = len(contributors)
        total_deposited = sum(contributors.values())
        
        embed.add_field(
            name="📊 Statistics",
            value=f"**Total Contributors:** {total_contributors}\n**Total Deposited:** ${total_deposited:,.2f}",
            inline=True
        )
        
        embed.set_footer(text="Use /serverbank_deposit to contribute • Admin commands available")
        
        await interaction.response.send_message(embed=embed)
        
    except Exception as e:
        await interaction.response.send_message("❌ Error loading server bank!", ephemeral=True)
        print(f"Serverbank error: {e}")

@bot.command(aliases=['sb', 'sbank', 'serverbank'])
async def serverbank_prefix(ctx):
    """Prefix version of serverbank command"""
    try:
        guild_ref = db.reference(f'guilds/{ctx.guild.id}')
        guild_data = guild_ref.get() or {'serverbank': 0, 'contributors': {}}
        
        serverbank_balance = guild_data.get('serverbank', 0)
        contributors = guild_data.get('contributors', {})
        
        embed = discord.Embed(
            title="🏛️ Server Bank",
            description=f"**Current Balance:** ${serverbank_balance:,.2f}",
            color=discord.Color.blue()
        )
        
        if contributors:
            top_contributors = sorted(contributors.items(), key=lambda x: x[1], reverse=True)[:5]
            contributor_list = []
            
            for user_id, amount in top_contributors:
                try:
                    user = ctx.guild.get_member(int(user_id))
                    if user:
                        contributor_list.append(f"• {user.display_name}: ${amount:,.2f}")
                    else:
                        contributor_list.append(f"• Unknown User: ${amount:,.2f}")
                except:
                    contributor_list.append(f"• Unknown User: ${amount:,.2f}")
            
            if contributor_list:
                embed.add_field(
                    name="🏆 Top Contributors",
                    value="\n".join(contributor_list),
                    inline=False
                )
        
        total_contributors = len(contributors)
        total_deposited = sum(contributors.values())
        
        embed.add_field(
            name="📊 Statistics",
            value=f"**Total Contributors:** {total_contributors}\n**Total Deposited:** ${total_deposited:,.2f}",
            inline=True
        )
        
        embed.set_footer(text="Use !serverbank_deposit to contribute • Admin commands available")
        
        await ctx.send(embed=embed)
        
    except Exception as e:
        await ctx.send("❌ Error loading server bank!")
        print(f"Serverbank prefix error: {e}")

@bot.tree.command(name="serverbank_deposit", description="Deposit money to the server bank")
@timing_decorator
@app_commands.describe(amount="Amount to deposit")
async def serverbank_deposit_slash(interaction: discord.Interaction, amount: str):
    """Deposit to server bank"""
    try:
        parsed_amount = parse_amount(amount)
        if parsed_amount <= 0:
            await interaction.response.send_message("❌ Amount must be positive!", ephemeral=True)
            return
            
        data = get_user_data(interaction.user.id)
        if data['wallet'] < parsed_amount:
            await interaction.response.send_message(f"❌ Insufficient funds! You have ${data['wallet']:,.2f}", ephemeral=True)
            return
        
        # Deduct from user wallet
        data['wallet'] -= parsed_amount
        data.setdefault('social', {}).setdefault('serverbank_contributions', 0)
        data['social']['serverbank_contributions'] += parsed_amount
        update_user_data(interaction.user.id, data)
        
        # Update server bank
        guild_ref = db.reference(f'guilds/{interaction.guild.id}')
        guild_data = guild_ref.get() or {'serverbank': 0, 'contributors': {}}
        guild_data['serverbank'] = guild_data.get('serverbank', 0) + parsed_amount
        guild_data['contributors'][str(interaction.user.id)] = guild_data['contributors'].get(str(interaction.user.id), 0) + parsed_amount
        guild_ref.set(guild_data)
        
        embed = discord.Embed(
            title="🏛️ Server Bank Deposit Successful",
            description=f"You deposited ${parsed_amount:,.2f} to the server bank!",
            color=discord.Color.green()
        )
        embed.add_field(name='Server Bank Balance', value=f"${guild_data['serverbank']:,.2f}", inline=True)
        embed.add_field(name='Your Total Contributions', value=f"${data['social']['serverbank_contributions']:,.2f}", inline=True)
        embed.add_field(name='Your Remaining Wallet', value=f"${data['wallet']:,.2f}", inline=True)
        
        await interaction.response.send_message(embed=embed)
        
    except ValueError as e:
        await interaction.response.send_message(f"❌ Invalid amount format! Use numbers or k/m/b/t suffixes (e.g., 5k, 2.5m)", ephemeral=True)
    except Exception as e:
        await interaction.response.send_message("❌ Error processing deposit!", ephemeral=True)
        print(f"Serverbank deposit error: {e}")

@bot.command(aliases=['sbd', 'sbdeposit', 'serverbank_deposit'])
async def serverbank_deposit_prefix(ctx, amount):
    """Prefix version of serverbank deposit"""
    try:
        parsed_amount = parse_amount(amount)
        if parsed_amount <= 0:
            await ctx.send("❌ Amount must be positive!")
            return
            
        data = get_user_data(ctx.author.id)
        if data['wallet'] < parsed_amount:
            await ctx.send(f"❌ Insufficient funds! You have ${data['wallet']:,.2f}")
            return
        
        # Deduct from user wallet
        data['wallet'] -= parsed_amount
        data.setdefault('social', {}).setdefault('serverbank_contributions', 0)
        data['social']['serverbank_contributions'] += parsed_amount
        update_user_data(ctx.author.id, data)
        
        # Update server bank
        guild_ref = db.reference(f'guilds/{ctx.guild.id}')
        guild_data = guild_ref.get() or {'serverbank': 0, 'contributors': {}}
        guild_data['serverbank'] = guild_data.get('serverbank', 0) + parsed_amount
        guild_data['contributors'][str(ctx.author.id)] = guild_data['contributors'].get(str(ctx.author.id), 0) + parsed_amount
        guild_ref.set(guild_data)
        
        embed = discord.Embed(
            title="🏛️ Server Bank Deposit Successful",
            description=f"You deposited ${parsed_amount:,.2f} to the server bank!",
            color=discord.Color.green()
        )
        embed.add_field(name='Server Bank Balance', value=f"${guild_data['serverbank']:,.2f}", inline=True)
        embed.add_field(name='Your Total Contributions', value=f"${data['social']['serverbank_contributions']:,.2f}", inline=True)
        embed.add_field(name='Your Remaining Wallet', value=f"${data['wallet']:,.2f}", inline=True)
        
        await ctx.send(embed=embed)
        
    except ValueError as e:
        await ctx.send(f"❌ Invalid amount format! Use numbers or k/m/b/t suffixes (e.g., 5k, 2.5m)")
    except Exception as e:
        await ctx.send("❌ Error processing deposit!")
        print(f"Serverbank deposit prefix error: {e}")

@bot.tree.command(name="serverbank_withdraw", description="[Admin] Withdraw money from the server bank")
@admin_required
@timing_decorator
@app_commands.describe(amount="Amount to withdraw")
async def serverbank_withdraw_slash(interaction: discord.Interaction, amount: str):
    """Admin command to withdraw from server bank"""
    if not is_admin(interaction):
        await interaction.response.send_message("❌ You are not authorized to use this command.", ephemeral=True)
        return
        
    try:
        parsed_amount = parse_amount(amount)
        if parsed_amount <= 0:
            await interaction.response.send_message("❌ Amount must be positive!", ephemeral=True)
            return
            
        guild_ref = db.reference(f'guilds/{interaction.guild.id}')
        guild_data = guild_ref.get() or {'serverbank': 0, 'contributors': {}}
        
        if guild_data.get('serverbank', 0) < parsed_amount:
            await interaction.response.send_message(f"❌ Insufficient server bank funds! Balance: ${guild_data.get('serverbank', 0):,.2f}", ephemeral=True)
            return
        
        # Deduct from server bank
        guild_data['serverbank'] -= parsed_amount
        guild_ref.set(guild_data)
        
        # Add to admin's wallet
        data = get_user_data(interaction.user.id)
        data['wallet'] += parsed_amount
        update_user_data(interaction.user.id, data)
        
        embed = discord.Embed(
            title="🏛️ Server Bank Withdrawal Successful",
            description=f"Withdrew ${parsed_amount:,.2f} from server bank to your wallet!",
            color=discord.Color.orange()
        )
        embed.add_field(name='Remaining Server Bank', value=f"${guild_data['serverbank']:,.2f}", inline=True)
        embed.add_field(name='Your Wallet', value=f"${data['wallet']:,.2f}", inline=True)
        
        await interaction.response.send_message(embed=embed, ephemeral=True)
        
    except ValueError as e:
        await interaction.response.send_message(f"❌ Invalid amount format! Use numbers or k/m/b/t suffixes (e.g., 5k, 2.5m)", ephemeral=True)
    except Exception as e:
        await interaction.response.send_message("❌ Error processing withdrawal!", ephemeral=True)
        print(f"Serverbank withdraw error: {e}")

@bot.command(aliases=['sbw', 'sbwithdraw'])
async def serverbank_withdraw_prefix(ctx, amount):
    """Admin prefix command to withdraw from server bank"""
    if str(ctx.author.id) not in ADMIN_IDS:
        await ctx.send("❌ You are not authorized to use this command.")
        return
        
    try:
        parsed_amount = parse_amount(amount)
        if parsed_amount <= 0:
            await ctx.send("❌ Amount must be positive!")
            return
            
        guild_ref = db.reference(f'guilds/{ctx.guild.id}')
        guild_data = guild_ref.get() or {'serverbank': 0, 'contributors': {}}
        
        if guild_data.get('serverbank', 0) < parsed_amount:
            await ctx.send(f"❌ Insufficient server bank funds! Balance: ${guild_data.get('serverbank', 0):,.2f}")
            return
        
        # Deduct from server bank
        guild_data['serverbank'] -= parsed_amount
        guild_ref.set(guild_data)
        
        # Add to admin's wallet
        data = get_user_data(ctx.author.id)
        data['wallet'] += parsed_amount
        update_user_data(ctx.author.id, data)
        
        embed = discord.Embed(
            title="🏛️ Server Bank Withdrawal Successful",
            description=f"Withdrew ${parsed_amount:,.2f} from server bank to your wallet!",
            color=discord.Color.orange()
        )
        embed.add_field(name='Remaining Server Bank', value=f"${guild_data['serverbank']:,.2f}", inline=True)
        embed.add_field(name='Your Wallet', value=f"${data['wallet']:,.2f}", inline=True)
        
        await ctx.send(embed=embed)
        
    except ValueError as e:
        await ctx.send(f"❌ Invalid amount format! Use numbers or k/m/b/t suffixes (e.g., 5k, 2.5m)")
    except Exception as e:
        await ctx.send("❌ Error processing withdrawal!")
        print(f"Serverbank withdraw prefix error: {e}")

@bot.tree.command(name="serverbank_pay", description="[Admin] Pay a user from the server bank")
@app_commands.describe(user="User to pay", amount="Amount to pay")
async def serverbank_pay_slash(interaction: discord.Interaction, user: discord.User, amount: str):
    """Admin command to pay user from server bank"""
    if not is_admin(interaction):
        await interaction.response.send_message("❌ You are not authorized to use this command.", ephemeral=True)
        return
        
    try:
        parsed_amount = parse_amount(amount)
        if parsed_amount <= 0:
            await interaction.response.send_message("❌ Amount must be positive!", ephemeral=True)
            return
            
        guild_ref = db.reference(f'guilds/{interaction.guild.id}')
        guild_data = guild_ref.get() or {'serverbank': 0, 'contributors': {}}
        
        if guild_data.get('serverbank', 0) < parsed_amount:
            await interaction.response.send_message(f"❌ Insufficient server bank funds! Balance: ${guild_data.get('serverbank', 0):,.2f}", ephemeral=True)
            return
        
        # Deduct from server bank
        guild_data['serverbank'] -= parsed_amount
        guild_ref.set(guild_data)
        
        # Add to user's wallet
        user_data = get_user_data(user.id)
        user_data['wallet'] += parsed_amount
        update_user_data(user.id, user_data)
        
        # Try to get Member object for mention formatting
        member = interaction.guild.get_member(user.id) if interaction.guild else user
        
        embed = discord.Embed(
            title="🏛️ Server Bank Payment Successful",
            description=f"Paid ${parsed_amount:,.2f} from server bank to {member.mention if member else user.name}!",
            color=discord.Color.green()
        )
        embed.add_field(name='Remaining Server Bank', value=f"${guild_data['serverbank']:,.2f}", inline=True)
        embed.add_field(name='User\'s New Wallet', value=f"${user_data['wallet']:,.2f}", inline=True)
        
        await interaction.response.send_message(embed=embed)
        
    except ValueError as e:
        await interaction.response.send_message(f"❌ Invalid amount format! Use numbers or k/m/b/t suffixes (e.g., 5k, 2.5m)", ephemeral=True)
    except Exception as e:
        await interaction.response.send_message("❌ Error processing payment!", ephemeral=True)
        print(f"Serverbank pay error: {e}")

@bot.command(aliases=['sbp', 'sbpay'])
async def serverbank_pay_prefix(ctx, user: discord.User, amount):
    """Admin prefix command to pay user from server bank"""
    if str(ctx.author.id) not in ADMIN_IDS:
        await ctx.send("❌ You are not authorized to use this command.")
        return
        
    try:
        parsed_amount = parse_amount(amount)
        if parsed_amount <= 0:
            await ctx.send("❌ Amount must be positive!")
            return
            
        guild_ref = db.reference(f'guilds/{ctx.guild.id}')
        guild_data = guild_ref.get() or {'serverbank': 0, 'contributors': {}}
        
        if guild_data.get('serverbank', 0) < parsed_amount:
            await ctx.send(f"❌ Insufficient server bank funds! Balance: ${guild_data.get('serverbank', 0):,.2f}")
            return
        
        # Deduct from server bank
        guild_data['serverbank'] -= parsed_amount
        guild_ref.set(guild_data)
        
        # Add to user's wallet
        user_data = get_user_data(user.id)
        user_data['wallet'] += parsed_amount
        update_user_data(user.id, user_data)
        
        # Try to get Member object for mention formatting
        member = ctx.guild.get_member(user.id) if ctx.guild else user
        
        embed = discord.Embed(
            title="🏛️ Server Bank Payment Successful",
            description=f"Paid ${parsed_amount:,.2f} from server bank to {member.mention if member else user.name}!",
            color=discord.Color.green()
        )
        embed.add_field(name='Remaining Server Bank', value=f"${guild_data['serverbank']:,.2f}", inline=True)
        embed.add_field(name='User\'s New Wallet', value=f"${user_data['wallet']:,.2f}", inline=True)
        
        await ctx.send(embed=embed)
        
    except ValueError as e:
        await ctx.send(f"❌ Invalid amount format! Use numbers or k/m/b/t suffixes (e.g., 5k, 2.5m)")
    except Exception as e:
        await ctx.send("❌ Error processing payment!")
        print(f"Serverbank pay prefix error: {e}")

@bot.tree.command(name="copy_trade", description="Copy another user's trades")
@app_commands.describe(user="User to copy")
async def copy_trade(interaction: discord.Interaction, user: discord.User):
    """Copy trading functionality"""
    try:
        if user.id == interaction.user.id or user.bot:
            await interaction.response.send_message("❌ Invalid target", ephemeral=True)
            return
        
        data = get_user_data(interaction.user.id)
        target_data = get_user_data(user.id)
        
        if not target_data.get('stocks'):
            await interaction.response.send_message("❌ No investments to copy!", ephemeral=True)
            return
        
        if str(user.id) in data.setdefault('social', {}).setdefault('copy_trades', []):
            await interaction.response.send_message("❌ Already copying!", ephemeral=True)
            return
        
        data['social']['copy_trades'].append(str(user.id))
        update_user_data(interaction.user.id, data)
        
        embed = discord.Embed(
            title="🤝 Copy Trading Activated",
            description=f"Copying {user.display_name}")
        embed.add_field(
            name='Their Portfolio',
            value=f"Stocks: {len(target_data['stocks'])}\nInvested: ${sum(s.get('invested', 0) for s in target_data['stocks'].values()):,.2f}"
        )
        embed.add_field(
            name='How it works',
            value="You may copy their trade decisions within 5 minutes of notification."
        )
        
        await interaction.response.send_message(embed=embed)
        
    except Exception as e:
        await interaction.response.send_message("❌ Error setting up copy trading!", ephemeral=True)
        print(f"Copy trade error: {e}")

# Enhanced Lootbox System Configuration
LOOTBOX_CONFIG = {
    'starter': {
        'name': 'Starter Box',
        'emoji': '📦',
        'color': discord.Color.dark_gray(),
        'wallet_cost': 250,
        'gem_cost': 0,  # Free to earn
        'nft_chance': 0.15,
        'gem_min': 2, 'gem_max': 8,
        'coin_min': 100, 'coin_max': 400,
        'rarity': 'Common'
    },
    'bronze': {
        'name': 'Bronze Box',
        'emoji': '🟫',
        'color': discord.Color.orange(),
        'wallet_cost': 500,
        'gem_cost': 15,
        'nft_chance': 0.3,
        'gem_min': 5, 'gem_max': 15,
        'coin_min': 200, 'coin_max': 800,
        'rarity': 'Common'
    },
    'silver': {
        'name': 'Silver Box',
        'emoji': '⚪',
        'color': discord.Color.light_grey(),
        'wallet_cost': 2000,
        'gem_cost': 50,
        'nft_chance': 0.5,
        'gem_min': 15, 'gem_max': 35,
        'coin_min': 800, 'coin_max': 2500,
        'rarity': 'Uncommon'
    },
    'gold': {
        'name': 'Gold Box',
        'emoji': '🟡',
        'color': discord.Color.gold(),
        'wallet_cost': 5000,
        'gem_cost': 120,
        'nft_chance': 0.7,
        'gem_min': 35, 'gem_max': 75,
        'coin_min': 2000, 'coin_max': 8000,
        'rarity': 'Rare'
    },
    'platinum': {
        'name': 'Platinum Box',
        'emoji': '🔘',
        'color': discord.Color.from_rgb(229, 228, 226),
        'wallet_cost': 12000,
        'gem_cost': 250,
        'nft_chance': 0.85,
        'gem_min': 75, 'gem_max': 150,
        'coin_min': 5000, 'coin_max': 15000,
        'rarity': 'Epic'
    },
    'diamond': {
        'name': 'Diamond Box',
        'emoji': '💎',
        'color': discord.Color.from_rgb(185, 242, 255),
        'wallet_cost': 25000,
        'gem_cost': 500,
        'nft_chance': 0.95,
        'gem_min': 150, 'gem_max': 300,
        'coin_min': 10000, 'coin_max': 30000,
        'rarity': 'Legendary'
    },
    'mythic': {
        'name': 'Mythic Box',
        'emoji': '🌟',
        'color': discord.Color.from_rgb(255, 215, 0),
        'wallet_cost': 50000,
        'gem_cost': 1000,
        'nft_chance': 0.99,
        'gem_min': 300, 'gem_max': 600,
        'coin_min': 25000, 'coin_max': 75000,
        'rarity': 'Mythic'
    }
}

@bot.tree.command(name="open_box", description="Open a lootbox with wallet money or gems!")
@app_commands.describe(box_type="Type of lootbox", currency="Pay with wallet or gems")
@app_commands.choices(
    box_type=[
        app_commands.Choice(name="📦 Starter Box ($250 / Free)", value="starter"),
        app_commands.Choice(name="🟫 Bronze Box ($500 / 15 gems)", value="bronze"),
        app_commands.Choice(name="⚪ Silver Box ($2K / 50 gems)", value="silver"),
        app_commands.Choice(name="🟡 Gold Box ($5K / 120 gems)", value="gold"),
        app_commands.Choice(name="🔘 Platinum Box ($12K / 250 gems)", value="platinum"),
        app_commands.Choice(name="💎 Diamond Box ($25K / 500 gems)", value="diamond"),
        app_commands.Choice(name="🌟 Mythic Box ($50K / 1000 gems)", value="mythic")
    ],
    currency=[
        app_commands.Choice(name="💰 Wallet Money", value="wallet"),
        app_commands.Choice(name="💎 Gems", value="gems")
    ]
)
async def open_box(interaction: discord.Interaction, box_type: str, currency: str = "wallet"):
    """Enhanced lootbox opening system with multiple tiers and payment options"""
    try:
        if box_type not in LOOTBOX_CONFIG:
            await interaction.response.send_message("❌ Invalid lootbox type!", ephemeral=True)
            return
        
        data = get_user_data(interaction.user.id)
        box_data = LOOTBOX_CONFIG[box_type]
        
        # Determine cost based on currency
        if currency == "gems":
            cost = box_data['gem_cost']
            if box_type == "starter" and cost == 0:
                await interaction.response.send_message("❌ Starter boxes cannot be purchased with gems! Use wallet or claim free ones.", ephemeral=True)
                return
            if data.get('gems', 0) < cost:
                await interaction.response.send_message(f"❌ Need {cost:,} gems for {box_data['name']}! You have {data.get('gems', 0):,} gems.", ephemeral=True)
                return
            data['gems'] -= cost
            payment_text = f"{cost:,} gems"
        else:  # wallet
            cost = box_data['wallet_cost']
            if data['wallet'] < cost:
                await interaction.response.send_message(f"❌ Need ${cost:,} for {box_data['name']}! You have ${data['wallet']:,.2f}.", ephemeral=True)
                return
            data['wallet'] -= cost
            payment_text = f"${cost:,}"
        
        # Generate rewards with risk factor - not guaranteed return
        # Random chance system for different reward outcomes
        reward_roll = random.random()
        
        # 50% chance for normal rewards, 25% for better, 25% for worse
        if reward_roll < 0.25:  # Bad luck - reduced rewards
            gems_multiplier = random.uniform(0.3, 0.7)
            coins_multiplier = random.uniform(0.3, 0.7)
            luck_text = "💀 Bad Luck!"
        elif reward_roll < 0.75:  # Normal rewards
            gems_multiplier = random.uniform(0.8, 1.0)
            coins_multiplier = random.uniform(0.8, 1.0)
            luck_text = "✨ Normal"
        else:  # Good luck - bonus rewards
            gems_multiplier = random.uniform(1.01, 2.0)
            coins_multiplier = random.uniform(1.01, 2.0)
            luck_text = "🍀 Lucky!"
        
        # Apply multipliers to base rewards
        base_gems = random.randint(box_data['gem_min'], box_data['gem_max'])
        base_coins = random.randint(box_data['coin_min'], box_data['coin_max'])
        
        gems = int(base_gems * gems_multiplier)
        coins = int(base_coins * coins_multiplier)
        
        # Sometimes give NO coins at all (10% chance on cheaper boxes)
        if box_type in ['starter', 'bronze'] and random.random() < 0.1:
            coins = 0
            luck_text = "💸 Empty!"
        
        data.setdefault('gems', 0)
        data['gems'] += gems
        data['wallet'] += coins
        
        rewards = [f"💎 {gems} gems", f"💰 ${coins:,}", f"🎲 {luck_text}"]
        
        # NFT chance with rarity boost for higher tier boxes
        nft_obtained = False
        if random.random() < box_data['nft_chance']:
            nft = await generate_nft()
            # Higher tier boxes have better chance for rare NFTs
            if box_type in ['platinum', 'diamond', 'mythic']:
                # Boost NFT rarity for premium boxes
                rarity_boost = random.choice(['Rare', 'Epic', 'Legendary'] if box_type == 'platinum' else 
                                           ['Epic', 'Legendary', 'Mythic'] if box_type == 'diamond' else 
                                           ['Legendary', 'Mythic'])
                nft['rarity'] = rarity_boost
            
            data.setdefault('nfts', {})[nft['id']] = nft
            rewards.append(f"🖼️ {nft['rarity']} NFT: {nft['name']}")
            nft_obtained = True
        
        # Track box openings for statistics
        data.setdefault('lootbox_stats', {})
        data['lootbox_stats'].setdefault(box_type, 0)
        data['lootbox_stats'][box_type] += 1
        
        # Update clan quest progress for lootbox opening
        try:
            clan_id, clan_data = clan_system.get_user_clan(interaction.user.id)
            if clan_id and hasattr(clan_system, 'quests_system'):
                clan_system.quests_system.update_quest_progress(clan_id, "lootboxes", 1)
        except:
            pass
        
        update_user_data(interaction.user.id, data)
        
        embed = discord.Embed(
            title=f"{box_data['emoji']} {box_data['name']} Opened!",
            description=f"**Paid:** {payment_text}\n**Rarity Tier:** {box_data['rarity']}\n\n**🎁 Your Rewards:**",
            color=box_data['color']
        )
        embed.add_field(name='💰 Loot Obtained', value="\n".join(rewards), inline=True)
        embed.add_field(
            name="💼 New Balance",
            value=f"Wallet: ${data['wallet']:,}\nGems: {data['gems']:,}",
            inline=True
        )
        
        if nft_obtained:
            embed.add_field(
                name="🌟 Bonus!",
                value="You got an NFT! Check `/nft_collection` to view it.",
                inline=False
            )
        
        embed.set_footer(text=f"Box #{data['lootbox_stats'][box_type]} opened • Use `/claim_free_box` for free boxes!")
        
        await interaction.response.send_message(embed=embed)
        
    except Exception as e:
        await interaction.response.send_message("❌ Error opening box!", ephemeral=True)
        print(f"Lootbox error: {e}")

@bot.tree.command(name="clan_log", description="View the clan's audit log")
async def clan_log(interaction: discord.Interaction):
    """Display the clan's audit log, showing membership and financial actions"""
    try:
        user_id = interaction.user.id
        
        # Check if user is in a clan
        clan_id, clan_data = clan_system.get_user_clan(user_id)
        if not clan_id:
            await interaction.response.send_message(
                "❌ You're not in a clan! Join one to view audit logs.",
                ephemeral=True
            )
            return
        
        # Retrieve audit log
        log_ref = clan_system.db_ref.child('clans').child(clan_id).child('audit_log')
        audit_log = log_ref.get() or {}
        
        if not audit_log:
            embed = discord.Embed(
                title=f"🧾 Clan Audit Log for {clan_data.get('name', 'Unknown')}",
                description="No audit log entries found. Actions will appear here as they happen.",
                color=discord.Color.orange()
            )
            await interaction.response.send_message(embed=embed)
            return
        
        # Sort log entries by timestamp (newest first)
        log_items = list(audit_log.items())
        log_items.sort(key=lambda x: x[1]['timestamp'], reverse=True)
        
        # Format log entries with better formatting
        log_entries = []
        action_emojis = {
            "DEPOSIT": "💰",
            "WITHDRAW": "💸",
            "MEMBER_JOINED": "🎉",
            "MEMBER_LEFT": "👋",
            "MEMBER_KICKED": "👢",
            "MEMBER_PROMOTED": "⭐",
            "MEMBER_DEMOTED": "📉"
        }
        
        for log_id, entry in log_items[:20]:  # Show last 20 entries
            emoji = action_emojis.get(entry['action_type'], "📋")
            timestamp = entry['timestamp'][:19].replace('T', ' ')  # Format timestamp
            log_entries.append(f"{emoji} **{timestamp}** - {entry['details']}")
        
        embed = discord.Embed(
            title=f"🧾 Clan Audit Log for {clan_data.get('name', 'Unknown')}",
            description="\n\n".join(log_entries) if log_entries else "No recent activity.",
            color=discord.Color.blue()
        )
        
        embed.add_field(
            name="📊 Log Information",
            value=f"**Total Entries:** {len(audit_log)}\n**Showing:** Last {min(20, len(audit_log))} entries",
            inline=False
        )
        
        embed.set_footer(text="Audit log tracks all clan financial and membership actions")
        
        await interaction.response.send_message(embed=embed)
        
    except Exception as e:
        await interaction.response.send_message(
            "❌ An error occurred while retrieving the audit log!",
            ephemeral=True
        )
        print(f"Error retrieving clan audit log: {e}")

@bot.tree.command(name="clan_list", description="View all public clans")
async def clan_list(interaction: discord.Interaction):
    """Display all public clans, allowing users to request to join"""
    try:
        clans_ref = clan_system.db_ref.child('clans')
        all_clans = clans_ref.get() or {}
        
        public_clans = [
            {
                'name': clan_data.get('name', 'Unknown'),
                'level': clan_data.get('level', {}).get('current_level', 1),
                'members': len(clan_data.get('members', {})),
                'net_worth': clan_system.calculate_clan_net_worth(clan_data),
                'id': clan_id,
                'tag': clan_data.get('tag', '')
            }
            for clan_id, clan_data in all_clans.items()
            if isinstance(clan_data, dict) and clan_data.get('is_public', False)
        ]
        
        if not public_clans:
            embed = discord.Embed(
                title="🌐 Public Clans Directory",
                description="No public clans available at the moment.\n\nClan leaders can use `/clan_toggle_public` to make their clan public.",
                color=discord.Color.orange()
            )
            await interaction.response.send_message(embed=embed)
            return
        
        public_clans.sort(key=lambda c: c['net_worth'], reverse=True)
        
        embed = discord.Embed(
            title="🌐 Public Clans Directory",
            description="Browse public clans and contact leaders to join",
            color=discord.Color.green()
        )
        
        for i, clan in enumerate(public_clans[:10]):  # Show top 10
            rank_emoji = ["🥇", "🥈", "🥉"][i] if i < 3 else f"{i+1}."
            tag_text = f"[{clan['tag']}] " if clan['tag'] else ""
            
            embed.add_field(
                name=f"{rank_emoji} {tag_text}{clan['name']}",
                value=(
                    f"**Level:** {clan['level']} ⭐\n"
                    f"**Members:** {clan['members']} 👥\n"
                    f"**Net Worth:** ${clan['net_worth']:,.0f} 💎\n"
                    "*Contact clan leaders to request joining*"
                ),
                inline=True
            )
        
        embed.set_footer(text="Rankings based on clan net worth • Leaders can toggle public status")
        
        await interaction.response.send_message(embed=embed)
        
    except Exception as e:
        await interaction.response.send_message("❌ An error occurred while retrieving public clans.", ephemeral=True)
        print(f"Error retrieving public clans: {e}")

@bot.tree.command(name="clan_toggle_public", description="Toggle your clan's public status (Leader only)")
async def clan_toggle_public(interaction: discord.Interaction):
    """Toggle the public status of the clan so it appears or disappears from the public directory"""
    try:
        user_id = interaction.user.id
        clan_id, clan_data = clan_system.get_user_clan(user_id)
        
        if not clan_id:
            await interaction.response.send_message(
                "❌ You're not in a clan! Only clan leaders can toggle public status.",
                ephemeral=True
            )
            return
        
        if clan_data.get('leader') != str(user_id):
            await interaction.response.send_message(
                "❌ Only the clan leader can toggle the public status!",
                ephemeral=True
            )
            return
        
        success, new_status = clan_system.toggle_clan_public(clan_id)
        if success:
            status_text = "public" if new_status else "private"
            visibility_text = "will now appear" if new_status else "will no longer appear"
            
            embed = discord.Embed(
                title=f"🌐 Clan Status Updated",
                description=f"**{clan_data.get('name', 'Your clan')}** is now **{status_text}**.\n\nYour clan {visibility_text} in the public directory (`/clan_list`).",
                color=discord.Color.green() if new_status else discord.Color.orange()
            )
            
            if new_status:
                embed.add_field(
                    name="📋 Public Benefits",
                    value="• Visible in `/clan_list`\n• Easier to recruit members\n• Increased clan visibility",
                    inline=False
                )
            else:
                embed.add_field(
                    name="🔒 Private Benefits",
                    value="• Hidden from public view\n• Invite-only membership\n• More exclusive feel",
                    inline=False
                )
                
            await interaction.response.send_message(embed=embed)
        else:
            await interaction.response.send_message(
                f"❌ Could not toggle public status: {new_status}", ephemeral=True
            )
    except Exception as e:
        print(f"Error toggling clan public status: {e}")
        await interaction.response.send_message("❌ An error occurred while toggling public status!", ephemeral=True)

@bot.tree.command(name="claim_free_box", description="Claim your free lootboxes!")
async def claim_free_box(interaction: discord.Interaction):
    """Claim free lootboxes based on achievements and streaks"""
    try:
        data = get_user_data(interaction.user.id)
        now = datetime.utcnow()
        
        # Initialize free box tracking
        free_boxes = data.setdefault('free_boxes', {
            'last_weekly_claim': None,
            'streak_boxes_claimed': [],
            'achievement_boxes_claimed': []
        })
        
        claimed_boxes = []
        
        # 1. Weekly Free Starter Box
        last_weekly = free_boxes.get('last_weekly_claim')
        weekly_available = True
        
        if last_weekly:
            try:
                last_weekly_time = datetime.fromisoformat(last_weekly)
                days_since = (now - last_weekly_time).days
                weekly_available = days_since >= 7
            except:
                weekly_available = True
        
        if weekly_available:
            # Give free starter box
            box_data = LOOTBOX_CONFIG['starter']
            gems = random.randint(box_data['gem_min'], box_data['gem_max'])
            coins = random.randint(box_data['coin_min'], box_data['coin_max'])
            
            data.setdefault('gems', 0)
            data['gems'] += gems
            data['wallet'] += coins
            
            # NFT chance
            nft_reward = ""
            if random.random() < box_data['nft_chance']:
                nft = await generate_nft()
                data.setdefault('nfts', {})[nft['id']] = nft
                nft_reward = f"\n🖼️ {nft['rarity']} NFT: {nft['name']}"
            
            free_boxes['last_weekly_claim'] = now.isoformat()
            claimed_boxes.append(f"🎁 **Weekly Free Starter Box**\n💎 {gems} gems\n💰 ${coins:,}{nft_reward}")
        
        # 2. Salary Streak Milestone Boxes
        current_streak = data.get('streak', 0)
        streak_milestones = {7: 'bronze', 15: 'silver', 30: 'gold', 60: 'platinum', 100: 'diamond'}
        
        for milestone, box_type in streak_milestones.items():
            if current_streak >= milestone and milestone not in free_boxes['streak_boxes_claimed']:
                box_data = LOOTBOX_CONFIG[box_type]
                gems = random.randint(box_data['gem_min'], box_data['gem_max'])
                coins = random.randint(box_data['coin_min'], box_data['coin_max'])
                
                data['gems'] += gems
                data['wallet'] += coins
                
                # Higher NFT chance for milestone boxes
                nft_reward = ""
                if random.random() < (box_data['nft_chance'] + 0.1):  # +10% NFT chance
                    nft = await generate_nft()
                    if box_type in ['platinum', 'diamond']:
                        # Guarantee higher rarity for big milestones
                        nft['rarity'] = random.choice(['Epic', 'Legendary'] if box_type == 'platinum' else ['Legendary', 'Mythic'])
                    data.setdefault('nfts', {})[nft['id']] = nft
                    nft_reward = f"\n🖼️ {nft['rarity']} NFT: {nft['name']}"
                
                free_boxes['streak_boxes_claimed'].append(milestone)
                claimed_boxes.append(f"🔥 **{milestone}-Day Streak {box_data['name']}**\n💎 {gems} gems\n💰 ${coins:,}{nft_reward}")
        
        # 3. Net Worth Achievement Boxes
        wallet = data.get('wallet', 0)
        bank = data.get('bank', 0)
        fd_value = sum(fd.get('amount', 0) for fd in data.get('fds', []) if not fd.get('isWithdrawn', False))
        stock_value = sum(stock.get('invested', 0) for stock in data.get('stocks', {}).values())
        net_worth = wallet + bank + fd_value + stock_value
        
        net_worth_milestones = {
            10000: 'bronze',    # $10K
            50000: 'silver',    # $50K  
            100000: 'gold',     # $100K
            500000: 'platinum', # $500K
            1000000: 'diamond', # $1M
            5000000: 'mythic'   # $5M
        }
        
        for milestone, box_type in net_worth_milestones.items():
            if net_worth >= milestone and f"networth_{milestone}" not in free_boxes['achievement_boxes_claimed']:
                box_data = LOOTBOX_CONFIG[box_type]
                gems = random.randint(box_data['gem_min'], box_data['gem_max'])
                coins = random.randint(box_data['coin_min'], box_data['coin_max'])
                
                data['gems'] += gems
                data['wallet'] += coins
                
                # Guaranteed NFT for net worth milestones
                nft = await generate_nft()
                if box_type in ['platinum', 'diamond', 'mythic']:
                    # Guarantee premium rarity
                    nft['rarity'] = random.choice(['Epic', 'Legendary'] if box_type == 'platinum' else 
                                                ['Legendary', 'Mythic'] if box_type == 'diamond' else 
                                                ['Mythic'])
                data.setdefault('nfts', {})[nft['id']] = nft
                nft_reward = f"\n🖼️ {nft['rarity']} NFT: {nft['name']}"
                
                free_boxes['achievement_boxes_claimed'].append(f"networth_{milestone}")
                claimed_boxes.append(f"💰 **${milestone:,} Net Worth {box_data['name']}**\n💎 {gems} gems\n💰 ${coins:,}{nft_reward}")
        
        data['free_boxes'] = free_boxes
        update_user_data(interaction.user.id, data)
        
        if claimed_boxes:
            embed = discord.Embed(
                title="🎁 Free Lootboxes Claimed!",
                description="\n\n".join(claimed_boxes),
                color=discord.Color.green()
            )
            embed.add_field(
                name="💼 Updated Balance",
                value=f"Wallet: ${data['wallet']:,}\nGems: {data['gems']:,}",
                inline=True
            )
            embed.set_footer(text="Keep up the great work! More milestones = more free boxes!")
        else:
            next_rewards = []
            
            # Show when next weekly box is available
            if last_weekly:
                try:
                    last_weekly_time = datetime.fromisoformat(last_weekly)
                    days_left = 7 - (now - last_weekly_time).days
                    if days_left > 0:
                        next_rewards.append(f"📦 Weekly starter box in {days_left} days")
                except:
                    pass
            
            # Show next streak milestone
            next_streak_milestone = None
            for milestone in sorted(streak_milestones.keys()):
                if current_streak < milestone:
                    next_streak_milestone = milestone
                    break
            
            if next_streak_milestone:
                days_needed = next_streak_milestone - current_streak
                box_name = streak_milestones[next_streak_milestone]
                next_rewards.append(f"🔥 {LOOTBOX_CONFIG[box_name]['name']} in {days_needed} more salary streak days")
            
            # Show next net worth milestone
            next_networth_milestone = None
            for milestone in sorted(net_worth_milestones.keys()):
                if net_worth < milestone:
                    next_networth_milestone = milestone
                    break
            
            if next_networth_milestone:
                needed = next_networth_milestone - net_worth
                box_name = net_worth_milestones[next_networth_milestone]
                next_rewards.append(f"💰 {LOOTBOX_CONFIG[box_name]['name']} at ${next_networth_milestone:,} net worth (need ${needed:,} more)")
            
            embed = discord.Embed(
                title="📦 No Free Boxes Available",
                description="You've claimed all available free boxes! Here's what you can work towards:",
                color=discord.Color.orange()
            )
            
            if next_rewards:
                embed.add_field(
                    name="🎯 Next Rewards",
                    value="\n".join(next_rewards[:3]),  # Show top 3
                    inline=False
                )
            
            embed.add_field(
                name="📊 Current Progress",
                value=f"Salary Streak: {current_streak} days\nNet Worth: ${net_worth:,.2f}",
                inline=True
            )
        
        await interaction.response.send_message(embed=embed)
        
    except Exception as e:
        await interaction.response.send_message("❌ Error claiming free boxes!", ephemeral=True)
        print(f"Free box claim error: {e}")

# ==================== LOOTBOX SHOP SYSTEM ====================

class LootboxShopView(ui.View):
    """Interactive lootbox shop interface"""
    
    def __init__(self, user_id):
        super().__init__(timeout=300)
        self.user_id = user_id
        self.current_page = 0
        self.boxes_per_page = 3
        self.box_types = list(LOOTBOX_CONFIG.keys())
    
    def get_shop_embed(self):
        """Create shop embed with current page of lootboxes"""
        start_idx = self.current_page * self.boxes_per_page
        end_idx = min(start_idx + self.boxes_per_page, len(self.box_types))
        current_boxes = self.box_types[start_idx:end_idx]
        
        embed = discord.Embed(
            title="🛒 GetAlife Lootbox Shop",
            description="Premium lootboxes with guaranteed rewards! Choose your payment method wisely.",
            color=discord.Color.gold()
        )
        
        for box_type in current_boxes:
            box_data = LOOTBOX_CONFIG[box_type]
            
            # Calculate value proposition
            avg_gems = (box_data['gem_min'] + box_data['gem_max']) / 2
            avg_coins = (box_data['coin_min'] + box_data['coin_max']) / 2
            total_value = avg_coins + (avg_gems * 50)  # Assume 1 gem = $50
            
            wallet_roi = ((total_value - box_data['wallet_cost']) / box_data['wallet_cost'] * 100) if box_data['wallet_cost'] > 0 else 0
            
            field_value = (
                f"💰 **Wallet Cost:** ${box_data['wallet_cost']:,}\n"
                f"💎 **Gem Cost:** {box_data['gem_cost']:,} gems\n"
                f"🎁 **Rewards:** {avg_gems:.0f} gems + ${avg_coins:,}\n"
                f"🖼️ **NFT Chance:** {box_data['nft_chance']*100:.0f}%\n"
                f"📊 **ROI (Wallet):** {wallet_roi:+.1f}%\n"
                f"🌟 **Rarity Tier:** {box_data['rarity']}"
            )
            
            embed.add_field(
                name=f"{box_data['emoji']} {box_data['name']}",
                value=field_value,
                inline=True
            )
        
        embed.add_field(
            name="💡 Pro Tips",
            value=(
                "• Gems offer better value than wallet money!\n"
                "• Higher tier boxes have better NFT chances\n"
                "• Premium boxes guarantee rare NFT rarities"
            ),
            inline=False
        )
        
        embed.set_footer(text=f"Page {self.current_page + 1}/{(len(self.box_types) + self.boxes_per_page - 1) // self.boxes_per_page} • Use buttons to navigate and purchase")
        
        return embed
    
    def update_buttons(self):
        """Update button states based on current page"""
        max_pages = (len(self.box_types) + self.boxes_per_page - 1) // self.boxes_per_page
        
        # Enable/disable navigation buttons
        for item in self.children:
            if hasattr(item, 'custom_id'):
                if item.custom_id == 'prev_page':
                    item.disabled = self.current_page == 0
                elif item.custom_id == 'next_page':
                    item.disabled = self.current_page >= max_pages - 1
    
    @ui.button(label="◀️ Previous", style=discord.ButtonStyle.gray, custom_id="prev_page")
    async def previous_page(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your shop!", ephemeral=True)
            return
        
        if self.current_page > 0:
            self.current_page -= 1
            self.update_buttons()
            embed = self.get_shop_embed()
            await interaction.response.edit_message(embed=embed, view=self)
        else:
            await interaction.response.defer()
    
    @ui.button(label="▶️ Next", style=discord.ButtonStyle.gray, custom_id="next_page")
    async def next_page(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your shop!", ephemeral=True)
            return
        
        max_pages = (len(self.box_types) + self.boxes_per_page - 1) // self.boxes_per_page
        if self.current_page < max_pages - 1:
            self.current_page += 1
            self.update_buttons()
            embed = self.get_shop_embed()
            await interaction.response.edit_message(embed=embed, view=self)
        else:
            await interaction.response.defer()
    
    @ui.button(label="🛒 Quick Buy", style=discord.ButtonStyle.green, emoji="💰")
    async def quick_buy(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your shop!", ephemeral=True)
            return
        
        await interaction.response.send_modal(QuickBuyModal(self.user_id))
    
    @ui.button(label="🎁 Free Boxes", style=discord.ButtonStyle.blurple, emoji="🆓")
    async def claim_free_boxes(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your shop!", ephemeral=True)
            return
        
        await claim_free_box(interaction)
    
    @ui.button(label="📊 My Stats", style=discord.ButtonStyle.secondary, emoji="📈")
    async def view_stats(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your shop!", ephemeral=True)
            return
        
        data = get_user_data(interaction.user.id)
        stats = data.get('lootbox_stats', {})
        
        if not stats:
            await interaction.response.send_message("📊 You haven't opened any lootboxes yet! Visit the shop to get started.", ephemeral=True)
            return
        
        embed = discord.Embed(
            title="📊 Your Lootbox Statistics",
            description="Track your lootbox opening history and rewards",
            color=discord.Color.blue()
        )
        
        total_opened = sum(stats.values())
        total_spent_wallet = sum(LOOTBOX_CONFIG[box]['wallet_cost'] * count for box, count in stats.items())
        
        embed.add_field(
            name="📦 Boxes Opened",
            value=f"**Total:** {total_opened:,} boxes\n**Wallet Spent:** ${total_spent_wallet:,}",
            inline=True
        )
        
        # Individual box stats
        box_breakdown = []
        for box_type, count in stats.items():
            if count > 0:
                box_data = LOOTBOX_CONFIG[box_type]
                box_breakdown.append(f"{box_data['emoji']} {box_data['name']}: {count:,}")
        
        if box_breakdown:
            embed.add_field(
                name="📈 Breakdown by Type",
                value="\n".join(box_breakdown[:10]),  # Limit to prevent embed overflow
                inline=True
            )
        
        embed.add_field(
            name="💰 Current Balance",
            value=f"Wallet: ${data['wallet']:,.2f}\nGems: {data.get('gems', 0):,}",
            inline=True
        )
        
        await interaction.response.send_message(embed=embed, ephemeral=True)

class QuickBuyModal(ui.Modal, title='Quick Purchase Lootbox'):
    """Modal for quick lootbox purchases"""
    
    def __init__(self, user_id):
        super().__init__()
        self.user_id = user_id
    
    box_type = ui.TextInput(
        label='Lootbox Type',
        placeholder='starter, bronze, silver, gold, platinum, diamond, mythic',
        max_length=20
    )
    
    quantity = ui.TextInput(
        label='Quantity',
        placeholder='How many boxes? (1-50)',
        default='1',
        max_length=2
    )
    
    payment_method = ui.TextInput(
        label='Payment Method',
        placeholder='wallet or gems',
        default='wallet',
        max_length=10
    )
    
    async def on_submit(self, interaction: discord.Interaction):
        try:
            box_type = self.box_type.value.lower().strip()
            quantity = int(self.quantity.value.strip())
            payment_method = self.payment_method.value.lower().strip()
            
            # Validation
            if box_type not in LOOTBOX_CONFIG:
                await interaction.response.send_message(
                    f"❌ Invalid box type! Available: {', '.join(LOOTBOX_CONFIG.keys())}",
                    ephemeral=True
                )
                return
            
            if quantity < 1 or quantity > 50:
                await interaction.response.send_message("❌ Quantity must be between 1-50!", ephemeral=True)
                return
            
            if payment_method not in ['wallet', 'gems']:
                await interaction.response.send_message("❌ Payment method must be 'wallet' or 'gems'!", ephemeral=True)
                return
            
            data = get_user_data(interaction.user.id)
            box_data = LOOTBOX_CONFIG[box_type]
            
            # Calculate total cost
            if payment_method == 'gems':
                total_cost = box_data['gem_cost'] * quantity
                if box_type == "starter" and total_cost == 0:
                    await interaction.response.send_message("❌ Starter boxes cannot be purchased with gems!", ephemeral=True)
                    return
                if data.get('gems', 0) < total_cost:
                    await interaction.response.send_message(
                        f"❌ Need {total_cost:,} gems! You have {data.get('gems', 0):,} gems.",
                        ephemeral=True
                    )
                    return
            else:  # wallet
                total_cost = box_data['wallet_cost'] * quantity
                if data['wallet'] < total_cost:
                    await interaction.response.send_message(
                        f"❌ Need ${total_cost:,}! You have ${data['wallet']:,.2f}.",
                        ephemeral=True
                    )
                    return
            
            # Process bulk purchase
            await interaction.response.defer()
            
            total_gems_earned = 0
            total_coins_earned = 0
            nfts_obtained = []
            
            for i in range(quantity):
                # Deduct cost (only on first iteration to avoid double-charging)
                if i == 0:
                    if payment_method == 'gems':
                        data['gems'] -= total_cost
                    else:
                        data['wallet'] -= total_cost
                
                # Generate rewards
                gems = random.randint(box_data['gem_min'], box_data['gem_max'])
                coins = random.randint(box_data['coin_min'], box_data['coin_max'])
                
                total_gems_earned += gems
                total_coins_earned += coins
                
                # NFT chance
                if random.random() < box_data['nft_chance']:
                    nft = await generate_nft()
                    # Higher tier boxes get rarity boosts
                    if box_type in ['platinum', 'diamond', 'mythic']:
                        rarity_boost = random.choice(['Rare', 'Epic', 'Legendary'] if box_type == 'platinum' else 
                                                   ['Epic', 'Legendary', 'Mythic'] if box_type == 'diamond' else 
                                                   ['Legendary', 'Mythic'])
                        nft['rarity'] = rarity_boost
                    
                    data.setdefault('nfts', {})[nft['id']] = nft
                    nfts_obtained.append(nft)
            
            # Apply all rewards
            data.setdefault('gems', 0)
            data['gems'] += total_gems_earned
            data['wallet'] += total_coins_earned
            
            # Update statistics
            data.setdefault('lootbox_stats', {})
            data['lootbox_stats'].setdefault(box_type, 0)
            data['lootbox_stats'][box_type] += quantity
            
            update_user_data(interaction.user.id, data)
            
            # Create result embed
            embed = discord.Embed(
                title=f"🎉 Bulk Purchase Complete!",
                description=f"Opened {quantity}x {box_data['emoji']} {box_data['name']}",
                color=box_data['color']
            )
            
            embed.add_field(
                name="💰 Total Cost",
                value=f"{total_cost:,} {'gems' if payment_method == 'gems' else 'dollars'}",
                inline=True
            )
            
            embed.add_field(
                name="🎁 Total Rewards",
                value=f"💎 {total_gems_earned:,} gems\n💰 ${total_coins_earned:,}",
                inline=True
            )
            
            embed.add_field(
                name="💼 New Balance",
                value=f"Wallet: ${data['wallet']:,}\nGems: {data['gems']:,}",
                inline=True
            )
            
            if nfts_obtained:
                nft_list = [f"🖼️ {nft['rarity']} {nft['name']}" for nft in nfts_obtained[:5]]
                if len(nfts_obtained) > 5:
                    nft_list.append(f"... and {len(nfts_obtained) - 5} more!")
                
                embed.add_field(
                    name=f"🌟 NFTs Obtained ({len(nfts_obtained)})",
                    value="\n".join(nft_list),
                    inline=False
                )
            
            embed.set_footer(text=f"Thanks for shopping! Use /nft_collection to view your NFTs.")
            
            await interaction.followup.send(embed=embed)
            
        except ValueError:
            await interaction.response.send_message("❌ Invalid quantity! Please enter a number between 1-50.", ephemeral=True)
        except Exception as e:
            await interaction.response.send_message("❌ Error processing purchase!", ephemeral=True)
            print(f"Quick buy error: {e}")

@bot.tree.command(name="shop", description="🛒 Browse and purchase lootboxes from the premium shop!")
async def shop(interaction: discord.Interaction):
    """Interactive lootbox shop with advanced features"""
    try:
        view = LootboxShopView(interaction.user.id)
        view.update_buttons()
        embed = view.get_shop_embed()
        
        await interaction.response.send_message(embed=embed, view=view)
        
    except Exception as e:
        await interaction.response.send_message("❌ Error loading shop!", ephemeral=True)
        print(f"Shop error: {e}")

@bot.command(aliases=['shop', 'store', 'lootshop'])
async def shop_prefix(ctx):
    """Prefix version of shop command"""
    try:
        view = LootboxShopView(ctx.author.id)
        view.update_buttons()
        embed = view.get_shop_embed()
        
        await ctx.send(embed=embed, view=view)
        
    except Exception as e:
        await ctx.send("❌ Error loading shop!")
        print(f"Shop prefix error: {e}")

@bot.tree.command(name="lootbox_info", description="See all available lootboxes, prices, and rewards!")
async def lootbox_info(interaction: discord.Interaction):
    """Display comprehensive lootbox information"""
    try:
        embed = discord.Embed(
            title="📦 Lootbox System Guide",
            description="Complete guide to lootbox tiers, prices, and earning methods",
            color=discord.Color.blue()
        )
        
        # Lootbox tiers
        tier_info = []
        for box_type, data in LOOTBOX_CONFIG.items():
            tier_info.append(
                f"{data['emoji']} **{data['name']}** ({data['rarity']})\n"
                f"${data['wallet_cost']:,} or {data['gem_cost']} gems\n"
                f"NFT Chance: {data['nft_chance']*100:.0f}% | Gems: {data['gem_min']}-{data['gem_max']} | Coins: ${data['coin_min']:,}-${data['coin_max']:,}"
            )
        
        embed.add_field(
            name="🏆 Lootbox Tiers",
            value="\n\n".join(tier_info[:4]),  # First 4 tiers
            inline=False
        )
        
        embed.add_field(
            name="🔥 Premium Tiers",
            value="\n\n".join(tier_info[4:]),  # Last 3 tiers
            inline=False
        )
        
        embed.add_field(
            name="🎁 Free Earning Methods",
            value=(
                "📅 **Weekly:** Free starter box every 7 days\n"
                "🔥 **Salary Streaks:** 7d=Bronze, 15d=Silver, 30d=Gold, 60d=Platinum, 100d=Diamond\n"
                "💰 **Net Worth:** $10K=Bronze, $50K=Silver, $100K=Gold, $500K=Platinum, $1M=Diamond, $5M=Mythic"
            ),
            inline=False
        )
        
        embed.add_field(
            name="💳 Payment Options",
            value=(
                "💰 **Wallet Money:** Use `/open_box` with wallet currency\n"
                "💎 **Gems:** Use `/open_box` with gems (better value!)\n"
                "🎁 **Free Claims:** Use `/claim_free_box` for milestone rewards"
            ),
            inline=False
        )
        
        data = get_user_data(interaction.user.id)
        wallet = data.get('wallet', 0)
        bank = data.get('bank', 0)
        fd_value = sum(fd.get('amount', 0) for fd in data.get('fds', []) if not fd.get('isWithdrawn', False))
        stock_value = sum(stock.get('invested', 0) for stock in data.get('stocks', {}).values())
        net_worth = wallet + bank + fd_value + stock_value
        current_streak = data.get('streak', 0)
        
        embed.add_field(
            name="📊 Your Progress",
            value=f"Salary Streak: {current_streak} days\nNet Worth: ${net_worth:,.2f}\nGems: {data.get('gems', 0):,}",
            inline=True
        )
        
        embed.set_footer(text="Tip: Gems offer better value than wallet money for premium boxes!")
        
        await interaction.response.send_message(embed=embed)
        
    except Exception as e:
        await interaction.response.send_message("❌ Error loading lootbox info!", ephemeral=True)
        print(f"Lootbox info error: {e}")

# Prefix command versions for compatibility
@bot.command(name="open_box", aliases=['openbox', 'box'])
async def open_box_prefix(ctx, box_type: str = "starter", currency: str = "wallet"):
    """Prefix version of open_box command"""
    try:
        if box_type.lower() not in LOOTBOX_CONFIG:
            available_types = ", ".join(LOOTBOX_CONFIG.keys())
            await ctx.send(f"❌ Invalid box type! Available: {available_types}")
            return
        
        # Create a mock interaction object for compatibility
        class MockInteraction:
            def __init__(self, user, response_func):
                self.user = user
                self.response_func = response_func
                
            async def response_send_message(self, content=None, embed=None, ephemeral=False):
                if embed:
                    await self.response_func(embed=embed)
                else:
                    await self.response_func(content)
        
        mock_interaction = MockInteraction(ctx.author, ctx.send)
        mock_interaction.response = mock_interaction
        
        # Call the main function
        await open_box(mock_interaction, box_type.lower(), currency.lower())
        
    except Exception as e:
        await ctx.send("❌ Error opening box!")
        print(f"Open box prefix error: {e}")

@bot.command(name="claim_free_box", aliases=['freebox', 'claimbox'])
async def claim_free_box_prefix(ctx):
    """Prefix version of claim_free_box command"""
    try:
        # Create a mock interaction object for compatibility
        class MockInteraction:
            def __init__(self, user, response_func):
                self.user = user
                self.response_func = response_func
                
            async def response_send_message(self, content=None, embed=None, ephemeral=False):
                if embed:
                    await self.response_func(embed=embed)
                else:
                    await self.response_func(content)
        
        mock_interaction = MockInteraction(ctx.author, ctx.send)
        mock_interaction.response = mock_interaction
        
        # Call the main function
        await claim_free_box(mock_interaction)
        
    except Exception as e:
        await ctx.send("❌ Error claiming free boxes!")
        print(f"Claim free box prefix error: {e}")

@bot.command(name="check_lootboxes", aliases=["lootboxes"])
async def check_lootboxes(ctx):
    """Check user's lootbox stats via a prefix command"""
    data = get_user_data(ctx.author.id)
    stats = data.get('lootbox_stats', {})
    if not stats:
        await ctx.send("📦 You haven't opened any lootboxes yet!")
        return
    
    embed = discord.Embed(
        title="📊 Your Lootbox Statistics",
        description="Track your lootbox opening history and rewards",
        color=discord.Color.blue()
    )

    total_opened = sum(stats.values())
    total_spent_wallet = sum(LOOTBOX_CONFIG[box]['wallet_cost'] * count for box, count in stats.items())

    embed.add_field(
        name="📦 Boxes Opened",
        value=f"**Total:** {total_opened:,} boxes\n**Wallet Spent:** ${total_spent_wallet:,}",
        inline=True
    )

    # Individual box stats
    box_breakdown = []
    for box_type, count in stats.items():
        if count > 0:
            box_data = LOOTBOX_CONFIG[box_type]
            box_breakdown.append(f"{box_data['emoji']} {box_data['name']}: {count:,}")

    if box_breakdown:
        embed.add_field(
            name="📈 Breakdown by Type",
            value="\n".join(box_breakdown[:10]),  # Limit to prevent embed overflow
            inline=True
        )

    embed.add_field(
        name="💰 Current Balance",
        value=f"Wallet: ${data['wallet']:,.2f}\nGems: {data.get('gems', 0):,}",
        inline=True
    )

    await ctx.send(embed=embed)

@bot.tree.command(name="check_lootboxes", description="Check your lootbox statistics.")
async def check_lootboxes_slash(interaction: discord.Interaction):
    """Check user's lootbox stats via a slash command"""
    data = get_user_data(interaction.user.id)
    stats = data.get('lootbox_stats', {})
    if not stats:
        await interaction.response.send_message("📦 You haven't opened any lootboxes yet!", ephemeral=True)
        return

    embed = discord.Embed(
        title="📊 Your Lootbox Statistics",
        description="Track your lootbox opening history and rewards",
        color=discord.Color.blue()
    )

    total_opened = sum(stats.values())
    total_spent_wallet = sum(LOOTBOX_CONFIG[box]['wallet_cost'] * count for box, count in stats.items())

    embed.add_field(
        name="📦 Boxes Opened",
        value=f"**Total:** {total_opened:,} boxes\n**Wallet Spent:** ${total_spent_wallet:,}",
        inline=True
    )

    # Individual box stats
    box_breakdown = []
    for box_type, count in stats.items():
        if count > 0:
            box_data = LOOTBOX_CONFIG[box_type]
            box_breakdown.append(f"{box_data['emoji']} {box_data['name']}: {count:,}")

    if box_breakdown:
        embed.add_field(
            name="📈 Breakdown by Type",
            value="\n".join(box_breakdown[:10]),  # Limit to prevent embed overflow
            inline=True
        )

    embed.add_field(
        name="💰 Current Balance",
        value=f"Wallet: ${data['wallet']:,.2f}\nGems: {data.get('gems', 0):,}",
        inline=True
    )

    await interaction.response.send_message(embed=embed, ephemeral=True)

@bot.command(aliases=['boxinfo'])
async def lootbox_info_prefix(ctx):
    """Prefix version of lootbox_info command"""
    try:
        # Create a mock interaction object for compatibility
        class MockInteraction:
            def __init__(self, user, response_func):
                self.user = user
                self.response_func = response_func
                
            async def response_send_message(self, content=None, embed=None, ephemeral=False):
                if embed:
                    await self.response_func(embed=embed)
                else:
                    await self.response_func(content)
        
        mock_interaction = MockInteraction(ctx.author, ctx.send)
        mock_interaction.response = mock_interaction
        
        # Call the main function
        await lootbox_info(mock_interaction)
        
    except Exception as e:
        await ctx.send("❌ Error loading lootbox info!")
        print(f"Lootbox info prefix error: {e}")

# Background task for dividends
@tasks.loop(hours=24)
async def process_dividends():
    """Process dividend payments for eligible stocks"""
    try:
        all_users = db.reference('users').get() or {}
        dividend_stocks = {
            'AAPL': 0.0025, 'MSFT': 0.002, 'JNJ': 0.003, 
            'KO': 0.0035, 'PG': 0.003
        }
        
        for user_id, user_data in all_users.items():
            stocks = user_data.get('stocks', {})
            dividend_tracker = user_data.get('dividend_tracker', {})
            
            for symbol, info in stocks.items():
                if symbol in dividend_stocks:
                    shares = info.get('shares', 0)
                    last_dividend = dividend_tracker.get(symbol, {}).get('last_dividend')
                    
                    if not last_dividend:
                        dividend_tracker.setdefault(symbol, {})['last_dividend'] = datetime.utcnow().isoformat()
                        continue
                    
                    try:
                        last_time = datetime.fromisoformat(last_dividend)
                        now = datetime.utcnow()
                        
                        if (now - last_time).days >= 7:  # Weekly dividends
                            dividend_amount = shares * dividend_stocks[symbol] * 100
                            user_data['wallet'] += dividend_amount
                            
                            dividend_tracker[symbol]['last_dividend'] = now.isoformat()
                            dividend_tracker[symbol]['total_received'] = dividend_tracker[symbol].get('total_received', 0) + dividend_amount
                            
                            user_data['dividend_tracker'] = dividend_tracker
                            update_user_data(user_id, user_data)
                    except:
                        continue
    except Exception as e:
        print(f"Error in dividends: {e}")

# Enhanced balance view with quick actions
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
        await interaction.response.send_modal(EnhancedQuickDepositModal())
    
    @ui.button(label="💰 Quick Withdraw", style=discord.ButtonStyle.red, emoji="💸")
    async def quick_withdraw(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your balance panel!", ephemeral=True)
            return
        await interaction.response.send_modal(EnhancedQuickWithdrawModal())
    
    @ui.button(label="📊 View Portfolio", style=discord.ButtonStyle.blurple, emoji="📈")
    async def view_portfolio(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your balance panel!", ephemeral=True)
            return
        
        embed, view = await create_portfolio_embed_and_view(interaction.user.id)
        await interaction.response.send_message(embed=embed, view=view, ephemeral=True)
    
    @ui.button(label="🔄 Refresh", style=discord.ButtonStyle.gray, emoji="♾️")
    async def refresh_balance(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This is not your balance panel!", ephemeral=True)
            return
        
        embed, view = create_enhanced_balance_embed_and_view(interaction.user.id)
        await interaction.response.edit_message(embed=embed, view=view)

class EnhancedQuickDepositModal(ui.Modal, title='Quick Bank Deposit'):
    amount = ui.TextInput(label='Amount to Deposit', placeholder='Enter amount (e.g., 1000, 5k)', max_length=20)
    
    async def on_submit(self, interaction: discord.Interaction):
        try:
            deposit_amount = parse_amount(self.amount.value)
            if deposit_amount <= 0:
                await interaction.response.send_message("❌ Amount must be positive!", ephemeral=True)
                return
            
            data = get_user_data(interaction.user.id)
            if data['wallet'] < deposit_amount:
                await interaction.response.send_message(f"❌ Insufficient wallet balance! You have ${data['wallet']:,.2f}", ephemeral=True)
                return
            
            data['wallet'] -= deposit_amount
            data['bank'] += deposit_amount
            update_user_data(interaction.user.id, data)
            
            await interaction.response.send_message(
                f"✅ Successfully deposited ${deposit_amount:,.2f} to your bank!\n"
                f"💵 Wallet: ${data['wallet']:,.2f} | 🏦 Bank: ${data['bank']:,.2f}", 
                ephemeral=True
            )
        except ValueError:
            await interaction.response.send_message("Please enter a valid amount!", ephemeral=True)

class EnhancedQuickWithdrawModal(ui.Modal, title='Quick Bank Withdrawal'):
    amount = ui.TextInput(label='Amount to Withdraw', placeholder='Enter amount (e.g., 500, 2k)', max_length=20)
    
    async def on_submit(self, interaction: discord.Interaction):
        try:
            withdraw_amount = parse_amount(self.amount.value)
            if withdraw_amount <= 0:
                await interaction.response.send_message("❌ Amount must be positive!", ephemeral=True)
                return
            
            data = get_user_data(interaction.user.id)
            if data['bank'] < withdraw_amount:
                await interaction.response.send_message(f"❌ Insufficient bank balance! You have ${data['bank']:,.2f}", ephemeral=True)
                return
            
            data['bank'] -= withdraw_amount
            data['wallet'] += withdraw_amount
            update_user_data(interaction.user.id, data)
            
            await interaction.response.send_message(
                f"✅ Successfully withdrew ${withdraw_amount:,.2f} from your bank!\n"
                f"💵 Wallet: ${data['wallet']:,.2f} | 🏦 Bank: ${data['bank']:,.2f}", 
                ephemeral=True
            )
        except ValueError:
            await interaction.response.send_message("Please enter a valid amount!", ephemeral=True)

def create_enhanced_balance_embed_and_view(user_id):
    """Enhanced balance display with detailed breakdown"""
    data = get_user_data(user_id)
    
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
    
    view = BalanceQuickActionsView(user_id)
    return embed, view

@bot.tree.command(name="toggle_trading", description="Enable or disable automated trading")
async def toggle_trading_slash(interaction: discord.Interaction):
    """Slash command to toggle automated trading"""
    data = get_user_data(interaction.user.id)
    auto_trading = data.setdefault("auto_trading", {})
    
    auto_trading["enabled"] = not auto_trading.get("enabled", False)
    update_user_data(interaction.user.id, data)
    
    status = "enabled" if auto_trading["enabled"] else "disabled"
    await interaction.response.send_message(f"🤖 Automated trading {status}!", ephemeral=True)

@bot.tree.command(name="set_risk", description="Set risk management parameters for automated trading")
@app_commands.describe(stop_loss="Stop loss percentage (e.g., 5 for 5%)", take_profit="Take profit percentage (e.g., 15 for 15%)")
async def set_risk_slash(interaction: discord.Interaction, stop_loss: float, take_profit: float):
    """Slash command to set risk management parameters"""
    try:
        # Validate ranges
        if not (0 < stop_loss <= 100):
            await interaction.response.send_message("❌ Stop loss must be between 0% and 100%!", ephemeral=True)
            return
        if not (0 < take_profit <= 100):
            await interaction.response.send_message("❌ Take profit must be between 0% and 100%!", ephemeral=True)
            return
        
        # Update user data
        data = get_user_data(interaction.user.id)
        auto_trading = data.setdefault("auto_trading", {})
        auto_trading["stop_loss"] = stop_loss / 100  # Convert to fraction
        auto_trading["take_profit"] = take_profit / 100  # Convert to fraction
        update_user_data(interaction.user.id, data)
        
        embed = discord.Embed(
            title="✅ Risk Management Updated",
            description="Your automated trading risk parameters have been configured",
            color=discord.Color.green()
        )
        
        embed.add_field(
            name="📊 New Settings",
            value=f"📉 **Stop Loss:** {stop_loss}%\n📈 **Take Profit:** {take_profit}%",
            inline=False
        )
        
        embed.add_field(
            name="💡 Info",
            value="These settings apply to all your automated trading strategies",
            inline=False
        )
        
        await interaction.response.send_message(embed=embed, ephemeral=True)
        
    except Exception as e:
        await interaction.response.send_message(f"❌ Error updating risk management: {str(e)}", ephemeral=True)

@bot.tree.command(name="gambling_stats", description="View your gambling statistics")
async def gambling_stats_slash(interaction: discord.Interaction):
    """Show gambling statistics"""
    data = get_user_data(interaction.user.id)
    gambling_stats = data.get("gambling", {})
    
    embed = discord.Embed(
        title="🎰 Your Gambling Statistics",
        description="Complete overview of your casino performance",
        color=discord.Color.gold()
    )
    
    games_played = gambling_stats.get('games_played', 0)
    total_won = gambling_stats.get('total_won', 0)
    total_lost = gambling_stats.get('total_lost', 0)
    net_profit = total_won - total_lost
    
    embed.add_field(
        name="🎯 Performance Overview",
        value=f"```diff\n{'+ ' if net_profit >= 0 else '- '}Net P&L: ${abs(net_profit):,.2f}\n+ Total Won: ${total_won:,.2f}\n- Total Lost: ${total_lost:,.2f}\nGames Played: {games_played}```",
        inline=False
    )
    
    if games_played > 0:
        win_rate = (total_won / (total_won + total_lost) * 100) if (total_won + total_lost) > 0 else 0
        avg_bet = (total_won + total_lost) / games_played if games_played > 0 else 0
        
        embed.add_field(
            name="📊 Statistics",
            value=f"**Win Rate:** {win_rate:.1f}%\n**Average Bet:** ${avg_bet:,.2f}\n**Biggest Win:** ${gambling_stats.get('biggest_win', 0):,.2f}",
            inline=True
        )
    
    await interaction.response.send_message(embed=embed, ephemeral=True)

@bot.tree.command(name="help", description="Show the comprehensive help menu")
async def help_slash(interaction: discord.Interaction):
    """Slash command version of help"""
    is_admin = str(interaction.user.id) in ADMIN_IDS
    view = HelpView(interaction.user.id, is_admin)
    embed = view.get_embed(0)
    await interaction.response.send_message(embed=embed, view=view, ephemeral=True)

@bot.tree.command(name="test_career", description="Test if career system is working")
async def test_career_slash(interaction: discord.Interaction):
    """Test command to verify career system is accessible"""
    try:
        # Test if we can access career data
        available_careers = list(CAREERS_DATA.keys())
        user_data = get_user_data(interaction.user.id)
        current_career = user_data.get('career', 'None')
        
        embed = discord.Embed(
            title="📁 Career System Test",
            description="Testing career system functionality",
            color=discord.Color.blue()
        )
        
        embed.add_field(
            name="👥 Your Current Career",
            value=current_career,
            inline=True
        )
        
        embed.add_field(
            name="🏢 Available Careers",
            value="\n".join(available_careers),
            inline=True
        )
        
        embed.add_field(
            name="🔧 System Status",
            value="✅ Career system is working!",
            inline=False
        )
        
        await interaction.response.send_message(embed=embed, ephemeral=True)
        
    except Exception as e:
        await interaction.response.send_message(f"❌ Career system error: {str(e)}", ephemeral=True)
        import traceback
        traceback.print_exc()

@bot.tree.command(name="sync_commands", description="[Admin] Manually sync slash commands")
async def sync_commands_slash(interaction: discord.Interaction):
    """Manually sync slash commands for testing"""
    if not is_admin(interaction):
        await interaction.response.send_message("You are not authorized to use this command.", ephemeral=True)
        return
    
    try:
        await interaction.response.defer(ephemeral=True)
        
        # Sync to current guild first for faster testing
        guild_synced = await bot.tree.sync(guild=interaction.guild)
        
        # Then sync globally
        global_synced = await bot.tree.sync()
        
        command_names = [cmd.name for cmd in global_synced]
        
        embed = discord.Embed(
            title="✅ Commands Synced Successfully",
            description="Slash commands have been updated",
            color=discord.Color.green()
        )
        
        embed.add_field(
            name="📊 Sync Results",
            value=f"Guild: {len(guild_synced)} commands\nGlobal: {len(global_synced)} commands",
            inline=True
        )
        
        embed.add_field(
            name="🔧 Available Commands",
            value="\n".join(command_names[:20]) + ("\n... and more" if len(command_names) > 20 else ""),
            inline=False
        )
        
        embed.set_footer(text="Commands may take a few minutes to appear in Discord")
        
        await interaction.followup.send(embed=embed, ephemeral=True)
        
    except Exception as e:
        await interaction.followup.send(f"❌ Error syncing commands: {str(e)}", ephemeral=True)
        import traceback
        traceback.print_exc()


# --- SLASH COMMANDS END ---



@bot.event
async def on_ready():
    import asyncio
    async def sync_and_start():
        # --- GLOBAL SLASH COMMAND SYNC FOR ALL GUILDS ---
        try:
            print("Starting command sync...")
            
            # List all commands before sync
            commands_before = [cmd.name for cmd in bot.tree.get_commands()]
            print(f"Commands registered before sync: {commands_before}")
            
            # Check specifically for career commands
            career_commands = [cmd.name for cmd in bot.tree.get_commands() if 'career' in cmd.name]
            print(f"Career commands found: {career_commands}")
            
            # Sync commands globally
            synced = await bot.tree.sync()
            print(f"✅ Synced {len(synced)} slash commands globally to all guilds.")
            
            # List synced commands
            command_names = [cmd.name for cmd in synced]
            print(f"Synced commands: {command_names}")
            
            # Optional: For faster testing, uncomment the line below and replace YOUR_GUILD_ID with your test server ID
            await bot.tree.sync(guild=discord.Object(id=940506967741460521))
            print(f"✅ Also synced commands to guild {940506967741460521} for immediate testing")
            
        except Exception as e:
            print(f"❌ Global sync failed: {e}")
            import traceback
            traceback.print_exc()
        
        # Start performance monitoring
        try:
            asyncio.create_task(start_performance_monitoring())
            print("✅ Performance monitoring started")
        except Exception as e:
            print(f"❌ Failed to start performance monitoring: {e}")
        
        # Start background tasks
        try:
            apply_fd_interest.start()
            stock_tracking_loop.start()
            automated_trading_loop.start()
            print("✅ Background tasks started successfully")
        except Exception as e:
            print(f"❌ Failed to start background tasks: {e}")
        
        print(f"🤖 Bot is ready. Logged in as {bot.user}")
        print("📝 Note: Slash commands may take a few minutes to appear in Discord")
    
    asyncio.create_task(sync_and_start())

bot.run(TOKEN)